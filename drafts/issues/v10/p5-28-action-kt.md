---
key: p5-action-kt
pillar: 5
epic: 84
title: "action: a `kt` step that triages a PR's failing workflow runs"
labels: [integration, enhancement, area/core, difficulty/medium]
milestone: v1.0
---
## Context
The Clarent GitHub Action (`action.yml`, `tools/action.py`) runs `redteam` and `spc` and posts one comment. `tools/action.py` says how to add a method: write a handler that returns `(markdown, failed)` and add it to `HANDLERS`. Flaky failures in CI are the most common case for `kt`, and the runs table it needs comes from the GitHub API the runner already has.

## Objective
With `methods: kt`, the Action collects recent runs of one workflow (`kt-workflow`, `kt-limit`), builds the table `kt analyze` expects (outcome, start time, branch, runner image, attempt, ...), runs it, and adds the specification to the comment. It never fails the job unless `kt-fail-on-specific: true`.

## Files to touch
- `tools/action.py`: a `kt` handler and the table builder.
- `action.yml`: the new inputs.
- `tests/test_action.py`: tests with a recorded `gh run list` JSON fixture (no network).
- `docs/integrations/github-action.md` and `.es.md`: the `kt` inputs and an example workflow.

## Acceptance criteria
- [ ] With fewer runs than `kt` needs, the section says so and the job passes.
- [ ] The comment section is cut like the other sections (`MAX_SECTION`).
- [ ] Existing inputs and outputs do not change.

## How to test
```bash
python tools/test_all.py
```

## References
- [`tools/action.py`](https://github.com/Joaquincuevas/clarent/blob/main/tools/action.py), [`action.yml`](https://github.com/Joaquincuevas/clarent/blob/main/action.yml)
- [`methods/kt/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/kt/CARD.md), #75
