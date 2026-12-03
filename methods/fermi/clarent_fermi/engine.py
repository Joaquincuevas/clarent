"""Fermi estimation engine.

A Fermi estimate is a product (or quotient) of bounded factors. Each factor is
estimated as a 90% interval with a reason, the factors are propagated in log
space, and the engine reports the median, the 90% interval of the result and
the share of the spread each factor is responsible for.

Propagation is analytic, not Monte Carlo: [low, high] is read as the factor's
90% interval, so its log is treated as normal with mean (ln low + ln high) / 2
and sigma ln(high / low) / (2 * Z90). One factor then reproduces its own
interval exactly, and the sum of independent log terms is approximately normal,
which gives the median and the interval without a random seed. The choice is
Clarent's, not the source's; see CARD.md, Limitations.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

Z90 = 1.6448536269514722  # two-sided 90% normal quantile
DOMINANT_SHARE = 0.5  # warn above this share of the log variance
_TOKEN = re.compile(r"[*/]|[A-Za-z_][A-Za-z0-9_]*")


class FermiError(ValueError):
    """Invalid input: the message says what to fix."""


def parse_formula(formula: str) -> list[tuple[int, str]]:
    """Return [(sign, factor)] with sign +1 for a product term, -1 for a quotient term."""
    if not isinstance(formula, str) or not formula.strip():
        raise FermiError("formula must be a non-empty string, e.g. 'requests * kb * days'")
    for char in formula:
        if char in "*/" or char.isspace() or (char.isascii() and (char.isalnum() or char == "_")):
            continue
        raise FermiError(f"formula {formula!r} has an unsupported character {char!r}: "
                         "only factor names, '*' and '/' are allowed")
    tokens = _TOKEN.findall(formula)
    if not tokens:
        raise FermiError(f"formula {formula!r} has no factor names")
    terms: list[tuple[int, str]] = []
    expect_name, sign = True, 1
    for token in tokens:
        if token in ("*", "/"):
            if expect_name:
                raise FermiError(f"formula {formula!r} has two operators in a row")
            sign, expect_name = (1 if token == "*" else -1), True
            continue
        if not expect_name:
            raise FermiError(f"formula {formula!r} is missing an operator before {token!r}")
        terms.append((sign, token))
        expect_name = False
    if expect_name:
        raise FermiError(f"formula {formula!r} ends with an operator")
    return terms


def _number(value: object, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise FermiError(f"{where} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise FermiError(f"{where} must be finite")
    return number


def _bounds(name: str, spec: dict) -> tuple[float, float]:
    if not isinstance(spec, dict):
        raise FermiError(f"factor {name!r} must be an object with low, high and reason")
    low = _number(spec.get("low"), f"factor {name!r}: low")
    high = _number(spec.get("high"), f"factor {name!r}: high")
    if low <= 0:
        raise FermiError(f"factor {name!r}: low must be greater than zero for a log-space interval")
    if low >= high:
        raise FermiError(f"factor {name!r}: low ({low:g}) must be below high ({high:g})")
    reason = spec.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        raise FermiError(f"factor {name!r}: a reason (or ref) is required for the interval")
    return low, high


def estimate(spec: dict) -> dict:
    """Validate an estimate specification and return the propagated result."""
    if not isinstance(spec, dict):
        raise FermiError("the estimate must be a JSON object")
    factors = spec.get("factors")
    if not isinstance(factors, dict) or not factors:
        raise FermiError("factors must be a non-empty object of name -> {low, high, reason}")
    terms = parse_formula(spec.get("formula", ""))
    unknown = sorted({name for _, name in terms if name not in factors})
    if unknown:
        raise FermiError(f"formula references unknown factor(s): {', '.join(unknown)}")

    # A factor used more than once is one uncertainty with a net exponent, not several independent ones:
    # a * a doubles its log, a / a cancels it exactly.
    exponents: dict[str, int] = {}
    for sign, name in terms:
        exponents[name] = exponents.get(name, 0) + sign

    rows, log_median, log_var = [], 0.0, 0.0
    for name, exponent in exponents.items():
        low, high = _bounds(name, factors[name])
        mean = (math.log(low) + math.log(high)) / 2
        sigma = math.log(high / low) / (2 * Z90)
        var = (exponent * sigma) ** 2
        log_median += exponent * mean
        log_var += var
        rows.append({"factor": name, "exponent": exponent, "low": low, "high": high, "variance": var,
                     "unit": factors[name].get("unit", ""), "reason": factors[name]["reason"].strip()})
    sigma = math.sqrt(log_var)
    scale = _number(spec.get("scale", 1), "scale")
    if scale <= 0:
        raise FermiError("scale must be greater than zero (it only converts the result for display)")
    for row in rows:
        row["share"] = row["variance"] / log_var if log_var else 0.0
    dominant = max(rows, key=lambda r: r["share"])
    return {
        "id": spec.get("id", ""),
        "question": spec.get("question", ""),
        "formula": spec["formula"],
        "unit": spec.get("unit", ""),
        "scale": scale,
        "median": math.exp(log_median) / scale,
        "interval90": [math.exp(log_median - Z90 * sigma) / scale, math.exp(log_median + Z90 * sigma) / scale],
        "log_sigma": sigma,
        "dominant": {"factor": dominant["factor"], "share": dominant["share"]},
        "warn_dominant": dominant["share"] >= DOMINANT_SHARE,
        "factors": rows,
    }


def load(path: str | Path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FermiError(f"file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise FermiError(f"{path} is not valid JSON: {exc}") from exc


def _fmt(value: float) -> str:
    if value >= 100:
        return f"{value:,.0f}"
    if value >= 10:
        return f"{value:.1f}"
    if value >= 1:
        return f"{value:.2f}"
    return f"{value:.3g}"


def render(result: dict) -> str:
    unit = (" " + result["unit"]) if result["unit"] else ""
    low, high = result["interval90"]
    share = result["dominant"]["share"] * 100
    lines = [
        f"Median {_fmt(result['median'])}{unit}, 90% interval {_fmt(low)}-{_fmt(high)}{unit}. "
        f"Dominant factor: {result['dominant']['factor']} ({share:.0f}% of the variance). Measure that first.",
        "",
        "| factor | low | high | share of spread | reason |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in result["factors"]:
        lines.append(f"| {row['factor']} | {_fmt(row['low'])} | {_fmt(row['high'])} | "
                     f"{row['share'] * 100:.0f}% | {row['reason']} |")
    if result["warn_dominant"]:
        lines += ["", f"Warning: {result['dominant']['factor']} drives {share:.0f}% of the spread. "
                      "Narrow that interval before trusting the result."]
    return "\n".join(lines) + "\n"
