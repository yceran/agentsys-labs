"""`lab check`: run a drill's tests, repeat them, and write the report.

Each repeat runs in a fresh process. A test that passes on every repeat counts
toward pass^k - the course's standard for "it works", because a model-backed
step that passed once proves very little.
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .drills import Drill, unfinished_markers
from .envfile import load

MARK = "@@LAB-RESULTS@@"


def run_once(root: Path, drill: Drill, use_solution: bool, timeout: int) -> list[dict]:
    variant = drill.variant(use_solution)
    cmd = [sys.executable, "-m", "lab._harness", str(variant), str(drill.tests)]
    try:
        proc = subprocess.run(cmd, cwd=root, env=load(root), capture_output=True,
                              text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return [{"test": "(run)", "status": "error",
                 "message": f"stopped after {timeout}s - look for a loop that never ends"}]
    if MARK not in proc.stdout:
        tail = (proc.stderr or proc.stdout)[-800:]
        return [{"test": "(run)", "status": "error",
                 "message": f"the tests did not finish (exit code {proc.returncode}).\n{tail}"}]
    return json.loads(proc.stdout.rsplit(MARK, 1)[1])


def check(root: Path, drill: Drill, use_solution: bool = False, repeat: int = 1,
          timeout: int = 120) -> dict:
    runs = [run_once(root, drill, use_solution, timeout) for _ in range(max(1, repeat))]
    per_test: dict[str, list[dict]] = defaultdict(list)
    for run in runs:
        for r in run:
            per_test[r["test"]].append(r)

    tests = []
    for name, outcomes in per_test.items():
        statuses = [o["status"] for o in outcomes]
        passed = statuses.count("passed")
        if all(s == "skipped" for s in statuses):
            final = "skipped"
        elif passed == len(runs):
            final = "passed"
        elif "not-started" in statuses:
            final = "not-started"
        elif passed:
            final = "flaky"                       # passed sometimes: fails pass^k
        else:
            final = statuses[-1]
        message = next((o["message"] for o in outcomes if o["status"] != "passed"), "")
        tests.append({"test": name, "status": final, "passed_runs": passed,
                      "runs": len(runs), "message": message})

    counted = [t for t in tests if t["status"] != "skipped"]
    report = {
        "drill": drill.id,
        "variant": "solution" if use_solution else "problem",
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repeats": len(runs),
        "passed": sum(t["status"] == "passed" for t in counted),
        "total": len(counted),
        "pass_all": bool(counted) and all(t["status"] == "passed" for t in counted),
        "unfinished_markers": unfinished_markers(drill.variant(use_solution)),
        "tests": tests,
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
        "lab_version": __version__,
    }
    return report


def write_report(root: Path, report: dict) -> Path:
    folder = root / "reports"
    folder.mkdir(exist_ok=True)
    suffix = "" if report["variant"] == "problem" else ".solution"
    path = folder / f"{report['drill']}{suffix}.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return path


SYMBOL = {"passed": "PASS", "failed": "FAIL", "error": "ERROR", "not-started": "TODO",
          "flaky": "FLAKY", "skipped": "SKIP"}


def render(report: dict) -> str:
    lines = [f"{report['drill']}  ({report['variant']}, {report['repeats']} run"
             f"{'s' if report['repeats'] != 1 else ''})"]
    for t in report["tests"]:
        runs = f" [{t['passed_runs']}/{t['runs']}]" if report["repeats"] > 1 else ""
        lines.append(f"  {SYMBOL[t['status']]:5} {t['test']}{runs}")
        if t.get("detail"):
            lines.append(f"        {t['detail']}")
        if t["status"] not in ("passed", "skipped") and t["message"]:
            for m in t["message"].strip().splitlines()[:6]:
                lines.append(f"        {m}")
    if report["unfinished_markers"]:
        lines.append(f"  {report['unfinished_markers']} stub(s) still raise NotImplementedError")
    verdict = "DONE - every test passed" if report["pass_all"] else \
        f"NOT DONE - {report['passed']} of {report['total']} passed"
    if report["repeats"] > 1 and report["pass_all"]:
        verdict += f" on all {report['repeats']} runs (pass^{report['repeats']})"
    lines.append(verdict)
    return "\n".join(lines)
