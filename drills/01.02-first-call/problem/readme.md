# 01.02 Your first call, both providers

The agent you ran in 01.01 is one model call, repeated. This drill is that one
call, to each provider, and the habit that makes every later drill readable: turn
each response into the **same record**, and log every call to a file.

The tests read two **real** responses, saved on 4 Dec 2026, from Tom's email 01
with the prompt in `main.PROMPT`. So the first three tests need no key. The last
two make one real call each, and are SKIPPED (not failed) for a provider you have
no key for.

## Steps

1. Read `tests/fixtures/claude-01.json` and `gemini-01.json`. These are the two
   responses, saved as JSON. Find the answer text, the model, why it stopped, and
   the token counts in each.
2. Write `claude_record(response, seconds)`. It returns the nine keys listed at
   the top of `main.py`. The first block of Claude's `content` is a thinking
   block with no `.text`, so join the text of every block whose `.type` is
   `"text"`.
3. Write `gemini_record(response, seconds)`. Gemini counts its answer and its
   thinking apart. Add them, so that `tokens_out` means the same thing for both.
4. Write `log_call(record, path)`. It adds one line of JSON to the file, and
   never overwrites it.
5. Write `ask_claude` and `ask_gemini`. Each makes the call, times it with
   `time.perf_counter()`, builds the record, logs it and returns it.
6. Check it: `python -m lab check 01.02`.
7. Run it: `python -m lab run 01.02`. It calls every provider you have a key for
   and appends to `calls.jsonl` at the top of the repo. Git ignores that file.

## Done when

`lab check 01.02` prints `DONE`. Then open `calls.jsonl`. Is your answer the same
as ours, word for word? Are your token counts the same?

## Not required yet

Dollars (Lesson 1.3), a system prompt (1.4), retries when a call fails (1.9).

If you get stuck, compare with `solution/main.py`.
