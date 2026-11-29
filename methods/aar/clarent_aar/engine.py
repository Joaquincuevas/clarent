"""aar engine: timeline, plan against reality, completeness, references, blameless check, follow-up.

From TC 25-20 (1993): the four questions (what was supposed to happen, what happened, why, what to sustain and
improve) and the insistence that every AAR keeps strengths as well as fixing weaknesses. Every rule below that
turns those into checks, and every threshold, is Clarent's own.
"""
from __future__ import annotations

import datetime as dt
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .i18n import t
from .model import ts

EXCEED_MARGIN = 0.10      # Clarent's constant: beating a bound by more than 10% of the target is "exceeded"
INCIDENT_MARKS = (("started_at", "detected_at", "to_detect"), ("detected_at", "mitigated_at", "to_mitigate"),
                  ("started_at", "resolved_at", "to_resolve"))
_SHA = re.compile(r"\b[0-9a-f]{7,40}\b")
_FILE_LINE = re.compile(r"^(?P<path>[^\s:]+\.[A-Za-z0-9_+-]+):(?P<line>\d+)$")


@dataclass(frozen=True)
class Issue:
    level: str      # error | warning
    code: str
    text: str


@dataclass
class Review:
    verdicts: dict[str, tuple[str, float | None, float | None]] = field(default_factory=dict)  # eid -> (verdict, value, diff)
    unplanned: list[str] = field(default_factory=list)       # difference ids with no expectation
    intervals: dict[str, float] = field(default_factory=dict)  # name -> hours
    issues: list[Issue] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "error"]


def _cmp(v: float, op: str, target: float) -> bool:
    return {"<": v < target, "<=": v <= target, ">": v > target, ">=": v >= target, "==": v == target}[op]


def verdict(metric: dict, value: float | None) -> tuple[str, float | None]:
    if value is None:
        return "unassessed", None
    op, target = metric["op"], float(metric["value"])
    diff = value - target
    if not _cmp(value, op, target):
        return "missed", diff
    if op != "==" and target and abs(diff) > EXCEED_MARGIN * abs(target):
        return "exceeded", diff
    return "met", diff


def intervals(incident: dict | None) -> dict[str, float]:
    out = {}
    if not incident:
        return out
    for a, b, name in INCIDENT_MARKS:
        if incident.get(a) and incident.get(b):
            out[name] = round((ts(incident[b]) - ts(incident[a])).total_seconds() / 3600, 2)
    return out


def _sha_exists(repo: Path, sha: str) -> bool:
    r = subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=repo, capture_output=True)
    return r.returncode == 0


def _refs(text: str):
    for tok in re.split(r"[\s,;()]+", text or ""):
        if _FILE_LINE.match(tok):
            yield "file", tok
        elif _SHA.fullmatch(tok) and not tok.isdigit() and re.search(r"\d", tok):
            yield "sha", tok


def review(data: dict, *, repo: Path | None = None, incident: dict | None = None) -> Review:
    r = Review()
    obs = {o["id"]: o for o in data["observations"]}
    # (b) plan against reality
    for e in data["expectations"]:
        m = e.get("metric")
        if not m:
            r.verdicts[e["id"]] = ("unassessed", None, None)
            r.issues.append(Issue("warning", "unassessed", t("w_unassessed", id=e["id"])))
            continue
        values = [o.get("value") for o in data["observations"] if o.get("metric") == m["name"] and o.get("value") is not None]
        v, diff = verdict(m, float(values[-1]) if values else None)
        r.verdicts[e["id"]] = (v, float(values[-1]) if values else None, diff)
        if v == "unassessed":
            r.issues.append(Issue("warning", "no-observation", t("w_no_obs", id=e["id"], m=m["name"])))
    # (c) completeness
    by_exp = {d.get("expectation"): d for d in data["differences"] if d.get("expectation")}
    for eid, (v, _, _) in r.verdicts.items():
        if v == "missed" and eid not in by_exp:
            r.issues.append(Issue("error", "missed-without-difference", t("e_missed_nodiff", id=eid)))
    actions_for = {}
    for a in data["actions"]:
        for d in a.get("differences", []):
            actions_for.setdefault(d, []).append(a["id"])
    for d in data["differences"]:
        if d.get("expectation") is None:
            r.unplanned.append(d["id"])
        needs_cause = d.get("expectation") is None or r.verdicts.get(d["expectation"], ("",))[0] == "missed"
        c = d.get("cause")
        if needs_cause and not c:
            r.issues.append(Issue("error", "no-cause", t("e_no_cause", id=d["id"])))
        elif c and c.get("category") != "unknown" and not c.get("evidence"):
            r.issues.append(Issue("error", "cause-without-evidence", t("e_cause_evidence", id=d["id"])))
        if not actions_for.get(d["id"]) and not d.get("no_action"):
            r.issues.append(Issue("error", "no-action", t("e_no_action", id=d["id"])))
    for a in data["actions"]:
        missing = [k for k in ("owner", "due", "verification") if not a.get(k)]
        if missing:
            r.issues.append(Issue("error", "incomplete-action", t("e_action", id=a["id"], keys=", ".join(missing))))
    if not any(a["kind"] == "sustain" for a in data["actions"]):
        r.issues.append(Issue("warning", "no-sustain", t("w_no_sustain")))
    # (d) references
    texts = [(f"observations.{o['id']}", (o.get("source") or {}).get("ref", "")) for o in data["observations"]]
    texts += [(f"differences.{d['id']}", ref) for d in data["differences"] for ref in (d.get("cause") or {}).get("evidence", [])]
    for where, text in texts:
        for kind, ref in _refs(text):
            if kind == "sha" and repo is not None and not _sha_exists(repo, ref):
                r.issues.append(Issue("error", "unknown-sha", t("e_sha", where=where, ref=ref)))
            if kind == "file" and repo is not None:
                m = _FILE_LINE.match(ref)
                f = repo / m.group("path")
                n = int(m.group("line"))
                if not f.is_file() or n < 1 or n > len(f.read_text(encoding="utf-8", errors="replace").splitlines()):
                    r.issues.append(Issue("error", "unknown-file-line", t("e_file", where=where, ref=ref)))
    # (e) blameless (heuristic, warning only)
    people = [p for p in data.get("people", []) if len(p) >= 3]
    for d in data["differences"]:
        text = " ".join([d.get("text", ""), (d.get("cause") or {}).get("text", "")])
        for p in people:
            if re.search(rf"(?<!\w){re.escape(p)}(?!\w)", text, re.I):
                r.issues.append(Issue("warning", "names-a-person", t("w_blame", id=d["id"], p=p)))
    r.intervals = intervals(incident or data.get("incident"))
    return r


