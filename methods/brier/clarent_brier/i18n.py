"""English and Spanish messages for the Brier method."""
from __future__ import annotations


M: dict[str, dict[str, str]] = {
    "en": {
        "logged": "logged {id} at p={p:g}",
        "resolved": "resolved {id} as {outcome}",
        "yes": "yes",
        "no": "no",
        "bad_json": "{path} line {number} is not valid JSON: {error}",
        "bad_record": "{path} line {number}: expected a prediction or a resolution record",
        "bad_record_id": "{path} line {number}: a {kind} record needs a non-blank id",
        "prediction": "prediction",
        "resolution": "resolution",
        "line_error": "{path} line {number}: {error}",
        "missing_question": "{path} line {number}: a prediction record needs a question",
        "bad_record_outcome": "{path} line {number}: a resolution record needs outcome 'yes' or 'no'",
        "bad_probability_type": "p must be a number between 0 and 1",
        "bad_probability_range": "p must be strictly between 0 and 1, got {p:g}",
        "blank_id": "id must not be blank",
        "blank_question": "question must not be blank",
        "duplicate_id": "id {id!r} is already in the ledger; use a new id",
        "bad_outcome": "outcome must be 'yes' or 'no'",
        "unknown_id": "no prediction with id {id!r} in the ledger",
        "no_resolved": "no resolved predictions yet: log predictions and resolve them first",
        "too_few": "Too few resolved predictions to conclude: {resolved} resolved, need >= {min_resolved}.",
        "score": (
            "{resolved} resolved. Brier {brier:.2f} (base-rate predictor: {base_rate_brier:.2f}): "
            "{verdict} always predicting the base rate."
        ),
        "better than": "better than",
        "worse than": "worse than",
        "no detectable difference from": "no detectable difference from",
        "bin_header": "| bin | n | said | happened |",
        "murphy": (
            "Murphy decomposition: reliability {reliability:.3f}, resolution {resolution:.3f}, "
            "uncertainty {uncertainty:.3f}, residual {residual:.3f} (spread of the forecasts within a bin). "
            "The base-rate predictor uses the in-sample rate, so it is a benchmark on this ledger, not a forecast."
        ),
        "enough": "{resolved} resolved is enough to compare bins against their stated probability.",
        "small_bins": "{small} bin(s) have fewer than {min_bin} cases and are shown without a comparison.",
    },
    "es": {
        "logged": "se registró {id} con p={p:g}",
        "resolved": "se resolvió {id} como {outcome}",
        "yes": "sí",
        "no": "no",
        "bad_json": "{path}, línea {number}: JSON no válido: {error}",
        "bad_record": "{path}, línea {number}: se esperaba un registro de predicción o de resolución",
        "bad_record_id": "{path}, línea {number}: el registro de {kind} necesita un id no vacío",
        "prediction": "predicción",
        "resolution": "resolución",
        "line_error": "{path}, línea {number}: {error}",
        "missing_question": "{path}, línea {number}: el registro de predicción necesita una pregunta",
        "bad_record_outcome": "{path}, línea {number}: el resultado del registro de resolución debe ser 'yes' o 'no'",
        "bad_probability_type": "p debe ser un número entre 0 y 1",
        "bad_probability_range": "p debe estar estrictamente entre 0 y 1 (se recibió {p:g})",
        "blank_id": "el id no puede estar vacío",
        "blank_question": "la pregunta no puede estar vacía",
        "duplicate_id": "el id {id!r} ya figura en el registro. Usa un id distinto",
        "bad_outcome": "el resultado debe ser 'yes' o 'no'",
        "unknown_id": "no hay ninguna predicción con el id {id!r} en el registro",
        "no_resolved": "aún no hay predicciones resueltas. Primero registra predicciones y resuélvelas",
        "too_few": "No hay suficientes predicciones resueltas para sacar conclusiones: {resolved} de {min_resolved} necesarias.",
        "score": (
            "{resolved} predicciones resueltas. Puntuación de Brier {brier:.2f} "
            "(predictor de tasa base: {base_rate_brier:.2f}): {verdict} predecir siempre la tasa base."
        ),
        "better than": "mejor que",
        "worse than": "peor que",
        "no detectable difference from": "sin diferencia detectable respecto a",
        "bin_header": "| intervalo | n | probabilidad pronosticada | frecuencia observada |",
        "murphy": (
            "Descomposición de Murphy: fiabilidad {reliability:.3f}, resolución {resolution:.3f}, "
            "incertidumbre {uncertainty:.3f}, residuo {residual:.3f} (dispersión de las predicciones dentro de un intervalo). "
            "El predictor de tasa base utiliza la tasa de la propia muestra como referencia para este registro."
        ),
        "enough": "Con {resolved} predicciones resueltas se puede comparar lo observado con lo pronosticado en cada intervalo.",
        "small_bins": "Los intervalos con menos de {min_bin} casos se muestran sin comparación ({small} en total).",
    },
}


def t(key: str, /, *, lang: str = "en", **values: object) -> str:
    return M[lang][key].format(**values)
