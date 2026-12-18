from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _load(path: str) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"file not found: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}")
    if not isinstance(data, dict):
        raise ValueError("top-level JSON value must be an object")
    return data


def _validate(data: dict) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    if not isinstance(data, dict):
        raise ValueError("top-level JSON value must be an object")
    needs, requirements, cells, roof = data.get("needs"), data.get("requirements"), data.get("cells"), data.get("roof", [])
    if not isinstance(needs, list) or not needs:
        raise ValueError("needs must be a non-empty list")
    if not isinstance(requirements, list) or not requirements:
        raise ValueError("requirements must be a non-empty list")
    if not isinstance(cells, list) or not isinstance(roof, list):
        raise ValueError("cells and roof must be lists")

    need_ids: set[str] = set()
    req_ids: set[str] = set()
    for need in needs:
        if not isinstance(need, dict) or not isinstance(need.get("id"), str) or not need["id"].strip() or not isinstance(need.get("text"), str) or not need["text"].strip():
            raise ValueError("each need requires non-empty id and text")
        weight = need.get("weight")
        if isinstance(weight, bool) or not isinstance(weight, (int, float)) or not 1 <= weight <= 5:
            raise ValueError("each need weight must be between 1 and 5")
        if need["id"] in need_ids:
            raise ValueError(f"duplicate need id: {need['id']}")
        need_ids.add(need["id"])
    for req in requirements:
        if not isinstance(req, dict) or not isinstance(req.get("id"), str) or not req["id"].strip() or not isinstance(req.get("text"), str) or not req["text"].strip():
            raise ValueError("each technical requirement requires non-empty id and text")
        if req["id"] in req_ids:
            raise ValueError(f"duplicate requirement id: {req['id']}")
        req_ids.add(req["id"])

    seen = set()
    for cell in cells:
        if not isinstance(cell, dict) or not all(k in cell for k in ("need", "requirement", "value", "reason")):
            raise ValueError("each relationship requires need, requirement, value, and reason")
        if not isinstance(cell["need"], str) or not isinstance(cell["requirement"], str):
            raise ValueError("relationship need and requirement IDs must be strings")
        value = cell["value"]
        if isinstance(value, bool) or value not in (9, 3, 1):
            raise ValueError("relationship value must be 9, 3, or 1")
        if not isinstance(cell["reason"], str) or not cell["reason"].strip():
            raise ValueError("each relationship must have a reason")
        if cell["need"] not in need_ids:
            raise ValueError(f"unknown need: {cell['need']}")
        if cell["requirement"] not in req_ids:
            raise ValueError(f"unknown requirement: {cell['requirement']}")
        key = (cell["need"], cell["requirement"])
        if key in seen:
            raise ValueError(f"duplicate relationship: {key}")
        seen.add(key)

    allowed = {"strong_positive", "positive", "negative", "strong_negative", "++", "+", "-", "--"}
    for pair in roof:
        if not isinstance(pair, dict) or not all(k in pair for k in ("left", "right", "correlation")):
            raise ValueError("each roof correlation requires left, right, and correlation")
        if not isinstance(pair["left"], str) or not isinstance(pair["right"], str) or pair["left"] not in req_ids or pair["right"] not in req_ids:
            raise ValueError("roof correlation references an unknown technical requirement")
        if pair["left"] == pair["right"]:
            raise ValueError("roof correlation must reference two different requirements")
        if pair["correlation"] not in allowed:
            raise ValueError("invalid roof correlation")
    return needs, requirements, cells, roof


def _rank(needs: list[dict], requirements: list[dict], cells: list[dict], roof: list[dict]) -> dict:
    weights = {n["id"]: n["weight"] for n in needs}
    scores = {r["id"]: 0 for r in requirements}
    for cell in cells:
        scores[cell["requirement"]] += weights[cell["need"]] * cell["value"]
    total = sum(scores.values())
    relative = {rid: (score / total * 100 if total else 0.0) for rid, score in scores.items()}
    texts = {r["id"]: r["text"] for r in requirements}
    ranking = sorted(
        ({"id": rid, "text": texts[rid], "importance": score,
          "absolute_importance": score, "relative_importance": round(relative[rid], 2),
          "percent": round(relative[rid], 2)} for rid, score in scores.items()),
        key=lambda item: (-item["importance"], item["id"]),
    )
    unserved = [n["id"] for n in needs if not any(c["need"] == n["id"] for c in cells)]
    empty_reqs = [r["id"] for r in requirements if scores[r["id"]] == 0]
    top_ids = {item["id"] for item in ranking[:3]}
    negative = [pair for pair in roof if pair["left"] in top_ids and pair["right"] in top_ids
                and pair["correlation"] in ("negative", "strong_negative", "-", "--")]
    return {"ranking": ranking, "absolute_importance": scores,
            "relative_importance": {rid: round(value, 2) for rid, value in relative.items()},
            "unserved": unserved, "empty_requirements": empty_reqs, "negative_roof": negative}


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("rank", help="rank technical requirements")
    p.add_argument("path")
    p.set_defaults(func=_rank_file)


def _rank_file(args) -> int:
    try:
        needs, requirements, cells, roof = _validate(_load(args.path))
        result = _rank(needs, requirements, cells, roof)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for index, item in enumerate(result["ranking"], 1):
        print(f"{index}. {item['id']} '{item['text']}' importance {item['importance']} ({item['percent']}%)")
    for need in result["unserved"]:
        print(f"Unserved need: {need}")
    for req in result["empty_requirements"]:
        print(f"Requirement with no need: {req}")
    for pair in result["negative_roof"]:
        print(f"Negative roof: {pair['left']} / {pair['right']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="clarent-qfd")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.metavar = "<command> {rank}"
    register(sub)
    args = parser.parse_args(argv)
    return args.func(args)
