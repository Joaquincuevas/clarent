"""Messages in English (default) and Spanish. Language: --lang, or CLARENT_LANG, or 'en'."""
from __future__ import annotations

import os

_LANG = os.environ.get("CLARENT_LANG", "en")

M: dict[str, dict[str, str]] = {
    "en": {
        "no_front_matter": "the file must start with TOML front matter between two '+++' lines",
        "bad_toml": "invalid TOML in the front matter: {e}",
        "unknown_keys": "unknown key(s): {keys}",
        "constraints_table": "'constraints' must be a table ([constraints])",
        "not_str_list": "'{key}' must be a list of strings",
        "not_str": "'{key}' must be a string",
        "err_no_file": "no such file: {path}", "err_exists": "{path} already exists (use --force)",
        "e_missing": "'{key}' is required and empty",
        "e_clash": "the same pattern is both allowed and forbidden: {p}",
        "e_git": "{cmd} failed: {e}",
        "w_observable": ("end_state names nothing observable (a number, a comparison, a `command` or a file path). "
                         "Say what will be true and how someone could check it."),
        "w_micro": ("{n} key_tasks read like numbered steps: that is a script, not an intent. Keep the few tasks "
                    "that matter and let the end state and constraints do the rest."),
        "w_no_allowed": "No constraints.allowed_paths: verify can catch forbidden paths but not other out-of-scope changes.",
        "timeout": "timed out after {s} s",
        "lint_ok": "ok: the contract is complete ({w} warning(s))",
        "h_verify": "Intent check", "h_purpose": "Purpose", "h_end": "End state",
        "h_drift": "Intent drift", "h_cmds": "Verification", "h_review": "To confirm by reading the change",
        "base": "Compared with `{base}`: {n} changed file(s).",
        "forbidden": "`{f}` is forbidden (matches `{p}`)", "outside": "`{f}` is outside allowed_paths",
        "no_drift": "No file outside the allowed paths.",
        "cmd_ok": "passed", "cmd_fail": "FAILED (exit {c})", "not_run": "Verification commands not run (--no-run).",
        "verdict_ok": "**Result: inside the intent.**", "verdict_bad": "**Result: not done — a file is out of scope or a check failed. Fix it before finishing.**",
        "hook_giveup": "intent: still failing after {n} attempts; letting the subagent stop. Review the change by hand.",
        "template_created": "contract created: {path}",
        "t_purpose": "Why this work matters (one sentence a newcomer understands)",
        "t_end": "What is observably true when it is done, e.g. `pytest tests/http` passes and no module imports requests",
        "t_stop": "the change would alter a public API",
    },
    "es": {
        "no_front_matter": "el archivo debe empezar con front matter TOML entre dos líneas '+++'",
        "bad_toml": "TOML inválido en el front matter: {e}",
        "unknown_keys": "clave(s) desconocida(s): {keys}",
        "constraints_table": "'constraints' debe ser una tabla ([constraints])",
        "not_str_list": "'{key}' debe ser una lista de textos",
        "not_str": "'{key}' debe ser un texto",
        "err_no_file": "no existe el archivo: {path}", "err_exists": "{path} ya existe (usa --force)",
        "e_missing": "'{key}' es obligatorio y está vacío",
        "e_clash": "el mismo patrón está permitido y prohibido: {p}",
        "e_git": "{cmd} falló: {e}",
        "w_observable": ("end_state no nombra nada observable (un número, una comparación, un `comando` o una ruta). "
                         "Di qué será cierto y cómo podría comprobarlo alguien."),
        "w_micro": ("{n} key_tasks parecen pasos numerados: eso es un guion, no una intención. Deja las pocas tareas "
                    "que importan y que el estado final y las restricciones hagan el resto."),
        "w_no_allowed": "Sin constraints.allowed_paths: verify detecta rutas prohibidas pero no otros cambios fuera del alcance.",
        "timeout": "se agotó el tiempo tras {s} s",
        "lint_ok": "ok: el contrato está completo ({w} advertencia(s))",
        "h_verify": "Control de intención", "h_purpose": "Propósito", "h_end": "Estado final",
        "h_drift": "Deriva de la intención", "h_cmds": "Verificación", "h_review": "Para confirmar leyendo el cambio",
        "base": "Comparado con `{base}`: {n} archivo(s) cambiados.",
        "forbidden": "`{f}` está prohibido (coincide con `{p}`)", "outside": "`{f}` está fuera de allowed_paths",
        "no_drift": "Ningún archivo fuera de las rutas permitidas.",
        "cmd_ok": "pasó", "cmd_fail": "FALLÓ (exit {c})", "not_run": "No se ejecutaron los comandos de verificación (--no-run).",
        "verdict_ok": "**Resultado: dentro de la intención.**", "verdict_bad": "**Resultado: no terminado; hay un archivo fuera del alcance o una verificación falló. Corrígelo antes de terminar.**",
        "hook_giveup": "intent: sigue fallando tras {n} intentos; se deja terminar al subagente. Revisa el cambio a mano.",
        "template_created": "contrato creado: {path}",
        "t_purpose": "Por qué importa este trabajo (una frase que entienda alguien nuevo)",
        "t_end": "Qué es observablemente cierto al terminar, p. ej. `pytest tests/http` pasa y ningún módulo importa requests",
        "t_stop": "el cambio alteraría una API pública",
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
