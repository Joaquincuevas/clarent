"""Brier command line.

  - standalone:  python -m clarent_brier log --id deploy --p 0.7 "Will the deploy finish by Friday?"
  - via core:    clarent brier score

Exit codes: 0 ok · 2 invalid input.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

from . import engine, i18n
from .i18n import t


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("log", help="record a yes/no prediction with its probability")
    p.add_argument("--id", required=True, help="short identifier, unique in the ledger")
    p.add_argument("--p", required=True, type=float, help="probability the answer is yes, strictly between 0 and 1")
    p.add_argument("question", help="the question, in one line")
    p.add_argument("--ledger", help="ledger file (default .clarent/brier/log.jsonl)")
    p.set_defaults(func=_log)

    p = sub.add_parser("resolve", help="record how a logged prediction turned out")
    p.add_argument("--id", required=True)
    p.add_argument("--outcome", required=True, choices=("yes", "no"))
    p.add_argument("--ledger", help="ledger file (default .clarent/brier/log.jsonl)")
    p.set_defaults(func=_resolve)

    p = sub.add_parser("score", help="Brier score, calibration table and the base-rate comparison")
    p.add_argument("--ledger", help="ledger file (default .clarent/brier/log.jsonl)")
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.add_argument("--out", help="write the score to this file instead of stdout")
    p.set_defaults(func=_score)


def _path(args: argparse.Namespace) -> Path:
    return Path(args.ledger) if args.ledger else engine.default_ledger()


def _log(args: argparse.Namespace) -> int:
    row = engine.log(_path(args), args.id, args.p, args.question, _now(), lang=args.lang)
    print(t("logged", lang=args.lang, id=row["id"], p=row["p"]))
    return 0


def _resolve(args: argparse.Namespace) -> int:
    row = engine.resolve(_path(args), args.id, args.outcome, _now(), lang=args.lang)
    print(t("resolved", lang=args.lang, id=row["id"], outcome=t(row["outcome"], lang=args.lang)))
    return 0


def _score(args: argparse.Namespace) -> int:
    result = engine.score(_path(args), lang=args.lang)
    text = (json.dumps(result, indent=2, ensure_ascii=False) + "\n" if args.format == "json"
            else engine.render(result, lang=args.lang))
    if args.out:
        try:
            Path(args.out).write_text(text, encoding="utf-8")
        except OSError as exc:
            raise engine.BrierError(f"{args.out}: {exc.strerror or exc}")
    else:
        print(text, end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="clarent-brier", description="Calibration of yes/no predictions (Brier score).")
    parser.add_argument("--lang", choices=sorted(i18n.M), default=os.environ.get("CLARENT_LANG", "en"),
                        help="output language (default: $CLARENT_LANG or en)")
    sub = parser.add_subparsers(dest="command", required=True)
    register(sub)
    sub.metavar = "<command> {" + ",".join(sub.choices) + "}"
    args = parser.parse_args(argv)
    if args.lang not in i18n.M:
        parser.error(f"unsupported language {args.lang!r} (choose from en, es)")
    try:
        return args.func(args)
    except engine.BrierError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
