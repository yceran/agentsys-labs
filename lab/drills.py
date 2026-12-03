"""Find drills and their parts.

A drill lives at drills/MM.NN-slug/ with:
    problem/   main.py with stubs that raise NotImplementedError, and readme.md
    solution/  the finished main.py, and readme.md
    tests/     test_*.py files; each test_* function may take `main` (the module)
An `explainer/` variant (readme only) is allowed for concept pages.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

DRILL_ID = re.compile(r"^(\d{2})\.(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
UNFINISHED = re.compile(r"raise\s+NotImplementedError|TODO\(lab\)")


@dataclass(frozen=True)
class Drill:
    id: str
    path: Path

    @property
    def problem(self) -> Path:
        return self.path / "problem"

    @property
    def solution(self) -> Path:
        return self.path / "solution"

    @property
    def tests(self) -> Path:
        return self.path / "tests"

    def variant(self, use_solution: bool) -> Path:
        return self.solution if use_solution else self.problem


def find_root(start: Path | None = None) -> Path:
    """The lab repo root: the nearest folder upwards holding drills/ and lab/."""
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        if (folder / "drills").is_dir() and (folder / "lab").is_dir():
            return folder
    raise SystemExit("lab: not inside the agentsys-labs folder (no drills/ found). "
                     "cd into the repo you cloned and try again.")


def all_drills(root: Path) -> list[Drill]:
    base = root / "drills"
    found = [Drill(p.name, p) for p in base.iterdir() if p.is_dir() and DRILL_ID.match(p.name)]
    return sorted(found, key=lambda d: d.id)


def resolve(root: Path, ref: str) -> Drill:
    """Accept the full id (01.03-cost-of-a-call), its number (01.03) or its slug."""
    drills = all_drills(root)
    exact = [d for d in drills if d.id == ref]
    if exact:
        return exact[0]
    matches = [d for d in drills if d.id.split("-", 1)[0] == ref or d.id.split("-", 1)[1] == ref]
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise SystemExit(f"lab: no drill called {ref!r}. Run `lab list` to see them.")
    raise SystemExit(f"lab: {ref!r} matches several drills: {', '.join(d.id for d in matches)}")


def unfinished_markers(folder: Path) -> int:
    """How many stubs are still in place: `raise NotImplementedError` or TODO(lab)."""
    count = 0
    for f in folder.rglob("*.py"):
        count += len(UNFINISHED.findall(f.read_text(encoding="utf-8")))
    return count
