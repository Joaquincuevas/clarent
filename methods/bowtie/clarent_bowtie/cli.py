from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _validate(data: dict) -> tuple[list[dict], list[dict], list[dict]]:
    if not isinstance(data, dict):
        raise ValueError("top-level JSON value must be an object")
    if not isinstance(data.get("top_event"), str) or not data["top_event"].strip():
        raise ValueError("top_event must be a non-empty string")
    threats = data.get("threats")
    consequences = data.get("consequences")
    barriers = data.get("barriers")
    if not isinstance(threats, list) or not isinstance(consequences, list) or not isinstance(barriers, list):
        raise ValueError("threats, consequences, and barriers must be lists")
    if not all(isinstance(x, dict) for x in threats + consequences + barriers):
        raise ValueError("threats, consequences, and barriers must contain only objects")

    def validate_nodes(items: list[dict], label: str) -> set[str]:
        ids = set()
        for item in items:
            identifier = item.get("id")
            if not isinstance(identifier, str) or not identifier.strip() or not isinstance(item.get("text"), str) or not item["text"].strip():
                raise ValueError(f"each {label} requires non-empty id and text")
            if identifier in ids:
                raise ValueError(f"duplicate {label} id: {identifier}")
            ids.add(identifier)
        return ids

    threat_ids = validate_nodes(threats, "threat")
    consequence_ids = validate_nodes(consequences, "consequence")
    barrier_ids = set()
    for barrier in barriers:
        identifier = barrier.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("each barrier requires a non-empty id")
        if identifier in barrier_ids:
            raise ValueError(f"duplicate barrier id: {identifier}")
        barrier_ids.add(identifier)
        if not isinstance(barrier.get("owner"), str) or not barrier["owner"].strip():
            raise ValueError(f"barrier {identifier} requires an owner")
        if not isinstance(barrier.get("check"), str) or not barrier["check"].strip():
            raise ValueError(f"barrier {identifier} requires a check")
        side = barrier.get("side")
        if side not in ("preventive", "mitigating"):
            raise ValueError(f"barrier {identifier} side must be preventive or mitigating")
        paths = barrier.get("paths")
        if not isinstance(paths, list) or not paths:
            raise ValueError(f"barrier {identifier} requires a non-empty paths list")
        allowed_ids = threat_ids if side == "preventive" else consequence_ids
        for path in paths:
            if not isinstance(path, str) or path not in allowed_ids:
                raise ValueError(f"unknown {side} path for barrier {identifier}: {path}")
        dependencies = barrier.get("dependencies", [])
        if not isinstance(dependencies, list) or not all(isinstance(x, str) and x.strip() for x in dependencies):
            raise ValueError(f"barrier {identifier} dependencies must be a list of non-empty strings")
    return threats, consequences, barriers


def _check(threats: list[dict], consequences: list[dict], barriers: list[dict]) -> dict:
        threats_out = []
    consequences_out = []
    for threat in threats:
        tied = [b for b in barriers if b["side"] == "preventive" and threat["id"] in b["paths"]]
        if not tied:
            threats_out.append({"id": threat["id"], "text": threat["text"], "count": 0})
        elif len(tied) == 1:
            threats_out.append({"id": threat["id"], "text": threat["text"], "count": 1})
    for consequence in consequences:
        tied = [b for b in barriers if b["side"] == "mitigating" and consequence["id"] in b["paths"]]
        if not tied:
            consequences_out.append({"id": consequence["id"], "text": consequence["text"], "count": 0})
        elif len(tied) == 1:
            consequences_out.append({"id": consequence["id"], "text": consequence["text"], "count": 1})
    shared = []
    for i, left in enumerate(barriers):
        for right in barriers[i + 1:]:
            deps_left = set(left.get("dependencies", []))
            deps_right = set(right.get("dependencies", []))
            common = sorted(deps_left & deps_right)
            if common:
                shared.append({"left": left["id"], "right": right["id"], "dependencies": common})
    return {"threats": threats_out, "consequences": consequences_out, "shared": shared}


def _load(path: str) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"file not found: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("check", help="validate barriers in a bow-tie")
    p.add_argument("path")
    p.set_defaults(func=_check_file)


def _check_file(args) -> int:
    try:
        threats, consequences, barriers = _validate(_load(args.path))
        result = _check(threats, consequences, barriers)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for item in result["threats"]:
        if item["count"] == 0:
            print(f"Unguarded: threat {item['id']} '{item['text']}' has no preventive barrier")
        else:
            print(f"Single barrier: threat {item['id']} '{item['text']} relies only on one barrier")
    for item in result["consequences"]:
        if item["count"] == 0:
            print(f"Unguarded: consequence {item['id']} '{item['text']}' has no mitigating barrier")
        else:
            print(f"Single barrier: consequence {item['id']} '{item['text']} relies only on one barrier")
    for pair in result["shared"]:
        print("Shared dependency: " + pair["left"] + " and " + pair["right"] + " both depend on " + ", ".join(pair["dependencies"]))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="clarent-bowtie")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.metavar = "<command> {check}"
    register(sub)
    args = parser.parse_args(argv)
    return args.func(args)
