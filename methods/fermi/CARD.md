# Fermi estimation — methodology card

## Origin
A Fermi estimate answers a quantity that nobody has measured by decomposing it into factors that can be bounded
("back of the envelope"). Weinstein and Adam collect the practice in *Guesstination* (2008). The failure the
method is meant to avoid is the single confident number: an estimate that carries its own interval tells the
reader how much to trust it.

## Sources
- Weinstein & Adam, *Guesstination: Solving the World's Problems on the Back of a Cocktail Napkin*, Princeton
  University Press (2008) — `exists` (entry D02 in `research/catalog.md`; the book was not opened).
Nothing below is quoted from it. The propagation, the dominance report and every threshold are Clarent's own
choices and are listed under Limitations.

## Problem it solves
"Will 30 days of logs fit in this bucket?" and "what does this cost per month?" are answered with one number, in
a meeting, with no range. The number that comes back later is either inside the range or the range was wrong.

## When to use / when NOT to use
Use when a quantity has no measurement and can be written as a product or quotient of factors someone can bound,
and when the cost of being wrong is a decision, not a life. Do not use it for a quantity that can be measured
cheaply (measure it), for a bound that is a guess with no reason behind it, or to justify a commitment: a range
is not a promise.

## How it maps to software work
Typical factors: requests per day, bytes per request, retention days, cost per GB-month, retries per request,
engineers on a rotation. The formula is a product (`requests_per_day * kb_per_request * retention_days`), the
output is storage, traffic or money, and the dominant factor is the one worth instrumenting first.

## Inputs and outputs
Input is one JSON file: `formula`, optional `id`, `question`, `unit` and `scale`, and one entry per factor with
`low`, `high` (a 90% interval) and a `reason` or ref.

```
clarent fermi run methods/fermi/examples/log-storage.json
Median 2.09 TB, 90% interval 0.298-14.7 TB. Dominant factor: retention_days (37% of the variance). Measure that first.
```

`--format json` returns the same numbers plus per-factor shares; `--out` writes to a file. Exit 2 means the input
was rejected.

## Algorithm (what is deterministic)
1. Parse the formula into signed terms: `a * b / c` is `+a, +b, -c`, evaluated left to right.
2. Reject a factor without a non-blank reason, an interval with `low >= high`, a `low <= 0`, a non-finite bound,
   and a formula that names an unknown factor.
3. Reject any character outside factor names, `*`, `/` and spaces, so `a*b^2` is an error and not silently `a*b`.
4. Read `[low, high]` as the factor's 90% interval: its log is normal with mean `(ln low + ln high) / 2` and
   sigma `ln(high / low) / (2 * 1.645)`. One factor then gives back exactly its own interval. A factor used more
   than once is one uncertainty with a net exponent, so `a * a` doubles its log and its sigma, and `a / a` cancels.
5. Sum the signed means for the median and the squared signed sigmas for the spread. Median `exp(sum)`, 90%
   interval `median * exp(±1.645 * sigma)`. No random seed is involved, so two runs on one file always agree.
6. Each factor's share of the spread is its variance over the summed variance. Shares sum to 1. The largest one
   is reported as dominant; above 50% the run prints a warning to narrow that factor first.

## Limitations
- **Log-space normal approximation, not Monte Carlo.** The interval is exact only if the factors are independent
  and the sum of their logs is normal. With three or four factors that is close enough to be useful and not close
  enough to be a confidence interval in the statistical sense. Clarent's choice, not the source's.
- **Independence is assumed.** Two factors that move together (traffic and bytes per request both grow with
  feature count) are counted twice, which narrows the interval too much.
- **`low <= 0` is rejected** because the log is undefined there. A factor that can legitimately be zero needs a
  different treatment, and this engine does not have one.
- **The 90% and the 50% dominance threshold are Clarent's constants**, as is the lognormal shape behind them: the
  card calls `[low, high]` a 90% interval, so the engine treats it as one. The source gives the practice, not the
  arithmetic.
- **The shape is an assumption, not a measurement.** A lognormal fits a factor someone bounded honestly by
  "somewhere between 2 and 20"; it does not fit a factor with a hard floor or a hard ceiling.
- **`scale` is presentation only.** It divides the printed median and interval so a result can be shown in TB; it
  changes no share and no decision.
- The dominance share answers "which factor moves the answer most", not "which factor is most uncertain in
  reality". A factor with a narrow interval because nobody thought about it looks unimportant here.

## Prior art (GitHub scan)
Scanned 2026-12-03 with repository search over `fermi estimation`, `fermi calculator` and `fermi monte carlo`,
descriptions only (`getguesstimate/guesstimate-app`, 2395★, Monte Carlo Fermi estimates in a web app;
`NunoSempere/distribution-calculator-android`, 14★, a distribution calculator for Fermi work;
`sanzgiri/fermi`, 1★, generates Fermi problems and scores reasoning). None of the three requires a reason per
bound, reports a per-factor share of the spread, or ships a stdlib-only CLI over a JSON formula. READMEs were not
read in full, so treat this as a description-level scan.

## Worked example
`examples/log-storage.json` (SYNTHETIC): one year of request logs for a mid-size service.

```bash
clarent fermi run methods/fermi/examples/log-storage.json
```

Median 2.09 TB with a 90% interval of 0.298-14.7 TB. Retention drives 37% of the spread, requests per day 31%,
bytes per request 31%: no factor dominates, so the interval stays wide until at least one of them is measured.

## Evaluation
No eval. The engine is arithmetic with a documented approximation, and the issue that requested it asks for no
performance claim. Not measured: whether showing an interval instead of a number changes any decision, and how
often a real bound is off by more than the 90% interval claims (that would need a log of resolved estimates,
which this method does not keep).
