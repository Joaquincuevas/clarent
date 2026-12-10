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
import random
from pathlib import Path

MIN_RESOLVED = 20  # refuse a calibration claim below this many resolved predictions
MIN_BIN = 5        # do not compare a bin with fewer cases than this, whatever the total
BINS = ((0.0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0))
BOOTSTRAP_SEED = 42
BOOTSTRAP_RESAMPLES = 1000
CONFIDENCE_LEVEL = 0.95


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
        ident = row.get("id")
        if not isinstance(ident, str) or not ident.strip():
            raise BrierError(f"{path} line {number}: a {row['kind']} record needs a non-blank id")
        row["id"] = ident.strip()
        if row["kind"] == "prediction":
            try:
                row["p"] = _probability(row.get("p"))
            except BrierError as exc:
                raise BrierError(f"{path} line {number}: {exc}") from exc
            if not isinstance(row.get("question"), str) or not row["question"].strip():
                raise BrierError(f"{path} line {number}: a prediction record needs a question")
            row["question"] = row["question"].strip()
        elif row.get("outcome") not in ("yes", "no"):
            raise BrierError(f"{path} line {number}: a resolution record needs outcome 'yes' or 'no'")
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
    ident = prediction_id.strip() if isinstance(prediction_id, str) else ""
    if not ident:
        raise BrierError("id must not be blank")
    if not question or not question.strip():
        raise BrierError("question must not be blank")
    rows = _read(path)
    # Compare the id as it will be stored, so " a" and "a" are the same prediction.
    if any(row.get("id") == ident for row in rows):
        raise BrierError(f"id {ident!r} is already in the ledger; use a new id")
    row = {"kind": "prediction", "id": ident, "p": _probability(p),
           "question": question.strip(), "logged_at": logged_at}
    _append(path, row)
    return row


def resolve(path: Path, prediction_id: str, outcome: str, resolved_at: str) -> dict:
    """Append a resolution for a logged prediction."""
    if outcome not in ("yes", "no"):
        raise BrierError("outcome must be 'yes' or 'no'")
    ident = prediction_id.strip() if isinstance(prediction_id, str) else ""
    rows = _read(path)
    if not any(row.get("kind") == "prediction" and row.get("id") == ident for row in rows):
        raise BrierError(f"no prediction with id {prediction_id!r} in the ledger")
    row = {"kind": "resolution", "id": ident, "outcome": outcome, "resolved_at": resolved_at}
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


def _resample_mean_diff(sample: list[tuple[float, float]]) -> float:
    """Mean of d_i = (p_i - o_i)^2 - (b - o_i)^2, with b the base rate of this sample."""
    n = len(sample)
    base_rate = sum(observed for _, observed in sample) / n
    return sum((p - observed) ** 2 - (base_rate - observed) ** 2 for p, observed in sample) / n


def _bootstrap_diff_ci(pairs: list[tuple[float, float]]) -> tuple[float, float]:
    """Seeded percentile bootstrap CI for the mean per-prediction Brier difference against the base rate.

    pairs are (p, observed). The base rate is recomputed from each resample's outcomes, so the interval
    includes the uncertainty in the base rate itself, not only in the forecasts.
    """
    n = len(pairs)
    rng = random.Random(BOOTSTRAP_SEED)
    means = sorted(_resample_mean_diff(rng.choices(pairs, k=n)) for _ in range(BOOTSTRAP_RESAMPLES))
    alpha = (1.0 - CONFIDENCE_LEVEL) / 2.0
    low_idx = int(alpha * BOOTSTRAP_RESAMPLES)
    high_idx = min(BOOTSTRAP_RESAMPLES - 1, int((1.0 - alpha) * BOOTSTRAP_RESAMPLES))
    return means[low_idx], means[high_idx]


