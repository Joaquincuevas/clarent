# Brier calibration — methodology card

## Origin
The Brier score (Brier, 1950) scores a set of probabilistic forecasts with the mean squared error against what
happened: 0 is perfect, 0.25 is what an uninformative 50/50 guess earns on a balanced question set. Tetlock's
forecasting work (Mellers et al., 2014) made calibration the visible part: a forecaster who says 70% should be
right about 70% of the time.

## Sources
- Brier, "Verification of forecasts expressed in terms of probability", *Monthly Weather Review* 78(1):1–3 (1950)
  — `exists` (the calibration entry in `research/catalog.md` is D03; the paper was not opened).
- Mellers et al., "Psychological Strategies for Winning a Geopolitical Forecasting Tournament", *Psychological
  Science* 25(5):1106–1115 (2014), doi:10.1177/0956797614524255 — `exists` (cited by the issue; not opened).
Nothing below is quoted from either. The ledger format, the bins and every threshold are Clarent's own choices.

## Problem it solves
"70% sure" is a number people say and never check. Without a ledger of predictions and their outcomes, an agent
and its user cannot tell a calibrated 70% from a habitual one.

## When to use / when NOT to use
Use for yes/no questions that will be settled by a dated event: will this ship, will this break, will this be
accepted. Do not use it for durations (that is `rcf`), for questions nobody can resolve, or to grade a person:
the score measures the forecasts that were logged, and a selective log can look good.

## How it maps to software work
Questions worth logging: "will this migration need a rollback", "will the dependency bump break CI", "will the
review need a second round". The ledger is a JSON-lines file in the repository's `.clarent/` directory, so it
travels with the work.

## Inputs and outputs
```
clarent brier log --id ship-v2 --p 0.7 "Will the v2 migration ship by Friday?"
clarent brier resolve --id ship-v2 --outcome yes
clarent brier score
```
`log` and `resolve` append one line each; `score` prints the resolved count, the Brier score, the base-rate
predictor's score, a calibration table by probability bin, and whether the count is high enough to conclude
anything. `--format json` and `--out` are available; exit 2 means the input was rejected.
Use `--lang en|es` to choose the output language. The default is `$CLARENT_LANG` or English. JSON fields and
ledger values such as `yes` and `no` stay the same in either language.

```
Too few resolved predictions to conclude: 12 resolved, need >= 20.
```

Above the minimum the report compares, and prints no verdict below it. This is the real output for a synthetic
24-prediction ledger:

```
24 resolved. Brier 0.30 (base-rate predictor: 0.19): no better than always predicting the base rate.

| bin | n | said | happened |
| --- | --- | --- | --- |
| 0%-20% | 4 | - | - |
| 20%-40% | 6 | 30% | 67% |
| 40%-60% | 7 | 49% | 71% |
| 60%-80% | 7 | 70% | 86% |

Murphy decomposition: reliability 0.117, resolution 0.005, uncertainty 0.188, residual 0.002 (spread of the forecasts within a bin). The base-rate predictor uses the in-sample rate, so it is a benchmark on this ledger, not a forecast.
24 resolved is enough to compare bins against their stated probability.
1 bin(s) have fewer than 5 cases and are shown without a comparison.
```

## Algorithm (what is deterministic)
1. Read the ledger. A prediction is `{kind: prediction, id, p, question, logged_at}`; a resolution is
   `{kind: resolution, id, outcome: yes|no, resolved_at}`. The last resolution for an id wins, so a corrected
   outcome is a new line and the history stays visible.
2. Reject: a duplicate id (compared after stripping spaces), `p` outside `(0, 1)`, a blank question or id, a
   resolution for an id that was never logged, an outcome other than yes/no, and a hand-edited line with a missing
   id, a non-numeric `p` or an unknown outcome. Every one of those is exit 2 with the line number, never a
   traceback.
