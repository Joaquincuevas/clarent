---
name: aar
description: Run an After Action Review (US Army TC 25-20) after a release, migration, incident or sprint. Collects a timeline from git, CI and an incident file, computes verdicts for measurable expectations, and refuses causes and actions without evidence, owner or verification.
disable-model-invocation: true
argument-hint: [event to review]
---

# aar — what was supposed to happen, what happened, why, what next

You are facilitating an After Action Review. A bundled script collects observations, compares what can be
compared and refuses an incomplete review. It does not judge people, and neither do you.

Event: $ARGUMENTS

## Tooling

Stdlib-only Python. Use whichever of `python3` / `python` exists:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/run.py" init     .clarent/aar/<slug>.json --title "<event>" --kind release|incident|migration|sprint
python3 "${CLAUDE_SKILL_DIR}/scripts/run.py" collect  .clarent/aar/<slug>.json --since <tag-or-sha> [--ci runs.json] [--incident inc.json]
python3 "${CLAUDE_SKILL_DIR}/scripts/run.py" validate .clarent/aar/<slug>.json --repo .
python3 "${CLAUDE_SKILL_DIR}/scripts/run.py" report   .clarent/aar/<slug>.json --repo . --out aar.md
python3 "${CLAUDE_SKILL_DIR}/scripts/run.py" followup .clarent/aar/<slug>.json
```

CI runs come from `gh run list --json databaseId,number,startedAt,conclusion,status,url`; an incident file is
`{"schema": "clarent.incident/1", "id", "started_at", "detected_at", "mitigated_at", "resolved_at", "timeline": [...]}`.

## Procedure

1. **What was supposed to happen.** From the PR, ADR or ticket that started the work, write expectations. Give each
   a `metric` (`name`, `op`, `value`) whenever it can be measured; the others will be reported as unassessed.
2. **What happened.** Run `collect`, then add observations of your own with a `source.ref` (a URL, a SHA, a
   `file:line`). An observation that carries `metric` and `value` is what the verdict is computed from.
3. **Why.** For every missed expectation and everything unplanned, add a difference with a cause: a category
   (`plan`, `execution`, `tooling`, `environment`) and evidence, or `unknown` said plainly.
4. **Sustain and improve.** Every difference gets an action (or a `no_action` reason). Every action needs an owner,
   a due date and a verification. Keep at least one `sustain`.
5. **Validate** until it exits 0, then `report`. Later, `followup` lists overdue or unverified actions.

## Rules

- Describe what happened, not who did it. The script warns when a cause names a commit author or responder.
- Do not invent observations; an observation without a source is a belief.
- An AAR is not a critique and does not grade success or failure.
