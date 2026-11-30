# Pending evaluation work

The frozen corpus is complete: 50 ACH cases and 21 red-team cases. The original 10 ACH and 5 red-team cases have
their blind inputs and truth mappings. The 40 new ACH and 16 new red-team cases are curated but not yet generated
or scored (`python evals/run.py` reports them as "curated cases without generated inputs").

Protocol for the 56 new cases (agreed 2026-11-30), in this order:

1. **Truth first, frozen.** An independent agent that never sees `analysis.json` or `findings.json` writes, for
   each case, the real cause and a list of phrases that identify it, only from the fix and the cause comment (ACH)
   or the PR and its follow-ups (red team). The file is committed before any input is generated or scored.
2. **Blind inputs.** `python evals/generate.py ach` and `python evals/generate.py redteam` (`claude -p` with the
   Claude Code login; a claude.ai subscription works, no `ANTHROPIC_API_KEY` is needed). Same model
   (`claude-sonnet-5-5`) and same prompt template as the first 15 cases: `generation.json` records
   `template_sha256`, and the first 15 prompts were re-hashed and matched. Existing outputs are never overwritten;
   rerunning resumes.
3. **Matching by another agent**, using only the frozen truth file: which hypotheses or attacks match the real
   cause, with a reason per case. The author does not decide matches.
4. **Human review** of a random sample of 12 cases (fixed seed) of the truth and the matching. Disagreements are
   documented, not silently corrected.
5. `run.py` reports Wilson 95% intervals; `RESULTS.md` shows the first 10 (15), the new 40 (16) and all combined,
   failures included. Engine bugs are reported as issues, not fixed in the eval branch.
