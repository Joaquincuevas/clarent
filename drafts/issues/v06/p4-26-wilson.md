---
key: p4-wilson
pillar: 4
epic: 83
title: "evals: Wilson 95% intervals for every rate in the `evals/run.py` summary and in `RESULTS.md`"
labels: [benchmark, area/evals, first-timers-only, difficulty/easy]
milestone: v0.6
---
## Context
`evals/RESULTS.md` reports results such as "the real cause leads: 5/10". With n = 10, the 95% Wilson interval for 5/10 is roughly 24%–76%, which says more about what the eval can show than the bare count. The counts come from the `summary` dict in `evals/run.py` (`truth_leader`, `truth_alive`, `redteam_detected`, ...).

## Objective
A small `wilson(k, n, z=1.96)` function in `evals/run.py`; the summary line prints each count as `k/n [lo%–hi%]`, and the "k/n" cells in the first table of `RESULTS.md` get the interval next to them.

## Files to touch
- `evals/run.py`: the function and its use in `table()`.
- `evals/test_run.py` or `tests/test_evals.py` (new): test `wilson()` against two published values.
- `evals/RESULTS.md`: add the intervals by hand to the summary table.
- `evals/results.json`: regenerate with `python evals/run.py` only if its content changes.

## Acceptance criteria
- [ ] `wilson(0, 10)` and `wilson(10, 10)` do not divide by zero and give lower 0% and upper 100%.
- [ ] A test checks one value against a published table or calculator (link it).
- [ ] `python evals/run.py --check` passes.

## How to test
```bash
python tools/test_all.py
python evals/run.py && python evals/run.py --check
```

## References
- Wilson, E. B. (1927), "Probable inference, the law of succession, and statistical inference", *JASA* 22(158).
- [Wikipedia: Wilson score interval](https://en.wikipedia.org/wiki/Binomial_proportion_confidence_interval#Wilson_score_interval)
