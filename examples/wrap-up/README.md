# A change to check (Lesson 2.3)

`orders.patch` is a change somebody made for this request:

> Add an --orders option to reference/agent.py that prints every order, one line each: the number, the date it was
> placed and the total, newest first. Add one line about it to the README.

Put it in your working tree, uncommitted, from the top folder of the repo:

    git apply examples/wrap-up/orders.patch

Take it out again:

    git restore reference/agent.py README.md
