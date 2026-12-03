"""Helpers for drill tests.

    from lab.testing import requires_env

    @requires_env("ANTHROPIC_API_KEY", "GEMINI_API_KEY", any_of=True)
    def test_live_call(main): ...

A test that needs a key the learner has not set is SKIPPED with a reason, not
failed: the free path must stay green for someone with no paid key.
"""
from __future__ import annotations

import os


def requires_env(*names: str, any_of: bool = False):
    def wrap(fn):
        present = [n for n in names if os.environ.get(n)]
        ok = bool(present) if any_of else len(present) == len(names)
        if not ok:
            want = " or ".join(names) if any_of else ", ".join(names)
            fn.lab_skip_reason = f"needs {want} in .env (see README: free options)"
        return fn
    return wrap
