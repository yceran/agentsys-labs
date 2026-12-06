"""Self-tests for the lab runner. Standard library only:

    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from lab import checker, gitops, lint  # noqa: E402
from lab.drills import all_drills, resolve, unfinished_markers  # noqa: E402
from lab.envfile import parse  # noqa: E402


def make_repo(tmp: Path) -> Path:
    """A throwaway copy of the lab repo (runner + the hello drill)."""
    root = tmp / "labs"
    shutil.copytree(REPO / "lab", root / "lab")
    shutil.copytree(REPO / "drills", root / "drills")
    return root


class EnvFile(unittest.TestCase):
    def test_parse(self):
        text = textwrap.dedent("""
            # comment
            A=1
            export B = two
            C="quoted # not a comment"
            D=plain # trailing comment
            EMPTY=
        """)
        self.assertEqual(parse(text), {"A": "1", "B": "two", "C": "quoted # not a comment",
                                       "D": "plain", "EMPTY": ""})


class UseEnv(unittest.TestCase):
    def test_use_sets_missing_keys_and_real_env_wins(self):
        from lab.envfile import use
        with tempfile.TemporaryDirectory() as d:
            Path(d, ".env").write_text("LAB_T_A=from-file\nLAB_T_B=from-file\nLAB_T_C=\n")
            os.environ["LAB_T_B"] = "from-env"
            try:
                self.assertEqual(use(Path(d)), ["LAB_T_A"])
                self.assertEqual(os.environ["LAB_T_A"], "from-file")
                self.assertEqual(os.environ["LAB_T_B"], "from-env")
                self.assertNotIn("LAB_T_C", os.environ)        # an empty value sets nothing
            finally:
                for k in ("LAB_T_A", "LAB_T_B", "LAB_T_C"):
                    os.environ.pop(k, None)

    def test_reference_agent_reads_dotenv(self):
        src = (REPO / "reference" / "agent.py").read_text()
        self.assertIn("use(HERE.parent)", src, "python reference/agent.py must load .env (1.1 runs it that way)")


class Drills(unittest.TestCase):
    def test_find_and_resolve(self):
        ids = [d.id for d in all_drills(REPO)]
        self.assertIn("00.01-hello-lab", ids)
        self.assertEqual(resolve(REPO, "00.01").id, "00.01-hello-lab")
        self.assertEqual(resolve(REPO, "hello-lab").id, "00.01-hello-lab")
        with self.assertRaises(SystemExit):
            resolve(REPO, "99.99")

    def test_markers(self):
        d = resolve(REPO, "00.01")
        self.assertEqual(unfinished_markers(d.problem), 1)
        self.assertEqual(unfinished_markers(d.solution), 0)


class Check(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = make_repo(self.tmp)
        self.drill = resolve(self.root, "00.01")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_problem_is_not_started(self):
        r = checker.check(self.root, self.drill)
        self.assertFalse(r["pass_all"])
        self.assertEqual({t["status"] for t in r["tests"]}, {"not-started"})
        self.assertEqual(r["unfinished_markers"], 1)

    def test_solution_passes_and_report_is_written(self):
        r = checker.check(self.root, self.drill, use_solution=True, repeat=2)
        self.assertTrue(r["pass_all"])
        self.assertEqual((r["passed"], r["total"], r["repeats"]), (2, 2, 2))
        path = checker.write_report(self.root, r)
        self.assertEqual(json.loads(path.read_text())["drill"], "00.01-hello-lab")

    def test_wrong_answer_fails_with_message(self):
        (self.drill.problem / "main.py").write_text(
            "def greeting(name):\n    return 'Hello, lab!'\n")
        r = checker.check(self.root, self.drill)
        statuses = {t["test"].split("::")[1]: t["status"] for t in r["tests"]}
        self.assertEqual(statuses, {"test_greets_lab": "passed", "test_greets_any_name": "failed"})

    def test_flaky_answer_fails_pass_k(self):
        (self.drill.problem / "main.py").write_text(textwrap.dedent("""
            import os, pathlib
            flag = pathlib.Path(os.environ["LAB_FLAG"])
            def greeting(name):
                first = not flag.exists()
                flag.write_text("x")
                return f"Hello, {name}!" if first else "nope"
        """))
        os.environ["LAB_FLAG"] = str(self.tmp / "flag")
        try:
            r = checker.check(self.root, self.drill, repeat=2)
        finally:
            del os.environ["LAB_FLAG"]
        self.assertFalse(r["pass_all"])
        self.assertIn("flaky", {t["status"] for t in r["tests"]})

    def test_hang_is_stopped(self):
        (self.drill.problem / "main.py").write_text(
            "def greeting(name):\n    while True:\n        pass\n")
        r = checker.check(self.root, self.drill, timeout=3)
        self.assertEqual(r["tests"][0]["status"], "error")
        self.assertIn("stopped after 3s", r["tests"][0]["message"])

    def test_skip_without_key(self):
        (self.drill.tests / "test_live.py").write_text(textwrap.dedent("""
            from lab.testing import requires_env
            @requires_env("LAB_TEST_NO_SUCH_KEY")
            def test_live(main):
                raise AssertionError("must not run")
        """))
        r = checker.check(self.root, self.drill, use_solution=True)
        live = [t for t in r["tests"] if t["test"].endswith("test_live")][0]
        self.assertEqual(live["status"], "skipped")
        self.assertTrue(r["pass_all"])            # a skipped test does not block "done"


class Lint(unittest.TestCase):
    def test_shipped_drills_are_clean(self):
        self.assertEqual({k: v for k, v in lint.lint_all(REPO).items() if v}, {})

    def test_catches_given_away_answer(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            root = make_repo(tmp)
            d = resolve(root, "00.01")
            shutil.copy(d.solution / "main.py", d.problem / "main.py")
            problems = lint.lint_drill(d)
            self.assertTrue(any("identical" in p for p in problems))
            self.assertTrue(any("no stub" in p for p in problems))
        finally:
            shutil.rmtree(tmp)


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True,
                          text=True).stdout.strip()


class Checkpoints(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "t")
        git(self.root, "checkout", "-q", "-b", "checkpoints")
        for slug, content in [("m01-first-call", "one"), ("m01-cost", "two"), ("m01-gate", "three")]:
            (self.root / "app.txt").write_text(content)
            git(self.root, "add", "-A")
            git(self.root, "commit", "-q", "-m", f"{slug}: step {content}")
        git(self.root, "checkout", "-q", "-b", "my-work")

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_steps_listed_in_order(self):
        self.assertEqual([s for s, _ in gitops.steps(self.root)],
                         ["m01-first-call", "m01-cost", "m01-gate"])

    def test_reset_start_and_final_with_backup(self):
        msg = gitops.reset(self.root, "m01-cost")
        self.assertEqual((self.root / "app.txt").read_text(), "one")       # start = before the step
        self.assertIn("lab-backup/", msg)
        self.assertIn("lab-backup/", git(self.root, "branch"))
        gitops.reset(self.root, "m01-cost", final=True)
        self.assertEqual((self.root / "app.txt").read_text(), "two")

    def test_refuses_dirty_tree(self):
        (self.root / "app.txt").write_text("my unsaved work")
        with self.assertRaises(SystemExit):
            gitops.reset(self.root, "m01-cost")
        self.assertEqual((self.root / "app.txt").read_text(), "my unsaved work")

    def test_refuses_duplicate_slug(self):
        git(self.root, "checkout", "-q", "checkpoints")
        (self.root / "app.txt").write_text("four")
        git(self.root, "commit", "-q", "-am", "m01-cost: duplicate")
        git(self.root, "checkout", "-q", "my-work")
        with self.assertRaises(SystemExit) as ctx:
            gitops.find_step(self.root, "m01-cost")
        self.assertIn("Refusing to guess", str(ctx.exception))

    def test_first_step_has_no_start(self):
        with self.assertRaises(SystemExit):
            gitops.reset(self.root, "m01-first-call")

    def test_pick_applies_one_step(self):
        gitops.reset(self.root, "m01-cost")              # back to "one"
        msg = gitops.pick(self.root, "m01-cost")
        self.assertIn("Applied", msg)
        self.assertEqual((self.root / "app.txt").read_text(), "two")


class Cli(unittest.TestCase):
    def test_check_command_exit_codes(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            root = make_repo(tmp)
            run = lambda *a: subprocess.run([sys.executable, "-m", "lab", *a], cwd=root,
                                            capture_output=True, text=True)
            bad = run("check", "00.01")
            self.assertEqual(bad.returncode, 1)
            self.assertIn("TODO", bad.stdout)
            good = run("check", "00.01", "--solution")
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            self.assertIn("DONE", good.stdout)
            self.assertEqual(run("lint").returncode, 0)
            listed = run("list")
            self.assertIn("00.01-hello-lab", listed.stdout)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
