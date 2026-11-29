"""Input for SPC: a time-ordered series. Stdlib only.

Accepted files
--------------
* CSV with a header. Individual values: `value` (or the column named with --metric), optional `timestamp`, `id`, `sha`.
  Proportions (p chart): `failed` and `total` per period instead of `value`.
* JSON: a list of objects with the same keys, or {"points": [...]}.

Rows are kept in file order (sorted by `timestamp` only when every row has one).
"""
from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from pathlib import Path

from .i18n import t


class SPCError(ValueError):
    """Invalid input (reported to the user without a traceback)."""


@dataclass(frozen=True)
class Point:
    index: int           # 1-based position in the series as charted
    value: float         # the charted value (a proportion for p charts)
    total: int = 0       # p chart only: sample size of the period
    label: str = ""      # id or timestamp shown in reports
    sha: str = ""        # commit of the run, when known


@dataclass(frozen=True)
class Series:
    title: str
    metric: str
    kind: str            # "xmr" | "p"
    points: tuple[Point, ...]


def _num(v, where: str, key: str) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise SPCError(t("bad_number", where=where, key=key, v=v))
    if x != x or x in (float("inf"), float("-inf")):
        raise SPCError(t("bad_number", where=where, key=key, v=v))
    return x


def from_rows(rows: list[dict], *, metric: str = "value", title: str = "") -> Series:
    if not rows:
        raise SPCError(t("empty"))
    if all(r.get("timestamp") for r in rows):
        rows = sorted(rows, key=lambda r: str(r["timestamp"]))
    is_p = "failed" in rows[0] and "total" in rows[0] and metric not in rows[0]
    pts = []
    for i, r in enumerate(rows, 1):
        where = f"row {i}"
        label = str(r.get("id") or r.get("timestamp") or i)
        sha = str(r.get("sha") or "")
        if is_p:
            failed, total = _num(r.get("failed"), where, "failed"), _num(r.get("total"), where, "total")
            if total <= 0 or failed < 0 or failed > total:
                raise SPCError(t("bad_proportion", where=where, f=failed, n=total))
            pts.append(Point(i, failed / total, int(total), label, sha))
        else:
            if metric not in r:
                raise SPCError(t("missing_metric", where=where, key=metric))
            pts.append(Point(i, _num(r[metric], where, metric), 0, label, sha))
    return Series(title or metric, metric if not is_p else "failed/total", "p" if is_p else "xmr", tuple(pts))


def load(path: str, *, metric: str = "value") -> Series:
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise SPCError(t("err_no_file", path=path))
    if p.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            raise SPCError(t("err_bad_json", path=path, e=e))
        title = ""
        if isinstance(data, dict):
            title = str(data.get("title", ""))
            data = data.get("points")
        if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
            raise SPCError(t("bad_json_shape"))
        return from_rows(data, metric=metric, title=title or p.stem)
    rows = list(csv.DictReader(io.StringIO(text)))
    return from_rows(rows, metric=metric, title=p.stem)


def aggregate(s: Series, k: int) -> Series:
    """Means of k consecutive points (a larger window for autocorrelated or noisy series). The tail is dropped."""
    if k <= 1:
        return s
    pts = []
    for j in range(len(s.points) // k):
        grp = s.points[j * k:(j + 1) * k]
        if s.kind == "p":
            n = sum(p.total for p in grp)
            v = sum(p.value * p.total for p in grp) / n
        else:
            n, v = 0, sum(p.value for p in grp) / k
        pts.append(Point(j + 1, v, n, f"{grp[0].label}..{grp[-1].label}", grp[-1].sha))
    if len(pts) < 2:
        raise SPCError(t("too_few_after_agg", k=k))
    return Series(s.title, s.metric, s.kind, tuple(pts))
