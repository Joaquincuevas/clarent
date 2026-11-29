"""Messages in English (default) and Spanish. Language: --lang, or CLARENT_LANG, or 'en'."""
from __future__ import annotations

import os

_LANG = os.environ.get("CLARENT_LANG", "en")

M: dict[str, dict[str, str]] = {
    "en": {
        "empty": "the series is empty",
        "bad_number": "{where}: '{key}' is not a finite number ({v!r})",
        "bad_proportion": "{where}: need 0 <= failed <= total and total > 0 (got failed={f}, total={n})",
        "missing_metric": "{where}: no column '{key}' (choose one with --metric)",
        "bad_json_shape": "JSON must be a list of objects or {\"points\": [...]}",
        "err_no_file": "no such file: {path}", "err_bad_json": "invalid JSON in {path}: {e}",
        "too_few": "need at least 2 points (got {n})",
        "too_few_after_agg": "fewer than 2 points remain after averaging every {k}",
        "bad_rules": "unknown rule(s): {r}; use any of {allowed}",
        "gh_failed": "`gh run list` failed: {e}",
        "w_short_baseline": "Baseline has {n} points (< {m}): the limits are unstable; treat signals as provisional.",
        "w_autocorr": ("Lag-1 autocorrelation of the baseline is {r}: consecutive points are not independent, "
                       "which inflates false alarms. Try a larger window (--window 5)."),
        "w_skew": ("Baseline skewness is {g}: the data are far from normal (common for durations), so the "
                   "1- and 2-sigma rules alarm more often. Try a larger window (--window 5)."),
        "w_zero_sigma": "The baseline has no variation: any different value is flagged.",
        "w_default_baseline": "Limits come from the first {n} points (default). Set --baseline to the stable period you trust.",
        "rule_beyond-3sigma": "1 point beyond 3 sigma",
        "rule_2-of-3-beyond-2sigma": "2 of 3 consecutive points beyond 2 sigma on the same side",
        "rule_4-of-5-beyond-1sigma": "4 of 5 consecutive points beyond 1 sigma on the same side",
        "rule_run": "{n} consecutive points on the same side of the centre line",
        "h_title": "SPC: {title}", "h_chart": "Chart", "h_signals": "Signals", "h_warn": "Warnings", "h_points": "Points",
        "chart_xmr": "XmR (individuals) chart of `{metric}`", "chart_p": "p chart of the proportion `{metric}`",
        "limits": "centre {c} · sigma {s} · UCL {u} · LCL {l} · baseline: points 1-{b}",
        "no_signal": "No signal: every point is explained by common-cause variation under the rules used.",
        "episode": "**{side}** from point {start} ({label}); first rule completed at point {first}: {rules}. Shift {delta} vs the centre.",
        "commits": "Candidate commits: `{c}` (`git log {c}`).",
        "above": "Above", "below": "Below",
        "not_probability": "A signal says the process changed, not why: look at what changed between those points.",
        "col_point": "point", "col_label": "label", "col_value": "value", "col_z": "z", "col_rules": "rules",
        "svg_written": "chart written to {path}", "report_written": "report written to {path}",
        "fa_line": "false-alarm rate: {rate:.1%} of {n} pure-noise series of {length} points (seed {seed}) raised at least one signal",
    },
    "es": {
        "empty": "la serie está vacía",
        "bad_number": "{where}: '{key}' no es un número finito ({v!r})",
        "bad_proportion": "{where}: se necesita 0 <= failed <= total y total > 0 (llegó failed={f}, total={n})",
        "missing_metric": "{where}: no hay columna '{key}' (elige una con --metric)",
        "bad_json_shape": "el JSON debe ser una lista de objetos o {\"points\": [...]}",
        "err_no_file": "no existe el archivo: {path}", "err_bad_json": "JSON inválido en {path}: {e}",
        "too_few": "se necesitan al menos 2 puntos (hay {n})",
        "too_few_after_agg": "quedan menos de 2 puntos al promediar cada {k}",
        "bad_rules": "regla(s) desconocida(s): {r}; usa alguna de {allowed}",
        "gh_failed": "`gh run list` falló: {e}",
        "w_short_baseline": "La línea base tiene {n} puntos (< {m}): los límites son inestables; toma las señales como provisorias.",
        "w_autocorr": ("La autocorrelación de orden 1 de la línea base es {r}: los puntos consecutivos no son independientes "
                       "y eso infla las falsas alarmas. Prueba una ventana mayor (--window 5)."),
        "w_skew": ("La asimetría de la línea base es {g}: los datos están lejos de la normal (típico en duraciones) y las "
                   "reglas de 1 y 2 sigma alarman más. Prueba una ventana mayor (--window 5)."),
        "w_zero_sigma": "La línea base no tiene variación: cualquier valor distinto se marca.",
        "w_default_baseline": "Los límites salen de los primeros {n} puntos (por defecto). Usa --baseline con el periodo estable en que confías.",
        "rule_beyond-3sigma": "1 punto más allá de 3 sigma",
        "rule_2-of-3-beyond-2sigma": "2 de 3 puntos seguidos más allá de 2 sigma del mismo lado",
        "rule_4-of-5-beyond-1sigma": "4 de 5 puntos seguidos más allá de 1 sigma del mismo lado",
        "rule_run": "{n} puntos seguidos del mismo lado de la línea central",
        "h_title": "SPC: {title}", "h_chart": "Carta", "h_signals": "Señales", "h_warn": "Advertencias", "h_points": "Puntos",
        "chart_xmr": "Carta XmR (individuales) de `{metric}`", "chart_p": "Carta p de la proporción `{metric}`",
        "limits": "centro {c} · sigma {s} · LCS {u} · LCI {l} · línea base: puntos 1-{b}",
        "no_signal": "Sin señal: todos los puntos se explican por variación de causa común con las reglas usadas.",
        "episode": "**{side}** desde el punto {start} ({label}); la primera regla se completó en el punto {first}: {rules}. Desplazamiento {delta} respecto del centro.",
        "commits": "Commits candidatos: `{c}` (`git log {c}`).",
        "above": "Sobre", "below": "Bajo",
        "not_probability": "Una señal dice que el proceso cambió, no por qué: mira qué cambió entre esos puntos.",
        "col_point": "punto", "col_label": "etiqueta", "col_value": "valor", "col_z": "z", "col_rules": "reglas",
        "svg_written": "carta escrita en {path}", "report_written": "reporte escrito en {path}",
        "fa_line": "tasa de falsa alarma: {rate:.1%} de {n} series de ruido puro de {length} puntos (semilla {seed}) dieron al menos una señal",
    },
}


def set_lang(lang: str) -> None:
    global _LANG
    if lang not in M:
        raise ValueError(f"unsupported language {lang!r}; use one of {sorted(M)}")
    _LANG = lang


def get_lang() -> str:
    return _LANG


def t(key: str, /, **kw) -> str:
    s = M[_LANG][key]
    return s.format(**kw) if kw else s
