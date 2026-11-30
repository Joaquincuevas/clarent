# Evaluation

Does a method help on real, already-solved problems? Everything here can be re-run: `python evals/run.py`
(offline, deterministic). Full results, including what did not work and what changed after the first run:
[`evals/RESULTS.md`](https://github.com/Joaquincuevas/clarent/blob/main/evals/RESULTS.md).

**Protocol in one paragraph.** For each closed bug, the issue thread is cut just before someone found the real cause.
A model (`claude -p`, no tools) writes the ACH matrix from that text alone; red team findings are written from the
PR description and diff alone. Afterwards, the author maps which hypotheses or attacks match what really happened,
with a written reason for each. One model, one run per case, ten bugs and five PRs: anecdotes with numbers, not a
benchmark.

| | before v0.2 fixes | after |
|---|:-:|:-:|
| ach: real cause among the hypotheses | 10/10 | 10/10 |
| ach: real cause leads (alone or tied) | 5/10 | 5/10 |
| ach: real cause still alive | 7/10 | **10/10** |
| ach: top recommended test separates the real cause from its best rival | 7/10 | **9/10** |
| redteam: findings file accepted by the engine | 2/5 | **5/5** |
| redteam: an accepted attack names the assumption that later failed | 2/5 | 3/5 |

Other methods, one real case each:

- **spc** on pytest's CI: one signal, in the window of the first run after a PR that removed quadratic work
  (15.5 → 13.4 min median). Synthetic noise alarms in 49% of 50-point series with all four rules.
- **rcf** on 400 pytest PRs: forecasts optimistic (66% under P80); the similarity added nothing over the whole
  history.
- **intent** with a real subagent: blocked once for a forbidden file, which the subagent then removed.
- **kt** on pytest's CI (642 job results): the 2 failing runs, not specific to os or python; the culprit PR is
  among the 6 of 30 commits in the window, and KT cannot pick it out of the six.
- **aar** on the axios 1.15.1 leak: verdicts and intervals computed; the first draft refused for a missing cause.

What this cannot show: that agents fix more bugs with Clarent, or that teams decide better. No such claim is made.
