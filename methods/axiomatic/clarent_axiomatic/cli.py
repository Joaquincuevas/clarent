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


def _validate(data: dict) -> tuple[list[dict], list[dict], list[dict]]:
    frs = data.get("frs")
    dps = data.get("dps")
    cells = data.get("cells")
    if not isinstance(frs, list) or not frs or not all(isinstance(x, dict) and x.get("id") and x.get("text") for x in frs):
        raise ValueError("frs must be a non-empty list of objects with id and text")
    if not isinstance(dps, list) or not dps or not all(isinstance(x, dict) and x.get("id") and x.get("text") for x in dps):
        raise ValueError("dps must be a non-empty list of objects with id and text")
    if not isinstance(cells, list):
        raise ValueError("cells must be a list")
    fr_ids = {x["id"] for x in frs}
    dp_ids = {x["id"] for x in dps}
    if len(fr_ids) != len(frs) or len(dp_ids) != len(dps):
        raise ValueError("FR and DP ids must be unique")
    if len(frs) > len(dps):
        raise ValueError("more functional requirements than design parameters")
    seen = set()
    clean = []
    for cell in cells:
        if not isinstance(cell, dict) or not all(k in cell for k in ("fr", "dp", "reason")):
            raise ValueError("each cell requires fr, dp, and reason")
        if not isinstance(cell["reason"], str) or not cell["reason"].strip():
            raise ValueError("each matrix cell must have a non-empty reason")
        if cell["fr"] not in fr_ids:
            raise ValueError(f"unknown FR: {cell['fr']}")
        if cell["dp"] not in dp_ids:
            raise ValueError(f"unknown DP: {cell['dp']}")
        key = (cell["fr"], cell["dp"])
        if key in seen:
            raise ValueError(f"duplicate matrix cell: {cell['fr']} / {cell['dp']}")
        seen.add(key)
        clean.append(cell)
    if len(frs) < len(dps):
        # The extra parameters are reported as an informational warning by check().
        pass
    return frs, dps, clean


def _check(frs: list[dict], dps: list[dict], cells: list[dict]) -> dict:
    fr_ids = [x["id"] for x in frs]
    dp_ids = [x["id"] for x in dps]
    by_dp = {fr: set() for fr in fr_ids}
    for cell in cells:
        by_dp[cell["fr"]].add(cell["dp"])

    indegree = {fr: len(by_dp[fr]) for fr in fr_ids}
    remaining = set(fr_ids)
    order = []
    while remaining:
        ready = sorted(fr for fr in remaining if indegree[fr] <= 1)
        if not ready:
            break
        for fr in ready:
            remaining.remove(fr)
            order.append(fr)
        indegree = {fr: indegree[fr] for fr in remaining}

    couplings = []
    for fr in fr_ids:
        deps = sorted(by_dp[fr])
        if len(deps) > 1:
            couplings.append({"fr": fr, "dps": deps})

    if len(couplings) == 0:
        kind = "Uncoupled"
    elif len(order) == len(fr_ids) or not couplings:
        kind = "Decoupled"
    else:
        kind = "Coupled"

    return {"classification": kind, "order": order, "couplings": couplings,
            "warning_extra_dps": len(dps) > len(frs)}


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("check", help="validate and classify a design matrix")
    p.add_argument("path")
    p.set_defaults(func=_check_file)


def _check_file(args) -> int:
    try:
        data = _load(args.path)
        frs, dps, cells = _validate(data)
        result = _check(frs, dps, cells)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    kind = result["classification"]
    print(f"{kind}: " + ("matrix is triangular" if kind == "Decoupled" else "independence classification complete"))
    if result["order"]:
        names = {x["id"]: x["text"] for x in frs}
        print("Set order: " + " -> ".join(f"{x} ({names[x]})" for x in result["order"]))
    for coupling in result["couplings"]:
        print("Coupling to break for an uncoupled design: " + coupling["fr"] + " depends on " + " and ".join(coupling["dps"]))
    if result["warning_extra_dps"]:
        print("Warning: more design parameters than functional requirements")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="clarent-axiomatic")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.metavar = "<command> {check}"
    register(sub)
    args = parser.parse_args(argv)
    return args.func(args)
