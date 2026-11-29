"""Mensajes en inglés (por defecto) y español. Idioma: --lang, o CLARENT_LANG, o 'en'."""
from __future__ import annotations

import os

_LANG = os.environ.get("CLARENT_LANG", "en")

M: dict[str, dict[str, str]] = {
    "en": {
        # --- model errors
        "root_not_object": "the file root must be a JSON object",
        "need_2_hyp": "at least 2 hypotheses are required in 'hypotheses'",
        "need_1_ev": "at least 1 item is required in 'evidence'",
        "missing_field": "{where}: missing required field '{key}'",
        "dup_id": "{where}: duplicate id {id!r}",
        "bad_status": "{where}: 'status' must be one of {allowed}",
        "ratings_not_obj": "{where}: 'ratings' must be an object {{hypothesis: rating}}",
        "unknown_hyp": "{where}: rating for unknown hypothesis {hid!r}",
        "bad_rating": "{where}: invalid rating {r!r}; use one of {allowed}",
        "bad_level": "{where}: '{key}' must be one of {allowed} (got {v!r})",
        "all_catch_all": "at least one hypothesis must be specific (not catch_all)",
        "strict_fail": "strict mode, warnings:",
        # --- model warnings
        "w_missing_rating": "{eid}: no rating for {ids} (assumed N)",
        "w_no_status": "{eid}: no 'status' and no 'ref', so it is treated as a proposed test (set \"status\": \"observed\" and a ref if it was observed)",
        "w_uncited": ("{eid}: observed evidence without 'ref' (command, file:line or log excerpt). "
                      "Without a citation it cannot be verified; do not accept it if an LLM inferred it."),
        "w_two_hyp": "Only 2 hypotheses: ACH works best with a broad set that includes a catch-all (\"catch_all\": true).",
        "w_no_catch_all": "No catch-all ('something else') hypothesis: mark one with \"catch_all\": true.",
        "w_few_obs": "Only {n} observed evidence items: the ranking is unreliable.",
        "w_only_confirms": ("No observed evidence is inconsistent with any hypothesis: "
                            "the matrix only confirms. ACH seeks to refute, not to confirm."),
        # --- engine warnings
        "w_no_discrim": "Observed evidence does not discriminate between hypotheses: gather diagnostic evidence (see 'next').",
        "w_fragile": "Fragile conclusion: removing {crit} changes the leader. Verify that evidence first.",
        "w_all_refuted": "Every hypothesis exceeds the refutation threshold: the correct hypothesis is probably missing.",
        "w_catch_all_alive": ("{id} (catch-all) is not refuted: 'something else' cannot be ruled out. "
                              "Treat the leader as a working hypothesis, not a conclusion."),
        # --- render
        "h_title": "ACH: {title}",
        "question": "**Question:** {q}",
        "h_conclusion": "Conclusion",
        "v_no-discrimination": "No discrimination: the observed evidence does not separate the hypotheses.",
        "v_single-leader": "One hypothesis has fewer inconsistencies than the rest.",
        "v_tied-leaders": "Tie: several hypotheses share the lowest inconsistency score.",
        "leaders": "Leader(s): {ids}",
        "margin": " (margin over the next: {m})",
        "fragile_flag": "⚠ **Fragile** conclusion (see Sensitivity).",
        "not_probability": "This is a ranking of inconsistencies, **not a probability**.",
        "h_ranking": "Hypothesis ranking (lower inconsistency = better)",
        "col_hyp": "Hypothesis", "col_incons": "Inconsistency", "col_state": "State", "col_contra": "Contradicted by",
        "st_catch_all": "catch-all", "st_refuted": "refuted", "st_alive": "alive", "st_contested": "contested",
        "w_no_leader_test": ("No proposed test separates the leaders ({ids}): more tests of this set will not change "
                             "the conclusion. Ask: what would I observe if {a} were true and {b} false? Add that as a "
                             "proposed test where they predict opposite results."),
        "w_contested": ("{id} passes the refutation threshold on a single item ({eid}), so it is kept alive as "
                        "contested. One observation is a weak reason to discard a cause: re-check {eid} and its rating."),
        "h_matrix": "Matrix", "col_evidence": "Evidence", "col_weight": "weight", "no_ref": "(no ref)",
        "h_diag": "Evidence diagnosticity", "col_type": "Type", "col_spread": "Spread", "col_spread_w": "Spread×weight",
        "non_diag": ("Evidence that does **not discriminate** under ACH logic: {ids}. "
                     "Consistent with several hypotheses ≠ proof of any."),
        "kind_diagnostic": "diagnostic", "kind_supports-only": "supports-only", "kind_non-diagnostic": "non-diagnostic",
        "h_sens": "Sensitivity (what if this evidence is wrong?)",
        "sens_item": "Without **{eid}** the leader becomes: {ids}",
        "sens_none": "No single evidence item changes the leader.",
        "h_next": "Recommended next test",
        "col_test": "Test", "col_priority": "Priority", "col_for": "Favors", "col_against": "Against",
        "no_next": ("No proposed tests separate the live hypotheses. "
                    "Propose observations that some hypotheses predict and others rule out."),
        "h_warnings": "Warnings",
        "footer": "_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._",
        # --- cli
        "t_title": "Describe the problem", "t_question": "What is the root cause of ...?",
        "t_h1": "First candidate cause", "t_h2": "Second candidate cause", "t_h3": "Something else I am not considering",
        "t_e1": "Concrete, verifiable observation",
        "t_e1_ref": "command run, file:line or log excerpt",
        "t_t1": "A test not yet run; ratings = what each hypothesis predicts",
        "err_no_file": "file not found: {path}", "err_bad_json": "invalid JSON in {path}: {e}",
        "err_exists": "{path} already exists (use --force)", "template_created": "template created: {path}",
        "warn_prefix": "warning: {w}",
        "validate_ok": "ok: {h} hypotheses, {o} observed evidence items, {p} proposed tests",
        "report_written": "report written to {path}", "no_tests": "no proposed tests separate the live hypotheses",
        "next_line": "{id}  priority={p}  for={f}  against={a}",
    },
    "es": {
        "root_not_object": "la raíz del archivo debe ser un objeto JSON",
        "need_2_hyp": "se requieren al menos 2 hipótesis en 'hypotheses'",
        "need_1_ev": "se requiere al menos 1 evidencia en 'evidence'",
        "missing_field": "{where}: falta el campo obligatorio '{key}'",
        "dup_id": "{where}: id duplicado {id!r}",
        "bad_status": "{where}: 'status' debe ser uno de {allowed}",
        "ratings_not_obj": "{where}: 'ratings' debe ser un objeto {{hipótesis: rating}}",
        "unknown_hyp": "{where}: rating para hipótesis inexistente {hid!r}",
        "bad_rating": "{where}: rating {r!r} inválido; usa {allowed}",
        "bad_level": "{where}: '{key}' debe ser uno de {allowed} (recibido: {v!r})",
        "all_catch_all": "al menos una hipótesis debe ser específica (no catch_all)",
        "strict_fail": "modo estricto, advertencias:",
        "w_missing_rating": "{eid}: sin rating para {ids} (se asume N)",
        "w_no_status": "{eid}: sin 'status' ni 'ref', así que se trata como prueba propuesta (pon \"status\": \"observed\" y una ref si se observó)",
        "w_uncited": ("{eid}: evidencia observada sin 'ref' (comando, archivo:línea o log). "
                      "Sin cita no es verificable; no la aceptes si la infirió un LLM."),
        "w_two_hyp": "Solo 2 hipótesis: ACH funciona mejor con un conjunto amplio que incluya una hipótesis comodín (\"catch_all\": true).",
        "w_no_catch_all": "Falta una hipótesis comodín ('otra causa'): marca una con \"catch_all\": true.",
        "w_few_obs": "Solo {n} evidencias observadas: el ranking es poco confiable.",
        "w_only_confirms": ("Ninguna evidencia observada es inconsistente con alguna hipótesis: "
                            "la matriz solo confirma. ACH busca refutar, no confirmar."),
        "w_no_discrim": "La evidencia observada no discrimina entre hipótesis: reúne evidencia diagnóstica (ver 'next').",
        "w_fragile": "Conclusión frágil: quitar {crit} cambia al líder. Verifica esa evidencia primero.",
        "w_all_refuted": "Todas las hipótesis superan el umbral de refutación: probablemente falta la hipótesis correcta.",
        "w_catch_all_alive": ("{id} (comodín) no está refutada: no puede descartarse 'otra causa'. "
                              "Trata al líder como hipótesis de trabajo, no como conclusión."),
        "h_title": "ACH: {title}",
        "question": "**Pregunta:** {q}",
        "h_conclusion": "Conclusión",
        "v_no-discrimination": "Sin discriminación: la evidencia observada no separa a las hipótesis.",
        "v_single-leader": "Hay una hipótesis con menos inconsistencias que el resto.",
        "v_tied-leaders": "Empate: varias hipótesis comparten el menor puntaje de inconsistencia.",
        "leaders": "Líder(es): {ids}",
        "margin": " (margen sobre el siguiente: {m})",
        "fragile_flag": "⚠ Conclusión **frágil** (ver Sensibilidad).",
        "not_probability": "Esto es un ranking de inconsistencias, **no una probabilidad**.",
        "h_ranking": "Ranking de hipótesis (menor inconsistencia = mejor)",
        "col_hyp": "Hipótesis", "col_incons": "Inconsistencia", "col_state": "Estado", "col_contra": "Contradicha por",
        "st_catch_all": "comodín", "st_refuted": "refutada", "st_alive": "viva", "st_contested": "disputada",
        "w_no_leader_test": ("Ninguna prueba propuesta separa a las líderes ({ids}): más pruebas de este conjunto no "
                             "cambian la conclusión. Pregunta: ¿qué observaría si {a} fuera cierta y {b} falsa? Agrégalo "
                             "como prueba propuesta donde predigan resultados opuestos."),
        "w_contested": ("{id} supera el umbral de refutación con una sola evidencia ({eid}), así que sigue viva como "
                        "disputada. Una observación es poca razón para descartar una causa: revisa {eid} y su calificación."),
        "h_matrix": "Matriz", "col_evidence": "Evidencia", "col_weight": "peso", "no_ref": "(sin ref)",
        "h_diag": "Diagnosticidad de la evidencia", "col_type": "Tipo", "col_spread": "Spread", "col_spread_w": "Spread×peso",
        "non_diag": ("Evidencia que **no discrimina** bajo la lógica ACH: {ids}. "
                     "Consistente con varias hipótesis ≠ prueba de ninguna."),
        "kind_diagnostic": "diagnóstica", "kind_supports-only": "solo-apoya", "kind_non-diagnostic": "no-diagnóstica",
        "h_sens": "Sensibilidad (¿y si esta evidencia está mal?)",
        "sens_item": "Sin **{eid}** el líder pasa a: {ids}",
        "sens_none": "Ninguna evidencia individual cambia al líder.",
        "h_next": "Próxima prueba recomendada",
        "col_test": "Prueba", "col_priority": "Prioridad", "col_for": "A favor de", "col_against": "En contra de",
        "no_next": ("No hay pruebas propuestas que separen a las hipótesis vivas. "
                    "Propón observaciones que unas hipótesis predigan y otras descarten."),
        "h_warnings": "Advertencias",
        "footer": "_Generado por Clarent · método ACH (Heuer, CIA). Pesos y umbrales son parametrización de Clarent._",
        "t_title": "Describe el problema", "t_question": "¿Cuál es la causa raíz de ...?",
        "t_h1": "Primera causa candidata", "t_h2": "Segunda causa candidata", "t_h3": "Otra causa que no estoy considerando",
        "t_e1": "Observación concreta y verificable",
        "t_e1_ref": "comando ejecutado, archivo:línea o extracto de log",
        "t_t1": "Prueba que aún no hice; ratings = lo que cada hipótesis predice",
        "err_no_file": "no existe el archivo: {path}", "err_bad_json": "JSON inválido en {path}: {e}",
        "err_exists": "{path} ya existe (usa --force)", "template_created": "plantilla creada: {path}",
        "warn_prefix": "advertencia: {w}",
        "validate_ok": "ok: {h} hipótesis, {o} evidencias observadas, {p} pruebas propuestas",
        "report_written": "reporte escrito en {path}", "no_tests": "no hay pruebas propuestas que separen a las hipótesis vivas",
        "next_line": "{id}  prioridad={p}  a favor={f}  en contra={a}",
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
