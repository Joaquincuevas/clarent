"""aar command line: init, collect, validate, report, followup.

Exit codes: 0 ok · 1 incomplete (validate/report) or something due (followup) · 2 invalid input.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from . import engine, i18n
from .i18n import t
from .model import SCHEMA, AARError, load, ts


def _template(title: str, kind: str) -> dict:
    return {"schema": SCHEMA,
            "event": {"id": "EVT-1", "title": title or "what happened", "kind": kind, "window": {"from": "", "to": ""}},
            "expectations": [{"id": "X1", "text": "p95 latency stays under 300 ms", "source": "ADR or PR link",
                              "metric": {"name": "p95_ms", "op": "<", "value": 300, "unit": "ms"}}],
            "observations": [], "differences": [], "actions": [], "people": [], "timeline": []}


def _save(path: str, data: dict) -> None:
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _repo(a) -> Path | None:
    return Path(a.repo) if getattr(a, "repo", None) else None


def _incident(path: str | None) -> dict | None:
    if not path:
        return None
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise AARError(t("err_no_file", path=path))
    except json.JSONDecodeError as e:
        raise AARError(t("err_bad_json", path=path, e=e))


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("init", help="write an aar.json template")
    p.add_argument("path")
    p.add_argument("--title", default="")
    p.add_argument("--kind", choices=("release", "incident", "migration", "sprint"), default="release")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=_init)

    p = sub.add_parser("collect", help="add observations from git, CI runs and an incident file")
    p.add_argument("path")
    p.add_argument("--repo", default=".")
    p.add_argument("--since", help="git revision where the window starts (e.g. v2.3.0)")
    p.add_argument("--until", default="HEAD")
    p.add_argument("--ci", help="saved `gh run list --json databaseId,number,startedAt,conclusion,status,url`")
    p.add_argument("--incident", help="incident JSON (clarent.incident/1)")
    p.set_defaults(func=_collect)

    for name, hlp in (("validate", "check completeness"), ("report", "print aar.md")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("path")
        p.add_argument("--repo", help="repository for SHA and file:line checks")
        p.add_argument("--incident", help="incident JSON for the intervals")
        if name == "report":
            p.add_argument("--out")
        p.set_defaults(func=globals()[f"_{name}"])

    p = sub.add_parser("followup", help="list overdue or unverified actions")
    p.add_argument("path")
    p.add_argument("--on", help="date to check against (default: today)")
    p.set_defaults(func=_followup)


def _init(a) -> int:
    if Path(a.path).exists() and not a.force:
        print("error: " + t("err_exists", path=a.path), file=sys.stderr)
        return 2
    Path(a.path).parent.mkdir(parents=True, exist_ok=True)
    _save(a.path, _template(a.title, a.kind))
    print(t("template_created", path=a.path))
    return 0


def _merge(data: dict, obs: list[dict]) -> int:
    have = {o["id"] for o in data["observations"]}
    new = [o for o in obs if o["id"] not in have]
    data["observations"] += new
    return len(new)


def _collect(a) -> int:
    data = load(a.path)
    n, people = 0, set(data.get("people", []))
    try:
        if a.since:
            obs, ppl = engine.git_observations(Path(a.repo), a.since, a.until)
            n += _merge(data, obs)
            people |= set(ppl)
        if a.ci:
            n += _merge(data, engine.ci_observations(_incident(a.ci)))
        inc = _incident(a.incident)
        if inc:
            obs, ppl = engine.incident_observations(inc)
            n += _merge(data, obs)
            people |= set(ppl)
            data["incident"] = {k: inc[k] for k in ("id", "severity", "started_at", "detected_at", "mitigated_at",
                                                     "resolved_at") if k in inc}
    except ValueError as e:
        raise AARError(str(e))
    data["people"] = sorted(people)
    data["timeline"] = sorted(({"at": o["at"], "text": o["text"], "ref": o["source"].get("ref", ""),
                                "kind": o["source"]["kind"]} for o in data["observations"] if o.get("at")),
                              key=lambda e: ts(e["at"]))
    _save(a.path, data)
    print(t("collected", path=a.path, o=n, p=len(people), i=len(engine.intervals(data.get("incident")))))
    return 0


def _validate(a) -> int:
    r = engine.review(load(a.path), repo=_repo(a), incident=_incident(a.incident))
    for i in r.issues:
        print(f"{i.level}: [{i.code}] {i.text}")
    if not r.errors:
        print(t("valid_ok", w=len(r.issues)))
    return 1 if r.errors else 0


def report(data: dict, r: engine.Review) -> str:
    ev, obs = data["event"], {o["id"]: o for o in data["observations"]}
    out = [f"# {t('h_title', title=ev['title'])}", "", f"`{ev['id']}` · {ev['kind']}", "", t("not_critique"), "",
           f"## {t('h_planned')}", "", "| id | expectation | verdict | observed |", "|---|---|---|---|"]
    for e in data["expectations"]:
        v, val, diff = r.verdicts.get(e["id"], ("unassessed", None, None))
        m = e.get("metric")
        crit = f"{m['name']} {m['op']} {m['value']}{(' ' + m['unit']) if m.get('unit') else ''}" if m else t("no_metric")
        seen = "—" if val is None else f"{val:g} ({diff:+g})"
        out.append(f"| {e['id']} | {e['text']} ({crit}) | **{v}** | {seen} |")
    out += ["", f"## {t('h_happened')}", ""]
    if r.intervals:
        out += [f"**{t('h_intervals')}:** " + "; ".join(f"{t(k)} {h:g} h" for k, h in r.intervals.items()), ""]
    out += [f"- {o.get('at', '')[:16].replace('T', ' ')} — {o['text']} (`{o['source'].get('ref', '')}`)"
            for o in sorted(data["observations"], key=lambda o: o.get("at") or "")]
    out += ["", f"## {t('h_why')}", ""]
    for d in data["differences"]:
        label = d.get("expectation") or t("unplanned")
        c = d.get("cause") or {}
        ev_refs = ", ".join(f"`{x}`" for x in c.get("evidence", []))
        out.append(f"- **{d['id']}** ({label}): {d.get('text', '')} — cause ({c.get('category', '?')}): "
                   f"{c.get('text', '—')}{(' · ' + ev_refs) if ev_refs else ''}")
    out += ["", f"## {t('h_actions')}", "", "| id | kind | action | owner | due | verification |", "|---|---|---|---|---|---|"]
    for a in data["actions"]:
        out.append(f"| {a['id']} | {a['kind']} | {a.get('text', '')} | {a.get('owner', '—')} | {a.get('due', '—')} | "
                   f"{a.get('verification', '—')} |")
    if r.issues:
        out += ["", f"## {t('h_issues')}", ""] + [f"- {i.level}: {i.text}" for i in r.issues]
    return "\n".join(out) + "\n"


def _report(a) -> int:
    data = load(a.path)
    r = engine.review(data, repo=_repo(a), incident=_incident(a.incident))
    text = report(data, r)
    if a.out:
        try:
            Path(a.out).write_text(text, encoding="utf-8")
        except OSError as exc:
            raise AARError(f"{a.out}: {exc.strerror or exc}")
    else:
        print(text, end="")
    return 1 if r.errors else 0


def _followup(a) -> int:
    try:
        on = dt.date.fromisoformat(a.on) if a.on else dt.date.today()
    except ValueError:
        raise AARError(t("bad_date", v=a.on))
    due = engine.followup(load(a.path), on)
    for i, why in due:
        print(f"{i}: {why}")
    if not due:
        print(t("nothing_due"))
    return 1 if due else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="clarent-aar", description="After Action Review with evidence")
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
    except AARError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
