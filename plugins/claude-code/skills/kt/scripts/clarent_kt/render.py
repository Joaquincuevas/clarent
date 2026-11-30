"""Markdown report: the IS / IS NOT specification, distinctions, changes, warnings and the checklist."""
from __future__ import annotations

import math

from .engine import Comparison, Result
from .i18n import t


def pct(f: int, n: int) -> str:
    return f"{100 * f / n:.1f}%" if n else "-"


def fmt_p(p: float | None) -> str:
    if p is None:
        return "-"
    return "<0.0001" if p < 1e-4 else f"{p:.4g}"


def fmt_rr(c: Comparison) -> str:
    rr = c.rr
    if rr is None:
        return "-"
    return "inf" if math.isinf(rr) else f"{rr:.2f}"


def clauses(r: Result) -> str:
    if r.joint is None:
        return ""
    parts = []
    for dim, vals in r.joint.clauses:
        parts.append(f"`{dim}={vals[0]}`" if len(vals) == 1 else f"`{dim}` ∈ {{{', '.join(vals)}}}")
    return " ∧ ".join(parts)


def _vals(cs) -> str:
    return "; ".join(f"`{c.dim}={c.value}` ({c.f_is}/{c.n_is})" for c in cs)


def markdown(r: Result) -> str:
    out = [f"# {t('title', outcome=r.outcome, name=r.name)}", "",
           t("intro", n=r.n, f=r.failures, outcome=r.outcome, rate=pct(r.failures, r.n), alpha=r.alpha, m=r.min_n), ""]
    j = r.joint
    out += [t("spec", f_is=j.f_is, n_is=j.n_is, clauses=clauses(r), f_not=j.f_not, n_not=j.n_not) if j
            else t("spec_none"), ""]
    rows = []
    for side in ("where", "when"):
        dist = [c for c in r.distinctions if c.side == side]
        spared = [c for c in r.spared if c.side == side]
        plain = r.plain_dims(side)
        is_ = [_vals(dist)] if dist else ([t("none")] if (r.where if side == "where" else r.when) else [])
        not_ = ([_vals(spared)] if spared else []) + ([t("not_specific", dims=", ".join(plain))] if plain else [])
        if side == "when":
            if r.first_failure:
                is_ = [t("first_fail", x=r.first_failure), t("last_fail", x=r.last_failure)] + (is_ if dist else [])
            if r.last_pass_before:
                not_ = [t("last_pass", x=r.last_pass_before)] + not_
        rows.append((t(side), "<br>".join(is_) or "-", "<br>".join(not_) or "-"))
    mag_is = [t("mag_is", f=r.failures, rate=pct(r.failures, r.n))]
    if r.trend:
        mag_is.append(t("trend", a=r.trend[0], b=r.trend[1], c=r.trend[2], d=r.trend[3]))
    mag_not = t("mag_not", f=j.f_not, n=j.n_not, rate=pct(j.f_not, j.n_not)) if j else "-"
    out += [f"| | {t('col_is')} | {t('col_not')} |", "|---|---|---|",
            f"| {t('what')} | {t('what_is', outcome=r.outcome, f=r.failures, n=r.n)} | {t('what_not', k=r.n - r.failures)} |"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    out += [f"| {t('magnitude')} | {'<br>'.join(mag_is)} | {mag_not} |", ""]

    def table(cs):
        lines = [t("dist_head"), "|---|---|--:|--:|--:|--:|--:|---|"]
        for c in cs:
            lines.append(f"| {c.dim} | {c.value} | {c.f_is}/{c.n_is} ({pct(c.f_is, c.n_is)}) | "
                         f"{c.f_not}/{c.n_not} ({pct(c.f_not, c.n_not)}) | {fmt_rr(c)} | {fmt_p(c.p)} | "
                         f"{fmt_p(c.p_adj)} | {c.first_seen or '-'} |")
        return lines

    if r.distinctions:
        out += [f"## {t('h_dist')}", ""] + table(r.distinctions) + ["", t("dist_note"), ""]
    if r.spared:
        out += [f"## {t('h_spared')}", ""] + table(r.spared) + [""]
    out += [f"## {t('h_changes')}", ""]
    if r.changes_given and r.first_failure:
        key = "window" if r.last_pass_before else "window_open"
        out += [t(key, a=r.last_pass_before, b=r.first_failure, k=len(r.window_changes), n=r.changes_given), ""]
        out += [f"- `{c.id}` {c.at.isoformat().replace('+00:00', 'Z')}: {c.text}" + (f" ({c.ref})" if c.ref else "")
                for c in r.window_changes]
    out += [f"- {t('new_value', dim=c.dim, value=c.value, at=c.first_seen)}" for c in r.new_values]
    if not r.window_changes and not r.new_values:
        out.append(t("no_changes"))
    out.append("")
    if r.refused:
        ex = ", ".join(f"`{c.dim}={c.value}` (n={c.n_is})" for c in r.refused[:3])
        out += [f"## {t('h_refused')}", "", t("refused", n=len(r.refused), m=r.min_n, ex=ex), ""]
    if r.warnings:
        out += [f"## {t('h_warn')}", ""] + [f"- {w}" for w in r.warnings] + [""]
    out += [f"## {t('h_check')}", "",
            f"- [ ] {t('c1', clauses=clauses(r) or t('none'))}",
            f"- [ ] {t('c2')}",
            f"- [ ] {t('c3', x=r.first_failure) if r.first_failure else t('c3b')}",
            f"- [ ] {t('c4', f=r.failures, n=r.n)}",
            f"- [ ] {t('c5')}", "", t("c_end"), ""]
    return "\n".join(out)
