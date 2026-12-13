# AI Agent Systems - labs

The hands-on half of the course. The lessons live on CodeAlibi; the code you
write lives here, against real models.

## Setup (5 minutes)

Work in one of two places. The commands are the same in both.

- **Your own machine.** You need Python 3.10+ and git. The `lab` runner uses
  only the standard library; the reference agent needs
  `python -m pip install anthropic google-genai`.
- **A browser workspace, nothing to install.** On this repository's GitHub page
  press **Code -> Codespaces -> Create codespace**. Python, both model libraries
  and your `.env` are set up for you, and `lab doctor` runs when it opens.
  Personal GitHub accounts get a free monthly allowance (120 core-hours on the
  free plan as of Dec 2026, about 60 hours on the default 2-core machine), so
  stop the workspace when you finish a sitting.

On your own machine:

    git clone https://github.com/yceran/agentsys-labs && cd agentsys-labs
    cp .env.example .env        # then add at least one way to reach a model
    python -m lab doctor        # tells you what is missing

With [uv](https://docs.astral.sh/uv/) you can also run `uv run lab ...`.

**No paid key needed.** Every lab has a free path: a free-tier API key, free
models through OpenRouter, or local models with [Ollama](https://ollama.com).
Free tiers change; the course re-checks them each term.

## Your two coding agents (Lesson 1.2)

Part I of the course is done by steering a coding agent, not by typing code.

- **OpenCode** - free and open source. Connect it to a model with `/connect`;
  a free Gemini API key works, and it is the same key the reference agent uses.
- **Claude Code** - optional, needs a Claude plan (the free plan does not include it).
  The course films use it.

    python -m lab check workbench          is your bench ready?

## The commands

    python -m lab list                     every drill and your progress
    python -m lab run 01.03                run a drill's main.py with your .env
    python -m lab check 01.03              run its tests; writes reports/<drill>.json
    python -m lab check 01.03 --repeat 5   done only if every run passes (pass^k)
    python -m lab steps                    the course project's checkpoints
    python -m lab reset <step>             jump to the start of a step
    python -m lab reset <step> --final     ...or to its finished state
    python -m lab pick <step>              apply one step on top of your work
    python -m lab doctor                   is this machine ready?

## How a drill works

    drills/01.03-cost-of-a-call/
        problem/    main.py with stubs, and readme.md (start here)
        solution/   the finished version - look only when stuck
        tests/      what `lab check` runs

A stub raises `NotImplementedError`, so an unfinished drill shows **TODO**, never
a quiet wrong answer. Each readme ends with **Done when** (what you will see) and
**Not required yet** (what to skip for now).

Upload the report `lab check` writes on the lesson page to get feedback.

## Your own problem

`my-domain/` holds the one problem you carry from Module 1 to the capstone. Each
module adds one real piece to it (its test cases, its tools, an agent that runs
on it), and every module's **NN.99** drill checks that piece. No problem of your
own? `my-domain/README.md` has three stand-ins to start from.

## The project and its checkpoints

The course project grows one step per module on the `checkpoints` branch.
`lab reset` and `lab pick` move you between steps. They refuse to run over
uncommitted work, make a backup branch before every reset, and print the command
to undo it.

## For course staff

    python -m lab lint                          every drill is well formed
    python -m unittest discover -s tests -v     the runner's own tests
