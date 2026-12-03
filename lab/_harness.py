"""Run one drill's tests against one variant, in its own process, and print JSON.

Invoked by lab.checker as:  python -m lab._harness <variant_dir> <tests_dir>
Kept separate so a drill that hangs, exits or crashes cannot take the runner
down with it. Standard library only.
"""
from __future__ import annotations

import importlib.util
import inspect
import io
import json
import sys
import traceback
from contextlib import redirect_stdout
from pathlib import Path


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main(variant: Path, tests_dir: Path) -> list[dict]:
    sys.path.insert(0, str(variant))
    results: list[dict] = []
    try:
        target = _load(variant / "main.py", "main")
    except NotImplementedError:
        return [{"test": "(import)", "status": "not-started",
                 "message": "main.py raised NotImplementedError at import time"}]
    except Exception as exc:
        return [{"test": "(import)", "status": "error",
                 "message": f"main.py failed to import: {type(exc).__name__}: {exc}"}]

    for test_file in sorted(tests_dir.glob("test_*.py")):
        try:
            mod = _load(test_file, f"_labtest_{test_file.stem}")
        except Exception as exc:
            results.append({"test": test_file.name, "status": "error",
                            "message": f"test file failed to import: {type(exc).__name__}: {exc}"})
            continue
        for name, fn in sorted(inspect.getmembers(mod, inspect.isfunction)):
            if not name.startswith("test_") or fn.__module__ != mod.__name__:
                continue
            label = f"{test_file.stem}::{name}"
            kwargs = {"main": target} if "main" in inspect.signature(fn).parameters else {}
            skip = getattr(fn, "lab_skip_reason", None)
            if skip:
                results.append({"test": label, "status": "skipped", "message": skip})
                continue
            buf = io.StringIO()
            try:
                with redirect_stdout(buf):
                    fn(**kwargs)
                results.append({"test": label, "status": "passed", "message": ""})
            except NotImplementedError:
                results.append({"test": label, "status": "not-started",
                                "message": "a stub still raises NotImplementedError"})
            except AssertionError as exc:
                results.append({"test": label, "status": "failed",
                                "message": str(exc) or "assertion failed"})
            except Exception as exc:
                tb = traceback.format_exc(limit=3)
                results.append({"test": label, "status": "error",
                                "message": f"{type(exc).__name__}: {exc}\n{tb}"})
    return results


if __name__ == "__main__":
    out = main(Path(sys.argv[1]), Path(sys.argv[2]))
    sys.stdout.write("\n@@LAB-RESULTS@@" + json.dumps(out))
