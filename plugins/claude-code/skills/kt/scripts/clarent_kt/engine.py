"""KT engine: IS / IS-NOT over CI runs. Pure and deterministic: same input -> same output.

Kepner and Tregoe's Problem Analysis specifies a deviation on WHAT / WHERE / WHEN / EXTENT (magnitude), each
as IS versus IS NOT ("could be, but is not"), then looks for what is distinctive about the IS side and for
changes in or around those distinctions; a candidate cause must explain the whole specification. Clarent's
part is the arithmetic on a run table:

  * every value of every dimension is compared with the rest of the rows (IS vs IS NOT): failure rate,
    relative risk and a two-sided Fisher exact test computed with exact integers (math.comb);
  * Holm's step-down correction over every comparison that was tested;
  * a value is a *distinction* only when it fails MORE than the rest and survives Holm; a value that fails
    significantly LESS is reported on the IS NOT side ("spared");
  * values with fewer than `min_n` rows on either side are refused, never flagged;
  * with a time column: first failure, last passing row before it, and the changes that landed in that window;
    a WHERE distinction whose value first appears after the start of the data (a new runner image, a new
    dependency version) is reported as a change too.

The constants (alpha = 0.05, min_n = 5, the 0.9 overlap used to call two distinctions confounded) are
Clarent's choices, not Kepner-Tregoe's.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from .i18n import t
from .model import Change, Table

DEFAULT_ALPHA = 0.05
DEFAULT_MIN_N = 5
OVERLAP = 0.9


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for [[a, b], [c, d]]: sum of the tables no more likely than the observed one."""
    if min(a, b, c, d) < 0:
        raise ValueError("negative count")
    n1, k, n = a + b, a + c, a + b + c + d
    if n == 0:
        return 1.0
    lo, hi = max(0, n1 - (n - k)), min(k, n1)
    obs = math.comb(k, a) * math.comb(n - k, n1 - a)
    tail = sum(w for w in (math.comb(k, x) * math.comb(n - k, n1 - x) for x in range(lo, hi + 1)) if w <= obs)
    return float(min(Fraction(1), Fraction(tail, math.comb(n, n1))))


