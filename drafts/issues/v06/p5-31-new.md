---
key: p5-new
pillar: 5
epic: 84
title: "core: `clarent new <id>` scaffolds a method folder"
labels: [integration, enhancement, area/devx, difficulty/medium]
milestone: v0.6
---
## Context
A new method needs `method.toml`, `CARD.md` (from `templates/methodology-card.md`), a package `clarent_<id>/` with `engine.py`, `cli.py` (`register` and `main`), an example and a test. Contributors copy an existing method and then remove what does not apply, which is where most `doctor` failures in new-method PRs come from. There are 15 open new-method issues.

## Objective
`clarent new <id> --name "<Name>"` creates `methods/<id>/` with status `experimental`, the card template, a minimal engine and CLI with one subcommand, an example and a passing test, so that `clarent doctor` and `python tools/test_all.py` pass on the untouched scaffold.

## Files to touch
- `src/clarent/scaffold.py`: new; writes the files from string templates (stdlib only).
- `src/clarent/cli.py`: the `new` subcommand.
- `tests/test_scaffold.py`: new; scaffold into a temporary methods directory and run `doctor` on it.
- `CONTRIBUTING.md` and `MAINTAINING.md`: replace "copy a method" with the command.

## Acceptance criteria
- [ ] Refuses an id that exists or is not `[a-z][a-z0-9-]*`.
- [ ] The scaffold passes `doctor` and its own test without edits.
- [ ] The scaffold contains `TODO` markers where the contributor must fill in the sources, and `doctor` keeps failing on a card whose sources are still `TODO` (so a scaffold cannot be merged as is).

## How to test
```bash
PYTHONPATH=src python -m clarent new demo-method --name "Demo method"
PYTHONPATH=src python -m clarent doctor
python tools/test_all.py
git clean -fd methods/demo-method
```

## References
- [`templates/methodology-card.md`](https://github.com/Joaquincuevas/clarent/blob/main/templates/methodology-card.md), [`MAINTAINING.md`](https://github.com/Joaquincuevas/clarent/blob/main/MAINTAINING.md)
