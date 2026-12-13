"""`lab check workbench`: is your bench ready for Part I? (Lesson 1.2)

Four checks, in the same report shape as a drill's:

    free agent answers      OpenCode replies to one short prompt
    Claude Code answers     the same, if Claude Code is installed (optional: SKIP if not)
    reference agent ran     a finished run of email 01 in reference/runs/
    no key in git           .env is ignored, and no tracked file holds a key

It never prints a key's value. The two agent checks each send one short prompt,
so they use a little of whatever plan or free allowance the agent is signed in to.
"""
from __future__ import annotations

import json
import platform
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .envfile import parse

PROMPT = "Reply with the single word OK and nothing else."
EMAIL_01 = "01-where-is-my-order"

# Shapes of real keys. A value from your own .env is checked as well, whatever it looks like.
KEY_SHAPES = [
    re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"),      # Anthropic
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),          # Google / Gemini
    re.compile(r"sk-or-v1-[0-9a-f]{20,}"),          # OpenRouter
]


def _find(name: str) -> str | None:
    """On PATH, or where the agent's own installer puts it (a fresh terminal may not
    have PATH updated yet)."""
    found = shutil.which(name)
    if found:
        return found
    home = Path.home()
    for p in (home / ".opencode" / "bin" / name, home / ".local" / "bin" / name,
              home / ".claude" / "local" / name):
        if p.exists():
            return str(p)
    return None


def _ask(cmd: list[str], timeout: int) -> tuple[bool, str]:
    """Run one prompt; True if it answered OK. Exit codes differ between agents, so
    the answer itself is what counts."""
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return False, f"no answer after {timeout}s"
    except OSError as e:
        return False, f"could not start it: {e}"
    out = (proc.stdout or "").strip()
    if re.search(r"\bok\b", out, re.I):
        return True, ""
    tail = (proc.stderr or proc.stdout or "").strip()[-400:]
    return False, f"it did not answer OK (exit code {proc.returncode}).\n{tail}"


def check_free_agent(timeout: int) -> dict:
    exe = _find("opencode")
    if not exe:
        return {"status": "failed", "message":
                "OpenCode is not installed, or not on PATH. Install it (Lesson 1.2), "
                "then open a new terminal."}
    # --standalone: no background service is left running; --archived: the session stays
    # out of your session list. Both checked on OpenCode 2.5.1, 13 Dec 2026.
    ok, why = _ask([exe, "run", "--standalone", "--archived", PROMPT], timeout)
    if ok:
        return {"status": "passed", "message": ""}
    return {"status": "failed", "message":
            why + "\nOpen `opencode`, run /connect, and pick a model before checking again."}


def check_claude_code(timeout: int) -> dict:
    exe = _find("claude")
    if not exe:
        return {"status": "skipped", "message": "", "detail": "not installed - optional, so it does not count"}
    ok, why = _ask([exe, "-p", PROMPT], timeout)
    if ok:
        return {"status": "passed", "message": ""}
    return {"status": "failed", "message":
            why + "\nClaude Code is installed but did not answer: run `claude` once and sign "
                  "in, or uninstall it if you are not using it."}


def finished_runs(root: Path) -> list[dict]:
    """Every finished run of email 01: the last step called no tool."""
    runs = []
    base = root / "reference" / "runs"
    if not base.is_dir():
        return runs
    for d in sorted(base.glob(f"*-{EMAIL_01}")):
        trace = d / "trace.jsonl"
        if not trace.exists():
            continue
        lines = [ln for ln in trace.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not lines:
            continue
        try:
            last = json.loads(lines[-1])
        except json.JSONDecodeError:
            continue
        if last.get("tool_calls"):
            continue                                   # stopped mid-run
        meta = {}
        if (d / "run.json").exists():
            meta = json.loads((d / "run.json").read_text(encoding="utf-8"))
        runs.append({"run": d.name, "provider": meta.get("provider", "unknown"),
                     "steps": len(lines)})
    return runs


def check_reference_run(root: Path) -> dict:
    runs = finished_runs(root)
    if not runs:
        return {"status": "failed", "message":
                f"no finished run of email 01 in reference/runs/. Run:\n"
                f"python reference/agent.py reference/data/inbox/{EMAIL_01}.txt"}
    providers = sorted({r["provider"] for r in runs})
    return {"status": "passed", "message": "", "detail":
            f"{len(runs)} finished run(s) of email 01; provider(s): {', '.join(providers)}"}


def _tracked(root: Path) -> list[str] | None:
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True,
                             text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if out.returncode != 0:
        return None
    return [p for p in out.stdout.split("\0") if p]


def check_no_key(root: Path) -> dict:
    files = _tracked(root)
    if files is None:
        return {"status": "failed", "message":
                "this folder is not a git repository, so nothing can be checked. "
                "Work in the folder you cloned."}
    problems = []
    if ".env" in files:
        problems.append(".env is tracked by git - run `git rm --cached .env` and commit, "
                        "then make a NEW key: the old one is in your history.")
    env = root / ".env"
    secrets = []
    if env.exists():
        secrets = [v for v in parse(env.read_text(encoding="utf-8")).values() if len(v) >= 20]
    for rel in files:
        if rel == ".env":
            continue
        p = root / rel
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue                                   # binary or unreadable: skip
        if any(s in text for s in secrets) or any(k.search(text) for k in KEY_SHAPES):
            problems.append(f"{rel} holds something that looks like a key")
    if problems:
        return {"status": "failed", "message": "\n".join(problems)}
    return {"status": "passed", "message": "", "detail": f"{len(files)} tracked file(s) scanned"}


def check(root: Path, timeout: int = 120) -> dict:
    results = [
        ("free agent answers (OpenCode)", check_free_agent(timeout)),
        ("Claude Code answers (optional)", check_claude_code(timeout)),
        ("reference agent ran on email 01", check_reference_run(root)),
        ("no key in any tracked file", check_no_key(root)),
    ]
    tests = [{"test": name, "status": r["status"], "passed_runs": int(r["status"] == "passed"),
              "runs": 1, "message": r.get("message", ""), "detail": r.get("detail", "")}
             for name, r in results]
    counted = [t for t in tests if t["status"] != "skipped"]
    return {
        "drill": "workbench",
        "variant": "problem",
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repeats": 1,
        "passed": sum(t["status"] == "passed" for t in counted),
        "total": len(counted),
        "pass_all": bool(counted) and all(t["status"] == "passed" for t in counted),
        "unfinished_markers": 0,
        "tests": tests,
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
        "lab_version": __version__,
    }
