"""KT -> ACH: seed an ACH analysis (or extend one) with KT's distinctions, IS NOT facts and changes.

Each item becomes an `observed` ACH evidence row with a `ref` back to the KT report. Ratings are left empty
on purpose: rating each row against every hypothesis is the ACH step the analyst (or agent) must do, and
`clarent ach score` warns about every missing rating until it is done.
"""
from __future__ import annotations

import copy

from .i18n import t
from .model import KTError


def _rr(x) -> str:
    return "inf" if x == "inf" else ("-" if x is None else f"{x:.2f}")


def _p(x) -> str:
    return "-" if x is None else ("<0.0001" if x < 1e-4 else f"{x:.4g}")


def _evidence(rep: dict) -> list[dict]:
    name, alpha = rep["name"], rep["alpha"]
    ev = []

    def add(text, ref, cred="high", rel="high"):
        ev.append({"text": text, "status": "observed", "credibility": cred, "relevance": rel, "cost": "low",
                   "ref": ref, "ratings": {}})

    for c in rep["distinctions"]:
        add(t("e_dist", f_is=c["is"]["failed"], n_is=c["is"]["n"], dim=c["dim"], value=c["value"],
              f_not=c["is_not"]["failed"], n_not=c["is_not"]["n"], rr=_rr(c["relative_risk"]), p=_p(c["p_holm"])),
            f"clarent kt analyze {name}: distinction {c['dim']}={c['value']}",
            "high" if c["p_holm"] < alpha / 10 else "medium")
    for c in rep["spared"]:
        add(t("e_spared", f_is=c["is"]["failed"], n_is=c["is"]["n"], dim=c["dim"], value=c["value"],
              f_not=c["is_not"]["failed"], n_not=c["is_not"]["n"]),
            f"clarent kt analyze {name}: IS NOT {c['dim']}={c['value']}", "medium")
    for side in ("where", "when"):
        for d in rep["plain_dimensions"][side]:
            add(t("e_plain", dim=d, alpha=alpha), f"clarent kt analyze {name}: IS NOT, no distinction on {d}",
                "medium", "medium")
    w = rep["when"]
    if w["first_failure"] and w["last_pass_before_first_failure"]:
        add(t("e_time", a=w["first_failure"], b=w["last_pass_before_first_failure"]),
            f"clarent kt analyze {name}: WHEN", "high", "medium")
    for c in rep["changes"]["in_window"]:
        add(t("e_change", id=c["id"], at=c["at"], text=c["text"]), c["ref"] or f"clarent kt analyze {name}: changes")
    for c in rep["changes"]["new_values"]:
        add(t("e_new", dim=c["dim"], value=c["value"], at=c["first_seen"], b=w["first_failure"]),
            f"clarent kt analyze {name}: new value {c['dim']}={c['value']}")
    if not rep["distinctions"] and rep["failures"]:
        add(t("e_none", f=rep["failures"], n=rep["rows"]), f"clarent kt analyze {name}: no distinction", "medium")
    return ev


def _hypotheses(rep: dict) -> list[dict]:
    hs = [t("h_change", id=c["id"], text=c["text"]) for c in rep["changes"]["in_window"]]
    new = {(c["dim"], c["value"]) for c in rep["changes"]["new_values"]}
    hs += [t("h_new", dim=d, value=v, at=next(c["first_seen"] for c in rep["changes"]["new_values"]
                                                if (c["dim"], c["value"]) == (d, v))) for d, v in sorted(new)]
    covered = {d for d, _ in new}
    by_dim: dict[str, list[str]] = {}
    for c in rep["distinctions"]:
        if c["dim"] not in covered:
            by_dim.setdefault(c["dim"], []).append(c["value"])
    hs += [t("h_dim", dim=d, values="|".join(v)) for d, v in by_dim.items()]
    return [{"id": f"KT-H{i}", "text": h} for i, h in enumerate(hs, 1)]


def _check(rep: dict) -> None:
    if not isinstance(rep, dict) or rep.get("method") != "kt":
        raise KTError(t("need_outcome"))


def to_ach(rep: dict, into: dict | None = None, *, add_hypotheses: bool = False) -> dict:
    """A new ACH analysis seeded from a KT report, or `into` extended with KT evidence (and, optionally, hypotheses)."""
    _check(rep)
    ev = _evidence(rep)
    if into is None:
        hyps = _hypotheses(rep)
        if not hyps:
            raise KTError(t("nothing_to_import"))
        hyps.append({"id": "KT-H0", "text": t("h_other"), "catch_all": True})
        for i, e in enumerate(ev, 1):
            e["id"] = f"KT-E{i}"
        return {"title": t("q", outcome=rep["outcome"], name=rep["name"]),
                "question": t("q", outcome=rep["outcome"], name=rep["name"]),
                "hypotheses": hyps, "evidence": [{"id": e.pop("id"), **e} for e in ev]}
    out = copy.deepcopy(into)
    if not isinstance(out.get("hypotheses"), list) or not isinstance(out.get("evidence"), list):
        raise KTError(t("bad_ach", path="--into"))
    texts = {e.get("text") for e in out["evidence"]}
    ids = {str(e.get("id")) for e in out["evidence"]}
    n = 0
    for e in ev:
        if e["text"] in texts:
            continue
        n += 1
        while f"KT-E{n}" in ids:
            n += 1
        out["evidence"].append({"id": f"KT-E{n}", **e})
    if add_hypotheses:
        have = {h.get("text") for h in out["hypotheses"]}
        hids = {str(h.get("id")) for h in out["hypotheses"]}
        k = 0
        for h in _hypotheses(rep):
            if h["text"] in have:
                continue
            k += 1
            while f"KT-H{k}" in hids:
                k += 1
            out["hypotheses"].append({"id": f"KT-H{k}", "text": h["text"]})
    return out
