---
key: p1-agents-skills
pillar: 1
epic: 80
title: "plugin: also build `.agents/skills/` for Codex and Copilot from the same sources"
labels: [agents, integration, enhancement, area/plugin, difficulty/medium]
milestone: v0.6
---
## Context
`tools/build_plugin.py` generates `plugins/claude-code/` from each method's `skill/` folder. Agent Skills (`SKILL.md` with YAML front matter) is now an open format read by other agents, including GitHub Copilot and VS Code agents, so the same skills could reach them without a second copy to maintain.

## Objective
`clarent init --agents-skills` (or a build option) writes the non-experimental skills into `.agents/skills/<id>/SKILL.md` in the user's project, following the Agent Skills spec, from the same sources as the Claude Code plugin.

## Files to touch
- `tools/build_plugin.py`: factor the per-skill rendering so it can write a second layout.
- `src/clarent/init.py`: the option that writes `.agents/skills/` into a project.
- `tests/test_init.py` (or a new test file): check the files, front matter keys and that experimental methods are excluded.
- `docs/integrations/` page (en + es): where the files go and which agents were tested.

## Acceptance criteria
- [ ] The generated `SKILL.md` files pass the Agent Skills reference validator (`skills-ref validate`) or, if it cannot run in CI, a test that checks the required front matter fields.
- [ ] Claude Code plugin output does not change (`python tools/build_plugin.py --check` passes).
- [ ] Docs say which agents you actually tried and mark the rest "not tested".

## How to test
```bash
python tools/test_all.py
python tools/build_plugin.py --check
cd /tmp && mkdir demo && cd demo && PYTHONPATH=~/clarent/src python -m clarent init --agents-skills && ls .agents/skills
```

## References
- [Agent Skills specification](https://agentskills.io/) and [agentskills/agentskills](https://github.com/agentskills/agentskills)
- [GitHub Docs: agent skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills), [VS Code: agent skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)