3. Brier score: mean of `(p - observed)²` over resolved predictions, with `observed` 1 for yes and 0 for no.
4. Base-rate predictor: the mean outcome over the same items, scored the same way. The report says whether the
   ledger beat it.
5. Calibration table: five fixed bins (0–20, 20–40, 40–60, 60–80, 80–100%), each with its count, the average
   probability said and the share that happened. Empty bins are not printed. A bin with fewer than 5 cases is
   listed with its count but no comparison, whatever the total: one or two cases in a bin say nothing.
6. Below 20 resolved predictions the report prints only the refusal. It does not print a verdict, because "no
   better than the base rate" over five predictions reads as a finding.
7. Murphy decomposition: reliability, resolution and uncertainty over the same bins, plus the residual that the
   three-term identity leaves when the forecasts within a bin differ. The base-rate predictor is scored on the in-sample
   rate, so it is a benchmark on this ledger, not a forecast of the next one.

## Limitations
- **The minimum count, the bins and the per-bin minimum are Clarent's constants**, not Brier's: 20 resolved
  predictions, bins of 0.2, and 5 cases before a bin is compared. Twenty is small; treat a "you are calibrated"
  line at exactly 20 as the start of evidence, not proof.
- **The base-rate significance test is also a Clarent constant**: `score` computes the per-prediction difference
  `d_i = (p_i - o_i)^2 - (b - o_i)^2` and uses a seeded percentile bootstrap (`seed = 42`, `1000` resamples,
  `95%` confidence interval) on its mean. Each resample recomputes `b` from its own outcomes before taking the
  mean, so the interval carries the uncertainty in the base rate as well as in the forecasts. The base rate is
  still in-sample: the benchmark is the rate of this ledger, not one known in advance. It reports "better than"
  only when the whole interval is below `0`, "worse than" only when the whole interval is above `0`, and "no
  detectable difference from" otherwise.
- **The decomposition is exact only when the forecasts within each bin are equal.** `reliability - resolution +
  uncertainty` equals the Brier score when every forecast in a bin is the same, whatever the outcomes; when the
  forecasts in a bin differ, the report shows the leftover as `residual`, which comes from their spread. It is
  printed rather than hidden, and it is not a quality signal.
- **The Brier score mixes calibration with resolution.** A forecaster who always says the base rate can score
  well on an imbalanced set; that is why the base-rate comparison is printed next to it, and why the per-bin table
  matters more than the single number.
- **A selective ledger looks calibrated.** Predictions that are never resolved simply vanish from the score, so a
  habit of logging only the confident calls inflates the result. The score does not know what was left out.
- **Outcomes are recorded by the person who logged the prediction**, with no second source. A generous
  interpretation of "yes" is invisible to the arithmetic.
- Questions and outcomes are not checked against anything external; the ledger is only as honest as its author.

## Prior art (GitHub scan)
Scanned 2026-12-03 with repository search over `brier score calibration` and `forecasting ledger calibration`,
descriptions only. Scoring libraries for the Brier formula itself are common, and forecasting trackers keep
ledgers of predictions. None of the descriptions showed a ledger paired with a per-bin calibration table and a
documented minimum count before a calibration claim. READMEs were not read, so treat this as description-level.

## Worked example
`examples/ledger.synthetic.jsonl` (SYNTHETIC, 12 predictions with 12 resolutions, written for this card):

```bash
clarent brier score --ledger methods/brier/examples/ledger.synthetic.jsonl
```

The Spanish version is `examples/ledger.synthetic.es.jsonl` (SYNTHETIC).

```bash
clarent --lang es brier score --ledger methods/brier/examples/ledger.synthetic.es.jsonl
```

Both ledgers have 12 resolutions, so the report shows the minimum-count warning in the selected language.

## Evaluation
No eval and no performance claim. The arithmetic is the published score; what is unmeasured is whether keeping
the ledger changes anyone's probabilities. That would need a before/after comparison over many resolved
predictions, which this method can collect but has not.
