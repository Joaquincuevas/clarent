# Kepner-Tregoe Problem Analysis (IS / IS NOT) — methodology card

## Origin
Charles Kepner and Benjamin Tregoe, social scientists at RAND, studied how managers who solved problems well
differed from the rest and published the procedure in *The Rational Manager* (1965), later *The New Rational
Manager*. Problem Analysis specifies a deviation before any cause is proposed: what, where, when and to what extent
it IS, against what it could be but IS NOT. The causes worth testing come from what is distinctive about the IS
side and from what changed in or around those distinctions; a candidate cause must explain the whole
specification. Here the deviation is a CI failure and the rows are runs or jobs.

## Sources
- **Kepner-Tregoe, *The New Rational Manager*, Problem Analysis excerpt (© Kepner-Tregoe, Inc.; workshop
  prework)** — `read` on 2026-11-30, page numbers of the PDF:
  <https://kepner-tregoe.com/wp-content/uploads/2025/08/The-New-Rational-Manager-Chapters-1-2-PA.pdf>.
  - p. 32, the steps include "Develop possible causes from … distinctions and changes" and "Test possible causes
    against the specification".
  - p. 36, the four dimensions: "WHAT", "WHERE", "WHEN" and "EXTENT– the magnitude of the deviation".
  - p. 37, the comparison is titled "IS and IS NOT: A Basis of Comparison".
  - p. 47, "The true cause must explain each and every aspect of the deviation".
  Only these short phrases are quoted; the book is copyrighted.
- Kepner and Tregoe, *The Rational Manager* (McGraw-Hill, 1965) — `exists` (bibliographic record; not opened).
- Fisher's exact test and Holm's (1979) step-down correction — `unverified` as sources: implemented from the
  standard definitions and pinned by tests to the values of R's documented examples (`fisher.test`,
  `p.adjust(method = "holm")`); R was not run. The Fisher p-values also match `scipy.stats.fisher_exact` within
  5e-16 on 2 000 random tables (checked once on 2026-11-30, not part of the test suite).
  Holm's paper was not opened.

## Problem it solves
"It fails sometimes" is the start of most flaky-test hunts, and the first guess anchors the rest. KT asks for the
specification first: on which values of which dimensions does it fail, where could it fail and does not, since
when, and how often. A machine can do that arithmetic over hundreds of runs without missing a dimension.

## When to use / when NOT to use
Use it for an intermittent or partial failure when you have a table of runs or jobs with their dimensions (os,
python, shard, runner image, branch, hour, test position) and enough of them: dozens of failures is comfortable,
a handful is not. Do NOT use it to name a cause: a distinction is a clue, and values that travel together (a new
image and a new kernel) cannot be told apart by these rows. Do not use it on a failure that is everywhere: with no
IS NOT side there is nothing to compare. For "did the rate change?" use `spc`; to rank causes use `ach`.

## How it maps to software work
| KT | Here |
|---|---|
| WHAT IS / IS NOT | the outcome column (`failed`) on the rows that fail / pass |
| WHERE | dimensions such as os, python, shard, runner image, job, test position |
| WHEN | the time column (first failure, last pass before it) and dimensions such as run, sha, hour, weekday |
| EXTENT (magnitude) | failures, rate, first half vs second half, the rate outside the specification |
| distinction | a value that fails more than the rest, after Holm |
| change | a commit or rollout inside (last pass, first failure], or a distinguishing value that is new |
| test the cause | `kt to-ach`, then rate and score the candidates with `ach` |

## Inputs and outputs
Input: CSV or JSON (a list of rows, or `{"runs": [...]}`), one row per run or job. `--outcome` names the failure
column (1/0, true/false, failure/success, fail/pass, sí/no). `--time` names an ISO time column. `--dims` and
`--when` choose and classify dimensions; by default every other column is a dimension, except ids (a different
value on every row) and constants. `--changes` is a JSON list of `{id, at, text, ref}`.

Output of `kt analyze`: Markdown (or `--format json`) with the specification line, the IS / IS NOT table on WHAT,
WHERE, WHEN and MAGNITUDE, the distinctions, the values that fail less ("spared"), the changes in the window, the
refused values, the warnings and the checklist. `kt to-ach` turns a report (or a run table) into an ACH analysis:
one hypothesis per change in the window, per new distinguishing value and per other distinguishing dimension,
plus a catch-all; one `observed` evidence row per distinction, per IS NOT fact and per change, each with a `ref`.
`--into existing.json` appends that evidence to an analysis you already have (`--add-hypotheses` adds the
candidates too). Ratings are left empty: rating every row against every hypothesis is ACH's step.

## Algorithm (what is deterministic)
Everything; same input, same output.
1. For each value of each dimension: IS = rows with that value, IS NOT = the other rows with a value in that
   dimension (missing cells are left out of that dimension only). Failures, rate, relative risk.