def followup(data: dict, on: dt.date) -> list[tuple[str, str]]:
    """Actions that are overdue (due before `on` and not done) or marked done without a verification result."""
    out = []
    for a in data["actions"]:
        due = dt.date.fromisoformat(str(a["due"])[:10]) if a.get("due") else None
        if not a.get("done") and due and due < on:
            out.append((a["id"], t("f_overdue", due=due.isoformat())))
        elif a.get("done") and not a.get("verified"):
            out.append((a["id"], t("f_unverified")))
    return out


# ------------------------------------------------------------------ collect
def git_observations(repo: Path, since: str, until: str) -> tuple[list[dict], list[str]]:
    fmt = "%H%x09%aI%x09%an%x09%P%x09%s"
    r = subprocess.run(["git", "log", f"{since}..{until}", f"--format={fmt}"], cwd=repo, capture_output=True, text=True)
    if r.returncode:
        raise ValueError(t("git_failed", e=r.stderr.strip()))
    obs, people = [], set()
    for line in r.stdout.splitlines():
        sha, at, author, parents, subject = line.split("\t", 4)
        people.add(author)
        kind = "merge" if len(parents.split()) > 1 else "revert" if subject.lower().startswith("revert") else "commit"
        obs.append({"id": f"git-{sha[:8]}", "text": f"{kind}: {subject}", "at": at,
                    "source": {"kind": "git", "ref": sha[:12]}})
    return obs[::-1], sorted(people)


def ci_observations(runs: list[dict]) -> list[dict]:
    out = []
    for x in runs:
        if x.get("status", "completed") != "completed":
            continue
        out.append({"id": f"ci-{x.get('databaseId') or x.get('number')}", "at": x.get("startedAt") or x.get("createdAt"),
                    "text": f"CI run #{x.get('number')} {x.get('conclusion')}",
                    "source": {"kind": "ci", "ref": str(x.get("url") or x.get("databaseId") or x.get("number"))}})
    return sorted(out, key=lambda o: o["at"] or "")


def incident_observations(inc: dict) -> tuple[list[dict], list[str]]:
    if inc.get("schema") != "clarent.incident/1":
        raise ValueError(t("bad_incident"))
    out, people = [], set()
    for k in ("started_at", "detected_at", "mitigated_at", "resolved_at"):
        if inc.get(k):
            out.append({"id": f"inc-{k}", "at": inc[k], "text": f"incident {inc.get('id', '')} {k.replace('_at', '')}",
                        "source": {"kind": "incident", "ref": inc.get("id", "")}})
    for i, e in enumerate(inc.get("timeline", [])):
        out.append({"id": f"inc-{i + 1}", "at": e["at"], "text": e["text"],
                    "source": {"kind": "incident", "ref": e.get("ref", "")}})
        if e.get("by"):
            people.add(e["by"])
    return sorted(out, key=lambda o: o["at"]), sorted(people)
