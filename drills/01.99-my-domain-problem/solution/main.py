"""Drill 01.99 - your own problem. Finished version.

Your inputs live in my-domain/inputs/, one .txt file per input.
"""
from pathlib import Path


def load_inputs(folder: str = "my-domain/inputs") -> list[str]:
    """The text of every .txt file in folder, sorted by file name."""
    files = sorted(Path(folder).glob("*.txt"))
    return [f.read_text(encoding="utf-8") for f in files]


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]          # the lab repo
    inputs = load_inputs(str(root / "my-domain" / "inputs"))
    print(len(inputs), "inputs")
    for i, text in enumerate(inputs, 1):
        first = text.strip().splitlines()[0] if text.strip() else "(empty)"
        print(f"{i:02d}  {first[:70]}")
