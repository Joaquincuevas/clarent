# Pending evaluation work

The frozen corpus is complete: 50 ACH cases and 21 red-team cases. The original 10 ACH and 5 red-team outputs are already present. The 40 new ACH and 16 new red-team cases have not been generated or scored.

## 1. Generate blind outputs when API credit is available

From the repository root, with Python 3.11+, Claude Code on `PATH`, and `ANTHROPIC_API_KEY` already set, run in Bash. The generator uses `claude-sonnet-5-5`. Explicit case IDs preserve the existing outputs and allow resuming.

```bash
: "${ANTHROPIC_API_KEY:?ANTHROPIC_API_KEY must be set}"
for suite in ach redteam; do
  output=analysis.json
  [[ "$suite" == redteam ]] && output=findings.json
  cases=()
  for d in "evals/$suite"/*/; do
    [[ -f "${d}case.json" && ! -f "${d}${output}" ]] && cases+=("$(basename "$d")")
  done
  if (("${#cases[@]}")); then
    python evals/generate.py "$suite" "${cases[@]}" || break
  fi
done
```

| Suite | Planned Claude calls | Est. input tokens | Est. output tokens |
|---|---:|---:|---:|
| ACH | 40 | 120,176 | 79,662 |
| Red team | 16 | 74,306 | 32,346 |
| **Total** | **56** | **194,482** | **112,008** |

The generator invokes `claude -p` once per pending case (56 invocations before any smoke test or retries). Input estimates use the generator's actual prompts built offline, at roughly four characters per token. Output estimates use the mean character count of the saved baseline `analysis.json` or `findings.json` files per suite, scaled to the pending cases at the same rate. These estimates do not include CLI or system-prompt overhead.

## 2. Map, score, and report

- Map the generated hypotheses and findings to the frozen ground truth without editing the blind outputs, then run `python evals/run.py`.
- Update `RESULTS.md` with the existing metrics, confidence intervals, failures, and comparison with the original 10 ACH and 5 red-team cases.
- Report any engine bugs separately without changing the engine.
- Run `python evals/run.py --check` against the expanded results.
