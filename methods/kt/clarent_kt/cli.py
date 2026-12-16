"""KT command line.
  - standalone:  python -m clarent_kt analyze runs.csv --outcome failed
  - via core:    clarent kt analyze runs.csv --outcome failed --time started --changes changes.json

Exit codes: 0 ok · 2 invalid input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import engine, i18n, render
from .bridge import to_ach
from .i18n import t
from .model import KTError, load, load_changes


def _table_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--outcome", help="column that says whether the row failed (1/0, true/false, failure/success, ...)")
    p.add_argument("--time", dest="time_col", help="ISO time column: enables WHEN, the change window and first appearances")
    p.add_argument("--dims", help="comma-separated dimensions (default: every other column that is not an id)")
    p.add_argument("--when", help="dimensions that are WHEN, not WHERE (default: date, hour, weekday, run, sha, ...)")
    p.add_argument("--changes", help="JSON list of changes {id, at, text, ref} placed against the first failure")
    p.add_argument("--min-n", type=int, default=engine.DEFAULT_MIN_N,
                   help=f"refuse values with fewer rows than this on either side (default {engine.DEFAULT_MIN_N})")
    p.add_argument("--alpha", type=float, default=engine.DEFAULT_ALPHA, help="family-wise error rate for Holm (default 0.05)")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("analyze", help="IS / IS NOT specification of a failure over a table of runs")
    p.add_argument("path", help="CSV or JSON table of runs (one row per run or job)")
    _table_args(p)
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.add_argument("--out", help="write the report to this file")
    p.set_defaults(func=_analyze)

    p = sub.add_parser("to-ach", help="turn a KT analysis into ACH hypotheses and evidence")
    p.add_argument("path", help="a JSON report from `kt analyze --format json`, or a run table (then --outcome is needed)")
    _table_args(p)
    p.add_argument("--into", help="existing ACH analysis to extend with KT evidence instead of starting a new one")
    p.add_argument("--add-hypotheses", action="store_true", help="with --into: also add KT's candidate causes")
    p.add_argument("--out", help="write the ACH JSON to this file")
    p.set_defaults(func=_to_ach)


def _out(text: str, path: str | None) -> None:
    if path:
        try:
            Path(path).write_text(text, encoding="utf-8")
        except OSError as exc:
            raise KTError(f"{path}: {exc.strerror or exc}")
        print(t("report_written", path=path))
    else:
        print(text, end="" if text.endswith("\n") else "\n")


def run(a) -> engine.Result:
    if not a.outcome:
        raise KTError(t("need_outcome"))
    tab = load(a.path, outcome=a.outcome, time_col=a.time_col, dims=a.dims, when=a.when)
    changes = load_changes(a.changes) if a.changes else ()
    try:
        return engine.analyze(tab, alpha=a.alpha, min_n=a.min_n, changes=changes)
    except ValueError as e:
        raise KTError(str(e))


def _analyze(a) -> int:
    res = run(a)
    text = (json.dumps(engine.to_dict(res), indent=2, ensure_ascii=False) + "\n" if a.format == "json"
            else render.markdown(res))
    _out(text, a.out)
    return 0


def _read_json(path: str):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise KTError(t("err_no_file", path=path))
    except json.JSONDecodeError as e:
        raise KTError(t("err_bad_json", path=path, e=e))


def _to_ach(a) -> int:
    rep = None
    if a.path.lower().endswith(".json") and not a.outcome:
        data = _read_json(a.path)
        if isinstance(data, dict) and data.get("method") == "kt":
            rep = data
    if rep is None:
        rep = engine.to_dict(run(a))
    into = None
    if a.into:
        into = _read_json(a.into)
        if not isinstance(into, dict):
            raise KTError(t("bad_ach", path=a.into))
    out = to_ach(rep, into, add_hypotheses=a.add_hypotheses)
    _out(json.dumps(out, indent=2, ensure_ascii=False) + "\n", a.out)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="clarent-kt", description="Kepner-Tregoe IS / IS NOT over CI runs")
    ap.add_argument("--lang", choices=sorted(i18n.M), default=i18n.get_lang(),
                    help="output language (default: $CLARENT_LANG or en)")
    commands = ap.add_subparsers(dest="cmd", required=True)
    register(commands)
    commands.metavar = "<command> {" + ",".join(commands.choices) + "}"
    args = ap.parse_args(argv)
    i18n.set_lang(args.lang)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        return args.func(args)
    except KTError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
