---
key: p3-record
pillar: 3
epic: 82
title: "core: `--record` appends a run summary to `.clarent/log.jsonl`"
labels: [decision-memory, enhancement, area/core, difficulty/medium]
milestone: v0.6
---
## Context
Each Clarent run prints a report and is gone. To remember what was analysed and what the method said, a team has to save files by hand. Every other piece of the decision-memory epic (ADR export, history, scoring against outcomes) needs a record first.

## Objective
`clarent --record <method> ...` (or `CLARENT_RECORD=1`) appends one JSON line to `.clarent/log.jsonl` in the current git root (or the current directory): timestamp, method, command, argument list, input file paths with their SHA-256, exit code, and the JSON report when the method can produce one. Nothing is sent anywhere.

## Files to touch
- `src/clarent/record.py`: new; build and append the entry (stdlib only, append-only, one line per run).
- `src/clarent/cli.py`: the `--record` flag, handled like `--lang`.
- `tests/test_record.py`: new.
- `docs/` (en + es): a short page on the log, its fields and that it may contain paths and data from the inputs.

## Acceptance criteria
- [ ] Without `--record` nothing is written.
- [ ] Each entry has `"schema": "clarent.log/1"` and a `run_id` (UUID4).
- [ ] A failed write to the log prints a warning to stderr and does not change the method's exit code.
- [ ] Concurrent runs do not interleave lines (open in append mode and write one line in one call; test it with two processes).

## How to test
```bash
PYTHONPATH=src python -m clarent --record ach score methods/ach/examples/flaky-test.json
tail -1 .clarent/log.jsonl | python -m json.tool
python tools/test_all.py
```

## References
- [JSON Lines](https://jsonlines.org/)
- [`src/clarent/cli.py`](https://github.com/Joaquincuevas/clarent/blob/main/src/clarent/cli.py)
