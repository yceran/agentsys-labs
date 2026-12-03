"""Drill 01.01 - read a trace. Finished version."""
import json
from pathlib import Path


def load_trace(path: str) -> list[dict]:
    """Read every line of the trace file into a list of dicts, in order."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def summarize_trace(path: str) -> dict:
    """Steps, tools in call order, token totals, and whether it escalated."""
    steps = load_trace(path)
    tools = [call["name"] for step in steps for call in step["tool_calls"]]
    return {
        "steps": len(steps),
        "tools": tools,
        "tokens_in": sum(step["tokens_in"] for step in steps),
        "tokens_out": sum(step["tokens_out"] for step in steps),
        "escalated": "escalate" in tools,
    }


if __name__ == "__main__":
    here = Path(__file__).resolve().parent.parent / "tests" / "fixtures"
    for name in ("gemini-04-big-refund.jsonl", "claude-04-big-refund.jsonl"):
        print(name, summarize_trace(str(here / name)))
