"""aar — After Action Review (US Army TC 25-20) with evidence from git, CI and incidents."""
from .cli import main, register  # noqa: F401
from .model import AARError, parse  # noqa: F401

__all__ = ["main", "register", "parse", "AARError"]
