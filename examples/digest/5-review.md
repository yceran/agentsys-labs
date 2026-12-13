# The review: a fresh session on a different model (Claude Sonnet 5.5)

*Captured 9-11 December 2026 with Claude Code. The person's turns are as sent; the agent's words are unedited. Each tool call is shown on one line with a summary of its output; absolute paths are shortened to paths inside the repo. 'needs approval' marks a command the session's permission settings did not allow; the agent then did the step another way or reported it.*

### The person

> Review the changes since commit c0f9e05 against `docs/digest-spec.md` and `docs/digest-tickets.md`. Don't change anything. List each problem you find with its file and line, and say whether it's a bug, something the spec asks for that's missing, or a matter of taste. Most important first.

### The agent

- `Bash` git diff c0f9e05 --stat; git log --oneline c0f9e05..HEAD | cat  
  -> 9 lines, ends: bce0232 Digest D1: every escalation, oldest first
- `Read` docs/digest-spec.md  
  -> 166 lines
- `Read` docs/digest-tickets.md  
  -> 141 lines
- `Bash` cat -n reference/digest.py; git diff c0f9e05 --stat -- reference/agent.py | cat  
  -> 229 lines, ends: 229	    main()
- `Bash` grep -n "def test_\|^class " tests/test_digest.py; git status --short | head  
  -> 34 lines, ends: 557:    def test_other_dates_digest_does_not_count(self):

I read `reference/digest.py` and `tests/test_digest.py` against the spec and tickets, and changed nothing. I didn't run the tests. `reference/agent.py` is untouched, as the spec requires.

I found no major spec gaps. All six tickets (D1–D6) are implemented, and the tests cover the spec's nine cases, including the marker staying unchanged when the write fails (D4). What's left is robustness holes and style.

**Bugs (most important first)**

1. `reference/digest.py:113-115`: the spec says a bad trace never stops the digest. Valid JSON with an unexpected shape would still crash it.
   - `tool_calls` could be a non-list, or a call could be a string.
   - `args` could be a non-dict.
   - Either raises `AttributeError` or `TypeError`, which `read_trace` doesn't catch, and the whole digest dies.
   - Line 97 has the same problem: `records[-1].get("tool_calls")` is fine, but the later loops aren't.
2. `reference/digest.py:139`: `email.read_text()` is unguarded. An inbox file that isn't valid UTF-8, or that can't be read, raises and kills the digest. The trace reader catches these errors (line 84), but the subject reader doesn't.
3. `reference/digest.py:140-141`: a line reading just `Subject:` returns an empty string. The heading becomes a bare `### ` instead of `(subject not found) - <stem>`. The spec says to use the fallback if the line "isn't there", and an empty one is arguably not there.
4. `reference/digest.py:159-164` and `:215`: `digest_path` checks `exists()` and then `write_text` overwrites. Two digests running at once could pick the same name, and the spec says "never overwrites". Opening the file with mode `"x"` would close the gap. It's unlikely in practice, so it's close to taste.

**Missing from the spec**

None found. One thing to double-check: the spec's sample puts the order ID in some headings, such as `### Wrong lock nuts - LC-10440`. The D2 ticket and the code use the subject alone, and the tickets win over the sample. The `Order:` line is still there.

**Taste**

5. `reference/digest.py:176`: the summary reads "1 runs". It also always says "N didn't finish", even when N is 0. The spec's sample does the same, so this is fine, but pluralizing would look better.
6. `reference/digest.py:88-89`: blank lines in the trace are skipped, not treated as invalid JSON. The spec says "a line that isn't valid JSON". A trailing newline makes skipping sensible, but it is a small deviation.
7. `reference/digest.py:192, 194`: a multi-line reason breaks the Markdown list. Indenting continuation lines would fix it.
8. `reference/digest.py:209`: the "Didn't finish" entry always says "after 8 steps". A crash or an empty trace also lands there, though the text does add "(or crashed mid-run)". That wording matches the spec's sample.
9. `reference/digest.py:101-103`: `finished()` re-reads and re-parses each trace. `read_trace` is also called separately for escalations and for order IDs, so each trace is parsed up to four times. It's harmless at this scale.
10. `reference/digest.py:130-131`: `email_stem` slices by a fixed length using the literal `"YYYYMMDD-HHMMSS-"`. That works, but a magic number like 16 would be clearer.

