---
key: p4-design
pillar: 4
epic: 83
title: "evals: design doc for clarent-bench tasks and metrics"
labels: [benchmark, area/evals, documentation, difficulty/hard]
milestone: v1.0
---
## Context
The current eval (`evals/RESULTS.md`) scores the methods on inputs a model wrote once; it does not run an agent on a task. #17 extends it to several runs and models, with and without the skills, and #21 measures hook behaviour. Neither defines a task an agent has to solve end to end, or what counts as "better": finding the root cause, fewer wrong fixes, fewer tool calls, less time. Without that written down first, any number the runner produces can be read in whatever way suits us.

## Objective
A design document, `evals/bench/DESIGN.md`, agreed in the PR discussion before any runner code: task format, how tasks are sourced (public, closed bugs and decisions with a known answer, after the model's training cut-off where possible), metrics, number of runs, the comparison (same agent, same task, with and without Clarent), the statistical test, and the rule that results are published whatever they show.

## Files to touch
- `evals/bench/DESIGN.md`: new.
- `evals/README.md`: one paragraph linking it.

## Acceptance criteria
- [ ] Defines a task file format with at least: repository and commit, problem statement as given to the agent, ground truth, and how a run is graded automatically.
- [ ] Defines the primary metric before seeing any result, and the minimum number of tasks and runs, with the reasoning (power or interval width).
- [ ] Lists threats to validity (contamination, prompt leakage of the answer, grader bias) and how each is handled.
- [ ] Says how this relates to #17 and #21 so the work does not overlap.
- [ ] Every source cited carries its verification level, as `CLAUDE.md` requires.

## How to test
Review the document; `mkdocs build --strict` if you link it from the docs.

## References
- [debug-gym](https://github.com/microsoft/debug-gym/) and [its paper](https://arxiv.org/abs/2503.21557)
- [cc-thinking-skills evals](https://github.com/tjboudreaux/cc-thinking-skills/blob/main/evals/README.md)
- [`evals/README.md`](https://github.com/Joaquincuevas/clarent/blob/main/evals/README.md), [`evals/PENDING.md`](https://github.com/Joaquincuevas/clarent/blob/main/evals/PENDING.md), #17, #21
