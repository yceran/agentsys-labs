"""Self-tests for `lab check workbench` (Lesson 1.2). Standard library only.

The two agents are faked with tiny scripts, so these tests make no model call.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from lab import workbench  # noqa: E402


def fake_agent(folder: Path, name: str, reply: str, code: int = 0) -> str:
    p = folder / name
    p.write_text(f"#!/bin/sh\necho '{reply}'\nexit {code}\n")
    p.chmod(0o755)
    return str(p)


def git_repo(root: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    (root / ".gitignore").write_text(".env\nreference/runs/\n")


def add_run(root: Path, last_has_tool: bool = False, provider: str = "gemini") -> None:
    d = root / "reference" / "runs" / "20261213-101500-01-where-is-my-order"
    d.mkdir(parents=True)
    steps = [{"step": 1, "tool_calls": [{"name": "lookup_order"}]},
             {"step": 2, "tool_calls": [{"name": "draft_reply"}] if last_has_tool else []}]
    (d / "trace.jsonl").write_text("".join(json.dumps(s) + "\n" for s in steps))
    (d / "run.json").write_text(json.dumps({"provider": provider}))


@unittest.skipIf(os.name == "nt", "fake agents are shell scripts")
class Agents(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self._find = workbench._find

    def tearDown(self):
        workbench._find = self._find
        self.tmp.cleanup()

    def use(self, **paths):
        workbench._find = lambda name: paths.get(name)

    def test_free_agent_passes_on_ok(self):
        self.use(opencode=fake_agent(self.dir, "opencode", "OK"))
        self.assertEqual(workbench.check_free_agent(10)["status"], "passed")

    def test_free_agent_fails_when_missing_or_not_answering(self):
        self.use()
        self.assertEqual(workbench.check_free_agent(10)["status"], "failed")
        self.use(opencode=fake_agent(self.dir, "opencode", "Error: no provider connected", 1))
        r = workbench.check_free_agent(10)
        self.assertEqual(r["status"], "failed")
        self.assertIn("/connect", r["message"])

    def test_ok_inside_a_word_does_not_count(self):
        self.use(opencode=fake_agent(self.dir, "opencode", "token limit reached"))
        self.assertEqual(workbench.check_free_agent(10)["status"], "failed")

    def test_claude_code_is_optional(self):
        self.use()
        self.assertEqual(workbench.check_claude_code(10)["status"], "skipped")
        self.use(claude=fake_agent(self.dir, "claude", "OK"))
        self.assertEqual(workbench.check_claude_code(10)["status"], "passed")
        self.use(claude=fake_agent(self.dir, "claude", "Invalid API key", 1))
        self.assertEqual(workbench.check_claude_code(10)["status"], "failed")


class ReferenceRun(unittest.TestCase):
    def test_needs_a_finished_run_of_email_01(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.assertEqual(workbench.check_reference_run(root)["status"], "failed")
            add_run(root, last_has_tool=True)
            self.assertEqual(workbench.check_reference_run(root)["status"], "failed")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            add_run(root)
            r = workbench.check_reference_run(root)
            self.assertEqual(r["status"], "passed")
            self.assertIn("gemini", r["detail"])


class NoKey(unittest.TestCase):
    def test_clean_repo_passes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            git_repo(root)
            (root / ".env").write_text("GEMINI_API_KEY=" + "x" * 39 + "\n")
            (root / "notes.md").write_text("nothing secret\n")
            subprocess.run(["git", "add", "-A"], cwd=root, check=True)
            self.assertEqual(workbench.check_no_key(root)["status"], "passed")

    def test_a_key_from_env_in_a_tracked_file_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            git_repo(root)
            secret = "my-own-key-" + "q" * 20
            (root / ".env").write_text(f"OPENROUTER_API_KEY={secret}\n")
            (root / "notes.md").write_text(f"key is {secret}\n")
            subprocess.run(["git", "add", "-A"], cwd=root, check=True)
            r = workbench.check_no_key(root)
            self.assertEqual(r["status"], "failed")
            self.assertIn("notes.md", r["message"])
            self.assertNotIn(secret, r["message"])

    def test_a_key_shape_or_a_tracked_env_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / ".env").write_text("A=1\n")
            (root / "cfg.py").write_text("KEY = 'AIza" + "B" * 35 + "'\n")
            subprocess.run(["git", "add", "-A"], cwd=root, check=True)
            msg = workbench.check_no_key(root)["message"]
            self.assertIn(".env is tracked", msg)
            self.assertIn("cfg.py", msg)

    def test_not_a_repo_fails(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(workbench.check_no_key(Path(d))["status"], "failed")


if __name__ == "__main__":
    unittest.main()
