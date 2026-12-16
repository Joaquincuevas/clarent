---
key: p4-route-eval
pillar: 4
epic: 83
title: "evals: router accuracy on labelled problem statements"
labels: [benchmark, area/evals, enhancement, difficulty/medium]
milestone: v1.0
---
## Context
`clarent route` (in the "Clarent for agents" epic) suggests methods from a problem descriptor. Before the docs recommend it, we need to know how often its suggestion matches what a maintainer would pick, and how often it rightly says "none".

## Objective
`evals/route/` holds at least 40 problem descriptors, each with the method(s) a maintainer labelled as appropriate (including "none"), taken from closed issues in public repositories and linked. `evals/run.py` reports top-1 and top-3 agreement and the "none" precision, with Wilson intervals.

## Files to touch
- `evals/route/<id>/case.json`: new; descriptor, expected methods, link to the source issue.
- `evals/run.py`: a `route_case()` scorer and a table, as for the other case kinds.
- `evals/RESULTS.md`: the result, whatever it is.
- `evals/results.json`: regenerated with `python evals/run.py`.

## Acceptance criteria
- [ ] At least 40 cases, at least 8 of them labelled "none".
- [ ] Each case links a public issue and says who labelled it; the labeller is not the author of the rule table.
- [ ] `python evals/run.py --check` passes after regenerating.
- [ ] Depends on `clarent route`; open the PR as a draft until it lands.

## How to test
```bash
python evals/run.py && python evals/run.py --check
```

## References
- [`evals/README.md`](https://github.com/Joaquincuevas/clarent/blob/main/evals/README.md)
