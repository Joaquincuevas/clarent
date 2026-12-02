# Cola de publicaciones pendientes

Generado 2026-12-02, actualizado el mismo día tras completar la Fase 2 parcial. Ritmo: máximo 3 publicaciones externas por día. Publicado el 2026-12-02 (3/3 del día): issue en heshenxian1/awesome-triz (#2), issue en sharathsphd/triz-engine (#1), issue en truinorva/triz-skills (#24). Lo ya publicado no aparece abajo; esto es lo que falta.

## Fase 1 — reintentos (bloqueados por umbral de adopción, no por redacción)

| Repo | Texto | Fecha sugerida | Nota |
|---|---|---|---|
| VoltAgent/awesome-agent-skills | ver `manual.md` | cuando Clarent tenga más estrellas/uso real | exige adopción probada en su CONTRIBUTING.md |
| ai-boost/awesome-prompts | ver `manual.md` | cuando Clarent tenga más estrellas/uso real | sin política escrita, pero su historial de merges exige ~1k+ estrellas |

No tiene sentido poner una fecha fija: ambos dependen de que Clarent acumule estrellas/uso, no de tiempo. Revisar de nuevo tras unas semanas o cuando haya tracción (menciones, estrellas, usuarios reales).

## Fase 2 — issues en repos afines (tono de colega)

Dos de tres ya publicados el 2026-12-02 (ver arriba). Queda uno:

### 2026-12-03 — NickScherbakov/Heinrich-The-Inventing-Machine

> This is an impressive amount of work on interpretable TRIZ reasoning. I've been building something smaller and narrower in scope — Clarent (https://github.com/Joaquincuevas/clarent) — which treats the 1973 contradiction matrix as a deterministic command (`clarent triz-matrix`) rather than part of an AI reasoning system, alongside a few unrelated classic methods (ACH, red teaming, SPC). Different philosophy (compute vs. reason), so I don't think they compete, but I'd be curious whether Heinrich ever falls back to a plain matrix lookup internally, and whether a comparison on a shared set of contradictions would be useful to either project.

(Antes de publicar: releer el README actual de ese repo para anclar el mensaje en algo concreto, igual que se hizo con los otros dos — el texto de arriba es un borrador, no el mensaje final.)

## Fase 3 — benchmark trizbench

1. Clonar `ellenzhuwang/trizbench`, revisar su dataset y método de evaluación.
2. Correr `clarent triz-matrix` sobre el dataset (o un subconjunto razonable si es muy grande) — método y resultados honestos, con los fallos incluidos.
3. Documentar en `benchmarks/trizbench.md` dentro de clarent + resumen en el README (PR propio del repo, no cuenta como "publicación externa").
4. Solo si los resultados son honestos y reproducibles: abrir un issue en `ellenzhuwang/trizbench` compartiéndolos.
5. Fecha sugerida para el issue en trizbench, si los resultados salen bien: 2026-12-09 (un día después de cerrar la Fase 2, deja margen para hacer el benchmark con cuidado antes de publicar nada).

## hesreallyhim/awesome-claude-code

Solo manual — ver `manual.md`. Exige formulario web, no PR.
