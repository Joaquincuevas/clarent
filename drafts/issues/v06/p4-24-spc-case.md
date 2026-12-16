---
key: p4-spc-case
pillar: 4
epic: 83
title: "evals: a second real `spc` case from a public CI history"
labels: [benchmark, area/evals, good first issue, difficulty/easy]
milestone: v0.6
---
## Context
The `spc` eval has one case, `evals/spc/pytest-ci/`: real workflow durations around a known change, scored on whether a rule signals at the change point. One case cannot tell a method that works from a lucky series.

## Objective
Add a second case from another public project: a CI workflow whose duration changed at a known, linked commit or PR (for example a cache added or removed, a test suite split).

## Files to touch
- `evals/spc/<project>-ci/runs.json`: new; fetched with `gh run list` (see `evals/fetch.py`), not edited by hand.
- `evals/spc/<project>-ci/case.json`: new; the change point and a link to the change.
- `evals/results.json`: regenerated with `python evals/run.py`.
- `evals/RESULTS.md`: add the row, whatever the result.

## Acceptance criteria
- [ ] The change is linked (commit or PR) and was chosen before running `spc` on the series.
- [ ] At least 30 runs before and 15 after the change.
- [ ] `python evals/run.py --check` passes.

## How to test
```bash
python evals/run.py && python evals/run.py --check
PYTHONPATH=src python -m clarent spc chart evals/spc/<project>-ci/runs.json
```

## References
- [`evals/spc/pytest-ci/case.json`](https://github.com/Joaquincuevas/clarent/blob/main/evals/spc/pytest-ci/case.json), [`evals/README.md`](https://github.com/Joaquincuevas/clarent/blob/main/evals/README.md)
