"""Fermi — interval estimates of a product of bounded factors."""
from .cli import main  # noqa: F401
from .engine import DOMINANT_SHARE, FermiError, estimate, load, parse_formula, render  # noqa: F401

__all__ = ["main", "estimate", "load", "parse_formula", "render", "FermiError", "DOMINANT_SHARE"]
