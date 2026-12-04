"""Drill 01.02 - your first call, both providers. See readme.md.

One prompt, two providers, one record shape. Every later drill that calls a
model goes through ask_claude / ask_gemini and writes to the same log.
"""
import json
import time
from pathlib import Path

PROMPT = ("Read this customer email. In one sentence, say what the customer wants "
          "and how urgent it is.\n\n")


def claude_record(response, seconds: float) -> dict:
    """The shared record for one Claude response."""
    text = "".join(b.text for b in response.content if b.type == "text")
    details = response.usage.output_tokens_details
    return {
        "provider": "claude",
        "model": response.model,
        "text": text,
        "stop": response.stop_reason,
        "tokens_in": response.usage.input_tokens,
        "tokens_out": response.usage.output_tokens,          # already includes thinking
        "thinking_tokens": (details.thinking_tokens if details else 0) or 0,
        "seconds": round(seconds, 2),
        "id": response.id,
    }


def gemini_record(response, seconds: float) -> dict:
    """The shared record for one Gemini response."""
    u = response.usage_metadata
    answer = u.candidates_token_count or 0
    thinking = u.thoughts_token_count or 0
    return {
        "provider": "gemini",
        "model": response.model_version,
        "text": response.text,
        "stop": response.candidates[0].finish_reason.name,
        "tokens_in": u.prompt_token_count or 0,
        "tokens_out": answer + thinking,                     # counted apart; add them
        "thinking_tokens": thinking,
        "seconds": round(seconds, 2),
        "id": response.response_id,
    }


def log_call(record: dict, path: str = "calls.jsonl") -> None:
    """Append the record to path as one line of JSON."""
    with open(path, "a") as f:
        f.write(json.dumps(record) + "\n")


def ask_claude(prompt: str, model: str = "claude-opus-5-5", log: str = "calls.jsonl") -> dict:
    """Send prompt to Claude, log the record, and return it."""
    import anthropic
    client = anthropic.Anthropic()                           # reads ANTHROPIC_API_KEY
    start = time.perf_counter()
    response = client.messages.create(
        model=model, max_tokens=2000,
        messages=[{"role": "user", "content": prompt}])
    record = claude_record(response, time.perf_counter() - start)
    log_call(record, log)
    return record


def ask_gemini(prompt: str, model: str = "gemini-3.8-flash", log: str = "calls.jsonl") -> dict:
    """Send prompt to Gemini, log the record, and return it."""
    from google import genai
    client = genai.Client()                                  # reads GEMINI_API_KEY
    start = time.perf_counter()
    response = client.models.generate_content(model=model, contents=prompt)
    record = gemini_record(response, time.perf_counter() - start)
    log_call(record, log)
    return record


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
