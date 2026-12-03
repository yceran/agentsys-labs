"""`lab lint`: the staff check every drill must pass before it ships.

Every rule here exists so a learner never meets a broken drill: a problem with
no stub (nothing to do), a solution that still has one (the answer is wrong), a
readme without its "Done when" line (no way to know you finished), or a
solution file copied into the problem folder (the answer given away).
"""
from __future__ import annotations

from pathlib import Path

from .drills import DRILL_ID, all_drills, unfinished_markers

REQUIRED_HEADINGS = ("## Done when", "## Not required yet")


def lint_drill(drill) -> list[str]:
    problems: list[str] = []
    if not DRILL_ID.match(drill.id):
        problems.append("id must look like 01.03-short-slug")
    explainer_only = (drill.path / "explainer").is_dir() and not drill.problem.exists()
    if explainer_only:
        readme = drill.path / "explainer" / "readme.md"
        if not readme.exists() or not readme.read_text(encoding="utf-8").strip():
            problems.append("explainer/readme.md is missing or empty")
        return problems

    for variant in (drill.problem, drill.solution):
        name = variant.name
        if not variant.is_dir():
            problems.append(f"{name}/ is missing")
            continue
        readme = variant / "readme.md"
        if not readme.exists() or not readme.read_text(encoding="utf-8").strip():
            problems.append(f"{name}/readme.md is missing or empty")
        if not (variant / "main.py").exists():
            problems.append(f"{name}/main.py is missing")

    if drill.problem.is_dir():
        readme = drill.problem / "readme.md"
        text = readme.read_text(encoding="utf-8") if readme.exists() else ""
        for heading in REQUIRED_HEADINGS:
            if heading not in text:
                problems.append(f"problem/readme.md has no '{heading}' section")
        if unfinished_markers(drill.problem) == 0:
            problems.append("problem/ has no stub (raise NotImplementedError) - nothing to do")
    if drill.solution.is_dir() and unfinished_markers(drill.solution):
        problems.append("solution/ still contains a stub")

    p, s = drill.problem / "main.py", drill.solution / "main.py"
    if p.exists() and s.exists() and p.read_text(encoding="utf-8") == s.read_text(encoding="utf-8"):
        problems.append("problem/main.py is identical to solution/main.py - the answer is given away")

    tests = list(drill.tests.glob("test_*.py")) if drill.tests.is_dir() else []
    if not tests:
        problems.append("tests/ has no test_*.py file")
    return problems


def lint_all(root: Path) -> dict[str, list[str]]:
    return {d.id: lint_drill(d) for d in all_drills(root)}
