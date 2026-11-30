# Clarent eval

Does a Clarent method help on real, already-solved problems? This folder holds the cases, the exact inputs, the
outputs and the scripts, so anyone can re-run the scoring. Results and their limits: [RESULTS.md](RESULTS.md).

```bash
python evals/run.py            # offline, stdlib only, deterministic: tables + results.json + out/*.md
python evals/run.py --check    # CI: fail if results.json is out of date
python evals/fetch.py          # optional, needs gh: rebuild ach/*/context.md from GitHub
python evals/generate.py ach   # optional, needs the claude CLI: regenerate the blind inputs (results will differ)
```

## Protocol

**ACH (10 closed bugs).** For each issue, `case.json` fixes a *cutoff*: the moment just before someone in the thread
found the real cause. `fetch.py` copies the issue and every comment before the cutoff into `context.md`, verbatim.
`generate.py` gives a model (`claude -p`, no tools, no MCP, no settings) only the `ach` skill and that context and
saves the matrix it writes as `analysis.json`. The model never sees the rest of the thread, the fix or the truth.
Afterwards, and only then, `case.json` records which of its hypotheses match the real cause (`truth_hypothesis`,
with a note on each judgement). `run.py` scores the frozen matrix with the engine and measures:

- whether the real cause is in the hypothesis set, its rank, whether it leads and whether it is still alive;
- whether the top recommended test separates the real cause from its strongest rival;
- *simulated steps*: run the top test, take as its outcome what the real cause predicted, re-score, repeat until only
  true hypotheses lead. This assumes each test is as informative as its ratings say: an upper bound, not a real run.
- for comparison, how many comments the real thread needed after the cutoff to reach the cause.

**KT (real job results).** `kt/<case>/runs.csv` holds one row per CI job copied from the GitHub API and
`changes.json` the commits of those days; `case.json` names the change the fix later identified as the cause.
`run.py` checks that the change falls in KT's window (last pass, first failure] and that the dimensions the fix
says are irrelevant are not flagged. No model is involved.

**Red team (5 merged PRs that later needed a revert, a fix or a docs change).** The model gets the `redteam` skill,
the PR description and the diff (`description.md`, `change.diff`, both copied from GitHub) and writes
`findings.json`. `case.json` records the assumption that really failed, the catalog class it belongs to, and which
attacks name it (`truth_attacks`). `run.py` reports whether the engine accepted that attack, its rank and severity.

## What this can and cannot show

- One model wrote every input, once per case, with a fixed prompt (`generation.json` records model, date and a
  hash of the prompt). Another run, model or human would write different matrices.
- I (the author) chose the cases, the cutoffs and the truth mappings, knowing the answers. Each mapping is written
  down with its reason so it can be disputed.
- The comparison with the thread is in *comments*, which are not experiments; it is a rough proxy.
- Ten bugs and five PRs are anecdotes, not a benchmark.

Copied GitHub text (issue threads, PR descriptions and diffs) keeps its link and its original license; it is here
only so the eval can be re-run.
