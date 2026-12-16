---
key: p4-aar-case
pillar: 4
epic: 83
title: "evals: a second real `aar` case from a public postmortem"
labels: [benchmark, area/evals, good first issue, difficulty/easy]
milestone: v0.6
---
## Context
The `aar` eval has one case, `evals/aar/axios-10576/` (`aar.json`, `incident.json`, `case.json`). A second case from another project shows whether `aar validate` and the intervals behave on a different kind of incident.

## Objective
Add a case built from a public postmortem with a timeline (a GitHub issue or a published incident report), with the review written from the public record only.

## Files to touch
- `evals/aar/<id>/aar.json`, `incident.json`, `case.json`: new, in the same shape as `axios-10576`.
- `evals/results.json`: regenerated with `python evals/run.py`.
- `evals/RESULTS.md`: add the row, whatever the result.

## Acceptance criteria
- [ ] Every claim in `aar.json` has evidence that links to the public source.
- [ ] `case.json` says what the check expects, written before running `aar` on it.
- [ ] `python evals/run.py --check` passes.

## How to test
```bash
python evals/run.py && python evals/run.py --check
PYTHONPATH=src python -m clarent aar validate evals/aar/<id>/aar.json --incident evals/aar/<id>/incident.json
```

## References
- [`evals/aar/axios-10576/`](https://github.com/Joaquincuevas/clarent/tree/main/evals/aar/axios-10576), [`methods/aar/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/aar/CARD.md)
