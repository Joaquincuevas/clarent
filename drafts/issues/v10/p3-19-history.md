---
key: p3-history
pillar: 3
epic: 82
title: "core: `clarent history` queries the decision log"
labels: [decision-memory, enhancement, area/core, difficulty/medium]
milestone: v1.0
---
## Context
Once runs are recorded in `.clarent/log.jsonl`, the useful question is "have we looked at this before?": a flaky test with the same name, an incident in the same service, a decision about the same library.

## Objective
`clarent history` lists recorded runs, newest first, with filters `--method`, `--since`, `--until`, `--grep <text>` (matched against arguments, file names and report text) and `--format md|json`.

## Files to touch
- `src/clarent/history.py`: new; streaming read of the log (do not load it all for large files).
- `src/clarent/cli.py`: the `history` subcommand.
- `tests/test_history.py`: new, with a fixture log.
- The docs page of the log (from the `--record` issue): a "Query the log" section.

## Acceptance criteria
- [ ] Malformed lines are skipped and counted in a warning, never fatal.
- [ ] Lines with an unknown `schema` major are skipped with a warning.
- [ ] `--format json` output has `"schema": "clarent.history/1"`.
- [ ] Depends on the `--record` issue in this epic.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -m clarent history --method ach --since 2027-01-01
```

## References
- [JSON Lines](https://jsonlines.org/)
