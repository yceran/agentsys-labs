# 01.01 Read a trace

Every run of the reference agent writes a **trace**: one line per step, saying
what the model asked for, what the tools returned, and how many tokens it cost.
Reading traces is the habit this whole course is built on. You will write the
small tool that summarises one.

The two traces in `tests/fixtures/` are real: the $868.50 refund email, run once
on Claude Opus 5.5 and once on Gemini 3.8 Flash on 2 Dec 2026.

## Steps

1. Open one fixture in your editor. Each line is one JSON object.
2. Write `load_trace(path)`: read the file line by line and `json.loads` each
   non-empty line. Return the list, in file order.
3. Write `summarize_trace(path)`: count the steps, list every tool name in the
   order it was called, add up `tokens_in` and `tokens_out`, and say whether
   `escalate` was ever called.
4. Run it: `python -m lab run 01.01`. You will see both runs summarised.
5. Check it: `python -m lab check 01.01`.

## Done when

`lab check 01.01` prints `DONE - every test passed`. Then compare the two
summaries: which model read more of the policy, and which spent more tokens?

## Not required yet

Cost in dollars (Lesson 1.3), and judging whether the reply was right (Module 10).

If you get stuck, compare with `solution/main.py`.
