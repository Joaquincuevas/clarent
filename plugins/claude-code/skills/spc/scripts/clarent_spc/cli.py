"""SPC command line.
  - standalone:  python -m clarent_spc chart series.csv
  - via core:    clarent spc chart series.csv

Exit codes: 0 no signal (or --fail-on-signal not set) · 1 a signal and --fail-on-signal · 2 invalid input.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from . import engine, i18n, render
from .i18n import t
from .model import SPCError, aggregate, from_rows, load


def _ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def gh_runs(workflow: str, metric: str, limit: int, branch: str | None, repo: str | None):
    """Read GitHub Actions runs with `gh run list` (oldest first)."""
    cmd = ["gh", "run", "list", "--workflow", workflow, "--limit", str(limit), "--json",
           "databaseId,startedAt,updatedAt,headSha,conclusion,status,number"]
    if branch:
        cmd += ["--branch", branch]
    if repo:
        cmd += ["--repo", repo]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        raise SPCError(t("gh_failed", e=getattr(e, "stderr", "") or e))
    return runs_to_series(json.loads(r.stdout), metric, workflow)


def runs_to_series(runs: list[dict], metric: str, name: str = "workflow"):
    """Turn `gh run list --json databaseId,startedAt,updatedAt,headSha,conclusion,status,number` into a series."""
    if not isinstance(runs, list):
        raise SPCError(t("bad_json_shape"))
    runs = [x for x in runs if x.get("status", "completed") == "completed" and x.get("startedAt")]
    runs.sort(key=lambda x: x["startedAt"])
    if metric == "failure-rate":   # p chart: one point per day
        by_day = defaultdict(lambda: [0, 0])
        for x in runs:
            d = x["startedAt"][:10]
            by_day[d][1] += 1
            by_day[d][0] += x.get("conclusion") == "failure"
        rows = [{"id": d, "failed": f, "total": n} for d, (f, n) in sorted(by_day.items())]
        return from_rows(rows, title=f"{name} failure rate per day")
    rows = [{"id": f"#{x['number']}", "sha": x["headSha"],
             "value": round((_ts(x["updatedAt"]) - _ts(x["startedAt"])).total_seconds() / 60, 2)}
            for x in runs if x.get("conclusion") == "success"]
    return from_rows(rows, title=f"{name} duration of successful runs (minutes)")


def _rules(text: str | None) -> tuple[str, ...]:
    if not text:
        return engine.RULES
    got = tuple(x.strip() for x in text.split(",") if x.strip())
    bad = [x for x in got if x not in engine.RULES]
    if bad:
        raise SPCError(t("bad_rules", r=", ".join(bad), allowed=", ".join(engine.RULES)))
    return got


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("chart", help="build a control chart and report signals")
    p.add_argument("path", nargs="?", help="CSV or JSON series (omit with --from-gh-runs)")
    p.add_argument("--from-gh-runs", metavar="WORKFLOW", help="read GitHub Actions runs of this workflow with gh")
    p.add_argument("--gh-json", metavar="FILE", help="saved output of `gh run list --json ...` (offline --from-gh-runs)")
    p.add_argument("--metric", default=None, help="column to chart (default 'value'); with --from-gh-runs: duration | failure-rate")
    p.add_argument("--limit", type=int, default=200, help="--from-gh-runs: how many runs to read")
    p.add_argument("--branch", help="--from-gh-runs: only this branch")
    p.add_argument("--repo", help="--from-gh-runs: OWNER/REPO (default: the current repository)")
    p.add_argument("--baseline", type=int, help=f"points used for the limits (default: first {engine.DEFAULT_BASELINE})")
    p.add_argument("--run-length", type=int, default=engine.DEFAULT_RUN, help="points on one side for the run rule (default 8)")
    p.add_argument("--rules", help="comma-separated subset of: " + ", ".join(engine.RULES))
    p.add_argument("--window", type=int, default=1, help="average every K points first (autocorrelated or skewed data)")
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.add_argument("--out", help="write the report to this file")
    p.add_argument("--svg", help="also write an SVG chart to this file")
    p.add_argument("--fail-on-signal", action="store_true", help="exit 1 if any signal is found")
    p.set_defaults(func=_chart)

    p = sub.add_parser("falsealarm", help="measure the false-alarm rate on simulated pure noise (fixed seed)")
    p.add_argument("--series", type=int, default=1000)
    p.add_argument("--length", type=int, default=50)
    p.add_argument("--seed", type=int, default=1931)
    p.add_argument("--baseline", type=int, default=engine.DEFAULT_BASELINE)
    p.add_argument("--run-length", type=int, default=engine.DEFAULT_RUN)
    p.add_argument("--rules")
    p.set_defaults(func=_falsealarm)


def _out(text: str) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(text, end="" if text.endswith("\n") else "\n")


def _chart(a) -> int:
    if a.from_gh_runs:
        s = gh_runs(a.from_gh_runs, a.metric or "duration", a.limit, a.branch, a.repo)
    elif a.gh_json:
        try:
            runs = json.loads(Path(a.gh_json).read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise SPCError(t("err_no_file", path=a.gh_json))
        except json.JSONDecodeError as e:
            raise SPCError(t("err_bad_json", path=a.gh_json, e=e))
        s = runs_to_series(runs, a.metric or "duration", Path(a.gh_json).stem)
    elif a.path:
        s = load(a.path, metric=a.metric or "value")
    else:
        raise SPCError(t("err_no_file", path="(none)"))
    s = aggregate(s, a.window)
    try:
        res = engine.chart(s, baseline=a.baseline, run_length=a.run_length, rules=_rules(a.rules))
    except ValueError as e:
        raise SPCError(str(e))
    text = (json.dumps(engine.to_dict(res), indent=2, ensure_ascii=False) + "\n" if a.format == "json"
            else render.markdown(s, res))
    if a.svg:
        try:
            Path(a.svg).write_text(render.svg(s, res), encoding="utf-8")
        except OSError as exc:
            raise SPCError(f"{a.svg}: {exc.strerror or exc}")
        print(t("svg_written", path=a.svg), file=sys.stderr)
    if a.out:
        try:
            Path(a.out).write_text(text, encoding="utf-8")
        except OSError as exc:
            raise SPCError(f"{a.out}: {exc.strerror or exc}")
        print(t("report_written", path=a.out))
    else:
        _out(text)
    return 1 if a.fail_on_signal and res.episodes else 0


def _falsealarm(a) -> int:
    rate = engine.false_alarm_rate(a.series, a.length, a.seed, a.run_length, _rules(a.rules), a.baseline)
    print(t("fa_line", rate=rate, n=a.series, length=a.length, seed=a.seed))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="clarent-spc", description="Statistical Process Control (XmR and p charts)")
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
    except SPCError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
