---
key: p5-entry-points
pillar: 5
epic: 84
title: "core: load third-party methods from the `clarent.methods` entry point"
labels: [integration, enhancement, area/core, difficulty/medium]
milestone: v1.0
---
## Context
`registry.discover()` only looks in the `methods/` folder of the installed package, so a method has to be merged here to exist. Some methods are useful but too domain-specific for the core repository. Python packages can register plugins through entry points, which the standard library reads with `importlib.metadata`.

## Objective
A separately installed package that declares `[project.entry-points."clarent.methods"] mymethod = "clarent_mymethod"` (pointing at a package that ships its `method.toml`) appears in `clarent list`, runs as `clarent mymethod ...`, and is checked by `clarent doctor`, marked as third-party.

## Files to touch
- `src/clarent/registry.py`: `discover()` also reads `importlib.metadata.entry_points(group="clarent.methods")`; built-in ids win on conflict, with a warning.
- `src/clarent/mcp_server.py`: third-party methods are not exposed unless `--include-third-party` is passed.
- `tests/test_registry_entry_points.py`: new; a fake distribution on `sys.path` with an entry point.
- `docs/` (en + es) and `MAINTAINING.md`: how to publish a third-party method, and that the project does not review them.

## Acceptance criteria
- [ ] A broken third-party package (import error, invalid manifest) is reported by `doctor` and does not break `clarent list` or other methods.
- [ ] `clarent list` shows the source of each method (built-in or package name).
- [ ] No new runtime dependency.

## How to test
```bash
python tools/test_all.py
pip install -e path/to/example-third-party-method && clarent list && clarent doctor
```

## References
- [Python packaging: entry points](https://packaging.python.org/en/latest/specifications/entry-points/)
- [`importlib.metadata.entry_points`](https://docs.python.org/3/library/importlib.metadata.html#entry-points)
- [`src/clarent/registry.py`](https://github.com/Joaquincuevas/clarent/blob/main/src/clarent/registry.py), [`research/roadmap.md`](https://github.com/Joaquincuevas/clarent/blob/main/research/roadmap.md)
