# 01.99 Your own problem

Every module's **NN.99** drill works on `my-domain/`, the one problem you carry
to the capstone (see `my-domain/README.md`). This first one sets it up: what the
problem is, and five examples of it. You do it by steering your coding agent
(Lesson 1.5), not by typing code.

## Steps

1. Start a fresh session of your coding agent in this repo and give it the
   prompt from Lesson 1.5. It interviews you, then writes
   `my-domain/problem.md` (seven parts) and five inputs as
   `my-domain/inputs/01.txt` to `05.txt`.
2. Read both, and correct anything that is not what you said.
3. See what is there: `python -m lab run 01.99`.
4. Check it: `python -m lab check 01.99`.

## Done when

`lab check 01.99` prints `DONE - every test passed`: all seven parts of
`problem.md` are filled with no TODO left, there are at least 5 inputs of 15
words or more, and no real email address or key is anywhere in `my-domain/`.
It checks that the work is there and safe to share, never what your problem
should be.

## Not required yet

Whether this problem needs an agent at all (Module 3), what a correct reply to
each input would be (Module 4), and code that reads the inputs (Module 8).
