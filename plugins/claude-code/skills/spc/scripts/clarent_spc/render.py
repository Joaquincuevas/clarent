"""Markdown report and an SVG control chart, both stdlib only."""
from __future__ import annotations

import math
from html import escape

from .engine import Result
from .i18n import t
from .model import Series


def _f(x: float, kind: str) -> str:
    if kind == "p":
        return f"{x:.2%}"
    return f"{x:.4g}" if abs(x) < 1e5 else f"{x:.0f}"


def rule_text(rule: str, run_length: int) -> str:
    return t(f"rule_{rule}", n=run_length) if rule == "run" else t(f"rule_{rule}")


def markdown(s: Series, r: Result) -> str:
    L, k = r.limits, r.kind
    out = [f"# {t('h_title', title=s.title)}", "",
           t("chart_p" if k == "p" else "chart_xmr", metric=s.metric) + ".",
           t("limits", c=_f(L.centre, k), s=_f(L.sigma, k), u=_f(L.ucl, k), l=_f(L.lcl, k), b=L.baseline), "",
           f"## {t('h_signals')}", ""]
    if not r.episodes:
        out.append(t("no_signal"))
    for e in r.episodes:
        label = s.points[e.start - 1].label
        rules = "; ".join(rule_text(x, r.run_length) for x in e.rules)
        sign = "+" if e.delta >= 0 else "-"
        out.append("- " + t("episode", side=t(e.side), start=e.start, label=label, first=e.first_signal,
                              rules=rules, delta=sign + _f(abs(e.delta), k)))
        if e.commits:
            out.append("  " + t("commits", c=e.commits))
    if r.episodes:
        out += ["", "_" + t("not_probability") + "_"]
    if r.warnings:
        out += ["", f"## {t('h_warn')}", ""] + [f"- ⚠ {w}" for w in r.warnings]
    out += ["", f"## {t('h_points')}", "",
            f"| {t('col_point')} | {t('col_label')} | {t('col_value')} | {t('col_z')} | {t('col_rules')} |",
            "|--:|---|--:|--:|---|"]
    for p, z in zip(s.points, r.z):
        rules = ", ".join(r.signals.get(p.index, ()))
        zs = "∞" if math.isinf(z) else f"{z:+.2f}"
        out.append(f"| {p.index} | {escape(p.label)} | {_f(p.value, k)} | {zs} | {rules} |")
    return "\n".join(out) + "\n"


def svg(s: Series, r: Result, width: int = 760, height: int = 300) -> str:
    """Line chart with centre, ±1/2/3 sigma bands and signalled points in red. Colours work on light and dark."""
    vals = [p.value for p in s.points]
    L = r.limits
    lo = min(vals + [L.lcl]); hi = max(vals + [L.ucl])
    if hi == lo:
        hi, lo = hi + 1, lo - 1
    pad = 40
    n = len(vals)
    X = lambda i: pad + (width - 2 * pad) * (i / max(1, n - 1))  # noqa: E731
    Y = lambda v: height - pad - (height - 2 * pad) * ((v - lo) / (hi - lo))  # noqa: E731
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
             f'font-family="sans-serif" font-size="11">',
             f'<title>{escape(s.title)}</title>', f'<rect width="{width}" height="{height}" fill="#ffffff"/>']
    for v, dash, name in ((L.ucl, "6 3", "UCL"), (L.centre, "", "CL"), (L.lcl, "6 3", "LCL")):
        parts.append(f'<line x1="{pad}" x2="{width - pad}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#666" '
                     f'stroke-dasharray="{dash}"/><text x="{width - pad + 4}" y="{Y(v) + 4:.1f}" fill="#333">{name}</text>')
    parts.append(f'<line x1="{X(L.baseline - 1):.1f}" x2="{X(L.baseline - 1):.1f}" y1="{pad}" y2="{height - pad}" '
                 f'stroke="#aaa" stroke-dasharray="2 3"/>')
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
    parts.append(f'<polyline points="{pts}" fill="none" stroke="#2563eb" stroke-width="1.5"/>')
    for i, v in enumerate(vals):
        bad = (i + 1) in r.signals
        parts.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="{3.5 if bad else 2.5}" fill="{"#dc2626" if bad else "#2563eb"}">'
                     f'<title>{escape(s.points[i].label)}: {v:.4g}</title></circle>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
