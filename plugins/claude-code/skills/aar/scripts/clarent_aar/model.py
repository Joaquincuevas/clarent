"""aar.json (schema clarent.aar/1): the four questions of an After Action Review as data.

    event         {id, title, kind: release|incident|migration|sprint, window: {from, to}}
    expectations  [{id, text, source, metric?: {name, op, value, unit?}}]            what was supposed to happen
    observations  [{id, text, at?, source: {kind: git|ci|incident|manual, ref}, metric?: name, value?}]  what happened
    differences   [{id, expectation | null, observations: [ids], verdict?, cause?: {category, text, evidence: [refs]},
                    no_action?: reason}]                                                   why it differed
    actions       [{id, kind: sustain|improve, differences: [ids], text, owner, due, verification, done?}]
    people        [names]   commit authors and responders found by `collect` (used only for the blameless check)
    timeline      [{at, text, ref, kind}]   filled by `collect`
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from .i18n import t

SCHEMA = "clarent.aar/1"
KINDS = ("release", "incident", "migration", "sprint")
SOURCES = ("git", "ci", "incident", "manual")
OPS = ("<", "<=", ">", ">=", "==")
CATEGORIES = ("plan", "execution", "tooling", "environment", "unknown")
ACTION_KINDS = ("sustain", "improve")


class AARError(ValueError):
    """Invalid input (reported without a traceback)."""


def ts(s) -> dt.datetime:
    try:
        d = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        raise AARError(t("bad_date", v=s))
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def _ids(items, where: str) -> set[str]:
    seen = set()
    for i, x in enumerate(items):
        if not isinstance(x, dict) or not x.get("id"):
            raise AARError(t("need_id", where=f"{where}[{i}]"))
        if x["id"] in seen:
            raise AARError(t("dup_id", where=where, id=x["id"]))
        seen.add(x["id"])
    return seen


def parse(data: dict) -> dict:
    """Validate the shape (exit 2 on failure). Completeness is judged by the engine, not here."""
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise AARError(t("bad_schema", schema=SCHEMA))
    ev = data.get("event")
    if not isinstance(ev, dict) or not ev.get("id") or not ev.get("title"):
        raise AARError(t("need_event"))
    if ev.get("kind") not in KINDS:
        raise AARError(t("bad_enum", where="event.kind", allowed=KINDS))
    for k in ("expectations", "observations", "differences", "actions", "timeline", "people"):
        data.setdefault(k, [])
        if not isinstance(data[k], list):
            raise AARError(t("need_list", key=k))
    eids = _ids(data["expectations"], "expectations")
    oids = _ids(data["observations"], "observations")
    dids = _ids(data["differences"], "differences")
    _ids(data["actions"], "actions")
    for e in data["expectations"]:
        m = e.get("metric")
        if m is not None:
            if not isinstance(m, dict) or not m.get("name") or m.get("op") not in OPS or not isinstance(m.get("value"), (int, float)):
                raise AARError(t("bad_metric", id=e["id"], ops=OPS))
    for o in data["observations"]:
        src = o.get("source") or {}
        if src.get("kind") not in SOURCES:
            raise AARError(t("bad_enum", where=f"observations.{o['id']}.source.kind", allowed=SOURCES))
        if o.get("at"):
            ts(o["at"])
    for d in data["differences"]:
        if d.get("expectation") is not None and d["expectation"] not in eids:
            raise AARError(t("unknown_ref", where=f"differences.{d['id']}", ref=d["expectation"]))
        for o in d.get("observations", []):
            if o not in oids:
                raise AARError(t("unknown_ref", where=f"differences.{d['id']}", ref=o))
        c = d.get("cause")
        if c is not None and (not isinstance(c, dict) or c.get("category") not in CATEGORIES):
            raise AARError(t("bad_enum", where=f"differences.{d['id']}.cause.category", allowed=CATEGORIES))
    for a in data["actions"]:
        if a.get("kind") not in ACTION_KINDS:
            raise AARError(t("bad_enum", where=f"actions.{a['id']}.kind", allowed=ACTION_KINDS))
        for x in a.get("differences", []):
            if x not in dids:
                raise AARError(t("unknown_ref", where=f"actions.{a['id']}", ref=x))
        if a.get("due"):
            try:
                dt.date.fromisoformat(str(a["due"])[:10])
            except ValueError:
                raise AARError(t("bad_date", v=a["due"]))
    return data


def load(path: str) -> dict:
    try:
        return parse(json.loads(Path(path).read_text(encoding="utf-8")))
    except FileNotFoundError:
        raise AARError(t("err_no_file", path=path))
    except json.JSONDecodeError as e:
        raise AARError(t("err_bad_json", path=path, e=e))
