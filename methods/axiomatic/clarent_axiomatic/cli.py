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
    """Classify the FR/DP matrix by searching valid row and column permutations."""
    fr_ids = [item["id"] for item in frs]
    dp_ids = [item["id"] for item in dps]
    matrix = [[0 for _ in dp_ids] for _ in fr_ids]
    for cell in cells:
        matrix[fr_ids.index(cell["fr"])][dp_ids.index(cell["dp"])] = 1

    active_cols = [j for j in range(len(dp_ids)) if any(row[j] for row in matrix)]
    row_has_relation = all(any(row) for row in matrix)
    col_has_relation = all(any(matrix[i][j] for i in range(len(fr_ids))) for j in active_cols)

    if row_has_relation and len(active_cols) == len(fr_ids):
        # A diagonal matrix is uncoupled regardless of the labels/order.
        for row_perm in __import__("itertools").permutations(range(len(fr_ids))):
            for col_perm in __import__("itertools").permutations(active_cols):
                if all(matrix[row_perm[i]][col_perm[j]] == (1 if i == j else 0)
                       for i in range(len(fr_ids)) for j in range(len(fr_ids))):
                    return {
                        "classification": "Uncoupled",
                        "order": [dp_ids[j] for j in col_perm],
                        "fr_order": [fr_ids[i] for i in row_perm],
                        "couplings": [],
                        "warning_extra_dps": len(dps) > len(frs),
                    }

    triangular = None
    if row_has_relation and col_has_relation and len(active_cols) == len(fr_ids):
        from itertools import permutations
        for row_perm in permutations(range(len(fr_ids))):
            for col_perm in permutations(active_cols):
                lower = all(
                    not matrix[row_perm[i]][col_perm[j]] or j <= i
                    for i in range(len(fr_ids)) for j in range(len(fr_ids))
                )
                upper = all(
                    not matrix[row_perm[i]][col_perm[j]] or j >= i
                    for i in range(len(fr_ids)) for j in range(len(fr_ids))
                )
                if lower:
                    triangular = ("Decoupled", row_perm, col_perm)
                    break
                if upper:
                    triangular = ("Decoupled", row_perm, tuple(reversed(col_perm)))
                    break
            if triangular:
                break

    couplings = []
    for i, fr_id in enumerate(fr_ids):
        deps = [dp_ids[j] for j, value in enumerate(matrix[i]) if value]
        if len(deps) > 1:
            couplings.append({"fr": fr_id, "dps": deps})

    if triangular:
        kind, row_perm, ordered_cols = triangular
        order = [dp_ids[j] for j in ordered_cols]
        fr_order = [fr_ids[i] for i in row_perm]
    else:
        kind = "Coupled"
        order = []
        fr_order = fr_ids

    return {
        "classification": kind,
        "order": order,
        "fr_order": fr_order,
        "couplings": couplings,
        "warning_extra_dps": len(dps) > len(frs),
        "warning_empty_frs": [fr_ids[i] for i, row in enumerate(matrix) if not any(row)],
        "warning_unused_dps": [dp_ids[j] for j in range(len(dp_ids)) if not any(row[j] for row in matrix)],
    }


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
        names = {x["id"]: x["text"] for x in dps}
        print("Set DP order: " + " -> ".join(f"{x} ({names[x]})" for x in result["order"]))
    for coupling in result["couplings"]:
        print("Coupling to break for an uncoupled design: " + coupling["fr"] + " depends on " + " and ".join(coupling["dps"]))
    if result["warning_extra_dps"]:
        print("Warning: more design parameters than functional requirements")
    for fr in result.get("warning_empty_frs", []):
        print(f"Warning: functional requirement {fr} has no design parameter")
    for dp in result.get("warning_unused_dps", []):
        print(f"Warning: design parameter {dp} is unused")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="clarent-axiomatic")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.metavar = "<command> {check}"
    register(sub)
    args = parser.parse_args(argv)
    return args.func(args)
