"""The AI Agent Systems lab runner.

One command, `lab`, lists, runs and checks every drill, and moves the course
project between checkpoints. Standard library only, so it runs on any machine
with Python 3.10+ and no install step. See README.md.
"""

__version__ = "0.1.0"


def use_env() -> list[str]:
    """Load the keys from the lab repo's .env into the environment, so the
    anthropic and google-genai clients find them. Call it at the top of any
    script you run with plain `python` (`lab run` and `lab check` do it for you):

        import lab
        lab.use_env()
    """
    from .drills import find_root
    from .envfile import use
    return use(find_root())
