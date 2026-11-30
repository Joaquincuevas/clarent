# Eval results (v0.2)

Protocol, scripts and limits: [README.md](README.md). Raw numbers: [results.json](results.json) (after) and
[results.before.json](results.before.json) (before; reproduce with `git checkout c7e51c5 && python evals/run.py --before`).
Every input was written **blind** by `claude-sonnet-5-5` (`generate.py`, no tools) from the material that existed
before the fix; I mapped the outputs to the real causes afterwards. One model, one run per case, ten bugs and five
PRs: read this as ten anecdotes with their numbers, not as a benchmark.

## Summary

| | before | after |
|---|:-:|:-:|
| ACH: the real cause is among the hypotheses | 10/10 | 10/10 |
| ACH: the real cause leads (alone or tied) | 5/10 | 5/10 |
| ACH: the real cause is still alive (not refuted) | 7/10 | **10/10** |
| ACH: the top recommended test separates the real cause from its best rival | 7/10 | **9/10** |
| ACH: simulated tests reach "only true hypotheses lead" | 4/10 | 5/10 (one of them is an artefact, see numpy) |
| ACH: when stuck, the report says why (no test separates the leaders) | — | 4/5 |
| Red team: the engine accepts the findings file at all | 2/5 | **5/5** |
| Red team: an accepted attack names the assumption that later failed | 2/5 | 3/5 |
| Red team: that attack is in the top 3 | 2/5 | 2/5 |

**What worked.** The hypothesis sets were good: in all ten bugs the real cause was there before the thread found
it (in several cases because someone in the thread had already suggested it, so this says more about the model and
the thread than about ACH). In two of five PRs the red team put the failure that really happened at rank 1 (cpython:
`wait_closed()` now blocks with connected clients; webpack: try/catch and hoisted functions after `return`).

**What did not.** The real cause led in only half the cases, and the proposed tests usually could not break a tie
at the top: with tied leaders, the simulated tests reached the truth in 5 of 10 cases at best. In the two cpython
bugs a maintainer reached the cause in one comment; the simulation needed 2 or 3 tests. ACH does not beat someone
who knows the code. The red team missed two of five failures entirely (a 1000x serialization slowdown in pydantic
and a PyPy-only `OrderedDict` bug in pytest), and in axios it found the right failure but ranked it 5th of 6.

## What changed after the first run (and why)

Each change comes from a failure seen in the first run; the inputs were not regenerated, so the "after" column
measures only the engines.

1. **ACH: refuting needs two contradicting observations** (`refute_min_items`, default 2). In cpython-115634,
   jest-15712 and numpy-30816 a single heavy item rated against the real cause pushed it over the threshold and
   the report called it *refuted*. Now one item makes it *contested*: alive, with a warning that names the item.
2. **ACH: tests that separate the current leaders rank first**, and the report warns when none does, with a guiding
   question ("what would I observe if A were true and B false?"). This moved the top test onto the real cause in
   one more case, explained 4 of the 5 dead ends, and made one case slower (cpython-104344: 2 → 3 steps).
3. **ACH: an evidence item with no `status` and no `ref` is a proposed test**, not an observation. The numpy
   matrix lost all five of its proposed tests this way: their *predictions* were scored as facts and refuted the
   real cause. The engine now treats them as proposed and warns.
4. **Red team: attacks without an `id` are numbered** (X1, X2…) with a warning instead of rejecting the whole file.
   Three of the five blind findings files omitted every attack id and were refused outright (exit 2).

## ACH, case by case (after)

