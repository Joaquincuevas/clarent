---
name: kt
description: Specify an intermittent CI failure Kepner-Tregoe style (IS / IS NOT on what, where, when, magnitude) from a table of runs, list the distinctions and the changes before the first failure, then hand them to ach as evidence.
disable-model-invocation: true
argument-hint: [failing test or job]
---

# KT — Problem Analysis, IS / IS NOT

You are specifying a failure before guessing its cause. The engine does the counting and the statistics; your job
is to give it honest rows and to keep the distinction "this is where it fails" apart from "this is why".

Problem: $ARGUMENTS

## Tooling

The engine is stdlib-only Python. Run it with whichever of `python3` / `python` exists:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/run.py" analyze .clarent/kt/runs.csv --outcome failed --time started --changes .clarent/kt/changes.json
python3 "${CLAUDE_SKILL_DIR}/scripts/run.py" to-ach  .clarent/kt/runs.csv --outcome failed --time started --changes .clarent/kt/changes.json --out .clarent/ach/<slug>.json
```

Add `--lang es` before the subcommand for Spanish output. `--format json` gives the report as JSON.

## Procedure

1. **Collect rows.** One row per run or job, from real data only (`gh run list`, `gh run view --json jobs`, the
   CI's API, a test report). Columns: the outcome (`failed` 1/0), an ISO time, and every dimension you can get:
   os, python, shard, runner image, job, branch, hour, test position. Do not fill a cell you did not observe;
   leave it empty.
2. **Collect changes.** Commits (`git log --format='%H %cI %s'`), dependency bumps, runner image rollouts, config
   edits, each as `{id, at, text, ref}` in `changes.json`.
3. **Analyze.** Run `analyze`. Read the warnings first: refused values, confounded dimensions, skipped columns.
4. **Read the specification.** The IS column is where it fails; the IS NOT column is where it could fail and does
   not. Both matter: a cause that cannot explain the IS NOT side is wrong.
5. **Hand over to ACH.** Run `to-ach --out .clarent/ach/<slug>.json` (or `--into` an analysis you already have),
   add any rival cause the data cannot see, then follow the `ach` skill: rate every evidence row against every
   hypothesis, score, run the next test.
6. **Verify.** Revert or reproduce the leading change before calling it the cause.

## Reporting

Paste the specification line and the IS / IS NOT table. Call distinctions distinctions and changes changes;
never present either as the cause. Mention every warning that appears.

## Rules

- No invented rows, values or changes. A run you did not see is not a row.
- Do not drop dimensions or rows to make a distinction appear, and do not lower `--min-n` or raise `--alpha`
  without saying so in the report.
- Two dimensions flagged as confounded stay a tie until you find rows where they differ.