def score(path: Path) -> dict:
    """Brier score, base-rate comparison and a calibration table."""
    items = _resolved(_read(path))
    n = len(items)
    if not n:
        raise BrierError("no resolved predictions yet: log predictions and resolve them first")
    brier = sum((item["p"] - item["observed"]) ** 2 for item in items) / n
    base_rate = sum(item["observed"] for item in items) / n
    base_brier = sum((base_rate - item["observed"]) ** 2 for item in items) / n
    ci_low, ci_high = _bootstrap_diff_ci([(item["p"], item["observed"]) for item in items])
    if ci_high < 0:
        base_rate_verdict = "better than"
    elif ci_low > 0:
        base_rate_verdict = "worse than"
    else:
        base_rate_verdict = "no detectable difference from"
    bins, reliability, resolution = [], 0.0, 0.0
    for low, high in BINS:
        inside = [item for item in items if low <= item["p"] < high or (high == 1.0 and item["p"] == 1.0)]
        said = (sum(item["p"] for item in inside) / len(inside)) if inside else None
        happened = (sum(item["observed"] for item in inside) / len(inside)) if inside else None
        if inside:
            # Murphy decomposition terms; a small bin still counts here, it is only not compared on its own.
            reliability += len(inside) / n * (said - happened) ** 2
            resolution += len(inside) / n * (happened - base_rate) ** 2
        bins.append({
            "low": low,
            "high": high,
            "n": len(inside),
            "said": said,
            "happened": happened,
            "compared": len(inside) >= MIN_BIN,
        })
    uncertainty = base_rate * (1 - base_rate)
    # reliability - resolution + uncertainty is exact when every forecast in a bin is the same (outcomes may mix);
    # the rest comes from the spread of the forecasts within a bin, reported so the three terms can be checked.
    residual = brier - (reliability - resolution + uncertainty)
    return {
        "resolved": n,
        "brier": brier,
        "base_rate": base_rate,
        "base_rate_brier": base_brier,
        "better_than_base_rate": ci_high < 0,
        "base_rate_verdict": base_rate_verdict,
        "base_rate_diff_ci": [ci_low, ci_high],
        "enough_to_conclude": n >= MIN_RESOLVED,
        "min_resolved": MIN_RESOLVED,
        "min_bin": MIN_BIN,
        # Brier = reliability - resolution + uncertainty, by construction over the same bins.
        "murphy": {"reliability": reliability, "resolution": resolution, "uncertainty": uncertainty,
                   "residual": residual},
        "base_rate_in_sample": True,
        "bins": bins,
        "items": items,
    }


def render(result: dict) -> str:
    if not result["enough_to_conclude"]:
        # No verdict below the minimum: a comparison of a handful of predictions reads as a finding.
        return (f"Too few resolved predictions to conclude: {result['resolved']} resolved, "
                f"need >= {result['min_resolved']}.\n")
    verdict = result["base_rate_verdict"]
    murphy = result["murphy"]
    lines = [f"{result['resolved']} resolved. Brier {result['brier']:.2f} "
             f"(base-rate predictor: {result['base_rate_brier']:.2f}): {verdict} always predicting the base rate.",
             "",
             "| bin | n | said | happened |",
             "| --- | --- | --- | --- |"]
    small = 0
    for row in result["bins"]:
        if not row["n"]:
            continue
        if row["compared"]:
            lines.append(f"| {row['low']:.0%}-{row['high']:.0%} | {row['n']} | {row['said']:.0%} | "
                         f"{row['happened']:.0%} |")
        else:
            small += 1
            lines.append(f"| {row['low']:.0%}-{row['high']:.0%} | {row['n']} | - | - |")
    lines += ["",
              f"Murphy decomposition: reliability {murphy['reliability']:.3f}, resolution "
              f"{murphy['resolution']:.3f}, uncertainty {murphy['uncertainty']:.3f}, residual "
              f"{murphy['residual']:.3f} (spread of the forecasts within a bin). "
              "The base-rate predictor uses the in-sample rate, so it is a benchmark on this ledger, not a forecast.",
              f"{result['resolved']} resolved is enough to compare bins against their stated probability."]
    if small:
        lines.append(f"{small} bin(s) have fewer than {result['min_bin']} cases and are shown without a comparison.")
    return "\n".join(lines) + "\n"
