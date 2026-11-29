"""Messages in English (default) and Spanish. Language: --lang, or CLARENT_LANG, or 'en'."""
from __future__ import annotations

import os

_LANG = os.environ.get("CLARENT_LANG", "en")

M: dict[str, dict[str, str]] = {
    "en": {
        "bad_date": "not an ISO date: {v!r}", "need_id": "{where}: every item needs an 'id'",
        "dup_id": "{where}: duplicate id {id!r}", "bad_schema": "not an AAR file (\"schema\": \"{schema}\" expected)",
        "need_event": "'event' needs an id and a title", "bad_enum": "{where} must be one of {allowed}",
        "need_list": "'{key}' must be a list", "bad_metric": "expectation {id}: metric needs name, op (one of {ops}) and a number",
        "unknown_ref": "{where}: unknown id {ref!r}", "err_no_file": "no such file: {path}",
        "err_bad_json": "invalid JSON in {path}: {e}", "err_exists": "{path} already exists (use --force)",
        "git_failed": "git log failed: {e}", "bad_incident": "the incident file needs \"schema\": \"clarent.incident/1\"",
        "w_unassessed": "{id} has no observable criterion (metric): nothing to compare it with.",
        "w_no_obs": "{id}: no observation carries the metric '{m}', so it is unassessed.",
        "e_missed_nodiff": "{id} was missed but no difference explains it.",
        "e_no_cause": "{id} needs a cause with evidence, or category 'unknown' said out loud.",
        "e_cause_evidence": "{id}: the cause has no evidence; cite it or set category 'unknown'.",
        "e_no_action": "{id} has no action and no 'no_action' reason.",
        "e_action": "action {id} is missing {keys}.",
        "w_no_sustain": "No 'sustain' action: TC 25-20 asks for what to keep doing, not only what to fix.",
        "e_sha": "{where}: commit {ref} does not exist in this repository.",
        "e_file": "{where}: {ref} does not exist.",
        "w_blame": "{id} names {p}, who appears in the inputs. Describe what happened, not who did it.",
        "f_overdue": "overdue (due {due})", "f_unverified": "marked done without a verification result",
        "collected": "{path}: +{o} observations, {p} people, {i} incident intervals",
        "template_created": "AAR template created: {path}",
        "valid_ok": "ok: complete ({w} warning(s))",
        "h_title": "After Action Review: {title}", "h_planned": "1. What was supposed to happen",
        "h_happened": "2. What happened", "h_why": "3. Why it differed", "h_actions": "4. Sustain and improve",
        "h_timeline": "Timeline", "h_intervals": "Intervals", "h_issues": "Open problems",
        "no_metric": "no observable criterion", "unplanned": "unplanned",
        "to_detect": "to detect", "to_mitigate": "detected to mitigated", "to_resolve": "to resolve",
        "not_critique": "_An AAR is not a critique and does not grade success or failure (TC 25-20)._",
        "nothing_due": "nothing overdue or unverified",
    },
    "es": {
        "bad_date": "no es una fecha ISO: {v!r}", "need_id": "{where}: cada elemento necesita un 'id'",
        "dup_id": "{where}: id duplicado {id!r}", "bad_schema": "no es un archivo AAR (se esperaba \"schema\": \"{schema}\")",
        "need_event": "'event' necesita id y título", "bad_enum": "{where} debe ser uno de {allowed}",
        "need_list": "'{key}' debe ser una lista", "bad_metric": "expectativa {id}: la métrica necesita name, op (uno de {ops}) y un número",
        "unknown_ref": "{where}: id desconocido {ref!r}", "err_no_file": "no existe el archivo: {path}",
        "err_bad_json": "JSON inválido en {path}: {e}", "err_exists": "{path} ya existe (usa --force)",
        "git_failed": "git log falló: {e}", "bad_incident": "el archivo de incidente necesita \"schema\": \"clarent.incident/1\"",
        "w_unassessed": "{id} no tiene criterio observable (metric): no hay con qué compararla.",
        "w_no_obs": "{id}: ninguna observación trae la métrica '{m}', así que queda sin evaluar.",
        "e_missed_nodiff": "{id} no se cumplió y ninguna diferencia lo explica.",
        "e_no_cause": "{id} necesita una causa con evidencia, o categoría 'unknown' dicha explícitamente.",
        "e_cause_evidence": "{id}: la causa no tiene evidencia; cítala o usa la categoría 'unknown'.",
        "e_no_action": "{id} no tiene acción ni motivo 'no_action'.",
        "e_action": "a la acción {id} le falta {keys}.",
        "w_no_sustain": "Ninguna acción 'sustain': TC 25-20 pide qué seguir haciendo, no solo qué corregir.",
        "e_sha": "{where}: el commit {ref} no existe en este repositorio.",
        "e_file": "{where}: {ref} no existe.",
        "w_blame": "{id} nombra a {p}, que aparece en los insumos. Describe qué pasó, no quién lo hizo.",
        "f_overdue": "vencida (vencía el {due})", "f_unverified": "marcada como hecha sin resultado de verificación",
        "collected": "{path}: +{o} observaciones, {p} personas, {i} intervalos del incidente",
        "template_created": "plantilla AAR creada: {path}",
        "valid_ok": "ok: completo ({w} advertencia(s))",
        "h_title": "Revisión después de la acción: {title}", "h_planned": "1. Qué debía ocurrir",
        "h_happened": "2. Qué ocurrió", "h_why": "3. Por qué hubo diferencias", "h_actions": "4. Sostener y mejorar",
        "h_timeline": "Línea de tiempo", "h_intervals": "Intervalos", "h_issues": "Problemas abiertos",
        "no_metric": "sin criterio observable", "unplanned": "no planeado",
        "to_detect": "hasta detectar", "to_mitigate": "de detectado a mitigado", "to_resolve": "hasta resolver",
        "not_critique": "_Un AAR no es una crítica y no califica éxito o fracaso (TC 25-20)._",
        "nothing_due": "nada vencido ni sin verificar",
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
