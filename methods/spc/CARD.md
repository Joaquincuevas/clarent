# Statistical Process Control (SPC) — methodology card

## Origin
Walter A. Shewhart proposed control charts at Bell Telephone Laboratories in the 1920s and published them in
*Economic Control of Quality of Manufactured Product* (1931). Western Electric's *Statistical Quality Control
Handbook* (1956) popularised the "run rules" that flag non-random patterns inside the limits. Here the process is
a CI pipeline or a delivery metric instead of a production line.

## Sources
- **NIST/SEMATECH e-Handbook of Statistical Methods, 6.3.2.2 Individuals Control Charts** — `read`. The XmR
  construction used here: "UCL = x̄ + 3·MR̄/1.128 … (Note that 1.128 is the value of d2 for n = 2)", and its
  flow-rate example (x̄ = 50.81, MR̄ = 1.8778, UCL 55.8041, LCL 45.8159), which is a test in `tests/test_spc.py`.
  <https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc322.htm>
- **NIST/SEMATECH e-Handbook, 6.3.2 What are Variables Control Charts?** — `read`. The WECO rules (any point beyond
  3 sigma; 2 of the last 3 beyond 2 sigma; 4 of the last 5 beyond 1 sigma; 8 consecutive points on one side) and the
  warning that matters most here: "Adding the WECO rules increases the frequency of false alarms to about once in
  every 91.75 points, on the average (see Champ and Woodall, 1987)", against once in 371 for the 3-sigma rule alone.
  <https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm>
- Shewhart (1931) — `exists` (Open Library record; not opened).
- Western Electric, *Statistical Quality Control Handbook* (1956) — `exists`; the manual was not opened. The rules
  are taken from NIST 6.3.2, not from it. Secondary sources disagree on the run length (8 or 9) and on the order of
  the two middle rules, so this tool names each rule by its definition and makes the run length configurable.

## Problem it solves
"CI got slower" or "the flaky rate is up" is usually decided by looking at a graph. SPC answers a narrower
question with arithmetic: is this variation the usual noise of the process, or did the process change, and from
which run?

## When to use / when NOT to use
Use when you have a few dozen comparable points (runs, days) of one metric and want to know whether a recent
change is real, or want CI to flag drifts without a fixed threshold. Do **not** use it to find the cause (it only
narrows the window), with fewer than about 20 baseline points, when the process changes by design every few
runs (a matrix that keeps growing), or when the series mixes different things (all jobs, different runners).

## How it maps to software work
- Duration of successful CI runs (`--from-gh-runs`, minutes) as an individuals (XmR) chart.
- Daily share of failed runs as a p chart (`--metric failure-rate`).
- Any CSV/JSON series (lead time, build size, test count) with `value`, or `failed`/`total`.
Clarent's additions: reading runs with `gh`, the candidate commit range for each signal (the commit of the run
before the pattern started to the commit of the run where the rule completed), averaging windows for skewed or
autocorrelated series, the warnings, and the false-alarm simulator.

## Inputs and outputs
Input: CSV or JSON points (`timestamp`, `value` or `failed`+`total`, optional `id`, `sha`), the saved output of
`gh run list --json …` (`--gh-json`), or `--from-gh-runs <workflow>`. Output: a Markdown report (limits, signals
with rule definitions, candidate commits, warnings, every point with its z-score), `--format json`, and an SVG
chart (`--svg`). Exit 1 with `--fail-on-signal` when there is a signal; 2 for invalid input.

```
- **Below** from point 36 (#11411..#11438); first rule completed at point 40: 4 of 5 consecutive points beyond 1 sigma on the same side; 8 consecutive points on the same side of the centre line. Shift -3.929 vs the centre.
  Candidate commits: `8cb80978556f..679d09c69451`
```

## Algorithm (what is deterministic)
1. Baseline: the first `--baseline` points (default 20). XmR: centre = mean, sigma = MR̄/1.128, limits = centre ±
   2.66·MR̄. p chart: centre = pooled proportion p̄, sigma_i = √(p̄(1−p̄)/n_i) for each period.
2. z = (x − centre)/sigma for every point; the four rules run on z, on each side separately.
3. Signalled points within `--run-length` of each other on the same side form one episode; each episode reports its
   first point, the point where the first rule completed, the rules that fired, the mean shift and the commit range.
4. Warnings: baseline under 20 points, |lag-1 autocorrelation| > 0.5, |skewness| > 1, no variation, default baseline.
No model is involved; same input, same output.

## Limitations
- **False alarms are frequent with all four rules.** Measured with `clarent spc falsealarm` (pure iid normal
  noise, 1000 series of 50 points, seed 1931, limits from the first 20): at least one signal in **49.1%** of series
  with all four rules, **35.5%** with `beyond-3sigma,run`, **22.9%** with `beyond-3sigma` alone. Part of this is
  NIST's point (the rules raise the false-alarm rate) and part comes from estimating the limits from only 20 points.
  The CI integration uses `beyond-3sigma,run` and a longer baseline; read 1- and 2-sigma-only signals as weak.
- CI durations are skewed (re-runs, queue time) and often autocorrelated; the warnings say so, and `--window`
  averages points, which trades detection delay for fewer false alarms.
- The commit range is a window, not a cause: in the real case below it holds 58 commits.
- Clarent's own constants: default baseline 20, warning thresholds (20 points, 0.5 autocorrelation, skewness 1),
  episode grouping by run length, the shift reported as the mean of signalled points.

## Prior art (GitHub scan)
Scanned 2026-11-28 with short queries (`research/data/github-scan-spc.json`: "control chart", "spc", "xmr chart",
"shewhart", "western electric", "ci duration", "ci metrics", "flaky rate", "build time regression"). General SPC
code exists: `KensoBI/spc-chart` (13★, Grafana panel), `JeremyColon/spc_plotly` (13★), `huft-jonathan/pyshewhart`
(34★), `cnicholas/processbehavior` (6★). No result read CI runs, named candidate commits or shipped as an agent
skill; READMEs were not read in full, so "none found" is about descriptions, not code.

## Worked example
Real data, saved from `gh run list` for pytest's `test.yml` on `main` (228 successful runs, May–Nov 2026):

```bash
clarent spc chart --gh-json methods/spc/examples/gh-pytest-main-runs.json --window 5
```

One signal: a sustained drop of about 4 minutes from the window of runs #11411–#11438, completed at point 40. The
first run after [pytest#15255](https://github.com/pytest-dev/pytest/pull/15255) (merged 2026-10-25, which removes
O(N²) work when creating numbered temp dirs) falls in point 40; the median run went from 15.5 to 13.4 minutes. The
chart narrows the change to that window; that #15255 caused it is plausible, not proven. Synthetic p-chart
examples: `examples/flaky-rate.json` and `examples/flaky-rate.es.json` (SYNTHETIC).

## Evaluation
In [`evals/`](../../evals/RESULTS.md): the pytest series above is checked by `python evals/run.py` (the first
signal must contain the run after the independent change: yes). One series is an anecdote. The detection tests use
synthetic series (a 3-sigma shift is flagged within 3 points) and the false-alarm rates above are pinned by tests.
