# 00.01 Your first lab

This drill exists to prove your machine and the `lab` command work before any
model is involved.

## Steps

1. Open `problem/main.py`. The function `greeting` raises `NotImplementedError`:
   that is a stub, and it makes `lab check` show TODO until you replace it.
2. Make it return `Hello, <name>!` for any name.
3. Run it: `python -m lab run 00.01`. You should see `Hello, lab!`.
4. Check it: `python -m lab check 00.01`.

## Done when

`lab check 00.01` prints `DONE - every test passed` and writes
`reports/00.01-hello-lab.json`.

## Not required yet

Models, keys and `.env`. They start in Module 1.

If you get stuck, compare with `solution/main.py`.
