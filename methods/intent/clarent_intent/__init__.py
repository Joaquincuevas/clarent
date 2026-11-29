"""intent — Commander's Intent delegation contract (ADP 6-0) with a deterministic drift check."""
from .cli import main, register  # noqa: F401
from .model import IntentError, parse  # noqa: F401

__all__ = ["main", "register", "parse", "IntentError"]
