---
key: p1-json-errors
pillar: 1
epic: 80
title: "cli: with `--format json`, errors are JSON too"
labels: [agents, enhancement, area/core, difficulty/medium]
milestone: v0.6
---
## Context
When an agent passes `--format json` and the input is wrong, the method prints a one-line message to stderr and exits 2 (#14). The agent then has to parse free text in another language (`--lang es`) to know which field was wrong.

## Objective
With `--format json`, an input or usage error prints `{"schema": "clarent.error/1", "error": {"code": ..., "message": ..., "path": ...}}` to stdout and keeps exit code 2. Without `--format json` nothing changes.

## Files to touch
- `src/clarent/cli.py`: detect `--format json` in the method's arguments and pass the choice down (for example `CLARENT_ERROR_FORMAT=json`).
- Each method's `cli.py` `main()`: where it catches its own error class and prints it, print the JSON form instead when requested. Keep the existing message text as `message`.
- `schemas/clarent.error.v1.json` if the schema issue has landed; otherwise describe the shape in `docs/integrations/mcp.md`.
- `tests/test_json_errors.py`: new.

## Acceptance criteria
- [ ] For each method that has `--format json`, a test feeds an invalid file and parses the JSON error from stdout.
- [ ] `code` is a stable English identifier (`invalid_input`, `file_not_found`, `unwritable_output`, ...); `message` follows `--lang`.
- [ ] Exit codes do not change.

## How to test
```bash
echo '{}' > /tmp/bad.json
PYTHONPATH=src python -m clarent ach score /tmp/bad.json --format json; echo "exit $?"
python tools/test_all.py
```

## References
- #14 (closed), which made the text errors consistent.
- [`src/clarent/cli.py`](https://github.com/Joaquincuevas/clarent/blob/main/src/clarent/cli.py)
