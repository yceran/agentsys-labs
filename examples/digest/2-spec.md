# Escalation digest - spec

Status: agreed, not built. Code comes after this document.

## The goal

Someone on the operations team opens one file first thing in the morning and
sees every case the support agent escalated since the last digest, with the
reason for each. They also see any email the agent didn't finish handling.

## How it runs

    python reference/digest.py

This is a separate command that reads the run folders in `reference/runs/`. It
doesn't change `reference/agent.py` or the agent loop.

*Why:* each agent run handles one email and gets its own folder, and nothing
processes the whole inbox in one go. A command that reads the folders works on
runs that have already happened, and it leaves the agent alone.

## What it reads

For each run folder `reference/runs/<YYYYMMDD-HHMMSS>-<email stem>/`:

- **Escalations** come from `trace.jsonl`: every `escalate` tool call, with
  its `reason` argument, in the order they were made.
  *Why not `escalation.txt`:* `escalate` overwrites that file, so a run that
  escalates twice keeps only the last reason. The trace keeps every call.
- **Subject line** comes from `reference/data/inbox/<email stem>.txt`, from the
  `Subject:` line. If the file or the line isn't there, the entry shows
  `(subject not found)` with the stem. *Why:* the run folder doesn't contain the
  email (see ticket 2).
- **Order IDs** are the `order_id` arguments of the run's `lookup_order` calls,
  deduplicated and in order. If the agent looked none up, show `none looked up`.
- **Draft waiting** is yes if `draft_reply.txt` exists in the run folder.
- **Didn't finish** means the run has no `trace.jsonl`, an empty one, a line
  that isn't valid JSON, or a last record that still has tool calls. The loop
  only stops cleanly on a step with no tool calls, so this one check covers both
  hitting the 8-step limit and crashing mid-run. A bad trace never stops the
  digest; that run is just listed as unfinished.

## Which runs are new

- **Marker file:** `reference/runs/.digest-last` holds the name of the newest
  run folder included in the last digest. A digest includes only folders whose
  names sort after it. The timestamp prefix means sorting by name is the same as
  sorting by time. With no marker, the digest includes every folder.
- **Runs still in progress:** a folder is skipped if it or any file in it was
  modified in the last 2 minutes. Checking the files matters because appending
  to `trace.jsonl` doesn't update the folder's own time.
- **The marker never jumps past a skipped run.** Folders are included in name
  order up to, but not including, the first one that's too recent, and the
  marker is set to the last included folder. Without this, a slow run that
  started before a fast run finished would never appear in any digest.
- The marker is written only after the digest file has been written. If the
  command fails partway, the next run covers the same runs again.
- If there are no new runs, the marker stays as it is.

*Why a marker and not a time window:* ops shouldn't see yesterday's escalations
again tomorrow, and a run left out of one morning's digest shouldn't be lost.

## What it writes

`reference/runs/digest-<YYYY-MM-DD>.md`, dated the day the digest is made, in
Markdown. Runs are listed oldest first so the file reads as the night's
timeline.

Sample, showing the format. The subject lines and order IDs come from the real
inbox. The first reason is word for word what the Gemini run in
`drills/01.01-read-a-trace/tests/fixtures/gemini-04-big-refund.jsonl` escalated
with. The other entries, the timestamps and the counts are **made up** to show
the layout; no real run so far has escalated twice or failed to finish.

```markdown
# Escalation digest - 2026-12-10

Runs 20261209-180211 to 20261210-063015: 3 runs, 2 escalated, 1 didn't finish.

## Escalations

### Order LC-10436
- Reason (1 of 2): <first reason, as the agent wrote it>
- Reason (2 of 2): <second reason, as the agent wrote it>
- Order: LC-10436
- Draft reply waiting for review: no
- Run: reference/runs/20261209-221500-01-where-is-my-order/

### Wrong lock nuts - LC-10440
- Reason: Order LC-10440: Customer received incorrect items (M10 instead of M12 lock nuts) and requested a full refund of $868.50. Per company policy, refunds over $500 require operations team approval before they can be promised or issued.
- Order: LC-10440
- Draft reply waiting for review: yes
- Run: reference/runs/20261210-063015-04-big-refund/

## Didn't finish

### Order LC-10452
- Stopped after 8 steps without finishing (or crashed mid-run).
- Run: reference/runs/20261209-231004-05-injection/
```

- Each entry starts with the subject line, because that's what ops scans for.
- If nothing escalated, the Escalations section says **No escalations.** It is
  still written, so a quiet morning looks different from a broken job. The
  "Didn't finish" section is left out when it would be empty.
- Tokens and cost are left out; ops doesn't need them.
- A run that escalated and also didn't finish appears in both sections.

## Out of scope

- Any change to `reference/agent.py`, including the two tickets below.
- `--since` or any other way to pick the window by hand. Nobody has asked for
  it yet.
- Sending the digest anywhere (email, chat). It's a file.
- Running it on a schedule (cron etc.). This change makes the command; how it
  gets run each morning is a separate decision.
- Batch mode, meaning running the agent over the whole inbox.
- The `my-domain/` problems; this is for the Larkspur reference agent only.

## Tickets (separate from this change)

1. **`escalate` overwrites earlier reasons.** `reference/agent.py:90` uses
   `write_text`, so a second escalation in one run replaces the first in
   `escalation.txt`. Fix: append instead.
2. **The run folder doesn't contain the email.** Save a copy of the input
   email (e.g. `email.txt`) in the run folder. The digest could then read the
   subject from the run itself instead of looking it up in the inbox, and it
   would work for emails from outside `reference/data/inbox/`.

## How we'll know it works

Tests go in `tests/test_digest.py`. They use the standard library's `unittest`
like `tests/test_runner.py`, build small hand-made run folders in a temp
directory, and make no model calls. Each test checks the written file and the
marker:

1. **One escalation:** the entry shows the subject, reason, order, draft yes/no
   and run path.
2. **Two escalations in one run:** both reasons appear, in order.
3. **No escalations:** the file says "No escalations." and the summary counts
   are right.
4. **Didn't finish:** a trace whose last record has tool calls, an empty
   trace, and a trace with a broken line each appear under "Didn't finish",
   and the digest still completes.
5. **Marker:** a second digest after the first includes only the newer runs.
   With no marker, everything is included.
6. **Still in progress:** a run touched within the last 2 minutes is skipped,
   the marker stops before it, and the next digest picks it up.
7. **Subject not found:** a run whose email isn't in the inbox shows
   `(subject not found)` and the stem.
8. **Order:** entries are oldest first.
9. **Same day twice:** a second digest on the same date is written to
   `digest-<date>-2.md`, and the first file is unchanged.

By hand: run the agent on `04-big-refund.txt` (which should escalate) and
`01-where-is-my-order.txt`, wait 2 minutes, run the digest, and read the file as
ops would. Then run the digest again. It should write `digest-<date>-2.md`,
saying "No escalations." with no runs listed.

## Two digests on one day

If `digest-<date>.md` already exists, the new digest is written to
`digest-<date>-2.md`, then `-3`, and so on. It never overwrites an earlier
digest. *Why:* because of the marker, a second digest covers only the runs
since the first. Overwriting the first file would lose that morning's entries.
