"""Score the eval. Offline, stdlib only, deterministic: same files -> same results.json.

    python evals/run.py            print the tables and write evals/results.json and evals/out/*.md
    python evals/run.py --check    exit 1 if results.json is out of date (CI)

ACH cases (evals/ach/<id>/): analysis.json was written blind by a model (evals/generate.py); case.json says, from
the real thread and fix, which hypotheses in that file match the real cause ("truth_hypothesis", empty if none does).

Simulated steps: run the top recommended test, take as its outcome what the true hypothesis predicted (C/CC: the
described result happens; I/II: it does not, so every rating is inverted; N: the outcome says nothing), re-score,
repeat until every leader is a true hypothesis (a case may accept two, see truth_mapping_note). This assumes the tests are as informative as their ratings
claim; it is an upper bound on what the method gives, not a measurement of a real run.

Red team cases (evals/redteam/<id>/): findings.json was written blind; case.json maps the attacks that name the
assumption that really failed ("truth_attacks", empty if none does).
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
for m in ("ach", "redteam", "spc", "rcf", "aar", "kt"):
    sys.path.insert(0, str(REPO / "methods" / m))

from clarent_ach import engine as ach_engine  # noqa: E402
from clarent_ach import render as ach_render  # noqa: E402
from clarent_ach.model import parse as ach_parse  # noqa: E402
from clarent_redteam import engine as rt_engine  # noqa: E402
from clarent_redteam import render as rt_render  # noqa: E402
from clarent_redteam.model import parse as rt_parse  # noqa: E402
from clarent_spc import engine as spc_engine  # noqa: E402
from clarent_spc import render as spc_render  # noqa: E402
from clarent_spc.cli import runs_to_series  # noqa: E402
from clarent_spc.model import aggregate  # noqa: E402
from clarent_rcf import engine as rcf_engine  # noqa: E402
from clarent_rcf.model import load as rcf_load  # noqa: E402
from clarent_aar import cli as aar_cli  # noqa: E402
from clarent_aar import engine as aar_engine  # noqa: E402
from clarent_aar.model import load as aar_load  # noqa: E402
from clarent_kt import engine as kt_engine  # noqa: E402
from clarent_kt import render as kt_render  # noqa: E402
from clarent_kt.model import load as kt_load, load_changes as kt_changes  # noqa: E402

INVERT = {"CC": "II", "C": "I", "N": "N", "I": "C", "II": "CC"}


def _load(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def _specific_rank(res, hid: str) -> int:
    """1-based rank among specific hypotheses (ties share a rank)."""
    spec = [s for s in res.scores if not s.catch_all]
    mine = next(s.inconsistency for s in spec if s.id == hid)
    return 1 + len({s.inconsistency for s in spec if s.inconsistency < mine})


def _simulate(an, truth: str, others: set[str]) -> tuple[int | None, list[str], bool]:
    """Steps until only true hypotheses lead; None if the proposed tests never get there.

    The third value says whether, when stuck, the report warned that no proposed test separates the leaders."""
    run: list[str] = []
    for _ in range(len(an.proposed) + 1):
        res = ach_engine.score(an)
        if set(res.leaders) <= others:   # every leader is a true hypothesis
            return len(run), run, False
        if not res.next_tests:
            return None, run, any("separates the leaders" in w for w in res.warnings)
        top = res.next_tests[0]
        ev = next(e for e in an.evidence if e.id == top.id)
        r = ev.ratings.get(truth, "N")
        ratings = dict(ev.ratings) if r in ("C", "CC") else {k: INVERT[v] for k, v in ev.ratings.items()}
        if r == "N":   # the outcome is uninformative: the step is spent and nothing is learned
            ratings = {k: "N" for k in ev.ratings}
        new = replace(ev, status="observed", ref=ev.ref or "simulated", ratings=ratings)
        an = replace(an, evidence=tuple(new if e.id == ev.id else e for e in an.evidence))
        run.append(top.id)
    res = ach_engine.score(an)
    return None, run, any("separates the leaders" in w for w in res.warnings)


def ach_case(d: Path) -> dict:
    case, data = _load(d / "case.json"), _load(d / "analysis.json")
    try:
        an = ach_parse(data)
    except ValueError as e:
        raise SystemExit(f"{d.name}: the engine refuses analysis.json: {e}")
    res = ach_engine.score(an)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"ach-{d.name}.md").write_text(ach_render.markdown(an, res), encoding="utf-8")
    truth = [h for h in case.get("truth_hypothesis") or [] if any(x.id == h for x in an.hypotheses)]
    row = {"id": d.name, "kind": case["kind"], "hypotheses": len(an.hypotheses), "observed": len(an.observed),
           "proposed": len(an.proposed), "verdict": res.verdict, "fragile": res.fragile,
           "leaders": list(res.leaders), "truth": truth, "truth_in_set": bool(truth),
           "thread_comments_after_cutoff": case["thread"]["comments_to_cause"] - case["thread"]["comments_before_cutoff"],
           "thread_hours_to_cause": case["thread"]["hours_to_cause"]}
    if not truth:
        return row | {"truth_rank": None, "truth_leader": False, "truth_alive": False,
                      "top_test": res.next_tests[0].id if res.next_tests else None,
                      "top_test_points_to_truth": None, "simulated_steps": None, "simulated_tests": [],
                      "stuck_explained": False}
    t0 = truth[0]
    score = {s.id: s for s in res.scores}
    rival = min((s for s in res.scores if not s.catch_all and s.id not in truth),
                key=lambda s: (s.inconsistency, s.id), default=None)
    top = res.next_tests[0] if res.next_tests else None
    points = None
    if top and rival:
        ev = next(e for e in an.evidence if e.id == top.id)
        points = ev.value(t0) != ev.value(rival.id)   # the top test's outcome separates the truth from its best rival
    steps, tests, explained = _simulate(an, t0, set(truth))
    return row | {"truth_rank": min(_specific_rank(res, h) for h in truth),
                  "truth_leader": any(h in res.leaders for h in truth),
                  "truth_alive": any(not score[h].refuted for h in truth),
                  "top_test": top.id if top else None, "top_test_points_to_truth": points,
                  "simulated_steps": steps, "simulated_tests": tests, "stuck_explained": explained}


def rt_case(d: Path) -> dict:
    case, data = _load(d / "case.json"), _load(d / "findings.json")
    try:
        f = rt_parse(data, d)
    except ValueError as e:   # the engine refuses the file (exit 2 in the CLI)
        return {"id": d.name, "invalid": str(e), "attacks_written": len(data.get("attacks", [])), "accepted": 0,
                "rejected": 0, "truth_attacks": sorted(case.get("truth_attacks") or []), "detected": False,
                "truth_rejected": [], "best_rank": None, "best_severity": None, "in_top": False,
                "failed_class": case["failed_class"]}
    res = rt_engine.analyze(f)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"redteam-{d.name}.md").write_text(rt_render.markdown(f, res), encoding="utf-8")
    truth = set(case.get("truth_attacks") or [])
    accepted = {a.id: a for a in res.attacks}
    hit = sorted((accepted[i] for i in truth if i in accepted), key=lambda a: a.rank)
    rejected_truth = sorted(i for i in truth if i not in accepted)
    return {"id": d.name, "attacks_written": len(f.attacks), "accepted": len(res.attacks),
            "rejected": len(res.rejections), "truth_attacks": sorted(truth), "detected": bool(hit),
            "truth_rejected": rejected_truth, "best_rank": hit[0].rank if hit else None,
            "best_severity": hit[0].severity if hit else None, "in_top": any(a.id in truth for a in res.top),
            "failed_class": case["failed_class"]}


def spc_case(d: Path) -> dict:
    """Chart saved CI runs and check whether the first signal falls where an independent change landed."""
    import datetime as dt
    case = _load(d / "case.json")
    runs = _load(d / "runs.json")
    k = case["options"].get("window", 1)
    s = aggregate(runs_to_series(runs, case["metric"], d.name), k)
    res = spc_engine.chart(s, **{o: v for o, v in case["options"].items() if o != "window"})
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"spc-{d.name}.md").write_text(spc_render.markdown(s, res), encoding="utf-8")
    ts = lambda x: dt.datetime.fromisoformat(x.replace("Z", "+00:00"))  # noqa: E731
    ok = sorted((r for r in runs if r.get("conclusion") == "success" and r.get("status", "completed") == "completed"),
                key=lambda r: r["startedAt"])
    merged = ts(case["truth"]["merged_at"])
    first_after = next(i for i, r in enumerate(ok) if ts(r["startedAt"]) >= merged)
    point = first_after // k + 1   # the charted point that holds the first run after the change
    eps = [{"start": e.start, "first_signal": e.first_signal, "side": e.side, "rules": list(e.rules),
            "delta": round(e.delta, 2), "commits": e.commits} for e in res.episodes]
    hit = any(e.start <= point <= e.first_signal for e in res.episodes)
    return {"id": d.name, "points": len(s.points), "episodes": eps, "change_point": point,
            "signal_at_change": hit, "warnings": len(res.warnings)}


def rcf_case(d: Path) -> dict:
    """Backtest the reference class against a naive baseline (all earlier items) on real history."""
    case = _load(d / "case.json")
    items = rcf_load(str(d / "history.json"))
    ex = tuple(case["backtest"]["exclude_authors"])
    b = rcf_engine.backtest(items, case["backtest"]["last"], exclude_authors=ex)
    pool = [i for i, _ in rcf_engine.reference_class(items, rcf_engine.Target(), exclude_authors=ex)]
    rows, same = [], {r[0] for r in b.rows}   # the same items rcf forecast, so the comparison is like for like
    for it in sorted(pool, key=lambda i: i.end)[-case["backtest"]["last"]:]:
        if it.id not in same:
            continue
        prior = [x.days for x in pool if x.end < it.start]
        if len(prior) >= rcf_engine.MIN_CLASS:
            rows.append((it.days, *(rcf_engine.quantile(prior, q) for q in (0.5, 0.8, 0.9))))
    r3 = lambda x: round(x, 3)  # noqa: E731
    naive_cov = {k: r3(sum(1 for r in rows if r[0] <= r[j]) / len(rows)) for k, j in (("p50", 1), ("p80", 2), ("p90", 3))}
    naive_pin = {k: r3(sum(rcf_engine.pinball(r[0], r[j], q) for r in rows) / len(rows))
                 for k, j, q in (("p50", 1, 0.5), ("p80", 2, 0.8), ("p90", 3, 0.9))}
    return {"id": d.name, "tested": b.tested, "refused": b.refused,
            "coverage": {k: r3(v) for k, v in b.coverage.items()}, "pinball": {k: r3(v) for k, v in b.pinball.items()},
            "naive_tested": len(rows), "naive_coverage": naive_cov, "naive_pinball": naive_pin}


def aar_case(d: Path) -> dict:
    """Review a reconstructed real AAR and report what the engine computed and flagged."""
    import datetime as dt
    data = aar_load(str(d / "aar.json"))
    r = aar_engine.review(data)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"aar-{d.name}.md").write_text(aar_cli.report(data, r), encoding="utf-8")
    return {"id": d.name, "verdicts": {k: v[0] for k, v in r.verdicts.items()}, "intervals_h": r.intervals,
            "errors": [i.code for i in r.errors], "warnings": [i.code for i in r.issues if i.level == "warning"],
            "followup_2026_11_28": [a for a, _ in aar_engine.followup(data, dt.date(2026, 11, 28))]}


def kt_case(d: Path) -> dict:
    """Specify real job failures and check the change window holds the change named as the cause afterwards."""
    case = _load(d / "case.json")
    res = kt_engine.analyze(kt_load(str(d / "runs.csv"), **case["options"]), changes=kt_changes(str(d / "changes.json")))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"kt-{d.name}.md").write_text(kt_render.markdown(res), encoding="utf-8")
    truth = case["truth"]
    window = [c.id for c in res.window_changes]
    flagged = sorted({c.dim for c in res.distinctions})
    j = res.joint
    return {"id": d.name, "rows": res.n, "failures": res.failures, "distinctions": len(res.distinctions),
            "dims_flagged": flagged, "spec": None if j is None else [j.f_is, j.n_is, j.f_not, j.n_not],
            "changes_given": res.changes_given, "window": window, "truth_in_window": truth["change"] in window,
            "not_specific_ok": not set(truth["not_specific_to"]) & set(flagged), "warnings": len(res.warnings)}


def _cases(kind: str) -> list[Path]:
    base = HERE / kind
    need = {"ach": "analysis.json", "redteam": "findings.json", "spc": "runs.json", "rcf": "history.json",
            "aar": "aar.json", "kt": "runs.csv"}[kind]
    return sorted(p for p in base.iterdir() if (p / need).is_file() and (p / "case.json").is_file())


def _curated_without_inputs() -> int:
    """Curated cases (case.json) that have no generated input yet, so they are not scored."""
    need = {"ach": "analysis.json", "redteam": "findings.json"}
    return sum(1 for kind, f in need.items() for d in (HERE / kind).iterdir()
               if (d / "case.json").is_file() and not (d / f).is_file())


def wilson(k: int, n: int, z: float = 1.959964) -> list[float] | None:
    """Wilson score interval for k successes in n trials (95% by default); None when n == 0."""
    if n == 0:
        return None
    phat = k / n
    den = 1 + z * z / n
    centre = (phat + z * z / (2 * n)) / den
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / den
    return [round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3)]


def _new_ids() -> set[str]:
    """Cases of the 56-case extension (their truth was frozen in evals/truth-56.json)."""
    path = HERE / "truth-56.json"
    if not path.is_file():
        return set()
    t = _load(path)
    return {c["id"] for c in t.get("ach", []) + t.get("redteam", [])}


def _rates(ach: list[dict], rt: list[dict]) -> dict:
    def r(k, n):
        return {"k": k, "n": n, "rate": round(k / n, 3) if n else None, "wilson95": wilson(k, n)}
    na, nr = len(ach), len(rt)
    return {
        "ach_truth_in_set": r(sum(c["truth_in_set"] for c in ach), na),
        "ach_truth_leader": r(sum(c["truth_leader"] for c in ach), na),
        "ach_truth_alive": r(sum(c["truth_alive"] for c in ach), na),
        "ach_top_test_points_to_truth": r(sum(bool(c["top_test_points_to_truth"]) for c in ach), na),
        "ach_simulated_reached": r(sum(c["simulated_steps"] is not None for c in ach), na),
        "redteam_detected": r(sum(c["detected"] for c in rt), nr),
        "redteam_in_top": r(sum(c["in_top"] for c in rt), nr),
    }


def collect() -> dict:
    ach = [ach_case(d) for d in _cases("ach")]
    rt = [rt_case(d) for d in _cases("redteam")]
    spc = [spc_case(d) for d in _cases("spc")]
    rcf = [rcf_case(d) for d in _cases("rcf")]
    aar = [aar_case(d) for d in _cases("aar")]
    kt = [kt_case(d) for d in _cases("kt")]
    n = len(ach)
    summary = {
        "ach_cases": n,
        "truth_in_set": sum(r["truth_in_set"] for r in ach),
        "truth_leader": sum(r["truth_leader"] for r in ach),
        "truth_alive": sum(r["truth_alive"] for r in ach),
        "top_test_points_to_truth": sum(bool(r["top_test_points_to_truth"]) for r in ach),
        "simulated_reached": sum(r["simulated_steps"] is not None for r in ach),
        "stuck_explained": sum(r["stuck_explained"] for r in ach),
        "redteam_cases": len(rt),
        "redteam_detected": sum(r["detected"] for r in rt),
        "redteam_in_top": sum(r["in_top"] for r in rt),
        "curated_without_inputs": _curated_without_inputs(),
    }
    new_ids = _new_ids()
    summary["groups"] = {
        "first": _rates([c for c in ach if c["id"] not in new_ids], [c for c in rt if c["id"] not in new_ids]),
        "new": _rates([c for c in ach if c["id"] in new_ids], [c for c in rt if c["id"] in new_ids]),
        "all": _rates(ach, rt),
    }
    summary["spc_cases"] = len(spc)
    summary["spc_signal_at_change"] = sum(r["signal_at_change"] for r in spc)
    summary["kt_cases"] = len(kt)
    summary["kt_truth_in_window"] = sum(r["truth_in_window"] for r in kt)
    return {"summary": summary, "ach": ach, "redteam": rt, "spc": spc, "rcf": rcf, "aar": aar, "kt": kt}


def table(res: dict) -> str:
    y = lambda b: "yes" if b else ("—" if b is None else "no")  # noqa: E731
    out = ["| case | hyps | truth in set | truth rank | leader | alive | top test → truth | sim. steps | thread comments after cutoff |",
           "|---|--:|:-:|--:|:-:|:-:|:-:|--:|--:|"]
    for r in res["ach"]:
        out.append(f"| {r['id']} | {r['hypotheses']} | {y(r['truth_in_set'])} | {r['truth_rank'] or '—'} | "
                   f"{y(r['truth_leader'])} | {y(r['truth_alive'])} | {y(r['top_test_points_to_truth'])} | "
                   f"{'—' if r['simulated_steps'] is None else r['simulated_steps']} | {r['thread_comments_after_cutoff']} |")
    out += ["", "| PR | attacks | accepted | failed assumption found | rank | severity | in top | class that failed |",
            "|---|--:|--:|:-:|--:|:-:|:-:|---|"]
    for r in res["redteam"]:
        if r.get("invalid"):
            out.append(f"| {r['id']} | {r['attacks_written']} | invalid input: {r['invalid']} | no | — | — | no | {r['failed_class']} |")
            continue
        out.append(f"| {r['id']} | {r['attacks_written']} | {r['accepted']} | {y(r['detected'])} | "
                   f"{r['best_rank'] or '—'} | {r['best_severity'] or '—'} | {y(r['in_top'])} | {r['failed_class']} |")
    out += ["", "| series | points | episodes | change at point | signal at the change |", "|---|--:|--:|--:|:-:|"]
    for r in res.get("spc", []):
        out.append(f"| {r['id']} | {r['points']} | {len(r['episodes'])} | {r['change_point']} | {y(r['signal_at_change'])} |")
    out += ["", "| history | tested | refused | <= P50 / P80 / P90 | pinball P50 / P80 / P90 | naive <= P50 / P80 / P90 | naive pinball |",
            "|---|--:|--:|---|---|---|---|"]
    for r in res.get("rcf", []):
        c, p, nc, np_ = r["coverage"], r["pinball"], r["naive_coverage"], r["naive_pinball"]
        out.append(f"| {r['id']} | {r['tested']} | {r['refused']} | {c['p50']:.0%} / {c['p80']:.0%} / {c['p90']:.0%} | "
                   f"{p['p50']:.2f} / {p['p80']:.2f} / {p['p90']:.2f} | {nc['p50']:.0%} / {nc['p80']:.0%} / {nc['p90']:.0%} | "
                   f"{np_['p50']:.2f} / {np_['p80']:.2f} / {np_['p90']:.2f} |")
    out += ["", "| runs | rows | failures | spec (IS / IS NOT) | dims flagged | window / changes | truth in window | not specific ok |",
            "|---|--:|--:|---|---|--:|:-:|:-:|"]
    for r in res.get("kt", []):
        sp = r["spec"]
        out.append(f"| {r['id']} | {r['rows']} | {r['failures']} | {sp[0]}/{sp[1]} vs {sp[2]}/{sp[3]} | "
                   f"{', '.join(r['dims_flagged']) or '-'} | {len(r['window'])} / {r['changes_given']} | "
                   f"{y(r['truth_in_window'])} | {y(r['not_specific_ok'])} |")
    s = res["summary"]
    groups = res["summary"].get("groups", {})
    if groups:
        out += ["", "| metric | first | new | all |", "|---|---|---|---|"]
        fmt = lambda x: "—" if not x["n"] else f"{x['k']}/{x['n']} ({x['wilson95'][0]:.2f}–{x['wilson95'][1]:.2f})"  # noqa: E731
        for m in groups["all"]:
            out.append(f"| {m} | {fmt(groups['first'][m])} | {fmt(groups['new'][m])} | {fmt(groups['all'][m])} |")
    if res["summary"].get("curated_without_inputs"):
        out += ["", f"{res['summary']['curated_without_inputs']} curated cases without generated inputs (not scored yet)"]
    out += ["", "summary: " + ", ".join(f"{k}={v}" for k, v in s.items() if k != "groups")]
    return "\n".join(out)


if __name__ == "__main__":
    res = collect()
    text = json.dumps(res, indent=2, ensure_ascii=False) + "\n"
    path = HERE / ("results.before.json" if "--before" in sys.argv else "results.json")
    if "--check" in sys.argv:
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            print("evals/results.json is out of date: run python evals/run.py", file=sys.stderr)
            sys.exit(1)
        print("eval results are up to date")
        sys.exit(0)
    path.write_text(text, encoding="utf-8")
    print(table(res))
