"""Drill 01.02 - your first call, both providers. See readme.md.

One prompt, two providers, one record shape. Every later drill that calls a
model goes through ask_claude / ask_gemini and writes to the same log.

The record every function returns has these nine keys:
    provider, model, text, stop, tokens_in, tokens_out, thinking_tokens, seconds, id
tokens_out means the SAME thing for both: every token the model wrote,
thinking included.
"""
import json
import time
from pathlib import Path

PROMPT = ("Read this customer email. In one sentence, say what the customer wants "
          "and how urgent it is.\n\n")


def claude_record(response, seconds: float) -> dict:
    """The shared record for one Claude response.

    text: join the .text of every block whose .type is "text" (the first block
    may be a thinking block, which has no .text). Claude's output_tokens
    already include thinking; thinking_tokens is in
    response.usage.output_tokens_details (which can be None: use 0 then).
    """
    raise NotImplementedError("build the nine-key record from a Claude Message")


def gemini_record(response, seconds: float) -> dict:
    """The shared record for one Gemini response.

    stop: response.candidates[0].finish_reason.name ("STOP").
    Gemini counts its answer (candidates_token_count) and its thinking
    (thoughts_token_count) apart, so tokens_out is their sum. Either count can
    be None: use 0 then.
    """
    raise NotImplementedError("build the nine-key record from a Gemini response")


def log_call(record: dict, path: str = "calls.jsonl") -> None:
    """Append the record to path as one line of JSON."""
    raise NotImplementedError("open path in append mode and write json.dumps(record)")


def ask_claude(prompt: str, model: str = "claude-opus-5-5", log: str = "calls.jsonl") -> dict:
    """Send prompt to Claude (max_tokens=2000), time it, log the record, return it."""
    raise NotImplementedError("anthropic.Anthropic().messages.create(...)")


def ask_gemini(prompt: str, model: str = "gemini-3.8-flash", log: str = "calls.jsonl") -> dict:
    """Send prompt to Gemini, time it, log the record, return it."""
    raise NotImplementedError("genai.Client().models.generate_content(...)")


if __name__ == "__main__":
    import os
    root = Path(__file__).resolve().parents[3]               # the lab repo
    email = (root / "reference/data/inbox/01-where-is-my-order.txt").read_text()
    log = str(root / "calls.jsonl")
    asked = False
    if os.environ.get("ANTHROPIC_API_KEY"):
        print(ask_claude(PROMPT + email, log=log)); asked = True
    if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
        print(ask_gemini(PROMPT + email, log=log)); asked = True
    print(f"logged to {log}" if asked else "No key in .env: run `python -m lab doctor`.")
