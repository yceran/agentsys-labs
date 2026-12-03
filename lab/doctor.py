"""`lab doctor`: is this machine ready for the labs?

Reports, never fixes, and never prints a key's value - only which names are set.
Everything it checks is local: no network call leaves the machine except an
optional probe of a local model server on localhost.
"""
from __future__ import annotations

import shutil
import sys
import urllib.request
from pathlib import Path

from .envfile import key_names

PROVIDER_KEYS = {
    "ANTHROPIC_API_KEY": "Claude",
    "GEMINI_API_KEY": "Gemini",
    "GOOGLE_API_KEY": "Gemini (alternative name)",
    "OPENROUTER_API_KEY": "OpenRouter (many models, some free)",
}


def _ollama_running(url: str = "http://localhost:11434/api/tags") -> bool:
    try:
        with urllib.request.urlopen(url, timeout=0.5) as r:
            return r.status == 200
    except Exception:
        return False


def report(root: Path) -> tuple[list[str], bool]:
    lines: list[str] = []
    ok = True
    v = sys.version_info
    if v < (3, 10):
        ok = False
        lines.append(f"FAIL  Python {v.major}.{v.minor} - the labs need 3.10 or newer")
    else:
        lines.append(f"ok    Python {v.major}.{v.minor}.{v.micro}")
    if shutil.which("git"):
        lines.append("ok    git")
    else:
        ok = False
        lines.append("FAIL  git not found - install it to use lab reset / lab pick")
    lines.append("ok    uv" if shutil.which("uv") else "info  uv not found (optional)")

    env = root / ".env"
    if not env.exists():
        lines.append("info  no .env yet - copy .env.example to .env and add a key")
    names = key_names(root)
    providers = [f"{PROVIDER_KEYS[n]} ({n})" for n in names if n in PROVIDER_KEYS]
    local = _ollama_running()
    if providers:
        lines.append("ok    model access: " + ", ".join(providers))
    if local:
        lines.append("ok    local models: Ollama is running on localhost:11434")
    if not providers and not local:
        ok = False
        lines.append("FAIL  no way to reach a model yet. Free options: a Gemini free-tier key, "
                     "an OpenRouter key with free models, or Ollama for local models (README).")
    return lines, ok
