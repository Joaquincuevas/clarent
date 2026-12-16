---
key: p1-schema-ids
pillar: 1
epic: 80
title: "core: a versioned `schema` id in every JSON report, JSON Schema files under `schemas/` and a conformance test"
labels: [agents, enhancement, area/core, difficulty/medium]
milestone: v0.6
---
## Context
Several commands print JSON with `--format json`, but only `redteam` and `aar` put a versioned `schema` id in it (for example `clarent.redteam.check/1`). For the rest, an agent cannot tell which shape it is reading, and nothing stops a refactor from renaming a key that some agent depends on.

## Objective
Every JSON report carries `"schema": "clarent.<method>.<command>/<major>"`, a JSON Schema file describes each shape, and a test fails when output and schema disagree.

## Files to touch
- `methods/*/clarent_*/engine.py` or `cli.py`: add the `schema` key to each `--format json` output that lacks one.
- `schemas/clarent.<method>.<command>.v1.json`: new, one JSON Schema (draft 2020-12) per output.
- `tests/test_schemas.py`: new; runs each method's example with `--format json` and checks it against its schema with a small stdlib validator (types, `required`, `properties`, `items`, `enum`); no `jsonschema` dependency.
- `MAINTAINING.md`: a short rule — a breaking change bumps the major and keeps the old schema file.

## Acceptance criteria
- [ ] Every `--format json` output has a `schema` key, and adding the key is the only change to existing outputs.
- [ ] One schema file per output, each with `$id` equal to the `schema` value.
- [ ] `tests/test_schemas.py` fails if a key listed in `required` disappears (show it with a test that edits a copy).
- [ ] `python tools/test_all.py`, `python tools/build_plugin.py --check` and `python tools/build_playground.py --check` pass.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -m clarent ach score methods/ach/examples/flaky-test.json --format json | python -m json.tool | head
```

## References
- [JSON Schema 2020-12](https://json-schema.org/draft/2020-12)
- [MCP spec: `outputSchema`](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) — the follow-up issue in this epic reuses these files.
