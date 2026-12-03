"""`lab reset` and `lab pick`: move the course project between checkpoints.

The project's history lives on a `checkpoints` branch: one commit per step,
each message starting with the step's slug and a colon, e.g.
    m01-first-call: Call Claude and Gemini on the same invoice
`reset <slug>` puts the learner's branch at the START of that step (the commit
before it), or at its finished state with --final. `pick <slug>` applies just
that step on top of the learner's own work.

Safety, because a learner's work is the one thing this must never lose:
  - refuses on uncommitted changes (commit or stash first);
  - makes a backup branch before every reset and prints the command to undo;
  - refuses when two commits share a slug, instead of guessing;
  - never force-deletes anything.
"""
from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

BRANCH = "checkpoints"


class GitError(SystemExit):
    pass


def git(root: Path, *args: str, check: bool = True) -> str:
    proc = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise GitError(f"lab: git {' '.join(args)} failed:\n{proc.stderr.strip()}")
    return proc.stdout.strip()


def _require_repo(root: Path) -> None:
    if git(root, "rev-parse", "--is-inside-work-tree", check=False) != "true":
        raise GitError("lab: this folder is not a git repository.")


def _require_clean(root: Path) -> None:
    if git(root, "status", "--porcelain"):
        raise GitError("lab: you have uncommitted changes. Commit them "
                       "(git add -A && git commit -m wip) or stash them (git stash), then retry.")


def find_step(root: Path, slug: str, branch: str = BRANCH) -> str:
    """The one commit on `branch` whose subject starts with '<slug>:'."""
    if not git(root, "rev-parse", "--verify", "--quiet", branch, check=False):
        raise GitError(f"lab: there is no '{branch}' branch. Fetch it with: "
                       f"git fetch origin {branch}:{branch}")
    log = git(root, "log", branch, "--format=%H%x00%s")
    hits = [line.split("\x00", 1)[0] for line in log.splitlines()
            if line.split("\x00", 1)[1].startswith(f"{slug}:")]
    if not hits:
        raise GitError(f"lab: no step called {slug!r} on '{branch}'. "
                       f"Run `lab steps` to list them.")
    if len(hits) > 1:
        raise GitError(f"lab: {len(hits)} commits on '{branch}' start with '{slug}:' "
                       f"({', '.join(h[:8] for h in hits)}). Refusing to guess - "
                       f"this is a course bug; please report it.")
    return hits[0]


def steps(root: Path, branch: str = BRANCH) -> list[tuple[str, str]]:
    """(slug, subject) for every step, oldest first."""
    _require_repo(root)
    log = git(root, "log", "--reverse", branch, "--format=%s")
    out = []
    for subject in log.splitlines():
        if ":" in subject:
            out.append((subject.split(":", 1)[0], subject))
    return out


def reset(root: Path, slug: str, final: bool = False, branch: str = BRANCH) -> str:
    _require_repo(root)
    _require_clean(root)
    commit = find_step(root, slug, branch)
    if final:
        target = commit
    else:
        parents = git(root, "rev-list", "--parents", "-n", "1", commit).split()
        if len(parents) < 2:
            raise GitError(f"lab: {slug!r} is the first step; there is no 'start' "
                           f"before it. Use --final to see its finished state.")
        target = parents[1]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup, n = f"lab-backup/{stamp}", 1
    while git(root, "rev-parse", "--verify", "--quiet", backup, check=False):
        n += 1                                        # two resets in one second
        backup = f"lab-backup/{stamp}-{n}"
    git(root, "branch", backup)                       # never lose the learner's work
    git(root, "reset", "--hard", target)
    where = "finished state" if final else "start"
    return (f"Moved to the {where} of {slug}.\n"
            f"Your previous work is saved on branch {backup}.\n"
            f"To undo: git reset --hard {backup}")


def pick(root: Path, slug: str, branch: str = BRANCH) -> str:
    _require_repo(root)
    _require_clean(root)
    commit = find_step(root, slug, branch)
    proc = subprocess.run(["git", "cherry-pick", commit], cwd=root,
                          capture_output=True, text=True)
    if proc.returncode != 0:
        return (f"Applying {slug} hit a conflict with your own changes.\n"
                f"Fix the files git lists (git status), then: git add -A && git cherry-pick --continue\n"
                f"Or give up and go back: git cherry-pick --abort")
    return f"Applied {slug} on top of your work."
