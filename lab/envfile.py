"""Read a .env file without any dependency.

Values already set in the real environment win, so a learner can override a
key for one command without editing the file.
"""
from __future__ import annotations

import os
from pathlib import Path


def parse(text: str) -> dict[str, str]:
    """KEY=value lines. Blank lines and # comments are skipped; one pair of
    surrounding quotes is removed; `export KEY=value` is accepted."""
    out: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        elif " #" in value:                      # trailing comment on an unquoted value
            value = value.split(" #", 1)[0].rstrip()
        if key:
            out[key] = value
    return out


def load(root: Path) -> dict[str, str]:
    """The environment a drill runs with: .env under the real environment."""
    path = root / ".env"
    file_values = parse(path.read_text(encoding="utf-8")) if path.exists() else {}
    env = dict(file_values)
    env.update(os.environ)
    return env


def use(root: Path) -> list[str]:
    """Put the keys from root/.env into os.environ, for a script you run with
    plain `python`. A value already in the real environment wins. Returns the
    names it set (never the values)."""
    path = root / ".env"
    if not path.exists():
        return []
    set_now = []
    for key, value in parse(path.read_text(encoding="utf-8")).items():
        if value and key not in os.environ:
            os.environ[key] = value
            set_now.append(key)
    return sorted(set_now)


def key_names(root: Path) -> list[str]:
    """Names (never values) of the keys set in .env, for `lab doctor`."""
    path = root / ".env"
    if not path.exists():
        return []
    return sorted(k for k, v in parse(path.read_text(encoding="utf-8")).items() if v)
