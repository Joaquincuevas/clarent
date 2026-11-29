"""SPC engine: XmR (individuals) and p charts with Western Electric style detection rules. Pure and deterministic.

From the standard XmR construction (NIST/SEMATECH e-Handbook, 6.3.2.2 Individuals Control Charts):
  centre = mean of the baseline; sigma = average moving range / 1.128 (d2 for n=2); limits = centre ± 2.66 × MRbar.
p chart: centre = pooled proportion of the baseline; sigma_i = sqrt(p (1 - p) / n_i) per period.

Detection rules, applied to z = (x - centre) / sigma (named by definition, never by number):
  beyond-3sigma            1 point beyond 3 sigma
  2-of-3-beyond-2sigma     2 of 3 consecutive points beyond 2 sigma on the same side
  4-of-5-beyond-1sigma     4 of 5 consecutive points beyond 1 sigma on the same side
  run                      N consecutive points on the same side of the centre (N configurable, default 8)
Secondary sources disagree on N (8 or 9) and on the order of the two middle rules, hence the names.
Warning thresholds (baseline < 20 points, |lag-1 autocorrelation| > 0.5, |skewness| > 1) are Clarent's own.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from .i18n import t
from .model import Series

D2 = 1.128
XMR_FACTOR = 2.66           # 3 / 1.128, the standard XmR constant
RULES = ("beyond-3sigma", "2-of-3-beyond-2sigma", "4-of-5-beyond-1sigma", "run")
DEFAULT_RUN = 8
DEFAULT_BASELINE = 20
MIN_BASELINE = 20
AUTOCORR_WARN = 0.5
SKEW_WARN = 1.0


@dataclass(frozen=True)
class Limits:
    centre: float
    sigma: float            # xmr: one value; p: sigma for the mean sample size (per-point sigma is used for rules)
    ucl: float
    lcl: float
    baseline: int


@dataclass(frozen=True)
class Episode:
    start: int              # first point of the pattern (1-based)
    first_signal: int       # point where the first rule completed
    last_signal: int
    rules: tuple[str, ...]  # rules that fired in the episode, in RULES order
    side: str               # "above" | "below"
    delta: float            # mean of the episode's signalled points minus the centre
    commits: str            # "<sha before start>..<sha at first signal>" when the series carries shas


@dataclass(frozen=True)
class Result:
    kind: str
    limits: Limits
    z: tuple[float, ...]
    signals: dict[int, tuple[str, ...]]     # point index -> rules that complete there
    episodes: tuple[Episode, ...]
    warnings: tuple[str, ...]
    run_length: int
    rules: tuple[str, ...]


def _mean(xs):
    return sum(xs) / len(xs)


def _lag1(xs) -> float:
    m = _mean(xs)
    den = sum((x - m) ** 2 for x in xs)
    if den == 0 or len(xs) < 3:
        return 0.0
    return sum((xs[i] - m) * (xs[i + 1] - m) for i in range(len(xs) - 1)) / den


def _skew(xs) -> float:
    m, n = _mean(xs), len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / n)
    if sd == 0 or n < 3:
        return 0.0
    return sum(((x - m) / sd) ** 3 for x in xs) / n


def _z(series: Series, base: int) -> tuple[Limits, list[float]]:
    vals = [p.value for p in series.points]
    b = vals[:base]
    if series.kind == "p":
        tot = sum(p.total for p in series.points[:base])
        pbar = sum(p.value * p.total for p in series.points[:base]) / tot
        nbar = tot / base
        sig = math.sqrt(pbar * (1 - pbar) / nbar)
        z = []
        for p in series.points:
            s = math.sqrt(pbar * (1 - pbar) / p.total)
            z.append(0.0 if s == 0 and p.value == pbar else (p.value - pbar) / s if s else math.copysign(math.inf, p.value - pbar))
        return Limits(pbar, sig, min(1.0, pbar + 3 * sig), max(0.0, pbar - 3 * sig), base), z
    centre = _mean(b)
    mrbar = _mean([abs(b[i] - b[i - 1]) for i in range(1, len(b))]) if len(b) > 1 else 0.0
    sig = mrbar / D2
    z = [0.0 if x == centre else (x - centre) / sig if sig else math.copysign(math.inf, x - centre) for x in vals]
    return Limits(centre, sig, centre + XMR_FACTOR * mrbar, centre - XMR_FACTOR * mrbar, base), z


def detect(z: list[float], run_length: int = DEFAULT_RUN, rules=RULES) -> dict[int, tuple[str, list[int]]]:
    """Return {index0: [(rule, start0), ...]} for every point where a rule completes."""
    out: dict[int, list[tuple[str, int]]] = {}

    def hit(i, rule, start):
        out.setdefault(i, []).append((rule, start))

    for i, v in enumerate(z):
        if "beyond-3sigma" in rules and abs(v) > 3:
            hit(i, "beyond-3sigma", i)
        for rule, k, m, lim in (("2-of-3-beyond-2sigma", 2, 3, 2), ("4-of-5-beyond-1sigma", 4, 5, 1)):
            if rule in rules and i >= m - 1:
                w = z[i - m + 1:i + 1]
                for sgn in (1, -1):
                    if sgn * v > lim and sum(1 for x in w if sgn * x > lim) >= k:
                        hit(i, rule, i - m + 1)
        if "run" in rules and i >= run_length - 1:
            w = z[i - run_length + 1:i + 1]
            if all(x > 0 for x in w) or all(x < 0 for x in w):
                hit(i, "run", i - run_length + 1)
    return out


def chart(series: Series, *, baseline: int | None = None, run_length: int = DEFAULT_RUN,
          rules: tuple[str, ...] = RULES) -> Result:
    n = len(series.points)
    if n < 2:
        raise ValueError(t("too_few", n=n))
    base = min(baseline or DEFAULT_BASELINE, n)
    if base < 2:
        raise ValueError(t("too_few", n=base))
    limits, z = _z(series, base)
    raw = detect(z, run_length, rules)

    warnings = []
    bvals = [p.value for p in series.points[:base]]
    if base < MIN_BASELINE:
        warnings.append(t("w_short_baseline", n=base, m=MIN_BASELINE))
    r1 = _lag1(bvals)
    if abs(r1) > AUTOCORR_WARN:
        warnings.append(t("w_autocorr", r=round(r1, 2)))
    g1 = _skew(bvals)
    if series.kind == "xmr" and abs(g1) > SKEW_WARN:
        warnings.append(t("w_skew", g=round(g1, 2)))
    if limits.sigma == 0:
        warnings.append(t("w_zero_sigma"))
    if baseline is None and n > base:
        warnings.append(t("w_default_baseline", n=base))

    # group signalled points into episodes: a new episode starts after a gap longer than run_length
    episodes, cur = [], None
    for i in sorted(raw):
        start = min(s for _, s in raw[i])
        side = "above" if z[i] > 0 else "below"
        if cur and i - cur["last"] <= run_length and side == cur["side"]:
            cur["last"] = i
            cur["rules"].update(r for r, _ in raw[i])
            cur["pts"].append(i)
            cur["start"] = min(cur["start"], start)
        else:
            if cur:
                episodes.append(cur)
            cur = {"start": start, "first": i, "last": i, "side": side, "rules": {r for r, _ in raw[i]}, "pts": [i]}
    if cur:
        episodes.append(cur)

    pts = series.points
    eps = []
    for e in episodes:
        before = pts[e["start"] - 1].sha if e["start"] > 0 else ""
        at = pts[e["first"]].sha
        commits = f"{before[:12]}..{at[:12]}" if before and at else (at[:12] if at else "")
        delta = _mean([pts[i].value for i in e["pts"]]) - limits.centre
        eps.append(Episode(e["start"] + 1, e["first"] + 1, e["last"] + 1, tuple(r for r in RULES if r in e["rules"]),
                           e["side"], delta, commits))
    signals = {i + 1: tuple(r for r in RULES if r in {x for x, _ in v}) for i, v in sorted(raw.items())}
    return Result(series.kind, limits, tuple(z), signals, tuple(eps), tuple(warnings), run_length, tuple(rules))


def to_dict(r: Result) -> dict:
    d = asdict(r)
    d["z"] = [None if math.isinf(x) else round(x, 4) for x in r.z]
    d["signals"] = {str(k): list(v) for k, v in r.signals.items()}
    return d


def false_alarm_rate(series_count: int = 1000, length: int = 50, seed: int = 1931, run_length: int = DEFAULT_RUN,
                     rules: tuple[str, ...] = RULES, baseline: int = DEFAULT_BASELINE) -> float:
    """Share of pure-noise series (iid normal) in which at least one rule fires. Fixed seed: reproducible."""
    import random
    from .model import Point

    rng = random.Random(seed)
    alarms = 0
    for _ in range(series_count):
        pts = tuple(Point(i + 1, rng.gauss(0, 1)) for i in range(length))
        if chart(Series("noise", "value", "xmr", pts), baseline=baseline, run_length=run_length, rules=rules).signals:
            alarms += 1
    return alarms / series_count
