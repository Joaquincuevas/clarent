"""rcf command line.
  build     history from git merges, a saved `gh pr list` JSON, or gh directly
  forecast  outside view for a target (paths, labels, size), then your inside estimate
  log       forecast and append it to a log, to be scored when the work is done
  score     calibration of logged forecasts against what really happened
  backtest  forecast each recent item from older history only, and measure calibration

Exit codes: 0 ok · 1 refused (class too small) · 2 invalid input.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

from . import engine, i18n
from .i18n import t
from .model import RCFError, from_gh_prs, from_git, load, save

LOG = ".clarent/rcf/log.jsonl"
GH_FIELDS = "number,createdAt,mergedAt,additions,deletions,labels,author,files"


def _d(x: float) -> str:
    return f"{x:.1f} d" if x >= 1 else f"{x * 24:.1f} h"


def _target(a) -> engine.Target:
    return engine.Target(tuple(a.path or ()), tuple(a.label or ()), a.size or 0)


def _fc(a):
    items = load(a.history)
    tgt = engine.Target() if a.any else _target(a)
    return engine.forecast(items, tgt, inside=a.inside, exclude_authors=tuple(a.exclude_author or ()),
                           min_class=a.min_class)


def report(f: engine.Forecast) -> str:
    out = [f"# {t('h_title')}", "", f"## {t('h_class')}", "", t("class_line", n=f.n), ""]
    if f.refused:
        out.append(t("refused", n=f.n, m=engine.MIN_CLASS))
        return "\n".join(out) + "\n"
    out += [f"## {t('h_outside')}", "", t("q_head"), "|---|--:|--:|"]
    for k, v in f.quantiles.items():
        lo, hi = f.intervals[k]
        out.append(t("q_line", q=k.upper(), v=_d(v), lo=_d(lo), hi=_d(hi)))
    out += ["", t("not_effort")]
    if f.inside is not None:
        p = round(f.inside_percentile * 100)
        verdict = t("v_low", pct=100 - p) if p <= 20 else t("v_high") if p >= 90 else t("v_mid")
        out += ["", f"## {t('h_inside')}", "", t("inside_line", d=_d(f.inside), p=p, verdict=verdict)]
    out += ["", f"## {t('h_members')}", ""] + [f"- {i}: {_d(d)} (similarity {s})" for i, s, d in f.members[:8]]
    return "\n".join(out) + "\n"


def _common(p):
    p.add_argument("history", help="history.json from `rcf build`")
    p.add_argument("--path", action="append", help="a file or folder the work will touch (repeatable)")
    p.add_argument("--label", action="append", help="a label the work will carry (repeatable)")
    p.add_argument("--size", type=int, help="expected changed lines")
    p.add_argument("--inside", type=float, help="your own estimate in days (shown after the outside view)")
    p.add_argument("--any", action="store_true", help="use the whole history as the class")
    p.add_argument("--exclude-author", action="append", help="author to leave out; 'app/*' drops GitHub apps (repeatable)")
    p.add_argument("--min-class", type=int, default=engine.MIN_CLASS)


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("build", help="build history.json")
    p.add_argument("out")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--git", metavar="REPO", help="merge commits of a local repository")
    g.add_argument("--gh-json", metavar="FILE", help=f"saved `gh pr list --state merged --json {GH_FIELDS}`")
    g.add_argument("--gh", metavar="OWNER/REPO", help="read merged PRs with gh")
    p.add_argument("--limit", type=int, default=300)
    p.set_defaults(func=_build)

    p = sub.add_parser("forecast", help="outside view for a target")
    _common(p)
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.set_defaults(func=_forecast)

    p = sub.add_parser("log", help="forecast and append it to a log")
    _common(p)
    p.add_argument("--id", required=True, help="a name for the work (branch, ticket)")
    p.add_argument("--log", default=LOG)
    p.set_defaults(func=_log)

    p = sub.add_parser("score", help="calibration of logged forecasts")
    p.add_argument("--log", default=LOG)
    p.add_argument("--history", help="history.json to look up actual durations by id")
    p.add_argument("--actual", nargs=2, action="append", metavar=("ID", "DAYS"), help="actual duration (repeatable)")
    p.set_defaults(func=_score)

    p = sub.add_parser("backtest", help="forecast each of the last N items from older history and measure calibration")
    p.add_argument("history")
    p.add_argument("--last", type=int, default=100)
    p.add_argument("--exclude-author", action="append")
    p.add_argument("--min-class", type=int, default=engine.MIN_CLASS)
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.set_defaults(func=_backtest)


def _build(a) -> int:
    if a.git:
        items, src = from_git(Path(a.git), a.limit), f"git merges of {a.git}"
    else:
        if a.gh:
            try:
                r = subprocess.run(["gh", "pr", "list", "-R", a.gh, "--state", "merged", "--limit", str(a.limit),
                                    "--json", GH_FIELDS], capture_output=True, text=True, check=True)
            except (OSError, subprocess.CalledProcessError) as e:
                raise RCFError(t("gh_failed", e=getattr(e, "stderr", "") or e))
            raw, src = r.stdout, f"gh pr list -R {a.gh}"
        else:
            try:
                raw, src = Path(a.gh_json).read_text(encoding="utf-8"), f"saved gh pr list ({Path(a.gh_json).name})"
            except FileNotFoundError:
                raise RCFError(t("err_no_file", path=a.gh_json))
        try:
            items = from_gh_prs(json.loads(raw))
        except (json.JSONDecodeError, TypeError, KeyError) as e:
            raise RCFError(t("err_bad_json", path=a.gh_json or a.gh, e=e))
    save(a.out, items, src)
    print(t("built", path=a.out, n=len(items), src=src))
    return 0


def _forecast(a) -> int:
    f = _fc(a)
    if a.format == "json":
        from dataclasses import asdict
        print(json.dumps(asdict(f), indent=2, ensure_ascii=False))
    else:
        print(report(f), end="")
    return 1 if f.refused else 0


def _log(a) -> int:
    f = _fc(a)
    print(report(f), end="")
    if f.refused:
        return 1
    Path(a.log).parent.mkdir(parents=True, exist_ok=True)
    rec = {"id": a.id, "created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "n": f.n,
           **{k: round(v, 3) for k, v in f.quantiles.items()}, "inside": a.inside}
    with open(a.log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(t("logged", id=a.id, path=a.log))
    return 0


def _score(a) -> int:
    try:
        recs = [json.loads(x) for x in Path(a.log).read_text(encoding="utf-8").splitlines() if x.strip()]
    except FileNotFoundError:
        raise RCFError(t("err_no_file", path=a.log))
    actual = {i: float(d) for i, d in (a.actual or [])}
    if a.history:
        actual.update({it.id: it.days for it in load(a.history) if it.id not in actual})
    for i in actual:
        if not any(r["id"] == i for r in recs) and a.actual and i in dict(a.actual):
            raise RCFError(t("unknown_id", id=i))
    done = [(r, actual[r["id"]]) for r in recs if r["id"] in actual]
    cov = lambda k: (sum(1 for r, x in done if x <= r[k]) / len(done)) if done else 0.0  # noqa: E731
    pin = (sum(engine.pinball(x, r["p80"], 0.8) for r, x in done) / len(done)) if done else 0.0
    print(t("score_head"))
    print("|--:|--:|--:|--:|--:|--:|")
    print(f"| {len(recs)} | {len(done)} | {cov('p50'):.0%} | {cov('p80'):.0%} | {cov('p90'):.0%} | {pin:.2f} |")
    print("\n" + t("calib_note"))
    return 0


def _backtest(a) -> int:
    b = engine.backtest(load(a.history), a.last, exclude_authors=tuple(a.exclude_author or ()), min_class=a.min_class)
    if a.format == "json":
        from dataclasses import asdict
        print(json.dumps(asdict(b), indent=2))
        return 0
    c, p = b.coverage, b.pinball
    print(t("backtest_head"))
    print("|--:|--:|--:|--:|--:|--:|")
    print(f"| {b.tested} | {b.refused} | {c['p50']:.0%} | {c['p80']:.0%} | {c['p90']:.0%} | "
          f"{p['p50']:.2f} / {p['p80']:.2f} / {p['p90']:.2f} |")
    print("\n" + t("calib_note"))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="clarent-rcf", description="Reference Class Forecasting from your own history")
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
    except RCFError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
