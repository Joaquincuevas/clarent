"""KT input: a table of CI runs (CSV or JSON), one row per run or job, one outcome column and categorical
dimensions (os, python, shard, runner_image, ...). Optional: a time column and a list of changes (commits,
image bumps, config edits) with the moment each one landed.

Values are compared as strings; an empty cell is "missing" and that row is left out of that dimension only.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
from dataclasses import dataclass
from pathlib import Path

from .i18n import t

FAILED = {"1", "true", "yes", "y", "fail", "failed", "failure", "error", "red", "sí", "si", "falló", "fallo"}
PASSED = {"0", "false", "no", "n", "pass", "passed", "success", "ok", "green", "éxito", "exito", "pasó"}
WHEN_NAMES = {"date", "day", "hour", "weekday", "week", "month", "run", "run_number", "run_id", "sha", "commit",
              "time", "timestamp", "started", "corrida", "fecha", "hora", "dia"}


class KTError(ValueError):
    """Invalid KT input; the CLI turns it into exit code 2."""


@dataclass(frozen=True)
class Change:
    id: str
    at: dt.datetime
    text: str
    ref: str


@dataclass(frozen=True)
class Table:
    name: str
    outcome: str
    failed: tuple[bool, ...]
    values: dict[str, tuple[str, ...]]   # dimension -> one value per row ("" = missing)
    times: tuple[dt.datetime | None, ...] | None
    time_col: str | None
    where: tuple[str, ...]
    when: tuple[str, ...]
    skipped: tuple[tuple[str, str], ...]  # (column, reason)

    @property
    def dims(self) -> tuple[str, ...]:
        return self.where + self.when

    @property
    def n(self) -> int:
        return len(self.failed)


def parse_time(v: object, where: str) -> dt.datetime:
    s = str(v).strip()
    try:
        d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        raise KTError(t("bad_time", where=where, v=s))
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def _cell(v: object) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v).strip()


def _outcome(v: object, where: str) -> bool:
    s = _cell(v).lower()
    if s in FAILED:
        return True
    if s in PASSED:
        return False
    raise KTError(t("bad_outcome", where=where, v=_cell(v), ok=", ".join(sorted(FAILED)), no=", ".join(sorted(PASSED))))


def read_rows(path: str) -> list[dict]:
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise KTError(t("err_no_file", path=path))
    if p.suffix.lower() == ".json" or text.lstrip()[:1] in "[{":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            raise KTError(t("err_bad_json", path=path, e=e))
        if isinstance(data, dict):
            data = data.get("runs")
        if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
            raise KTError(t("bad_json_shape"))
        return data
    return list(csv.DictReader(text.splitlines()))


def _names(text: str | None) -> tuple[str, ...] | None:
    if text is None:
        return None
    return tuple(x.strip() for x in text.split(",") if x.strip())


def from_rows(rows: list[dict], *, outcome: str, time_col: str | None = None, dims: str | None = None,
              when: str | None = None, name: str = "runs") -> Table:
    if not rows:
        raise KTError(t("empty"))
    cols: list[str] = []
    for r in rows:
        cols += [c for c in r if c not in cols]
    if outcome not in cols:
        raise KTError(t("missing_outcome", key=outcome, cols=", ".join(cols)))
    if time_col and time_col not in cols:
        raise KTError(t("missing_col", key=time_col))
    failed = tuple(_outcome(r.get(outcome), f"row {i + 1}") for i, r in enumerate(rows))
    times = None
    if time_col:
        times = tuple(parse_time(r[time_col], f"row {i + 1}") if _cell(r.get(time_col)) else None
                      for i, r in enumerate(rows))
    chosen = _names(dims)
    skipped: list[tuple[str, str]] = []
    if chosen is not None:
        for c in chosen:
            if c not in cols:
                raise KTError(t("missing_col", key=c))
    else:
        chosen = tuple(c for c in cols if c not in (outcome, time_col))
    values: dict[str, tuple[str, ...]] = {}
    for c in chosen:
        vs = tuple(_cell(r.get(c)) for r in rows)
        present = [v for v in vs if v]
        distinct = len(set(present))
        if dims is None and distinct == len(present) and len(present) > 1:
            skipped.append((c, "unique"))
        elif distinct < 2:
            skipped.append((c, "constant"))
        else:
            values[c] = vs
    when_set = set(_names(when) or ()) if when is not None else WHEN_NAMES
    if when is not None:
        for c in when_set:
            if c not in cols:
                raise KTError(t("missing_col", key=c))
    if not values:
        raise KTError(t("no_dims"))
    return Table(name=name, outcome=outcome, failed=failed, values=values, times=times, time_col=time_col,
                 where=tuple(c for c in values if c not in when_set),
                 when=tuple(c for c in values if c in when_set), skipped=tuple(skipped))


def load(path: str, **kw) -> Table:
    return from_rows(read_rows(path), name=Path(path).name, **kw)


def load_changes(path: str) -> tuple[Change, ...]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise KTError(t("err_no_file", path=path))
    except json.JSONDecodeError as e:
        raise KTError(t("err_bad_json", path=path, e=e))
    if isinstance(data, dict):
        data = data.get("changes")
    if not isinstance(data, list):
        raise KTError(t("bad_changes_shape"))
    out = []
    for i, c in enumerate(data):
        where = f"changes[{i}]"
        if not isinstance(c, dict) or not c.get("id") or not c.get("at"):
            raise KTError(t("bad_change", where=where))
        out.append(Change(str(c["id"]), parse_time(c["at"], where), str(c.get("text", "")), str(c.get("ref", ""))))
    return tuple(sorted(out, key=lambda c: c.at))
