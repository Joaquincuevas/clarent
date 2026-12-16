"""Delphi command line.

  - standalone:  python -m clarent_delphi summary estimate.json
  - via core:    clarent delphi summary estimate.json --format json

Exit codes: 0 ok · 2 invalid input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import engine


def register(sub: argparse._SubParsersAction) -> None:
    parser = sub.add_parser("summary", help="aggregate estimate rounds and report convergence")
    parser.add_argument("path", help="JSON with question, convergence_threshold and estimate rounds")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--out", help="write the summary to this file instead of stdout")
    parser.set_defaults(func=_summary)


def _summary(args: argparse.Namespace) -> int:
    try:
        result = engine.analyze(engine.load(args.path))
    except engine.DelphiError as exc:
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
    parser = argparse.ArgumentParser(
        prog="clarent-delphi",
        description="Aggregate anonymous Delphi estimate rounds and report convergence.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    register(sub)
    sub.metavar = "<command> {" + ",".join(sub.choices) + "}"
    args = parser.parse_args(argv)
    return args.func(args)
