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
    needs = data.get("needs")
    requirements = data.get("requirements")
    cells = data.get("cells")
    roof = data.get("roof", [])
    if not isinstance(needs, list) or not needs:
        raise ValueError("needs must be a non-empty list")
    if not isinstance(requirements, list) or not requirements:
        raise ValueError("requirements must be a non-empty list")
    if not isinstance(cells, list):
        raise ValueError("cells must be a list")
    if not isinstance(roof, list):
        raise ValueError("roof must be a list")
    need_ids = set()
    req_ids = set()
    for need in needs:
        if not isinstance(need, dict) or not need.get("id") or not need.get("text"):
            raise ValueError("each need requires id and text")
        if isinstance(need.get("weight"), bool) or not isinstance(need.get("weight"), (int, float)) or not 1 <= need["weight"] <= 5:
            raise ValueError("each need weight must be between 1 and 5")
        need_ids.add(need["id"])
    for req in requirements:
        if not isinstance(req, dict) or not req.get("id") or not req.get("text"):
            raise ValueError("each technical requirement requires id and text")
        req_ids.add(req["id"])
    if len(need_ids) != len(needs) or len(req_ids) != len(requirements):
        raise ValueError("need and requirement ids must be unique")
    seen = set()
    for cell in cells:
        if not isinstance(cell, dict) or not all(k in cell for k in ("need", "requirement", "value", "reason")):
            raise ValueError("each relationship requires need, requirement, value, and reason")
        if cell["value"] not in (9, 3, 1):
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
    return needs, requirements, cells, roof


def _rank(needs: list[dict], requirements: list[dict], cells: list[dict], roof: list[dict]) -> dict:
    weights = {n["id"]: n["weight"] for n in needs}
    scores = {r["id"]: 0 for r in requirements}
    for cell in cells:
        scores[cell["requirement"]] += weights[cell["need"]] * cell["value"]
    total = sum(scores.values()) or 1
    ranking = sorted(({ "id": rid, "text": next(r["text"] for r in requirements if r["id"] == rid), "importance": score, "percent": round(score * 100 / total) } for rid, score in scores.items()), key=lambda x: (-x["importance"], x["id"]))
    unserved = [n["id"] for n in needs if not any(c["need"] == n["id"] and c["value"] for c in cells)]
    empty_reqs = [r["id"] for r in requirements if not any(c["requirement"] == r["id"] and c["value"] for c in cells)]
    top_ids = {r["id"] for r in ranking[:3]}
    negative = []
    for pair in roof:
        if pair.get("left") in top_ids and pair.get("right") in top_ids and pair.get("correlation") == "negative":
            negative.append(pair)
    return {"ranking": ranking, "unserved": unserved, "empty_requirements": empty_reqs, "negative_roof": negative}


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
