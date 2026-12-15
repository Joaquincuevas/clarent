"""Deterministic CARVER scoring and top-rank sensitivity analysis."""
from __future__ import annotations

import json
from pathlib import Path

FACTORS = (
    "criticality",
    "accessibility",
    "recuperability",
    "vulnerability",
    "effect",
    "recognizability",
)
FACTOR_LABELS = {factor: factor.title() for factor in FACTORS}
MIN_SCORE = 1
MAX_SCORE = 10
DOMINANT_BAND_MIN = 9


class CarverError(ValueError):
    """Invalid CARVER input with a message suitable for the CLI."""


def _one_line(value: object, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CarverError(f"{where} must be a non-empty string")
    text = value.strip()
    if "\n" in text or "\r" in text:
        raise CarverError(f"{where} must fit on one line")
    return text


def _parse_target(raw: object, index: int) -> dict:
    where = f"target {index}"
    if not isinstance(raw, dict):
        raise CarverError(f"{where} must be an object")
    name = _one_line(raw.get("name"), f"{where}: name")
    raw_factors = raw.get("factors")
    if not isinstance(raw_factors, dict):
        raise CarverError(f"{where} {name!r}: factors must be an object")

    missing = [factor for factor in FACTORS if factor not in raw_factors]
    if missing:
        raise CarverError(f"{where} {name!r}: missing factors: {', '.join(missing)}")
    unknown = sorted(set(raw_factors) - set(FACTORS))
    if unknown:
        raise CarverError(f"{where} {name!r}: unknown factors: {', '.join(unknown)}")

    factors = {}
    for factor in FACTORS:
        rating = raw_factors[factor]
        factor_where = f"{where} {name!r}, {factor}"
        if not isinstance(rating, dict):
            raise CarverError(f"{factor_where} must be an object with score and reason")
        score = rating.get("score")
        if isinstance(score, bool) or not isinstance(score, int):
            raise CarverError(f"{factor_where}: score must be an integer from 1 to 10")
        if not MIN_SCORE <= score <= MAX_SCORE:
            raise CarverError(f"{factor_where}: score must be from 1 to 10")
        reason = _one_line(rating.get("reason"), f"{factor_where}: reason")
        factors[factor] = {"score": score, "reason": reason}
    return {"name": name, "factors": factors}


def parse(spec: object) -> dict:
    """Validate and normalize a CARVER JSON object."""
    if not isinstance(spec, dict):
        raise CarverError("the CARVER input must be a JSON object")
    title = spec.get("title", "CARVER ranking")
    title = _one_line(title, "title")
    raw_targets = spec.get("targets")
    if not isinstance(raw_targets, list) or len(raw_targets) < 2:
        raise CarverError("targets must contain at least two targets")
    targets = [_parse_target(raw, index) for index, raw in enumerate(raw_targets, 1)]
    names = [target["name"] for target in targets]
    if len(set(names)) != len(names):
        duplicate = next(name for name in names if names.count(name) > 1)
        raise CarverError(f"duplicate target name: {duplicate!r}")
    return {"title": title, "targets": targets}


def _name_key(name: str) -> tuple[str, str]:
    return name.casefold(), name


def _leaders(totals: dict[str, int]) -> tuple[str, ...]:
    best = max(totals.values())
    return tuple(sorted((name for name, total in totals.items() if total == best), key=_name_key))


def _dominant_factors(factors: dict[str, dict]) -> list[dict]:
    high = [factor for factor in FACTORS if factors[factor]["score"] >= DOMINANT_BAND_MIN]
    if not high:
        maximum = max(factors[factor]["score"] for factor in FACTORS)
        high = [factor for factor in FACTORS if factors[factor]["score"] == maximum]
    high.sort(key=lambda factor: (-factors[factor]["score"], FACTORS.index(factor)))
    return [
        {
            "factor": factor,
            "label": FACTOR_LABELS[factor],
            "score": factors[factor]["score"],
        }
        for factor in high
    ]


def analyze(spec: object) -> dict:
    """Rank targets and exhaustively test every valid one-point score change."""
    data = parse(spec)
    totals = {
        target["name"]: sum(target["factors"][factor]["score"] for factor in FACTORS)
        for target in data["targets"]
    }
    ordered = sorted(data["targets"], key=lambda target: (-totals[target["name"]], *_name_key(target["name"])))

    rankings = []
    previous_total = None
    previous_rank = 0
    for position, target in enumerate(ordered, 1):
        total = totals[target["name"]]
        rank = previous_rank if total == previous_total else position
        rankings.append(
            {
                "rank": rank,
                "name": target["name"],
                "total": total,
                "dominant_factors": _dominant_factors(target["factors"]),
                "factors": target["factors"],
            }
        )
        previous_total = total
        previous_rank = rank

    ties = []
    for rank in sorted({item["rank"] for item in rankings}):
        group = [item for item in rankings if item["rank"] == rank]
        if len(group) > 1:
            ties.append(
                {
                    "rank": rank,
                    "total": group[0]["total"],
                    "targets": [item["name"] for item in group],
                }
            )

    baseline_top = _leaders(totals)
    changes = []
    for target in data["targets"]:
        name = target["name"]
        for factor in FACTORS:
            score = target["factors"][factor]["score"]
            for delta in (-1, 1):
                changed_score = score + delta
                if not MIN_SCORE <= changed_score <= MAX_SCORE:
                    continue
                changed_totals = dict(totals)
                changed_totals[name] += delta
                changed_top = _leaders(changed_totals)
                if changed_top != baseline_top:
                    changes.append(
                        {
                            "target": name,
                            "factor": factor,
                            "label": FACTOR_LABELS[factor],
                            "from": score,
                            "to": changed_score,
                            "top_rank": list(changed_top),
                        }
                    )

    return {
        "title": data["title"],
        "rankings": rankings,
        "ties": ties,
        "top_rank": list(baseline_top),
        "sensitivity": {
            "stable": not changes,
            "step": 1,
            "changes": changes,
        },
    }


def load(path: str | Path) -> object:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CarverError(f"file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise CarverError(f"{path} is not valid JSON: {exc}") from exc


def render(result: dict) -> str:
    """Render the ranking, ties, and one witness for unstable top ranks."""
    lines = [result["title"]]
    tied_ranks = {tie["rank"] for tie in result["ties"]}
    for item in result["rankings"]:
        rank_marker = f"{item['rank']}=" if item["rank"] in tied_ranks else f"{item['rank']}."
        dominant = ", ".join(
            f"{factor['label']} {factor['score']}" for factor in item["dominant_factors"]
        )
        lines.append(f"{rank_marker} {item['name']}   {item['total']}  ({dominant})")

    for tie in result["ties"]:
        lines.append(
            f"Tie at rank {tie['rank']} with {tie['total']}: {', '.join(tie['targets'])}."
        )

    sensitivity = result["sensitivity"]
    if sensitivity["stable"]:
        lines.append("Top rank is stable to ±1 on any single score.")
    else:
        witness = sensitivity["changes"][0]
        new_top = ", ".join(witness["top_rank"])
        lines.append(
            "Top rank is sensitive to a one-point score change: "
            f"{witness['target']} {witness['label']} {witness['from']}→{witness['to']} "
            f"makes the top rank {new_top}."
        )
    return "\n".join(lines) + "\n"
