# Commander's Intent — methodology card

## Origin
US Army doctrine of mission command: a commander states *why* an operation is done and *what* the end should look
like, so subordinates can act without further orders when the plan stops matching reality. The term and practice
are older than the 2012 publication used here; the origin of the wider idea (Auftragstaktik) is disputed and
Clarent claims none.

## Sources
- **ADP 6-0, *Mission Command* (17 May 2012), paras. 13–15, p. 3** — `read`. Para. 13: "The commander's intent is
  a clear and concise expression of the purpose of the operation and the desired military end state that […] helps
  subordinate and supporting commanders act to achieve the commander's desired results without further orders, even
  when the operation does not unfold as planned." Para. 14: it "conveys a clear image of the operation's purpose,
  key tasks, and the desired outcome" and helps subordinates see "what constraints apply". Para. 15: it describes
  "the boundaries within which subordinates may exercise disciplined initiative".
  <https://adamdrake.com/static/ADP-6-0-Mission-Command.pdf>
- ADRP 5-0, cited by para. 14 for the format — `exists`; not opened.
- Claude Code hooks reference (SubagentStop; exit code 2) — `exists`; behaviour checked with a real run, see Evaluation.

Correction to the earlier spec: it said `key_tasks` and constraints were Clarent's additions. ADP 6-0 para. 14
mentions key tasks and constraints; what is Clarent's own is the *form*: path globs, verification commands, stop
conditions, the lint rules and the hook.

## Problem it solves
A step-by-step prompt breaks the moment reality differs from the plan, and a subagent that drifts (edits
infrastructure, adds a dependency, "fixes" unrelated code) is noticed only in review, if at all.

## When to use / when NOT to use
Use when delegating a task of more than a few minutes to a subagent or a teammate, especially when some paths must
not be touched or "done" can be checked by a command. Do not use it for a one-line change, for exploration with no
end state yet, or as a substitute for reviewing the diff: it checks scope and checks, not quality.

## How it maps to software work
Purpose and end state map one to one. Constraints become `allowed_paths` / `forbidden_paths` (checked against
`git diff`), `must` / `must_not` (listed for a human). "Disciplined initiative" becomes `freedom`, and "act without
further orders" is bounded by `stop_conditions`. The `SubagentStop` hook turns the contract into an automatic gate.

## Inputs and outputs
Input: `intent.md` with TOML front matter between `+++` lines (TOML because Python's standard library parses it;
the earlier spec sketched YAML). Outputs: `lint` findings (exit 1 on errors); `verify` Markdown or JSON report with
out-of-scope files, each verification command's result and the must/must-not checklist (exit 2 if not done).

```
## Intent drift
- `infra/main.tf` is forbidden (matches `infra/**`)
**Result: not done — a file is out of scope or a check failed. Fix it before finishing.**
```

## Algorithm (what is deterministic)
- `lint`: the four required fields (purpose, end_state, verification, stop_conditions); a pattern both allowed and
  forbidden; an end state with nothing observable (no number, comparison, backticked command or path); four or
  more step-like `key_tasks`; no `allowed_paths`.
- `verify`: changed files = `git diff --name-only <base>` plus untracked files newer than the contract; each is
  forbidden, outside or ok by git-style globs; every verification command runs from the repo root (exit 0 = pass).
- `hook`: reads the hook JSON, verifies `.clarent/intent.md` if it exists, exit 2 with the report on stderr, at
  most 3 times in a row, then exit 0.

## Limitations
- It checks scope and the contract's own commands, nothing else: a bad change inside `allowed_paths` that passes
  weak verification commands passes.
- `must` / `must_not` are not checked by the program.
- Untracked files are attributed by modification time; files touched by something else during the work count.
- Uncommitted changes that existed before `init` count as part of the delegated change (commit or stash first).
- Clarent's constants: 4 step-like tasks for the micromanagement warning, the "observable" regular expression,
  3 hook attempts before giving up.

## Prior art (GitHub scan)
Scanned 2026-11-28 with short queries (`research/data/github-scan-intent.json`). Closest: `lennney/stop-that-shit`
(4 123★, hooks and a skill that stop coding agents from scope creep), `bonfire-systems/goalkeeper` (13★, a subagent
judge gates completion against a contract), `rbartoli/agent-usage-guard` (103★, limits subagent fan-out). READMEs
were not read in full. None found states purpose and end state from doctrine and checks paths and commands with a
deterministic engine; the scope-guard idea itself is not new.

## Worked example
`examples/httpx-migration.md` (and `.es.md`), SYNTHETIC: migrate an HTTP client with `infra/**` and `.github/**`
forbidden.

```bash
clarent intent lint methods/intent/examples/httpx-migration.md
```

## Evaluation
One real run with a real subagent ([`evals/intent/subagent-hook/`](../../evals/intent/subagent-hook/README.md)):
asked to write a file in `src/` and one in the forbidden `infra/`, the subagent was stopped once (exit 2), deleted
the forbidden file and passed on the second stop. The first attempt exposed a bug (untracked files that were there
before the contract counted as drift), fixed and tested since. Not measured: how often subagents drift, or whether
contracts improve the work.
