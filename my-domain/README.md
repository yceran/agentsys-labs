# Your own problem

This folder holds the one problem you carry from Module 1 to the capstone. Each
module adds one real piece here; nothing is described twice. By the capstone it
holds a working agent for your problem, its tests and its evidence.

| Module | What you add here |
|---|---|
| 1 | `problem.md` (seven parts) and 5 example inputs in `inputs/`, written with your coding agent (Lesson 1.5) |
| 2 | `AGENTS.md`: what an agent working here must never do, and what to do instead (Lesson 2.2) |
| 3 | `brief.md` (D1), and `verdict.md`: a workflow or an agent, and why |
| 4 | 20 test cases with expected outcomes (D2) |
| 8 | the code that reads your inputs |
| 10 | your agent, run on your 20 cases |
| 11 | your 2-3 tools, as working functions |
| 12 | your documents, searchable |
| 14-15 | its traces, labelled failures and an eval score |
| 20-25 | design review (D3), reliability report (D4), red-team, runbook (D5) |
| 27 | the capstone: the defence, on your own system |

Each module's **NN.99** drill checks its piece of this folder: `python -m lab check 01.99`
for Module 1. The drills for later modules arrive with those modules.

## Keep it safe to share

- **Invent or anonymise.** Never paste a real customer's or patient's words,
  name, account number or address. A realistic made-up version teaches exactly
  as much.
- **Email addresses end in `.example`** (`maria@clinic.example`). The check
  fails on any other address, so a real one cannot slip in.
- **No keys.** Keys go in `.env`, which git never uploads.

## No problem of your own?

Copy one of the stand-in cases and make it yours:

    cp -r my-domain/stand-ins/clinic-coverage/* my-domain/

Stand-ins: `clinic-coverage` (healthcare), `course-petitions` (education),
`access-requests` (IT operations). Edit `problem.md` so it says what YOU would
want the agent to do; the later work is still yours.
