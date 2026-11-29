"""Reference class forecasting engine. Deterministic (the bootstrap uses a fixed seed).

Outside view first (Kahneman & Tversky 1979; Flyvbjerg 2006): pick past work that resembles the new work, take
the distribution of how long it really took, and only then compare your own estimate with it.

Clarent's own choices (none come from the sources):
  * similarity: Jaccard overlap of directories (first DIR_DEPTH segments of each changed file's folder) >= 0.3,
    optional shared label, optional size within one power-of-two band of the target's changed lines;
  * refuse with fewer than MIN_CLASS = 10 similar items;
  * quantiles P50/P80/P90 by linear interpolation, with a 90% bootstrap interval (1000 resamples, seed 0);
  * calibration: coverage (share of real durations at or under P80 / P90) and pinball loss.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .model import Item

DIR_DEPTH = 2
MIN_JACCARD = 0.3
MIN_CLASS = 10
QUANTILES = (0.5, 0.8, 0.9)
BOOT = 1000


def dirs(paths, depth: int = DIR_DEPTH) -> frozenset[str]:
    out = set()
    for p in paths:
        parts = p.strip("/").split("/")[:-1]
        out.add("/".join(parts[:depth]) or ".")
    return frozenset(out)


def jaccard(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b) if a or b else 0.0


def band(lines: int) -> int:
    return int(math.log2(max(0, lines) + 1))


def quantile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    if not s:
        raise ValueError("empty")
    pos = (len(s) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def percentile_of(xs: list[float], x: float) -> float:
    """Share of the class that took at most x (empirical CDF)."""
    return sum(1 for v in xs if v <= x) / len(xs)


@dataclass(frozen=True)
class Target:
    paths: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    size: int = 0


@dataclass(frozen=True)
class Forecast:
    n: int
    members: tuple[tuple[str, float, float], ...]   # (id, similarity, days), most similar first
    quantiles: dict[str, float]                     # "p50" -> days
    intervals: dict[str, tuple[float, float]]       # "p50" -> bootstrap 90% interval
    refused: bool
    inside: float | None = None                     # the user's own estimate (days), if given
    inside_percentile: float | None = None


def reference_class(items: list[Item], target: Target, *, exclude_authors=(), before=None,
                    min_jaccard: float = MIN_JACCARD) -> list[tuple[Item, float]]:
    tdirs = dirs(target.paths) if target.paths else frozenset()
    out = []
    for it in items:
        if before is not None and it.end >= before:
            continue
        if any(it.author == a or (a.endswith("*") and it.author.startswith(a[:-1])) for a in exclude_authors):
            continue
        sim = jaccard(tdirs, dirs(it.paths)) if tdirs else 1.0
        if sim < min_jaccard:
            continue
        if target.labels and not set(target.labels) & set(it.labels):
            continue
        if target.size and abs(band(it.size) - band(target.size)) > 1:
            continue
        out.append((it, sim))
    out.sort(key=lambda x: (-x[1], -x[0].end.timestamp(), x[0].id))
    return out


def forecast(items: list[Item], target: Target, *, inside: float | None = None, exclude_authors=(),
             before=None, min_class: int = MIN_CLASS, seed: int = 0) -> Forecast:
    cls = reference_class(items, target, exclude_authors=exclude_authors, before=before)
    days = [it.days for it, _ in cls]
    members = tuple((it.id, round(s, 3), round(it.days, 2)) for it, s in cls)
    if len(days) < min_class:
        return Forecast(len(days), members, {}, {}, True, inside, None)
    qs = {f"p{int(q * 100)}": quantile(days, q) for q in QUANTILES}
    rng = random.Random(seed)
    boots = {k: [] for k in qs}
    for _ in range(BOOT):
        sample = [rng.choice(days) for _ in days]
        for q in QUANTILES:
            boots[f"p{int(q * 100)}"].append(quantile(sample, q))
    iv = {k: (quantile(v, 0.05), quantile(v, 0.95)) for k, v in boots.items()}
    pct = percentile_of(days, inside) if inside is not None else None
    return Forecast(len(days), members, qs, iv, False, inside, pct)


def pinball(actual: float, pred: float, q: float) -> float:
    return max(q * (actual - pred), (q - 1) * (actual - pred))


@dataclass(frozen=True)
class Backtest:
    tested: int
    refused: int
    coverage: dict[str, float]      # share of actual <= quantile
    pinball: dict[str, float]       # mean pinball loss (days)
    rows: tuple[tuple[str, float, float, float, float], ...]   # id, actual, p50, p80, p90


def backtest(items: list[Item], last: int, *, exclude_authors=(), min_class: int = MIN_CLASS) -> Backtest:
    """Forecast each of the `last` finished items using only items that ended before it started."""
    pool = [i for i in items if not any(i.author == a or (a.endswith("*") and i.author.startswith(a[:-1]))
                                        for a in exclude_authors)]
    tests = sorted(pool, key=lambda i: i.end)[-last:]
    rows, refused = [], 0
    for it in tests:
        f = forecast(items, Target(it.paths, (), it.size), exclude_authors=exclude_authors, before=it.start,
                     min_class=min_class)
        if f.refused:
            refused += 1
            continue
        rows.append((it.id, it.days, f.quantiles["p50"], f.quantiles["p80"], f.quantiles["p90"]))
    cov = {k: (sum(1 for r in rows if r[1] <= r[j]) / len(rows) if rows else 0.0)
           for k, j in (("p50", 2), ("p80", 3), ("p90", 4))}
    pin = {k: (sum(pinball(r[1], r[j], q) for r in rows) / len(rows) if rows else 0.0)
           for k, j, q in (("p50", 2, 0.5), ("p80", 3, 0.8), ("p90", 4, 0.9))}
    return Backtest(len(rows), refused, cov, pin, tuple(rows))
