---
key: p2-ach-merge
pillar: 2
epic: 81
title: "ach: `ach merge` combines independent matrices and reports where the analysts disagree"
labels: [multi-agent, enhancement, area/methods, difficulty/hard]
milestone: v1.0
---
## Context
A common way to use several agents is to let each one analyse the same problem on its own and compare the results. With ACH, that gives N analysis files with the same hypotheses and evidence ids but different consistency ratings. Today they can only be scored one by one, so the places where analysts disagree, which are often the evidence worth re-checking, are invisible.

## Objective
`clarent ach merge a.json b.json c.json` checks that the files share hypothesis and evidence ids, builds a merged matrix (median rating per cell), scores it with the existing engine, and lists the cells where ratings differ by more than one step, plus whether the leading hypothesis is the same in every input.

## Files to touch
- `methods/ach/clarent_ach/merge.py`: new; the merge and the disagreement report (no LLM calls).
- `methods/ach/clarent_ach/cli.py`: the `merge` subcommand, with `--format md|json` and `--out`.
- `methods/ach/clarent_ach/i18n.py`: new message keys in `en` and `es`.
- `methods/ach/tests/test_merge.py`: new.
- `methods/ach/examples/merge/`: three small example files, marked `SYNTHETIC EXAMPLE`.
- `methods/ach/CARD.md`: what merging can and cannot tell you.
- Regenerate: `python tools/build_plugin.py` and `python tools/build_playground.py`.

## Acceptance criteria
- [ ] Files with different hypothesis or evidence ids fail with exit code 2 and a message that lists the mismatched ids.
- [ ] Merging one file gives the same scores as `ach score` on that file.
- [ ] The report lists every disagreeing cell with each analyst's rating, and says when inputs do not agree on the leader.
- [ ] The card cites a real source on independent analysts or wisdom of crowds, with its verification level, and makes no claim that merging improves accuracy.

## How to test
```bash
python tools/test_all.py
PYTHONPATH=src python -m clarent ach merge methods/ach/examples/merge/*.json
```

## References
- [Du et al. (2023), multi-agent debate](https://arxiv.org/abs/2305.14325)
- [`methods/ach/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/ach/CARD.md)
