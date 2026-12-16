"""Fermi command line.

  - standalone:  python -m clarent_fermi run log-storage.json
  - via core:    clarent fermi run log-storage.json --format json

Exit codes: 0 ok · 2 invalid input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import engine


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("run", help="propagate a formula of bounded factors into a median and a 90% interval")
    p.add_argument("path", help="JSON estimate: formula plus one low/high/reason per factor")
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.add_argument("--out", help="write the result to this file instead of stdout")
    p.set_defaults(func=_run)


def _run(args: argparse.Namespace) -> int:
    try:
        result = engine.estimate(engine.load(args.path))
    except engine.FermiError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n" if args.format == "json" else engine.render(result)
    if args.out:
        try:
            Path(args.out).write_text(text, encoding="utf-8")
        except OSError as exc:
            print(f"error: {args.out}: {exc.strerror or exc}", file=sys.stderr)
            return 2
    else:
        print(text, end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="clarent-fermi", description="Fermi estimates with an interval and a dominant factor.")
    sub = parser.add_subparsers(dest="command", required=True)
    register(sub)
    sub.metavar = "<command> {" + ",".join(sub.choices) + "}"
    args = parser.parse_args(argv)
    return args.func(args)
