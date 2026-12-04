"""Checks on my-domain/: the learner's own problem, not a fixture.

These read the learner's files, so there is no single right answer. They check
that the work is there and safe to share, never what the problem is.
"""
import re
from pathlib import Path

from lab.drills import find_root

DOMAIN = find_root() / "my-domain"
INPUTS = DOMAIN / "inputs"
HEADINGS = ("## The task", "## What it arrives as", "## What has to be looked up",
            "## The decision or reply at the end", "## Who does it now, and how often",
            "## What a bad job costs")
EMAIL = re.compile(r"[\w.+-]+@([\w-]+\.)+[A-Za-z]{2,}")
KEY = re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{30,})")


def _sections(text):
    parts, current = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line.strip()
            parts[current] = []
        elif current:
            parts[current].append(line)
    return {k: "\n".join(v).strip() for k, v in parts.items()}


def test_problem_has_all_six_parts():
    path = DOMAIN / "problem.md"
    assert path.exists(), "my-domain/problem.md is missing"
    sections = _sections(path.read_text(encoding="utf-8"))
    for h in HEADINGS:
        assert h in sections, f"problem.md has no '{h}' heading - keep all six headings"
        body = sections[h]
        assert body and "TODO" not in body, f"'{h}' still has its TODO line - replace it"


def test_at_least_five_inputs():
    files = sorted(INPUTS.glob("*.txt"))
    assert len(files) >= 5, f"found {len(files)} .txt inputs in my-domain/inputs - write at least 5"
    for f in files:
        words = len(f.read_text(encoding="utf-8").split())
        assert words >= 15, f"{f.name} has {words} words - write a realistic input, at least 15 words"


def test_load_inputs_returns_them_in_order(main):
    got = main.load_inputs(str(INPUTS))
    files = sorted(INPUTS.glob("*.txt"))
    assert isinstance(got, list), f"load_inputs should return a list, got {type(got).__name__}"
    assert len(got) == len(files), f"expected {len(files)} inputs, got {len(got)}"
    assert got == [f.read_text(encoding="utf-8") for f in files], \
        "the texts are not in file-name order, or not read whole"


def test_no_real_email_addresses_or_keys():
    for f in sorted(DOMAIN.rglob("*")):
        if not f.is_file() or "stand-ins" in f.parts or f.suffix not in (".md", ".txt"):
            continue
        text = f.read_text(encoding="utf-8")
        for m in EMAIL.finditer(text):
            assert m.group(0).lower().endswith(".example"), \
                f"{f.relative_to(DOMAIN)}: '{m.group(0)}' looks real - use an address ending in .example"
        assert not KEY.search(text), f"{f.relative_to(DOMAIN)} contains what looks like an API key"
