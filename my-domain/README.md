# Your own problem

This folder holds the one problem you carry from Module 1 to the capstone. Each
module adds one real piece here; nothing is described twice. By the capstone it
holds a working agent for your problem, its tests and its evidence.

| Module | What you add here | Check |
|---|---|---|
| 1 | `problem.md` (seven parts) and 5 example inputs in `inputs/`, written with your coding agent | `lab check 01.99` |
| 3 | `verdict.md`: a workflow or an agent, and why | `lab check 03.99` |
| 4 | `brief.md` (D1) and 20 test cases with expected outcomes (D2) | `lab check 04.99` |
| 5 | your 2-3 tools, as working functions | `lab check 05.99` |
| 6 | your documents, searchable | `lab check 06.99` |
| 8 | your agent, run on your 20 cases | `lab check 08.99` |
| 9-10 | its traces, labelled failures and an eval score | `lab check 10.99` |
| 15-20 | design review (D3), reliability report (D4), red-team, runbook (D5) | |
| 22 | the defence, on your own system | |

The drills for later modules arrive with those modules. Every module's
**NN.99** drill is this folder.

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
