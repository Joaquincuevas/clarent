---
key: p4-runner
pillar: 4
epic: 83
title: "evals: a headless runner for Claude Code and Codex, with and without Clarent"
labels: [benchmark, area/evals, enhancement, difficulty/hard]
milestone: v1.0
---
## Context
Once `evals/bench/DESIGN.md` is agreed (previous issue in this epic), someone has to run the tasks. Both Claude Code (`claude -p`) and Codex (`codex exec`) can run without a terminal, which makes repeatable runs possible.

## Objective
`python evals/bench/run.py --agent claude|codex --arm with|without --runs N` prepares a clean checkout per task and run, starts the agent headless with Clarent's MCP server and skills enabled or absent, saves the full transcript and the final answer, and grades it with the rule from the design doc.

## Files to touch
- `evals/bench/run.py`: new; stdlib only, the agents are external commands.
- `evals/bench/tasks/`: two or three tasks from the design doc to prove the runner works.
- `evals/bench/README.md`: how to run, cost, and what it sends to which provider.
- `.gitignore`: transcripts and checkouts.

## Acceptance criteria
- [ ] The two arms differ only in Clarent being available; the prompt, model and tools are otherwise identical, and the runner logs them.
- [ ] Runs are resumable and each result file records agent version, model, seed if any, and date.
- [ ] Grading is automatic and does not use an LLM (or, if the design doc allows an LLM grader, it is blind to the arm).
- [ ] No result is published in this PR; only the runner and a dry run with a fake agent command that CI can execute.

## How to test
```bash
python evals/bench/run.py --agent fake --arm with --runs 1      # CI-safe fake agent
python evals/bench/run.py --agent claude --arm without --runs 1 --task <id>   # locally, costs tokens
```

## References
- [Claude Code headless mode](https://code.claude.com/docs/en/headless)
- [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive)
- [debug-gym](https://github.com/microsoft/debug-gym/)
