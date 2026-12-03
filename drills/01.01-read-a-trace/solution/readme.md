# 01.01 Read a trace - finished

`load_trace` is one list comprehension over the file's lines. `summarize_trace`
flattens every step's `tool_calls` into one list of names (order matters - it is
the story of the run), sums the two token fields, and checks `"escalate" in tools`.

What the two runs show: Gemini read five policy sections over four steps and spent
3,142 output tokens; Claude read four in three steps and spent 1,268. Both
escalated. Which reply was actually right is a different question, answered by
reading the drafts - Lesson 1.1 does that.
