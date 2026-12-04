# 01.99 Your own problem

Every module's **NN.99** drill works on `my-domain/`, the one problem you carry
to the capstone (see `my-domain/README.md`). This first one sets it up: what the
problem is, five examples of it, and the few lines of code that load them. In
Module 8 your agent reads these same inputs.

## Steps

1. Fill in `my-domain/problem.md`: replace every TODO line. Paste it into the
   box on the lesson page first if you want feedback on it.
2. Write 5 example inputs as `my-domain/inputs/01.txt` to `05.txt`. One input
   per file, invented or anonymised, and at least one of them hard.
3. In `main.py`, write `load_inputs(folder)`: the text of every `.txt` file in
   the folder, sorted by file name.
4. Run it: `python -m lab run 01.99`. It prints how many inputs it found and
   the first line of each.
5. Check it: `python -m lab check 01.99`.

## Done when

`lab check 01.99` prints `DONE - every test passed`: `problem.md` has no TODO
left, there are at least 5 inputs, `load_inputs` returns them in order, and no
real email address or key is anywhere in the folder.

## Not required yet

Whether this problem needs an agent at all (Module 3), and what a correct reply
to each input would be (Module 4).

If you get stuck on `load_inputs`, compare with `solution/main.py`.