def holm(ps: list[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, in the input order."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    out = [1.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        out[i] = run
    return out


@dataclass(frozen=True)
class Comparison:
    dim: str
    value: str
    side: str                 # "where" | "when"
    n_is: int
    f_is: int
    n_not: int
    f_not: int
    p: float | None           # None = refused (too few rows)
    p_adj: float | None
    verdict: str              # distinction | spared | none | refused
    first_seen: str | None    # ISO time of the first row with this value
    new: bool                 # first seen after the first row of the table

    @property
    def rate_is(self) -> float:
        return self.f_is / self.n_is if self.n_is else 0.0

    @property
    def rate_not(self) -> float:
        return self.f_not / self.n_not if self.n_not else 0.0

    @property
    def rr(self) -> float | None:
        if self.rate_not == 0:
            return None if self.rate_is == 0 else math.inf
        return self.rate_is / self.rate_not


@dataclass(frozen=True)
class Joint:
    clauses: tuple[tuple[str, tuple[str, ...]], ...]   # (dim, values), ANDed; values ORed
    n_is: int
    f_is: int
    n_not: int
    f_not: int


@dataclass(frozen=True)
class Result:
    name: str
    outcome: str
    n: int
    failures: int
    alpha: float
    min_n: int
    where: tuple[str, ...]
    when: tuple[str, ...]
    comparisons: tuple[Comparison, ...]
    joint: Joint | None
    first_failure: str | None
    last_failure: str | None
    last_pass_before: str | None
    window_changes: tuple[Change, ...]
    changes_given: int
    trend: tuple[int, int, int, int] | None   # (fails, n) in the first and second half by time
    overlaps: tuple[tuple[str, str, float], ...]
    warnings: tuple[str, ...]

    @property
    def distinctions(self) -> tuple[Comparison, ...]:
        return tuple(c for c in self.comparisons if c.verdict == "distinction")

    @property
    def spared(self) -> tuple[Comparison, ...]:
        return tuple(c for c in self.comparisons if c.verdict == "spared")

    @property
    def refused(self) -> tuple[Comparison, ...]:
        return tuple(c for c in self.comparisons if c.verdict == "refused")

    @property
    def new_values(self) -> tuple[Comparison, ...]:
        return tuple(c for c in self.distinctions if c.new and c.side == "where")

    def plain_dims(self, side: str) -> tuple[str, ...]:
        """Dimensions with tested values and no distinction: the problem is not specific to them."""
        dims = self.where if side == "where" else self.when
        return tuple(d for d in dims
                     if not any(c.dim == d and c.verdict in ("distinction", "spared") for c in self.comparisons)
                     and any(c.dim == d and c.verdict != "refused" for c in self.comparisons))


def _iso(x) -> str | None:
    return x.isoformat().replace("+00:00", "Z") if x is not None else None


def analyze(tab: Table, *, alpha: float = DEFAULT_ALPHA, min_n: int = DEFAULT_MIN_N,
            changes: tuple[Change, ...] = ()) -> Result:
    if not 0 < alpha < 1:
        raise ValueError(t("bad_alpha", v=alpha))
    if min_n < 1:
        raise ValueError(t("bad_min_n", v=min_n))
    failed = tab.failed
    times = tab.times
    start = min((x for x in times if x is not None), default=None) if times else None
    raw = []
    for dim in tab.dims:
        vs = tab.values[dim]
        rows = [i for i, v in enumerate(vs) if v]
        tot_n, tot_f = len(rows), sum(failed[i] for i in rows)
        for value in sorted({vs[i] for i in rows}):
            idx = [i for i in rows if vs[i] == value]
            n_is, f_is = len(idx), sum(failed[i] for i in idx)
            n_not, f_not = tot_n - n_is, tot_f - f_is
            first = min((times[i] for i in idx if times[i] is not None), default=None) if times else None
            ok = n_is >= min_n and n_not >= min_n
            p = fisher_two_sided(f_is, n_is - f_is, f_not, n_not - f_not) if ok else None
            raw.append([dim, value, "when" if dim in tab.when else "where", n_is, f_is, n_not, f_not, p, first])
    tested = [r for r in raw if r[7] is not None]
    # Two-valued dimension: "linux vs rest" and "mac vs rest" are the same 2x2
    # table with the rows swapped, so they share one two-sided Fisher p.
    # Counting both in Holm's m double-counts one test.
    # Only when the dimension has exactly two values in total (refused ones included) and both were tested: with
    # a third value refused by min_n, its rows stay in "the rest", so the two tested tables differ.
    kept, twin_of = [], {}
    by_dim: dict[str, list] = {}
    n_values: dict[str, int] = {}
    for r in raw:
        n_values[r[0]] = n_values.get(r[0], 0) + 1
    for r in tested:
        by_dim.setdefault(r[0], []).append(r)
    for dim, rows in by_dim.items():
        if len(rows) == 2 and n_values[dim] == 2:
            assert math.isclose(rows[0][7], rows[1][7], rel_tol=1e-9), (dim, rows[0][7], rows[1][7])
            rows.sort(key=lambda r: r[4] / r[3] if r[3] else 0.0)  # f_is / n_is
            keep, drop = rows[1], rows[0]
            kept.append(keep)
            twin_of[id(drop)] = keep
        else:
            kept.extend(rows)
    adj = dict(zip((id(r) for r in kept), holm([r[7] for r in kept])))
    for r in tested:
        r.append(adj[id(twin_of.get(id(r), r))])
    comps = []
    for r in raw:
        dim, value, side, n_is, f_is, n_not, f_not, p, first = r[:9]
        q = r[9] if p is not None else None
        rate_is, rate_not = f_is / n_is, (f_not / n_not if n_not else 0.0)
        if p is None:
            verdict = "refused"
        elif q < alpha and rate_is > rate_not:
            verdict = "distinction"
        elif q < alpha and rate_is < rate_not:
            verdict = "spared"
        else:
            verdict = "none"
        comps.append(Comparison(dim, value, side, n_is, f_is, n_not, f_not, p, q, verdict, _iso(first),
                                bool(first and start and first > start)))
    comps.sort(key=lambda c: (c.verdict != "distinction", c.p_adj if c.p_adj is not None else 2.0, c.dim, c.value))
    res_d = [c for c in comps if c.verdict == "distinction"]

    joint = None
    by_dim: dict[str, list[str]] = {}
    for c in res_d:
        by_dim.setdefault(c.dim, []).append(c.value)
    if by_dim:
        inside = [all(tab.values[d][i] in vals for d, vals in by_dim.items()) for i in range(tab.n)]
        n_is = sum(inside)
        f_is = sum(f for f, x in zip(failed, inside) if x)
        joint = Joint(tuple((d, tuple(v)) for d, v in by_dim.items()), n_is, f_is, tab.n - n_is,
                      sum(failed) - f_is)

    overlaps = []
    sets = {(c.dim, c.value): {i for i, v in enumerate(tab.values[c.dim]) if v == c.value} for c in res_d}
    dim_sets = {d: set().union(*(sets[(d, v)] for v in vals)) for d, vals in by_dim.items()}
    names = list(dim_sets)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            j = len(dim_sets[a] & dim_sets[b]) / len(dim_sets[a] | dim_sets[b])
            if j >= OVERLAP:
                overlaps.append((a, b, round(j, 3)))

    first_fail = last_fail = last_pass = None
    window: tuple[Change, ...] = ()
    trend = None
    warnings = []
    if times:
        ft = [x for x, f in zip(times, failed) if f and x is not None]
        if ft:
            first_fail, last_fail = min(ft), max(ft)
            before = [x for x, f in zip(times, failed) if not f and x is not None and x < first_fail]
            last_pass = max(before) if before else None
            if last_pass is None:
                warnings.append(t("w_no_pass_before"))
            window = tuple(c for c in changes if (last_pass is None or c.at > last_pass) and c.at <= first_fail)
        order = sorted((x, f) for x, f in zip(times, failed) if x is not None)
        h = len(order) // 2
        if h:
            trend = (sum(f for _, f in order[:h]), h, sum(f for _, f in order[h:]), len(order) - h)
    elif changes:
        warnings.append(t("w_changes_no_time"))

    nf = sum(failed)
    if nf == 0:
        warnings.append(t("w_no_failures"))
    elif nf == tab.n:
        warnings.append(t("w_all_failures"))
    if any(c.verdict == "refused" for c in comps):
        warnings.append(t("w_refused", n=sum(c.verdict == "refused" for c in comps), m=min_n))
    for a, b, j in overlaps:
        warnings.append(t("w_overlap", a=a, b=b, j=j))
    for col, why in tab.skipped:
        warnings.append(t("w_skipped_" + why, col=col))
    if nf and not res_d:
        warnings.append(t("w_no_distinction"))
    return Result(tab.name, tab.outcome, tab.n, nf, alpha, min_n, tab.where, tab.when, tuple(comps), joint,
                  _iso(first_fail), _iso(last_fail), _iso(last_pass), window, len(changes), trend,
                  tuple(overlaps), tuple(warnings))


def _num(x: float | None):
    if x is None:
        return None
    return "inf" if math.isinf(x) else round(x, 6)


def _pval(x: float | None):
    """p-values with 3 significant digits, so a very small one stays visible (1.23e-70, not 0)."""
    return None if x is None else float(f"{x:.3g}")


def to_dict(r: Result) -> dict:
    """JSON report. `"method": "kt"` marks it as a KT report for `kt to-ach`."""
    comp = lambda c: {"dim": c.dim, "value": c.value, "side": c.side, "verdict": c.verdict,  # noqa: E731
                      "is": {"failed": c.f_is, "n": c.n_is, "rate": round(c.rate_is, 6)},
                      "is_not": {"failed": c.f_not, "n": c.n_not, "rate": round(c.rate_not, 6)},
                      "relative_risk": _num(c.rr), "p": _pval(c.p), "p_holm": _pval(c.p_adj),
                      "first_seen": c.first_seen, "new": c.new}
    return {
        "method": "kt",
        "name": r.name, "outcome": r.outcome, "rows": r.n, "failures": r.failures,
        "alpha": r.alpha, "min_n": r.min_n,
        "dimensions": {"where": list(r.where), "when": list(r.when)},
        "distinctions": [comp(c) for c in r.distinctions],
        "spared": [comp(c) for c in r.spared],
        "plain_dimensions": {"where": list(r.plain_dims("where")), "when": list(r.plain_dims("when"))},
        "joint": None if r.joint is None else {
            "clauses": [{"dim": d, "values": list(v)} for d, v in r.joint.clauses],
            "is": {"failed": r.joint.f_is, "n": r.joint.n_is}, "is_not": {"failed": r.joint.f_not, "n": r.joint.n_not}},
        "when": {"first_failure": r.first_failure, "last_failure": r.last_failure,
                 "last_pass_before_first_failure": r.last_pass_before,
                 "trend": None if r.trend is None else {"first_half": {"failed": r.trend[0], "n": r.trend[1]},
                                                        "second_half": {"failed": r.trend[2], "n": r.trend[3]}}},
        "changes": {"given": r.changes_given,
                    "in_window": [{"id": c.id, "at": _iso(c.at), "text": c.text, "ref": c.ref} for c in r.window_changes],
                    "new_values": [{"dim": c.dim, "value": c.value, "first_seen": c.first_seen} for c in r.new_values]},
        "confounded": [{"a": a, "b": b, "overlap": j} for a, b, j in r.overlaps],
        "refused": len(r.refused),
        "comparisons": [comp(c) for c in r.comparisons],
        "warnings": list(r.warnings),
    }
