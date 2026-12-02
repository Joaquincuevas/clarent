# Entradas listas para enviar manualmente

Generado 2026-12-02. Cada bloque es texto listo para pegar en el sitio indicado. Ninguno de estos se publicó automáticamente, por los motivos que se explican en cada uno.

## hesreallyhim/awesome-claude-code

Exige formulario web (no acepta PRs directos). Enviar a mano en https://github.com/hesreallyhim/awesome-claude-code (ver su formulario/README para el proceso exacto).

> **Clarent** — Classic decision, optimization and engineering methods as deterministic CLI tools (no LLM involved): ACH, Red Teaming, TRIZ contradiction matrix, SPC, Commander's Intent, Reference Class Forecasting, After Action Review, Kepner-Tregoe. Ships as a Claude Code plugin/skill marketplace, a CLI (`pip install clarent-methods`), an optional MCP server, and a GitHub Action. v0.2 (beta), Apache-2.0.
> Repo: https://github.com/Joaquincuevas/clarent

## VoltAgent/awesome-agent-skills

Bloqueado: su CONTRIBUTING.md exige que el skill ya tenga adopción real en la comunidad ("Brand new skills that were just created are not accepted"). Clarent tiene 7 días y 1 estrella — no cumple el criterio todavía. Reintentar cuando haya más estrellas/uso real.

Formato de entrada (va al final de la categoría "Other" en README.md):

> - **[Joaquincuevas/clarent](https://github.com/Joaquincuevas/clarent)** - Classic decision and optimization methods as tools, not prompts

Título de PR sugerido: `Add skill: Joaquincuevas/clarent`

## sickn33/agentic-awesome-skills

Bloqueado: no es una lista markdown de enlaces — cada entrada requiere importar el skill completo como árbol validado por CI (plantilla completa, LICENSE, `npm run pr:preflight`, evidencia de validación). Desalienta explícitamente los "listados promocionales". Para entrar de verdad habría que empaquetar los skills de Claude Code de Clarent (`plugins/claude-code/skills/`) siguiendo su pipeline — tarea mayor, no un PR de una línea.

Entrada de referencia si se decide intentarlo más adelante:

> - **[Joaquincuevas/clarent](https://github.com/Joaquincuevas/clarent)**: Official Clarent source — deterministic Python engines (no LLM) for classic decision, optimization and engineering methods (ACH, Red Teaming, TRIZ contradiction matrix, SPC, Commander's Intent, Reference Class Forecasting, After Action Review, Kepner-Tregoe Problem Analysis), shipped as a CLI (`pip install clarent-methods`), a Claude Code plugin, an optional MCP server, and a GitHub Action (Apache-2.0).

## github/awesome-copilot

No es un buen destino: es un repo de formatos específicos de GitHub Copilot (instructions/agents/skills/plugins con esquema propio), no una lista de enlaces a proyectos externos. El único mecanismo que lista plugins externos (`plugins/external.json`) prohíbe explícitamente los PRs directos para esa ruta. Clarent no encaja en ese esquema de todos modos. Mejor candidato: una lista enfocada en Claude Code en vez de Copilot.

Texto de referencia para usar en otro sitio (lista general, README, redes):

> **Clarent** — Classic decision, optimization and engineering methods — as tools that compute, not prompts that sound smart. Deterministic Python engines (no LLM involved) for methods like ACH (Analysis of Competing Hypotheses), Red Teaming, TRIZ, SPC, Commander's Intent, Reference Class Forecasting, After Action Review, and Kepner-Tregoe Problem Analysis. Ships as a CLI, a Claude Code plugin, an optional MCP server, and a GitHub Action. v0.2 (beta), evaluated against real closed bugs/PRs with documented failure cases. Apache-2.0.
> Repo: https://github.com/Joaquincuevas/clarent · PyPI: `pip install clarent-methods`

## promptslab/Awesome-Prompt-Engineering

No es un buen destino temático: todas las categorías de esa lista están ancladas a LLM/prompting (papers, prompt management, red-teaming de LLMs/jailbreaks, etc.). Clarent es explícitamente lo contrario — un motor determinista sin LLM. Forzar una entrada ahí se vería fuera de lugar. Nota: no hay barrera de madurez real (solo exige mantenimiento activo en los últimos 6 meses, que Clarent cumple), el problema es puramente de encaje temático.

Entrada de referencia para una lista de herramientas de decisión más general:

> | **Clarent** | Deterministic Python engines for classic decision, optimization and engineering methods (ACH, Red Teaming, TRIZ, SPC, Commander's Intent, Reference Class Forecasting, After Action Review, Kepner-Tregoe) — tools that compute, not prompts. CLI + Claude Code plugin + optional MCP server. | [GitHub](https://github.com/Joaquincuevas/clarent) |

## ai-boost/awesome-prompts

Bloqueado: no tiene política de madurez escrita, pero su historial real de merges es contundente — cada entrada revisada (decenas de filas en Agent Skills / Harness Engineering / Sandboxed Execution / Agent Memory) tiene como mínimo ~1,000 estrellas, normalmente decenas de miles. Clarent tiene 1 estrella y 6 días de vida: un outlier total frente a ese historial. Mejor sección de encaje si se reintenta: "Agent Ecosystem" → "Agent Skills" (no "Red Team & Security", que es específicamente sobre jailbreaking de LLMs).

Entrada de referencia (fila de tabla, estilo "Agent Skills"):

> | [**Clarent**](https://github.com/Joaquincuevas/clarent) | Deterministic Python engines for classic decision and engineering methods — not prompts, computed scores: `ach` (CIA/Heuer Analysis of Competing Hypotheses) ranks rival causes by contradicting evidence; `redteam` (US Army UFMCS) attacks a design doc or PR and rejects any attack not quoted from the text; plus `triz-matrix`, `spc`, `intent`, `rcf`, `aar`, and `kt` (Kepner-Tregoe). Ships as a CLI (`pip install clarent-methods`), a Claude Code plugin/skill marketplace, an optional MCP server, and a GitHub Action. Evaluated against real closed bugs and merged PRs with documented failure cases, not just wins — see `evals/RESULTS.md` (Apache-2.0, v0.2 beta, created Nov 2026) |

Recomendación general para VoltAgent y ai-boost: reintentar cuando Clarent tenga más estrellas/uso real — no es un problema de redacción ni de proceso, es un umbral de adopción.
