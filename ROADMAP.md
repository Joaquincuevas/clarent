# Roadmap

Clarent turns classic decision, optimization and engineering methods into **tools that compute**, so developers and
AI agents can use them on real work (PRs, CI history, incidents, designs). The roadmap is a list of methods plus the
surfaces that make them easy to use. Comment on an issue to take it; 🟢 marks good first issues.

Each version has a [milestone](https://github.com/Joaquincuevas/clarent/milestones) with a target date; targets
move if contributions need more time.

## Done: v0.4

`fermi` (#35), `brier` (#36) and red team Team A / Team B (#34) merged from outside contributors; `doctor --format
json` (#48), shell completion (#49) and a citation file (#50).

## Now: v0.5, new methods (target: end of January 2027)

- 🟢 Easy methods: Pugh matrix (#30), Heilmeier gate (#5), Key Assumptions Check (#44), Ishikawa (#45), Delphi (#46),
  CARVER (#47), Suh's design matrix (#63), bow-tie (#64), House of Quality (#65), morphological box (#66)
- 🟢 Take `fermi` and `brier` out of experimental: docs pages (#39, #42), Spanish output (#38), skill/MCP/demo
  (#40, #43)
- 🟢 Newcomer docs: "Which method should I use?" (#70), glossary (#51), a `triz-matrix` demo GIF (#69), plugin icon
  (#11)
- Red team: accept the object form of `skipped_classes` with a clear message (#26)

## Next: v0.6, reliability methods (target: end of March 2027)

- FMEA (#9) and HAZOP guide words (#7) for software modules and APIs
- Design Structure Matrix from imports (#67) and Theory of Constraints on a delivery pipeline (#68)
- `kt next` feeding `ach` (#20); playground: `kt` with its hand-off to ACH (#25), Pyodide served from the site with
  pinned hashes (#24)
- `spc` with robust limits and per-job series (#19); `rcf` with open PRs as censored data (#18)

## Later: v1.0, methods for systems and agents (target: mid-2027; design discussion first)

- **Fault Tree Analysis** with minimal cut sets (#6)
- **STAMP/STPA** control-structure analysis for agents and microservices (#10)
- **Evals that measure the agent:** several runs and models, with and without the skill (#17), and whether hook
  suggestions change agent behaviour (#21)

## Principles that don't change

- Every engine is deterministic and stdlib-only; no LLM calls inside a method.
- No invented sources: every source carries its verification level.
- No performance claims without a published eval; null results are published too.
