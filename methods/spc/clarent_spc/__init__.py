"""SPC — Statistical Process Control (Shewhart) on CI and delivery metrics."""
from .cli import main, register  # noqa: F401
from .engine import chart  # noqa: F401
from .model import SPCError, load  # noqa: F401

__all__ = ["main", "register", "chart", "load", "SPCError"]
