---
key: p5-python-api
pillar: 5
epic: 84
title: "core: an in-process Python API, `clarent.api.run(method, args)`"
labels: [integration, enhancement, area/core, difficulty/medium]
milestone: v0.6
---
## Context
Python code that wants a Clarent result (an agent written with LangGraph or the OpenAI Agents SDK, a notebook, a CI script) has two options today: start a subprocess or run the MCP server. Both are heavy for a function call, and both return text.

## Objective
`from clarent.api import run; r = run("ach", ["score", "analysis.json", "--format", "json"])` returns an object with `exit_code`, `stdout`, `stderr` and, when the output is JSON, `data`, without starting a process. It calls the same `main(argv)` as the CLI.

## Files to touch
- `src/clarent/api.py`: new; resolve the method with `registry`, call `get_main(m)(argv)` with stdout/stderr captured (`contextlib.redirect_stdout`), catch `SystemExit` from argparse, honour `lang=`.
- `src/clarent/mcp_server.py`: optionally reuse `api.run` (keep the subprocess path if a method is not safe in-process, such as `intent`, and say why in a comment).
- `tests/test_api.py`: new; one call per non-experimental method, plus a usage error.
- `docs/` (en + es): a short "Python API" page.

## Acceptance criteria
- [ ] For every non-experimental method's example, `run()` returns the same `exit_code` and `stdout` as the CLI (test it).
- [ ] An unknown method returns exit code 2 with a message, like `run_method()` in the MCP server.
- [ ] The global language set by one call does not leak into the next call.
- [ ] No new runtime dependency.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -c "from clarent.api import run; print(run('ach', ['score', 'methods/ach/examples/flaky-test.json', '--format', 'json']).data['verdict'])"
```

## References
- [`src/clarent/mcp_server.py`](https://github.com/Joaquincuevas/clarent/blob/main/src/clarent/mcp_server.py) (`run_method`), [`src/clarent/registry.py`](https://github.com/Joaquincuevas/clarent/blob/main/src/clarent/registry.py) (`get_main`)
