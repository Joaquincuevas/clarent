---
key: p2-delphi-sources
pillar: 2
epic: 81
title: "delphi: record which model or agent gave each estimate and report convergence per source"
labels: [multi-agent, enhancement, area/methods, difficulty/medium]
milestone: v0.6
---
## Context
`delphi summary` aggregates anonymous estimate rounds (each estimate has an `id`) and reports whether the panel converged. When the panel is several LLMs, or several runs of the same LLM, "converged" can just mean the panelists copy one another. The method does not know which panelist is which kind of source, so it cannot show that.

## Objective
Each estimate may carry an optional `source` (for example `"model-a"`, `"human"`). When sources are present, the summary also reports spread and convergence per source and flags a panel where every panelist shares one source.

## Files to touch
- `methods/delphi/clarent_delphi/engine.py`: accept and validate `source`; per-source statistics.
- `methods/delphi/clarent_delphi/cli.py`: no new flags needed; include the new section in text and `--format json`.
- `methods/delphi/tests/`: new tests.
- `methods/delphi/examples/`: one example with sources, marked `SYNTHETIC EXAMPLE`.
- `methods/delphi/CARD.md`: what the per-source report means, and its limits.

## Acceptance criteria
- [ ] Files without `source` give exactly the same output as today.
- [ ] A panel with a single source gets a warning in text and JSON.
- [ ] `source` must be a non-empty string; other types fail with exit code 2 and a clear message.
- [ ] Anonymity is kept: the report never maps an estimate back to its `id` in the per-source section.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -m clarent delphi summary methods/delphi/examples/<your-example>.json --format json
```

## References
- [`methods/delphi/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/delphi/CARD.md), [#46](https://github.com/Joaquincuevas/clarent/issues/46)
- [Verga et al. (2024), panels of diverse LLM judges](https://arxiv.org/abs/2404.18796)
