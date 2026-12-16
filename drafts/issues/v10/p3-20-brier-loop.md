---
key: p3-brier-loop
pillar: 3
epic: 82
title: "brier: a recorded decision with a probability becomes a `brier log` entry"
labels: [decision-memory, enhancement, area/methods, difficulty/medium]
milestone: v1.0
---
## Context
`brier` keeps a ledger of forecasts (`brier log --id ID --p P question`), resolves them, and scores calibration. Decisions often contain a forecast ("this fix removes the flake: 80%"), but it lives in an ADR or a PR comment and is never scored.

## Objective
`clarent brier log --from-run <run_id> --p 0.8 "<question>"` creates a ledger entry linked to a recorded run, and `brier score` can group results by method of the linked run. An ADR made with `clarent adr` can reference the entry id.

## Files to touch
- `methods/brier/clarent_brier/cli.py` and `engine.py`: the `--from-run` option and an optional `run_id` field.
- `methods/brier/clarent_brier/i18n.py`: new keys in `en` and `es`.
- `methods/brier/tests/`: new tests.
- `methods/brier/CARD.md`: the link between runs and forecasts.

## Acceptance criteria
- [ ] Existing ledgers load and score exactly as before.
- [ ] An unknown run id fails with exit code 2.
- [ ] `brier score --by method` shows per-method Brier score and count; groups with fewer than 10 resolved forecasts are marked as too small to compare.
- [ ] Depends on the `--record` issue in this epic.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -m clarent brier score --by method   # default ledger: .clarent/brier/log.jsonl
```

## References
- [`methods/brier/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/brier/CARD.md), #32, #43
- Brier, G. W. (1950), "Verification of forecasts expressed in terms of probability", *Monthly Weather Review* 78(1).
