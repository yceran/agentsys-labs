"""Drill 01.02. The record tests run on two REAL responses, saved on 4 Dec 2026
(Tom's email 01, the prompt in main.PROMPT), so they need no key. The two live
tests make one real call each and are skipped when that provider has no key."""
import json
import os
import tempfile
from pathlib import Path

from lab.testing import requires_env

FIX = Path(__file__).resolve().parent / "fixtures"
KEYS = ["provider", "model", "text", "stop", "tokens_in", "tokens_out",
        "thinking_tokens", "seconds", "id"]


def _claude():
    import anthropic
    return anthropic.types.Message.model_validate(json.loads((FIX / "claude-01.json").read_text()))


def _gemini():
    from google.genai import types
    return types.GenerateContentResponse.model_validate(json.loads((FIX / "gemini-01.json").read_text()))


def test_claude_record(main):
    r = main.claude_record(_claude(), 1.934)
    assert sorted(r) == sorted(KEYS), f"keys: expected {KEYS}, got {sorted(r)}"
    assert r["text"].startswith("Tom wants a delivery update"), \
        f"text: got {r['text'][:40]!r} - the first block is thinking; join the text blocks"
    assert (r["model"], r["stop"]) == ("claude-opus-5-5", "end_turn"), f"got {(r['model'], r['stop'])}"
    assert (r["tokens_in"], r["tokens_out"], r["thinking_tokens"]) == (106, 110, 52), \
        f"tokens (in, out, thinking): expected (106, 110, 52), got {(r['tokens_in'], r['tokens_out'], r['thinking_tokens'])}"
    assert r["seconds"] == 1.93, f"seconds: round to 2 places, got {r['seconds']}"
    assert r["id"] == "msg_011ChhX8qkZSqLgTbfGcDprQ", f"id: got {r['id']}"


def test_gemini_record(main):
    r = main.gemini_record(_gemini(), 5.4567)
    assert sorted(r) == sorted(KEYS), f"keys: expected {KEYS}, got {sorted(r)}"
    assert r["text"].startswith("The customer wants to know"), f"text: got {r['text'][:40]!r}"
    assert (r["model"], r["stop"]) == ("gemini-3.8-flash", "STOP"), \
        f"got {(r['model'], r['stop'])} - stop is finish_reason.name"
    assert (r["tokens_in"], r["thinking_tokens"]) == (75, 423), \
        f"tokens (in, thinking): expected (75, 423), got {(r['tokens_in'], r['thinking_tokens'])}"
    assert r["tokens_out"] == 466, \
        f"tokens_out: expected 466 (43 answer + 423 thinking), got {r['tokens_out']}"
    assert r["seconds"] == 5.46 and r["id"] == "uUYTa62MMfnEodAP3tXMqAc"


def test_log_call_appends_one_line_each(main):
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    try:
        a = main.claude_record(_claude(), 1.93)
        b = main.gemini_record(_gemini(), 5.46)
        main.log_call(a, path)
        main.log_call(b, path)
        lines = Path(path).read_text().splitlines()
        assert len(lines) == 2, f"expected 2 lines after 2 calls, got {len(lines)} - append, do not overwrite"
        assert [json.loads(x) for x in lines] == [a, b], "each line must json.loads back to its record"
    finally:
        os.remove(path)


def _live(ask):
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    try:
        r = ask(main_prompt(), log=path)
        assert sorted(r) == sorted(KEYS), f"keys: got {sorted(r)}"
        assert r["text"].strip() and r["tokens_in"] > 0 and r["tokens_out"] > 0, f"got {r}"
        assert len(Path(path).read_text().splitlines()) == 1, "the call was not logged"
    finally:
        os.remove(path)


def main_prompt():
    email = (Path(__file__).resolve().parents[3] / "reference/data/inbox/01-where-is-my-order.txt").read_text()
    return ("Read this customer email. In one sentence, say what the customer wants "
            "and how urgent it is.\n\n" + email)


@requires_env("ANTHROPIC_API_KEY")
def test_live_claude(main):
    _live(main.ask_claude)


@requires_env("GEMINI_API_KEY", "GOOGLE_API_KEY", any_of=True)
def test_live_gemini(main):
    _live(main.ask_gemini)
