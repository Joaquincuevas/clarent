"""Messages in English (default) and Spanish. Language: --lang, or CLARENT_LANG, or 'en'."""
from __future__ import annotations

import os

_LANG = os.environ.get("CLARENT_LANG", "en")

M: dict[str, dict[str, str]] = {
    "en": {
        "bad_date": "not an ISO date: {v!r}", "missing": "item {id}: missing '{key}'",
        "err_no_file": "no such file: {path}", "err_bad_json": "invalid JSON in {path}: {e}",
        "bad_history": "not a history file (expected {{\"schema\": \"{schema}\", \"items\": [...]}}; run `rcf build`)",
        "git_failed": "git {cmd} failed: {e}", "gh_failed": "gh failed: {e}",
        "built": "history written to {path}: {n} items ({src})",
        "h_title": "Reference class forecast", "h_class": "Reference class", "h_outside": "Outside view (do this first)",
        "h_inside": "Inside view", "h_members": "Most similar past items",
        "class_line": "{n} past items similar to the target (directories, labels, size); bots and excluded authors left out.",
        "refused": ("**Refused:** only {n} similar items (need {m}). A forecast from so few is a guess with decimals. "
                    "Widen the target (fewer paths, no label) or use the whole history with --any."),
        "q_line": "| {q} | {v} | {lo} – {hi} |", "q_head": "| quantile | days | 90% bootstrap interval |",
        "inside_line": "Your own estimate, {d}, is at the P{p} of the class: {verdict}",
        "v_low": "more optimistic than {pct}% of similar work. Expect the outside view unless you know why this one is different.",
        "v_mid": "within the usual range of similar work.",
        "v_high": "more pessimistic than most similar work.",
        "not_effort": "_Durations are calendar time from PR opened to merged, not effort. They include review waits._",
        "logged": "forecast logged as {id} in {path}",
        "score_head": "| logged forecasts | resolved | actual <= P50 | <= P80 | <= P90 | pinball P80 (days) |",
        "backtest_head": "| tested | refused | actual <= P50 | <= P80 | <= P90 | pinball P50 / P80 / P90 (days) |",
        "calib_note": "Calibrated forecasts have about 50% / 80% / 90% of real durations at or under P50 / P80 / P90.",
        "unknown_id": "no logged forecast with id {id!r}",
    },
    "es": {
        "bad_date": "no es una fecha ISO: {v!r}", "missing": "elemento {id}: falta '{key}'",
        "err_no_file": "no existe el archivo: {path}", "err_bad_json": "JSON inválido en {path}: {e}",
        "bad_history": "no es un archivo de historial (se esperaba {{\"schema\": \"{schema}\", \"items\": [...]}}; usa `rcf build`)",
        "git_failed": "git {cmd} falló: {e}", "gh_failed": "gh falló: {e}",
        "built": "historial escrito en {path}: {n} elementos ({src})",
        "h_title": "Pronóstico por clase de referencia", "h_class": "Clase de referencia", "h_outside": "Vista externa (primero esto)",
        "h_inside": "Vista interna", "h_members": "Trabajos pasados más parecidos",
        "class_line": "{n} trabajos pasados parecidos al objetivo (directorios, etiquetas, tamaño); sin bots ni autores excluidos.",
        "refused": ("**Rechazado:** solo {n} trabajos parecidos (se necesitan {m}). Un pronóstico con tan pocos es una "
                    "conjetura con decimales. Amplía el objetivo (menos rutas, sin etiqueta) o usa todo el historial con --any."),
        "q_line": "| {q} | {v} | {lo} – {hi} |", "q_head": "| cuantil | días | intervalo bootstrap 90% |",
        "inside_line": "Tu propia estimación, {d}, queda en el P{p} de la clase: {verdict}",
        "v_low": "más optimista que el {pct}% del trabajo parecido. Espera la vista externa salvo que sepas por qué este es distinto.",
        "v_mid": "dentro del rango habitual del trabajo parecido.",
        "v_high": "más pesimista que la mayor parte del trabajo parecido.",
        "not_effort": "_Las duraciones son tiempo calendario desde que se abrió el PR hasta su fusión, no esfuerzo. Incluyen esperas de revisión._",
        "logged": "pronóstico registrado como {id} en {path}",
        "score_head": "| pronósticos registrados | resueltos | real <= P50 | <= P80 | <= P90 | pinball P80 (días) |",
        "backtest_head": "| probados | rechazados | real <= P50 | <= P80 | <= P90 | pinball P50 / P80 / P90 (días) |",
        "calib_note": "Un pronóstico calibrado deja cerca de 50% / 80% / 90% de las duraciones reales en o bajo P50 / P80 / P90.",
        "unknown_id": "no hay pronóstico registrado con id {id!r}",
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
