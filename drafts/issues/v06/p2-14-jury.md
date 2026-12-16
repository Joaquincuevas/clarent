---
key: p2-jury
pillar: 2
epic: 81
title: "method: jury, aggregate a panel's verdicts and refuse to conclude when agreement is low"
labels: [multi-agent, new-method, area/methods, difficulty/medium]
milestone: v0.6
---
## Context
Agents increasingly ask several models (or several prompts) to judge the same items: is this PR risky, is this log line the cause, which of three designs is best. The usual answer is a majority vote, which hides how much the judges disagreed. A panel of diverse judges can be less biased than one judge, but only if the agreement is reported.

## Objective
A new experimental method `jury`: `clarent jury tally verdicts.json` reads items × judges × categorical verdicts, reports the majority per item, Fleiss' kappa for the whole panel and per-item agreement, and refuses to name a verdict for items (or a panel) below a threshold set in the file.

## Files to touch
- `methods/jury/`: new method folder from `templates/` (`method.toml`, `CARD.md`, `clarent_jury/engine.py`, `cli.py`, `examples/`, `tests/`). Status `experimental`.
- No other folder: the registry discovers the method; experimental methods are not in the plugin.

## Acceptance criteria
- [ ] Fleiss' kappa matches a published worked example (cite it in the card and the test).
- [ ] Ties and items with fewer than two verdicts are reported, not silently resolved.
- [ ] `--format json` output; exit code 0 when a verdict is reached for every item, 1 when the method refuses for any item, 2 for input errors.
- [ ] The card has verified sources and says the method does not call or choose the judges.
- [ ] `PYTHONPATH=src python -m clarent doctor` passes.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -m clarent doctor
PYTHONPATH=src python -m clarent jury tally methods/jury/examples/pr-risk.json
```

## References
- Fleiss, J. L. (1971), "Measuring nominal scale agreement among many raters", *Psychological Bulletin* 76(5).
- [Verga et al. (2024)](https://arxiv.org/abs/2404.18796)
- [`MAINTAINING.md`](https://github.com/Joaquincuevas/clarent/blob/main/MAINTAINING.md) (what a new method needs)
