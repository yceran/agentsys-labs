"""Drill 01.99 - your own problem. Same file as problem/main.py: there is no answer to give away.

Nothing to write here: this drill's work is in my-domain/, done with your coding
agent. `python -m lab run 01.99` runs this file, which prints what it finds there.
"""
from pathlib import Path

HEADINGS = ("## The task", "## What it arrives as", "## What has to be looked up",
            "## The decision or reply at the end", "## Who does it now, and how often",
            "## What a bad job costs", "## What it must never do")


def summary(domain: Path) -> list[str]:
    lines = []
    problem = domain / "problem.md"
    text = problem.read_text(encoding="utf-8") if problem.exists() else ""
    for h in HEADINGS:
        if h not in text:
            state = "missing"
        else:
            body = text.split(h, 1)[1].split("\n## ", 1)[0].strip()
            state = "TODO" if (not body or "TODO" in body) else "filled"
        lines.append(f"{state:8} {h[3:]}")
    files = sorted((domain / "inputs").glob("*.txt"))
    lines.append(f"{len(files)} inputs")
    for f in files:
        first = f.read_text(encoding="utf-8").strip().splitlines()
        lines.append(f"  {f.name}  {(first[0] if first else '(empty)')[:66]}")
    return lines


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]          # the lab repo
    print("\n".join(summary(root / "my-domain")))
