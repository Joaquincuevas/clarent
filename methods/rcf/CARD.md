# Reference Class Forecasting — methodology card

## Origin
Kahneman and Tversky (1979) described the "planning fallacy" and proposed a corrective: forecast from the
distribution of outcomes of similar past cases (the *outside view*) instead of from the details of the case at
hand (the *inside view*). Flyvbjerg turned it into a procedure for project forecasts in the 2000s.

## Sources
- Flyvbjerg, "From Nobel Prize to Project Management: Getting Risks Right", *Project Management Journal* 37(3):5–15
  (2006), doi:10.1177/875697280603700302 — `exists` (Crossref record matched; not opened).
- Kahneman & Tversky, "Intuitive prediction: biases and corrective procedures", *TIMS Studies in Management Science*
  12:313–327 (1979) — `exists` (matching secondary citations; no Crossref record; not opened).
Nothing below is quoted from either: neither was opened. Everything in the algorithm is Clarent's own choice.

## Problem it solves
"How long will this take?" is answered from the inside: the steps we can imagine. Similar work in the same repo
usually took longer, and we do not look.

## When to use / when NOT to use
Use when someone asks for a duration and the repository has a few hundred finished PRs or merges. Do not use it for
effort (durations include waiting for review), for work unlike anything the repo has done, for a young repo, or to
set deadlines for people.

## How it maps to software work
The reference class is past PRs (from `gh`) or merge commits (from `git`) that touched the same directories, carried
the same label or were about the same size; the outcome is calendar days from opened (or first commit) to merged.
Clarent's additions: the refusal below 10 cases, bootstrap intervals, the forecast log and the calibration score,
and a backtest that forecasts each recent PR from older history only.

## Inputs and outputs
`build` writes `history.json` (`clarent.rcf/1`: id, start, end, paths, labels, size, author). `forecast` prints the
class size, P50/P80/P90 with 90% bootstrap intervals, then where `--inside` falls, then the most similar items;
exit 1 when it refuses. `log` appends to `.clarent/rcf/log.jsonl`; `score` and `backtest` print coverage and
pinball loss.

```
| quantile | days | 90% bootstrap interval |
| P50 | 10.0 d | 8.7 d – 11.0 d |
```

## Algorithm (what is deterministic)
1. Class: items whose directory set (first two segments of each changed file's folder) has Jaccard ≥ 0.3 with the
   target's, sharing a label if one is given, within one power-of-two size band if a size is given; excluded authors
   dropped (`app/*` matches every GitHub app).
2. Refuse if fewer than 10 items.
3. Quantiles by linear interpolation; 90% interval from 1000 bootstrap resamples with seed 0.
4. Inside view: the share of the class that finished within your estimate.
5. Backtest: for each of the last N items, the class is built only from items merged before it was opened.

## Limitations
- **Measured on pytest, the similarity adds nothing.** On 86 real PRs, the directory/size class had pinball losses
  of 7.02 / 8.87 / 8.15 days (P50/P80/P90) against 7.12 / 8.92 / 7.89 for "every earlier PR" with no similarity
  ([`evals/RESULTS.md`](../../evals/RESULTS.md)). Treat `--path` and `--size` as optional; the outside view of the
  whole history is as good on that repo.
- **Forecasts from merged-only history are optimistic.** Only 66% of real durations were at or under P80 (80%
  expected), with or without similarity. PRs still open, or closed without merging, are not in the history, so long
  work is under-represented when you forecast.
- Durations are calendar time and include review waits; squash or rebase rewrite dates (use `--gh` then).
- Clarent's constants: Jaccard ≥ 0.3, directory depth 2, power-of-two size bands, class minimum 10, 1000 resamples.

## Prior art (GitHub scan)
Scanned 2026-11-28 with short queries (`research/data/github-scan-rcf.json`). `kimmobrunfeldt/git-hours` (816★)
estimates hours spent from commit gaps, not forecasts. Prompt-only reference-class skills exist
(`sethmblack/skill-reference-class-forecasting`, 0★). None found builds the class from a repository's own PRs,
refuses small classes and scores calibration; READMEs were not read in full.

## Worked example
`examples/history.synthetic.json` (and `.es.json`), SYNTHETIC, seed 7: docs work takes under a day, parser work
5–15 days.

```bash
clarent rcf forecast methods/rcf/examples/history.synthetic.json --path src/parser/x.py --inside 1
```

Real: `evals/rcf/pytest/history.json` (400 merged pytest PRs).

## Evaluation
`python evals/run.py` backtests the pytest history: 86 PRs forecast (14 refused), coverage 33% / 66% / 74% at
P50 / P80 / P90, no better than the baseline without similarity. A null result for the similarity, and a warning
that the outside view from merged PRs runs short. Not measured: whether showing the outside view first changes
anyone's estimate.
