# The escalation digest, built by steering an agent

Everything here came out of one real piece of work: a person adding an **escalation digest** to the reference agent
in `reference/`, by steering Claude Code rather than writing code. Lesson 1.1 of the course shows it as a film; this
folder is what the session left behind, so you can read it for yourself.

The digest is one file that someone on the operations team reads each morning: every email the support agent handed
to a person since the last digest, with the reason.

Read it in this order:

| File | What it is |
|---|---|
| `1-interview-spec-tickets.md` | The first session: the person's request, the agent's questions and the person's answers, then the spec and the tickets |
| `2-spec-first-draft.md` | The spec as the agent first wrote it. Look at the sample digest's refund amount, then at order LC-10440 in `reference/data/orders.json` |
| `2-spec.md` | The spec as it ended |
| `3-tickets.md` | The work in six tickets, D1 to D6 |
| `4-builds/` | One fresh session per ticket: the request, what the agent did, its report, and the change it committed |
| `5-review.md` | A fresh session on a different model reviewing all six changes against the spec |
| `6-fixes.md` | The person chose five of the ten findings; this session fixed them |
| `7-check/` | The person's own check: the real agent on two emails, then the digest run twice |

The digest code itself is not part of this repo's `reference/` folder: it lived on a branch made for the film. The
diffs in `4-builds/` and `6-fixes.md` show every line of it.

Costs and times are in the lesson ("The case in numbers"). The agent's words are unedited, mistakes included; the
first draft of the spec invented a figure, and the person caught it.
