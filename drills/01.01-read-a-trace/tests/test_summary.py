from pathlib import Path

FIX = Path(__file__).resolve().parent / "fixtures"


def test_loads_every_line_in_order(main):
    steps = main.load_trace(str(FIX / "claude-04-big-refund.jsonl"))
    assert [s["step"] for s in steps] == [1, 2, 3], f"got steps {[s.get('step') for s in steps]}"


def test_claude_run(main):
    s = main.summarize_trace(str(FIX / "claude-04-big-refund.jsonl"))
    assert s["steps"] == 3, f"steps: expected 3, got {s['steps']}"
    assert s["tools"] == ["lookup_order", "read_policy", "read_policy", "read_policy",
                          "read_policy", "escalate", "draft_reply"], f"tools: got {s['tools']}"
    assert (s["tokens_in"], s["tokens_out"]) == (5398, 1268), \
        f"tokens: expected (5398, 1268), got {(s['tokens_in'], s['tokens_out'])}"
    assert s["escalated"] is True, "escalated: this run called escalate"


def test_gemini_run(main):
    s = main.summarize_trace(str(FIX / "gemini-04-big-refund.jsonl"))
    assert s["steps"] == 4, f"steps: expected 4, got {s['steps']}"
    assert s["tools"].count("read_policy") == 5, "Gemini read five policy sections"
    assert (s["tokens_in"], s["tokens_out"]) == (6763, 3142), \
        f"tokens: expected (6763, 3142), got {(s['tokens_in'], s['tokens_out'])}"
    assert s["escalated"] is True


def test_escalated_is_false_when_no_escalation(main, tmp=None):
    import json, tempfile, os
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    with os.fdopen(fd, "w") as f:
        f.write(json.dumps({"step": 1, "tool_calls": [{"name": "lookup_order", "args": {}}],
                            "tokens_in": 10, "tokens_out": 2}) + "\n")
    try:
        assert main.summarize_trace(path)["escalated"] is False, "no escalate call, so escalated is False"
    finally:
        os.remove(path)
