# Roadmap

Clarent turns classic decision, optimization and engineering methods into **tools that compute**, so developers and
AI agents can use them on real work (PRs, CI history, incidents, designs). The roadmap is a list of methods plus the
surfaces that make them easy to use. Comment on an issue to take it; 🟢 marks good first issues.

## Now: v0.4

- Merge the open outside contributions: `fermi` (#35), `brier` (#36), red team Team A / Team B (#34)
- 🟢 Take `fermi` and `brier` out of experimental: docs pages (#39, #42), Spanish output and examples (#38, #41),
  skill/MCP/demo (#40, #43)
- 🟢 New easy methods: Pugh matrix (#30), Heilmeier gate (#5), Key Assumptions Check (#44), Ishikawa (#45),
  Delphi (#46), CARVER (#47)
- 🟢 CLI: `doctor --format json` (#48), shell completion (#49); a citation file (#50) and a glossary (#51)
- Red team: accept the object form of `skipped_classes` with a clear message (#26)

## Next: v0.5, reliability methods

- FMEA (#9) and HAZOP guide words (#7) for software modules and APIs
- Playground: `kt` with its hand-off to ACH (#25), Pyodide served from the site with pinned hashes (#24)
- `spc` with robust limits and per-job series (#19); `rcf` with open PRs as censored data (#18)
- Real worked examples from public, closed bugs (#13)

## Later: v1, methods for systems and agents (roadmap items, design discussion first)

- **Fault Tree Analysis** with minimal cut sets (#6)
- **STAMP/STPA** control-structure analysis for agents and microservices (#10)
- **Evals that measure the agent:** several runs and models, with and without the skill (#17), and whether hook
  suggestions change agent behaviour (#21)

## Principles that don't change

- Every engine is deterministic and stdlib-only; no LLM calls inside a method.
- No invented sources: every source carries its verification level.
- No performance claims without a published eval; null results are published too.
