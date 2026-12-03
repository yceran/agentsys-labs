"""Drill 01.01 - read a trace. See readme.md.

A trace is a .jsonl file: one JSON object per line, one line per step of the
agent. Each line has: step, seconds, stop, text, tool_calls (a list of
{"name", "args"}), tool_results, tokens_in, tokens_out.
"""
import json
from pathlib import Path


def load_trace(path: str) -> list[dict]:
    """Read every line of the trace file into a list of dicts, in order."""
    raise NotImplementedError("read each line and json.loads it")


def summarize_trace(path: str) -> dict:
    """Return a summary of one run:

    {"steps": number of lines,
     "tools": every tool name called, in the order called (a list of str),
     "tokens_in": total of tokens_in over all steps,
     "tokens_out": total of tokens_out over all steps,
     "escalated": True if any step called the escalate tool}
    """
    raise NotImplementedError("build the summary from load_trace(path)")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent.parent / "tests" / "fixtures"
    for name in ("gemini-04-big-refund.jsonl", "claude-04-big-refund.jsonl"):
        print(name, summarize_trace(str(here / name)))
