# Cola de publicaciones pendientes

Generado 2026-12-02. Ritmo: máximo 3 publicaciones externas por día. Lo ya publicado hoy no aparece aquí (ver la tabla de estado en la respuesta de la sesión); esto es lo que falta.

## Fase 1 — reintentos (bloqueados por umbral de adopción, no por redacción)

| Repo | Texto | Fecha sugerida | Nota |
|---|---|---|---|
| VoltAgent/awesome-agent-skills | ver `manual.md` | cuando Clarent tenga más estrellas/uso real | exige adopción probada en su CONTRIBUTING.md |
| ai-boost/awesome-prompts | ver `manual.md` | cuando Clarent tenga más estrellas/uso real | sin política escrita, pero su historial de merges exige ~1k+ estrellas |

No tiene sentido poner una fecha fija: ambos dependen de que Clarent acumule estrellas/uso, no de tiempo. Revisar de nuevo tras unas semanas o cuando haya tracción (menciones, estrellas, usuarios reales).

## Fase 2 — issues en repos afines (tono de colega)

Los tres repos tienen Discussions desactivado pero Issues activo, sin plantilla que limite los issues a bugs. Se decidió usar issues. Espaciar uno por día siguiendo el ritmo de 3/día.

### 2026-12-03 — sharathsphd/triz-engine

> Hi — nice work on the contradiction-resolution engine. I built something adjacent: Clarent (https://github.com/Joaquincuevas/clarent) implements the 1973 TRIZ matrix as one of several deterministic methods (`clarent triz-matrix`), alongside ACH, red teaming, SPC, and a few other classic decision/engineering methods — all computed, no LLM in the loop. Different angle from TRIZ Arena's benchmark/participant setup, but same "stop trusting an LLM to just know the answer" instinct. Happy to compare notes on where contradiction-matrix tools actually help vs. where they don't (our evals/RESULTS.md is pretty candid about the misses). Would a cross-link make sense, or is there a common problem worth comparing on?

### 2026-12-04 — truinorva/triz-skills

> Hey — this is a nice, broad TRIZ skills library. I went a narrower route with Clarent (https://github.com/Joaquincuevas/clarent): instead of skill files that guide an LLM through TRIZ reasoning, `clarent triz-matrix` is a deterministic CLI command — same 1973 contradiction matrix, but computed and reproducible rather than LLM-interpreted, plus a handful of other classic methods (ACH, red teaming, SPC, Kepner-Tregoe). Could be complementary: your skills for guided TRIZ work, ours for the parts that should just be a lookup. Open to comparing where each approach holds up on real contradictions, if useful.

### 2026-12-05 — NickScherbakov/Heinrich-The-Inventing-Machine

> This is an impressive amount of work on interpretable TRIZ reasoning. I've been building something smaller and narrower in scope — Clarent (https://github.com/Joaquincuevas/clarent) — which treats the 1973 contradiction matrix as a deterministic command (`clarent triz-matrix`) rather than part of an AI reasoning system, alongside a few unrelated classic methods (ACH, red teaming, SPC). Different philosophy (compute vs. reason), so I don't think they compete, but I'd be curious whether Heinrich ever falls back to a plain matrix lookup internally, and whether a comparison on a shared set of contradictions would be useful to either project.

## Fase 3 — benchmark trizbench

1. Clonar `ellenzhuwang/trizbench`, revisar su dataset y método de evaluación.
2. Correr `clarent triz-matrix` sobre el dataset (o un subconjunto razonable si es muy grande) — método y resultados honestos, con los fallos incluidos.
3. Documentar en `benchmarks/trizbench.md` dentro de clarent + resumen en el README (PR propio del repo, no cuenta como "publicación externa").
4. Solo si los resultados son honestos y reproducibles: abrir un issue en `ellenzhuwang/trizbench` compartiéndolos.
5. Fecha sugerida para el issue en trizbench, si los resultados salen bien: 2026-12-08 (deja margen para hacer el benchmark con cuidado antes de publicar nada).

## hesreallyhim/awesome-claude-code

Solo manual — ver `manual.md`. Exige formulario web, no PR.