2. If both sides have at least `min_n` rows, a two-sided Fisher exact test on the 2×2 table, computed with exact
   integers (`math.comb`): the p-value is the share of tables with the same margins that are no more likely than
   the observed one. Otherwise the value is refused, never flagged.
3. Holm's step-down correction over every tested value of every dimension. A dimension with exactly two values (both tested) contributes one comparison to the Holm family (the two values are the same 2x2 table with the rows swapped); the other value receives the same adjusted p.
4. Distinction: Holm p < alpha and the IS rate is higher. Spared: Holm p < alpha and the rate is lower (an IS NOT
   fact). A dimension with tested values and neither is "not specific to" that dimension.
5. Specification: the rows that match a distinguishing value in every dimension that has one (values ORed within a
   dimension, dimensions ANDed), against the rest.
6. With a time column: first and last failure, the last passing row before the first failure, the given changes in
   (last pass, first failure], and WHERE distinctions whose value first appears after the start of the data.
7. Warnings: refused values, distinctions in two dimensions that cover almost the same rows, skipped columns, no
   failure, all failures, failures with no distinction.

## Limitations
- Clarent's constants, not Kepner-Tregoe's: alpha = 0.05 (family-wise, Holm), `min_n` = 5 rows per side, the
  0.9 Jaccard overlap above which two dimensions are called confounded, the list of column names treated as WHEN
  (date, day, hour, weekday, week, month, run, run_number, run_id, sha, commit, time, timestamp, started and
  Spanish equivalents), the first-half / second-half trend split, and the accepted outcome words.
- One value against the rest, one dimension at a time. An interaction that only shows when two values meet is
  found only if each value fails more than its rest; the joint line reports their conjunction, it does not search
  all pairs.
- Rows are assumed independent. Jobs of one run share a commit and a runner, so with job rows the p-values are
  too small; read them as a ranking.
- The change window is only as good as the changes you give it and the time column: runs that start late, or a
  change not in the list, move or hide the cause. The window comes from the first failure overall.
- Holm with many dimensions and values costs power: a real but weak distinction can be missed. Unflagged is not
  "ruled out".
- A distinction is not a cause; a change in the window is not a cause. `ach` and a test (revert, reproduce) decide.

## Prior art (GitHub scan)
Scanned 2026-11-30 with short queries (`research/data/github-scan-kt.json`: "kepner tregoe", "kepner-tregoe",
"is not analysis", "problem specification", "flaky matrix", "flaky test analysis", "ci failure analysis", "test
failure correlation"). KT code exists only as worksheets and calculators: `yousrariouch146/KepnerTregoe-wizard`,
`KingaBurnejko/Kepner-Tregoe_Method_Calculator`, `rlowrance/extending-kepner-tregoe`, `dx111ge/bykt` (0-1★).
Flaky-test tooling exists and detects flakes rather than specifying them: `WithSecureOpenSource/flaky-tests-detection`
(26★), `shakhov-dmitrii/pytest-test-observer` (10★), `unlikelyzero/playwright-flakerfinder` (6★); CI triage
agents such as `caeser-org/caeser` (39★) read logs with a model. None found that computes IS / IS NOT distinctions
over runs with a multiple-comparison correction or feeds them to a hypothesis matrix. READMEs were not read in
full, so "none found" is about descriptions, not code.

## Worked example
`examples/flaky-shard.csv` (SYNTHETIC): 43 pipeline runs × 5 shards; a new runner image rolls out on 2026-11-02.

```bash
clarent kt analyze methods/kt/examples/flaky-shard.csv --outcome failed --time started \
    --changes methods/kt/examples/changes.json
```

Specification: fails 14/15 on `shard=3` ∧ `runner_image=2026-11-02`; 0/200 elsewhere. Not specific to os or
python. One of the four changes is in the window between the last pass and the first failure: the image rollout.
`clarent kt to-ach ... --out ach.json` then gives `ach` the candidates (the image, something specific to shard 3,
something else) and the evidence to rate. The Spanish example (`flaky-shard.es.json`, `changes.es.json`) is the
same table with Spanish columns and `--lang es`.

## Evaluation
In [`evals/`](../../evals/RESULTS.md): `kt/pytest-unittest-skip`, 642 real job results from 25 runs of pytest's
`test.yml` on `main` (2026-05-23 to 06-02) and the 30 commits of 05-22 to 05-24. KT finds the two failing runs
(48/54 against 0/588), says the failure is not specific to os, python or job variant, and puts 6 of the 30 commits
in the window between the last pass and the first failure, among them
[pytest#14210](https://github.com/pytest-dev/pytest/pull/14210), which
[pytest#14505](https://github.com/pytest-dev/pytest/pull/14505) names as the cause ("main is red on every platform
since #14210 landed"). It does not pick #14210 out of the six; nothing in the run table can. One case is an
anecdote. Synthetic tests pin the rest: a planted shard × image cause is found, and on pure noise at most 4 of 40
tables flag anything.
