# Roadmap

Clarent turns classic decision, optimization and engineering methods into **tools that compute**, so developers and
AI agents can use them on real work (PRs, CI history, incidents, designs). The roadmap is a list of methods plus the
surfaces that make them easy to use. Comment on an issue to take it; 🟢 marks good first issues.

Each version has a [milestone](https://github.com/Joaquincuevas/clarent/milestones) with a target date; targets
move if contributions need more time.

## Done: v0.4

`fermi` (#35), `brier` (#36) and red team Team A / Team B (#34) merged from outside contributors; `doctor --format
json` (#48), shell completion (#49) and a citation file (#50).

## Now: v0.5 (target: end of January 2027)

- 🟢 Easy methods: Pugh matrix (#30), Heilmeier gate (#5), Key Assumptions Check (#44), Ishikawa (#45), Delphi (#46),
  CARVER (#47), Suh's design matrix (#63), bow-tie (#64), House of Quality (#65), morphological box (#66)
- 🟢 Take `fermi` and `brier` out of experimental: docs pages (#39, #42), Spanish output (#38), skill/MCP/demo
  (#40, #43)
- 🟢 Newcomer docs: "Which method should I use?" (#70), glossary (#51), a `triz-matrix` demo GIF (#69), plugin icon
  (#11)
- Red team: accept the object form of `skipped_classes` with a clear message (#26)
- For agents: `--format json` for `ach next` (#85) and `aar report` (#86); an unsupported `--lang` (#87) or an
  unwritable `--out` (#88) no longer ends in a traceback; the MCP server serves only what the manifests allow (#89);
  Codex setup (#90)
- 🟢 Tutorials and docs: Team A / Team B red team (#91), a `delphi` page (#92), a flaky test with `kt` and `ach`
  (#93), a postmortem with `aar` (#94); Spanish output for `delphi` (#95) and `carver` (#96)

## Next: v0.6 (target: end of March 2027)

- FMEA (#9) and HAZOP guide words (#7) for software modules and APIs
- Design Structure Matrix from imports (#67) and Theory of Constraints on a delivery pipeline (#68)
- `kt next` feeding `ach` (#20); playground: `kt` with its hand-off to ACH (#25), Pyodide served from the site with
  pinned hashes (#24)
- `spc` with robust limits and per-job series (#19); `rcf` with open PRs as censored data (#18)
- A stable JSON contract with structured MCP results, a deterministic method router, and the first pieces of
  decision memory and integrations (see the pillars below; issues to be filed)

## Later: v1.0 (target: mid-2027; design discussion first)

- **Fault Tree Analysis** with minimal cut sets (#6)
- **STAMP/STPA** control-structure analysis for agents and microservices (#10)
- **Evals that measure the agent:** several runs and models, with and without the skill (#17), and whether hook
  suggestions change agent behaviour (#21)
- Multi-agent consolidation, a queryable decision history, and a benchmark of agents with and without Clarent (see the
  pillars below; issues to be filed)

## Pillars for the next 12 months

Each pillar has a tracking issue with its sub-issues; issues for v0.6 and v1.0 are filed as their milestone comes up.

1. **Clarent for agents** (#80): versioned JSON reports with published schemas, structured MCP results, a
   deterministic method router that can answer "none", and skills for agents beyond Claude Code.
2. **Multi-agent referee** (#81): Clarent consolidates the work of independent agents (merged matrices, Delphi rounds
   by source, a jury with an agreement statistic) without calling a model itself.
3. **Decision memory** (#82): a local, append-only log of runs, MADR export, history queries, and `brier` scores
   once outcomes are known.
4. **clarent-bench** (#83): a reproducible benchmark of the same agent with and without Clarent, published whatever
   the result.
5. **Integrations and a method ecosystem** (#84): an in-process Python API, a `kt` step in the Action, an OpenAI
   Agents SDK example, third-party methods as packages, and tutorials by use case.

## Principles that don't change

- Every engine is deterministic and stdlib-only; no LLM calls inside a method.
- No invented sources: every source carries its verification level.
- No performance claims without a published eval; null results are published too.
