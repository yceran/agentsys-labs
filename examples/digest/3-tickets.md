# Escalation digest - tickets

Built from `docs/digest-spec.md`; read that first. Each ticket ends with a
working `python reference/digest.py` and passing tests, and is small enough for
one fresh session. "Tests" refers to the numbered list in the spec's "How
we'll know it works".

    D1 ──┬── D2
         ├── D3
         ├── D4 ── D5
         └── D6

D2, D3, D4 and D6 each wait only on D1, so they can be built in any order. A1
and A2 are separate from the digest work.

## Facts a fresh session needs

- A run folder is `reference/runs/<YYYYMMDD-HHMMSS>-<email stem>/`, written by
  `run()` in `reference/agent.py`. It can contain `trace.jsonl`,
  `draft_reply.txt` and `escalation.txt`.
- Each line of `trace.jsonl` is one step:
  `{"step", "seconds", "stop", "text", "tool_calls": [{"name", "args"}],
  "tool_results": [{"name", "result"}], "tokens_in", "tokens_out"}`.
  Real examples are in `drills/01.01-read-a-trace/tests/fixtures/`.
- Tests use the standard library's `unittest`, like `tests/test_runner.py`, and
  run with `python -m unittest discover -s tests -v`. They make no model calls.
- `reference/` is not a package. Tests load `reference/digest.py` by putting
  `reference/` on `sys.path`. Don't import `agent.py`; it needs the model SDKs.
- Leave `reference/agent.py` unchanged in every D ticket.

---

## D1 - Skeleton: every escalation, oldest first

**Waits on:** nothing.

Build `reference/digest.py`. It reads every run folder (no marker yet), finds
every `escalate` call in each trace, and writes
`reference/runs/digest-<YYYY-MM-DD>.md` with:

- the title, and the summary line ("Runs A to B: N runs, M escalated"),
- an "Escalations" section with one entry per escalating run, oldest first. The
  heading is the run folder name for now; it lists each reason (numbered
  "1 of 2" when there is more than one) and the run path,
- **No escalations.** when there are none.

For testing, put the work in one function that takes the runs directory, the
inbox directory, today's date and the current time as parameters. `main()`
passes the real values. Later tickets use the same parameters.

**Done when:** tests 2, 3 and 8 pass, plus a reason-and-path version of test 1.
Running the command with no `reference/runs/` folder doesn't crash.

**Not in this ticket:** subject lines, order IDs, draft flag, "Didn't finish",
the marker, skipping recent runs, same-day naming.

## D2 - Entry details: subject, order, draft

**Waits on:** D1.

- Each entry's heading becomes the `Subject:` line from
  `<inbox>/<email stem>.txt`. If the file or the line is missing, it shows
  `(subject not found) - <stem>`.
- Add `Order:` with the `order_id` values from `lookup_order` calls, in order
  and without repeats, or `none looked up`.
- Add `Draft reply waiting for review:` yes if `draft_reply.txt` exists.

**Done when:** tests 1 (in full) and 7 pass.

## D3 - "Didn't finish" section

**Waits on:** D1.

A run didn't finish if `trace.jsonl` is missing or empty, has a line that isn't
valid JSON, or its last record has tool calls. List those runs under "Didn't
finish", leaving the section out when it's empty. Add "K didn't finish" to the
summary line. A bad trace must not stop the digest. Escalations before the bad
line still count, so a run can appear in both sections.

**Done when:** test 4 passes. If D2 is done, these entries use the subject as
their heading; if not, the folder name.

## D4 - Marker: only runs since the last digest

**Waits on:** D1.

Read `reference/runs/.digest-last` and include only folders whose names sort
after it, or every folder if the marker is missing. After the digest file is
written, and only then, set the marker to the last included folder. If there
are no new runs, leave the marker as it is. Ignore the digest files and the
marker itself when listing run folders.

**Done when:** test 5 passes, plus a test that the marker is unchanged when
writing the digest fails.

## D5 - Skip runs still in progress

**Waits on:** D4.

Skip a run folder if it or any file in it was modified within 2 minutes of the
current time. Stop at the first such folder in name order: later folders wait
too, and the marker stops before it.

**Done when:** test 6 passes, including the case where a newer finished run
sits after an older in-progress one.

## D6 - Two digests on one day

**Waits on:** D1.

If `digest-<date>.md` already exists, write `digest-<date>-2.md`, then `-3`,
and so on. Never overwrite a digest.

**Done when:** test 9 passes.

## Finished when

All D tickets are done, the whole test suite passes, and the by-hand check in
the spec's "How we'll know it works" has been done with real agent runs.

---

## Separate tickets: agent changes (not part of the digest work)

### A1 - `escalate` keeps every reason

**Waits on:** nothing.

`reference/agent.py:90` uses `write_text`, so a second `escalate` in one run
replaces the first reason in `escalation.txt`. Change it to append. The digest
doesn't depend on this, because it reads the trace.

### A2 - Save the email in the run folder

**Waits on:** nothing. A follow-up digest change waits on A2 and D2.

Save a copy of the input email as `email.txt` in the run folder. Follow-up:
have the digest read the subject from `email.txt` first, and fall back to the
inbox. That makes subjects work for emails from outside
`reference/data/inbox/`.