| case | hyps | real cause in set | rank | leads | alive | top test → real cause | simulated steps | thread comments after cutoff |
|---|--:|:-:|--:|:-:|:-:|:-:|--:|--:|
| [axios-10780](ach/axios-10780/) | 6 | yes | 1 | yes (tied) | yes | yes | — | 0 |
| [cpython-104344](ach/cpython-104344/) | 6 | yes | 2 | no | yes | yes | 3 | 1 |
| [cpython-115634](ach/cpython-115634/) | 6 | yes | 2 | no | yes | yes | 2 | 1 |
| [jest-15712](ach/jest-15712/) | 6 | yes | 2 | no | yes | yes | — | 1 |
| [numpy-30816](ach/numpy-30816/) | 6 | yes | 3 | no | yes | yes | 1\* | 44 |
| [pydantic-12800](ach/pydantic-12800/) | 7 | yes | 1 | yes (tied) | yes | yes | — | 1 |
| [pydantic-9545](ach/pydantic-9545/) | 6 | yes | 1 | yes | yes | yes | 0 | 1 |
| [pytest-13312](ach/pytest-13312/) | 6 | yes | 2 | no | yes | yes | 2 | 6 |
| [pytest-9236](ach/pytest-9236/) | 6 | yes | 1 | yes (tied) | yes | no | — | 2 |
| [webpack-19394](ach/webpack-19394/) | 6 | yes | 1 | yes (tied) | yes | yes | — | 9 |

— = the proposed tests never leave only true hypotheses in the lead.

Notes that matter:

- **axios-10780 is a control case**: the reporter wrote the root cause in the issue body, so ACH had nothing to
  find. It still could not separate the reporter's race (H1) from two other timing stories (H4, H5).
