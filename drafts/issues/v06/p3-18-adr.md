---
key: p3-adr
pillar: 3
epic: 82
title: "core: `clarent adr` renders a decision and its Clarent reports as a MADR file, with a linter"
labels: [decision-memory, enhancement, area/core, difficulty/medium]
milestone: v0.6
---
## Context
Teams record decisions as Architecture Decision Records, often in the MADR format, and agents now write them too. An ADR rarely links to the analysis behind the decision. Clarent produces that analysis (an ACH matrix, a red-team check, a Delphi estimate) but has no way to attach it to the decision.

## Objective
`clarent adr new "<title>" --run <run_id> ...` writes `docs/decisions/NNNN-<slug>.md` in MADR format with a "Decision drivers" or "More information" section that links each referenced run from `.clarent/log.jsonl` and quotes its verdict. `clarent adr lint <file>` checks the required MADR sections and that each referenced run exists.

## Files to touch
- `src/clarent/adr.py`: new; template rendering and the linter.
- `src/clarent/cli.py`: the `adr` subcommand.
- `tests/test_adr.py`: new.
- `docs/` (en + es): a page with one full example.

## Acceptance criteria
- [ ] Numbering continues from the highest existing `NNNN-` file in the target folder (`--dir` to change it).
- [ ] The output passes `adr lint`, and the linter fails on a file missing "Context and Problem Statement" or "Decision Outcome".
- [ ] A run id not found in the log is an error, not a silent skip.
- [ ] Depends on `--record` (the first issue in this epic); until it lands, `--run` can also take a report JSON file.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -m clarent adr new "Use Postgres for the job queue" --run <run_id> --dir /tmp/decisions
PYTHONPATH=src python -m clarent adr lint /tmp/decisions/0001-use-postgres-for-the-job-queue.md
```

## References
- [MADR](https://adr.github.io/madr/), [ADR tooling](https://adr.github.io/adr-tooling/)
- [npryce/adr-tools](https://github.com/npryce/adr-tools), [log4brains](https://github.com/thomvaill/log4brains/)
