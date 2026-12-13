"""The `lab` command.

    lab list                       every drill and whether you have finished it
    lab run 01.03 [--solution]     run a drill's main.py with your .env loaded
    lab check 01.03 [--repeat 5]   run its tests; writes reports/<drill>.json
    lab check workbench            is your bench ready? (Lesson 1.2)
    lab steps                      the course project's checkpoints
    lab reset <step> [--final]     jump to the start (or end) of a step
    lab pick <step>                apply one step on top of your own work
    lab doctor                     is this machine ready?
    lab lint                       (staff) every drill is well formed
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from . import __version__, checker, doctor, gitops, lint, workbench
from .drills import all_drills, find_root, resolve
from .envfile import load


def cmd_list(root: Path, _args) -> int:
    for d in all_drills(root):
        report = root / "reports" / f"{d.id}.json"
        status = "        "
        if report.exists():
            data = json.loads(report.read_text(encoding="utf-8"))
            status = "done    " if data.get("pass_all") else f"{data['passed']}/{data['total']}     "
        print(f"{status}{d.id}")
    return 0


def cmd_run(root: Path, args) -> int:
    drill = resolve(root, args.drill)
    variant = drill.variant(args.solution)
    script = variant / "main.py"
    if not script.exists():
        print(f"lab: {script} does not exist", file=sys.stderr)
        return 2
    return subprocess.run([sys.executable, str(script)], cwd=variant, env=load(root)).returncode


def cmd_check(root: Path, args) -> int:
    if args.drill == "workbench":                   # Lesson 1.2: not a drill, a bench check
        report = workbench.check(root, timeout=args.timeout)
        path = checker.write_report(root, report)
        print(checker.render(report))
        print(f"Report: {path.relative_to(root)}  (paste it on the lesson page)")
        return 0 if report["pass_all"] else 1
    drill = resolve(root, args.drill)
    report = checker.check(root, drill, use_solution=args.solution, repeat=args.repeat,
                           timeout=args.timeout)
    path = checker.write_report(root, report)
    print(checker.render(report))
    print(f"Report: {path.relative_to(root)}  (upload it on the lesson page for review)")
    return 0 if report["pass_all"] else 1


def cmd_steps(root: Path, _args) -> int:
    for slug, subject in gitops.steps(root):
        print(subject)
    return 0


def cmd_reset(root: Path, args) -> int:
    print(gitops.reset(root, args.step, final=args.final))
    return 0


def cmd_pick(root: Path, args) -> int:
    print(gitops.pick(root, args.step))
    return 0


def cmd_doctor(root: Path, _args) -> int:
    lines, ok = doctor.report(root)
    print("\n".join(lines))
    print("Ready." if ok else "Not ready yet - fix the FAIL lines above.")
    return 0 if ok else 1


def cmd_lint(root: Path, _args) -> int:
    bad = 0
    for drill_id, problems in lint.lint_all(root).items():
        if problems:
            bad += 1
            print(drill_id)
            for p in problems:
                print(f"  - {p}")
    print("All drills well formed." if not bad else f"{bad} drill(s) need fixing.")
    return 0 if not bad else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lab", description="AI Agent Systems lab runner")
    p.add_argument("--version", action="version", version=f"lab {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="every drill and your progress")
    r = sub.add_parser("run", help="run a drill's main.py")
    r.add_argument("drill")
    r.add_argument("--solution", action="store_true", help="run the finished version")
    c = sub.add_parser("check", help="run a drill's tests and write its report")
    c.add_argument("drill")
    c.add_argument("--solution", action="store_true", help="check the finished version")
    c.add_argument("--repeat", type=int, default=1, help="runs; done only if all pass (pass^k)")
    c.add_argument("--timeout", type=int, default=120, help="seconds per run")
    sub.add_parser("steps", help="the course project's checkpoints")
    rs = sub.add_parser("reset", help="jump to the start of a step (backup made first)")
    rs.add_argument("step")
    rs.add_argument("--final", action="store_true", help="jump to the step's finished state")
    pk = sub.add_parser("pick", help="apply one step on top of your work")
    pk.add_argument("step")
    sub.add_parser("doctor", help="is this machine ready?")
    sub.add_parser("lint", help="(staff) check every drill is well formed")
    return p


COMMANDS = {"list": cmd_list, "run": cmd_run, "check": cmd_check, "steps": cmd_steps,
            "reset": cmd_reset, "pick": cmd_pick, "doctor": cmd_doctor, "lint": cmd_lint}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = find_root()
    return COMMANDS[args.command](root, args)


if __name__ == "__main__":
    sys.exit(main())