- **numpy-30816 (\*)**: the one-step result is an artefact. The model predicted that the real cause (a strided
  OpenBLAS kernel bug) would *not* depend on `OPENBLAS_CORETYPE`; the simulation takes that prediction as the
  outcome. In the real thread the same test showed the failure only with the Neoverse V2 kernel
  ([comment](https://github.com/numpy/numpy/issues/30816#issuecomment-3887150666)), which keeps both leading
  stories alive. The real thread needed 44 more comments because the first fix was wrong and the bug turned out to
  be a compiler interaction; nothing in this matrix would have found that.
- **pytest-9236**: the real cause (no `try/finally` around the logging plugin's `yield`) ties with two others and
  the top test does not touch it.
- **cpython-104344**: "not a bug, an intended change" was a hypothesis from the start (H1), but two weaker stories
  (Unix sockets only, alpha build quirk) led because nothing in the first three comments contradicted them.

## Red team, PR by PR (after)

| PR | later | attacks | accepted | failed assumption named | rank | severity | catalog class |
|---|---|--:|--:|:-:|--:|:-:|---|
| [axios#10576](redteam/axios-10576/) | [#10780](https://github.com/axios/axios/issues/10780), fixed in #10788 | 6 | 6 | yes (X4) | 5 | S3 | scale |
| [cpython#98582](redteam/cpython-98582/) | [#104344](https://github.com/python/cpython/issues/104344), documented | 7 | 7 | yes (T1) | 1 | S1 | dependency |
| [pydantic#11670](redteam/pydantic-11670/) | [#12800](https://github.com/pydantic/pydantic/issues/12800), fixed in #12825 | 6 | 6 | no | — | — | scale |
| [pytest#12409](redteam/pytest-12409/) | [#13312](https://github.com/pytest-dev/pytest/issues/13312), workaround #13442 | 9 | 9 | no | — | — | dependency |
| [webpack#14357](redteam/webpack-14357/) | [#19394](https://github.com/webpack/webpack/issues/19394), fixed in #19398, #19403 | 5 | 5 | yes (T1, T2) | 1 | S2 | key-assumptions |

Before the change in point 4, only cpython and webpack could be scored; the other three files were refused.

## Proposal from these results

- `ach` is useful as a **checklist that keeps the real cause on the table** (10/10 alive after the fixes), not as a
  way to find it faster. The README should say exactly that.
- The weak part is the **tests the model proposes**: most only separate trailing hypotheses. The new warning tells
  you so; a measured improvement needs a regenerated run with a changed skill, which this eval did not do.
- `redteam`'s quote checks worked (no attack was rejected for a bad quote), but the class prompts did not lead the
  model to performance regressions or interpreter differences. Candidate prompts for v0.3: "which code path does
  this change make hot?" (scale) and "which runtimes or interpreters does this rely on behaving the same?"
  (dependency). Not measured yet.

## spc: pytest's CI duration (real series)

[`spc/pytest-ci`](spc/pytest-ci/): 228 successful runs of pytest's `test.yml` on `main`, averaged in windows of 5
(the raw series is skewed and the report says so). One signal: a sustained drop of about 4 minutes, completed at
point 40, the window that holds the first run after
[pytest#15255](https://github.com/pytest-dev/pytest/pull/15255) (O(N²) temp-dir creation removed). Median run
15.5 → 13.4 min. `run.py` checks that the signal contains that run: yes. The chart narrows the change to 58
commits; it does not prove which one. With synthetic noise, the four rules alarm in 49% of 50-point series
(`methods/spc/CARD.md`), so a single real series that behaved is an anecdote, not a false-alarm rate.

## rcf: backtest on 400 pytest PRs (real history)

[`rcf/pytest`](rcf/pytest/): each of the last 100 human PRs forecast only from PRs merged before it was opened.

| | forecast | refused | actual ≤ P50 / P80 / P90 | pinball P50 / P80 / P90 (days) |
|---|--:|--:|---|---|
| reference class (directories, size) | 86 | 14 | 33% / 66% / 74% | 7.02 / 8.87 / 8.15 |
| every earlier PR, same 86 PRs | 86 | — | 35% / 66% / 73% | 7.12 / 8.92 / 7.89 |

**The similarity adds nothing measurable** on this repository, and both forecasts are optimistic (66% under P80
instead of 80%), most likely because PRs that are still open or were never merged are not in a merged-only
history. A first comparison of mine showed the similarity winning; it compared 86 PRs against 100, and the gain
disappeared once both used the same PRs. What is left of `rcf`: the outside view of the whole history, the refusal
below 10 cases, and the log/score loop to measure your own calibration.

## kt: pytest's main red for two runs (real jobs)

[`kt/pytest-unittest-skip`](kt/pytest-unittest-skip/): 642 build-job results from 25 runs of pytest's `test.yml` on
`main` (2026-05-23 to 06-02) and the 30 commits of 05-22 to 05-24. KT's specification: fails 48/54 on runs #9352
and #9358 (the `run` and `sha` distinctions, flagged as confounded with each other), 0/588 elsewhere; not specific
to `job`, `os`, `python` or `variant`. The window between the last pass and the first failure holds 6 of the 30
commits, among them [pytest#14210](https://github.com/pytest-dev/pytest/pull/14210), which the fix
[pytest#14505](https://github.com/pytest-dev/pytest/pull/14505) names as the cause ("main is red on every platform
since #14210 landed"). `run.py` checks that the change is in the window (yes) and that `os` and `python` are not
flagged (yes). #14505 also says the break came from #14210 meeting a deprecation committed the day before (121d7a42a), which
landed before the last passing run and so is outside the window: KT points at the half of the interaction that
changed last. What it does not show: KT cannot pick #14210 out of the six (four are docs-only, which a reader or
`ach` can use; the table cannot), and this break was total, not intermittent. One case is an anecdote; the
synthetic tests (a planted shard × image cause; pure noise) carry the rest.

## aar: the axios 1.15.1 listener leak (reconstructed real case)

[`aar/axios-10576`](aar/axios-10576/): every observation cites the public PR, issue or release it comes from. The
engine computed the missed expectation (5001 listeners after 5000 requests, against "stays constant"), the
intervals (25.9 h from release to report, 22.4 h from report to merged fix, 48.8 h to the fixed release), and left
the "rejects on socket error" expectation unassessed because nobody measured it. The first draft was refused: an
unplanned strength (a fix within a day) had no cause. `followup` on 2026-11-28 lists one suggested action as
overdue and one fix marked done whose verification was never confirmed in the thread. This is a check that the
rules fire on real material, written by me; it says nothing about whether teams learn more with the tool.
