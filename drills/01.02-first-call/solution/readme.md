# 01.02 Your first call, both providers - finished

The two `*_record` functions are where the work is. The two `ask_*` functions are
each one call wrapped in a timer.

- **Claude's text** is joined from the `"text"` blocks. `response.content[0].text`
  raises `AttributeError` here, because block 0 is a `ThinkingBlock`.
- **tokens_out** means "everything the model wrote, thinking included" for both.
  Claude's `output_tokens` already counts thinking (110 = 52 thinking + 58
  answer). Gemini's `candidates_token_count` does not (43 answer, plus 423
  thinking, gives 466).
- **stop** is a plain string for both: `"end_turn"` and `"STOP"`.

On the saved run, Gemini wrote over four times as many tokens as Claude for one
sentence of answer, and took nearly three times as long (5.46 s against 1.93 s).
Lesson 1.3 turns that into money, and 1.8 decides when the thinking is worth it.
