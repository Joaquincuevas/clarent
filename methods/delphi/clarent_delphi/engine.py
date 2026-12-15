"""Deterministic aggregation for rounds of anonymous Delphi estimates.

Panelists use stable anonymous IDs so the engine can require a rationale in the
round after one of their estimates is an outlier. Quartiles use linear
interpolation at positions ``(n - 1) * p``; see CARD.md for the limitations of
that convention on small panels.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

OUTLIER_IQR_MULTIPLIER = 1.5


class DelphiError(ValueError):
    """Invalid input: the message says what to fix."""


def _number(value: object, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DelphiError(f"{where} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise DelphiError(f"{where} must be finite")
    return number


def _quantile(sorted_values: list[float], probability: float) -> float:
    position = (len(sorted_values) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return sorted_values[lower]
    fraction = position - lower
    return sorted_values[lower] + fraction * (sorted_values[upper] - sorted_values[lower])


def _parse_round(raw: object, round_number: int) -> list[dict]:
    if not isinstance(raw, list) or len(raw) < 2:
        raise DelphiError(f"round {round_number} must contain at least two estimates")
    estimates: list[dict] = []
    ids: set[str] = set()
    for index, item in enumerate(raw, 1):
        where = f"round {round_number} estimate {index}"
        if not isinstance(item, dict):
            raise DelphiError(f"{where} must be an object with id and estimate")
        panelist_id = item.get("id")
        if not isinstance(panelist_id, str) or not panelist_id.strip():
            raise DelphiError(f"{where}: id must be a non-empty anonymous identifier")
        panelist_id = panelist_id.strip()
        if panelist_id in ids:
            raise DelphiError(f"round {round_number}: duplicate panelist id {panelist_id!r}")
        ids.add(panelist_id)
        estimate = _number(item.get("estimate"), f"{where}: estimate")
        rationale = item.get("rationale")
        if rationale is not None:
            if not isinstance(rationale, str):
                raise DelphiError(f"{where}: rationale must be a string")
            rationale = rationale.strip()
            if "\n" in rationale or "\r" in rationale:
                raise DelphiError(f"{where}: rationale must fit on one line")
            rationale = rationale or None
        estimates.append({"id": panelist_id, "estimate": estimate, "rationale": rationale})
    return estimates


def analyze(spec: dict) -> dict:
    """Validate a Delphi specification and aggregate every estimate round."""
    if not isinstance(spec, dict):
        raise DelphiError("the Delphi input must be a JSON object")
    question = spec.get("question")
    if not isinstance(question, str) or not question.strip():
        raise DelphiError("question must be a non-empty string")
    unit = spec.get("unit", "")
    if not isinstance(unit, str) or "\n" in unit or "\r" in unit:
        raise DelphiError("unit must be a one-line string")
    if "convergence_threshold" not in spec:
        raise DelphiError("convergence_threshold is required; there is no default")
    threshold = _number(spec["convergence_threshold"], "convergence_threshold")
    if threshold < 0:
        raise DelphiError("convergence_threshold must be zero or greater")
    raw_rounds = spec.get("rounds")
    if not isinstance(raw_rounds, list) or not raw_rounds:
        raise DelphiError("rounds must be a non-empty list")

    parsed = [_parse_round(raw, number) for number, raw in enumerate(raw_rounds, 1)]
    rounds: list[dict] = []
    previous_width: float | None = None
    converged_round: int | None = None

    for index, estimates in enumerate(parsed):
        values = sorted(item["estimate"] for item in estimates)
        q1 = _quantile(values, 0.25)
        median = _quantile(values, 0.5)
        q3 = _quantile(values, 0.75)
        iqr_width = q3 - q1
        lower_fence = q1 - OUTLIER_IQR_MULTIPLIER * iqr_width
        upper_fence = q3 + OUTLIER_IQR_MULTIPLIER * iqr_width
        is_converged = iqr_width < threshold
        if is_converged and converged_round is None:
            converged_round = index + 1

        outliers = []
        for item in estimates:
            if lower_fence <= item["estimate"] <= upper_fence:
                continue
            outlier = {
                "id": item["id"],
                "estimate": item["estimate"],
                "lower_fence": lower_fence,
                "upper_fence": upper_fence,
                "rationale_required_in_round": index + 2,
            }
            if index + 1 < len(parsed):
                next_by_id = {candidate["id"]: candidate for candidate in parsed[index + 1]}
                follow_up = next_by_id.get(item["id"])
                if follow_up is None:
                    raise DelphiError(
                        f"round {index + 2}: outlier {item['id']!r} from round {index + 1} "
                        "must submit the next-round estimate with a rationale"
                    )
                if not follow_up["rationale"]:
                    raise DelphiError(
                        f"round {index + 2}: outlier {item['id']!r} from round {index + 1} "
                        "requires a one-line rationale"
                    )
                outlier["rationale_status"] = "provided"
                outlier["rationale"] = follow_up["rationale"]
            else:
                outlier["rationale_status"] = "pending"
                outlier["rationale"] = None
            outliers.append(outlier)

        rounds.append(
            {
                "round": index + 1,
                "count": len(values),
                "median": median,
                "iqr": [q1, q3],
                "iqr_width": iqr_width,
                "iqr_change": None if previous_width is None else iqr_width - previous_width,
                "range": [values[0], values[-1]],
                "range_width": values[-1] - values[0],
                "converged": is_converged,
                "outliers": outliers,
            }
        )
        previous_width = iqr_width

    return {
        "question": question.strip(),
        "unit": unit.strip(),
        "convergence_threshold": threshold,
        "converged": converged_round is not None,
        "converged_round": converged_round,
        "rounds": rounds,
    }


def load(path: str | Path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise DelphiError(f"file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise DelphiError(f"{path} is not valid JSON: {exc}") from exc


def _fmt(value: float) -> str:
    return f"{value:.6g}"


def render(result: dict) -> str:
    """Render a compact, deterministic text summary."""
    unit = f" {result['unit']}" if result["unit"] else ""
    lines = [result["question"]]
    for round_result in result["rounds"]:
        q1, q3 = round_result["iqr"]
        low, high = round_result["range"]
        line = (
            f"round {round_result['round']}: median {_fmt(round_result['median'])}{unit}, "
            f"IQR {_fmt(q1)}-{_fmt(q3)} ({_fmt(round_result['iqr_width'])}{unit}), "
            f"range {_fmt(low)}-{_fmt(high)} ({_fmt(round_result['range_width'])}{unit})"
        )
        if round_result["iqr_change"] is not None:
            line += f", IQR change {_fmt(round_result['iqr_change'])}{unit}"
        if round_result["converged"]:
            line += f"  converged (threshold {_fmt(result['convergence_threshold'])}{unit})"
        lines.append(line)
    for round_result in result["rounds"]:
        for outlier in round_result["outliers"]:
            status = (
                f"rationale provided in round {outlier['rationale_required_in_round']}: {outlier['rationale']}"
                if outlier["rationale_status"] == "provided"
                else f"rationale required in round {outlier['rationale_required_in_round']}"
            )
            lines.append(
                f"outlier in round {round_result['round']}: {outlier['id']} = "
                f"{_fmt(outlier['estimate'])}{unit} ({status})"
            )
    if not result["converged"]:
        latest = result["rounds"][-1]["iqr_width"]
        lines.append(
            f"not converged (latest IQR {_fmt(latest)}{unit}; "
            f"threshold {_fmt(result['convergence_threshold'])}{unit})"
        )
    return "\n".join(lines) + "\n"
