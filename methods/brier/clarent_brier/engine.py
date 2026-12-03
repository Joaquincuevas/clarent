"""Brier calibration engine: a ledger of yes/no predictions and its score.

The ledger is append-only JSON lines. A prediction is one line with id, p and
question; a resolution is another line with the same id and the outcome. The
score uses the last resolution for an id, so a corrected outcome is a new line
rather than an edit.

Constants that are Clarent's own, not Brier's: the probability bins, the
minimum number of resolved predictions before a calibration claim is allowed,
and the definition of "the base-rate predictor". See CARD.md, Limitations.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

MIN_RESOLVED = 20  # refuse a calibration claim below this many resolved predictions
BINS = ((0.0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0))


class BrierError(ValueError):
    """Invalid input: the message says what to fix."""


def default_ledger() -> Path:
    return Path.cwd() / ".clarent" / "brier" / "log.jsonl"


def _read(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise BrierError(f"{path} line {number} is not valid JSON: {exc}") from exc
        if not isinstance(row, dict) or row.get("kind") not in ("prediction", "resolution"):
            raise BrierError(f"{path} line {number}: expected a prediction or a resolution record")
        rows.append(row)
    return rows


def _append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _probability(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise BrierError("p must be a number between 0 and 1")
    p = float(value)
    if not math.isfinite(p) or not 0.0 < p < 1.0:
        raise BrierError(f"p must be strictly between 0 and 1, got {p:g}")
    return p


def log(path: Path, prediction_id: str, p: float, question: str, logged_at: str) -> dict:
    """Append a prediction. Refuses an id that is already in the ledger."""
    if not prediction_id or not prediction_id.strip():
        raise BrierError("id must not be blank")
    if not question or not question.strip():
        raise BrierError("question must not be blank")
    rows = _read(path)
    if any(row.get("id") == prediction_id for row in rows):
        raise BrierError(f"id {prediction_id!r} is already in the ledger; use a new id")
    row = {"kind": "prediction", "id": prediction_id.strip(), "p": _probability(p),
           "question": question.strip(), "logged_at": logged_at}
    _append(path, row)
    return row


def resolve(path: Path, prediction_id: str, outcome: str, resolved_at: str) -> dict:
    """Append a resolution for a logged prediction."""
    if outcome not in ("yes", "no"):
        raise BrierError("outcome must be 'yes' or 'no'")
    rows = _read(path)
    if not any(row.get("kind") == "prediction" and row.get("id") == prediction_id for row in rows):
        raise BrierError(f"no prediction with id {prediction_id!r} in the ledger")
    row = {"kind": "resolution", "id": prediction_id, "outcome": outcome, "resolved_at": resolved_at}
    _append(path, row)
    return row


def _resolved(rows: list[dict]) -> list[dict]:
    predictions = {row["id"]: row for row in rows if row["kind"] == "prediction"}
    outcomes: dict[str, str] = {}
    for row in rows:
        if row["kind"] == "resolution" and row["id"] in predictions:
            outcomes[row["id"]] = row["outcome"]
    return [{"id": pid, "p": predictions[pid]["p"], "question": predictions[pid]["question"],
             "observed": 1.0 if outcomes[pid] == "yes" else 0.0}
            for pid in predictions if pid in outcomes]


def score(path: Path) -> dict:
    """Brier score, base-rate comparison and a calibration table."""
    items = _resolved(_read(path))
    n = len(items)
    if not n:
        raise BrierError("no resolved predictions yet: log predictions and resolve them first")
    brier = sum((item["p"] - item["observed"]) ** 2 for item in items) / n
    base_rate = sum(item["observed"] for item in items) / n
    base_brier = sum((base_rate - item["observed"]) ** 2 for item in items) / n
    bins = []
    for low, high in BINS:
        inside = [item for item in items if low <= item["p"] < high or (high == 1.0 and item["p"] == 1.0)]
        bins.append({
            "low": low,
            "high": high,
            "n": len(inside),
            "said": (sum(item["p"] for item in inside) / len(inside)) if inside else None,
            "happened": (sum(item["observed"] for item in inside) / len(inside)) if inside else None,
        })
    return {
        "resolved": n,
        "brier": brier,
        "base_rate": base_rate,
        "base_rate_brier": base_brier,
        "better_than_base_rate": brier < base_brier,
        "enough_to_conclude": n >= MIN_RESOLVED,
        "min_resolved": MIN_RESOLVED,
        "bins": bins,
        "items": items,
    }


def render(result: dict) -> str:
    verdict = "better than" if result["better_than_base_rate"] else "no better than"
    lines = [f"{result['resolved']} resolved. Brier {result['brier']:.2f} "
             f"(base-rate predictor: {result['base_rate_brier']:.2f}): {verdict} always predicting the base rate.",
             "",
             "| bin | n | said | happened |",
             "| --- | --- | --- | --- |"]
    for row in result["bins"]:
        if row["n"]:
            lines.append(f"| {row['low']:.0%}-{row['high']:.0%} | {row['n']} | {row['said']:.0%} | "
                         f"{row['happened']:.0%} |")
    lines.append("")
    if result["enough_to_conclude"]:
        lines.append(f"{result['resolved']} resolved is enough to compare bins against their stated probability.")
    else:
        lines.append(f"Too few resolved predictions to conclude: need >= {result['min_resolved']}.")
    return "\n".join(lines) + "\n"
