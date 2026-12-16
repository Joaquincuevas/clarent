---
key: p1-route
pillar: 1
epic: 80
title: "core: `clarent route`, a deterministic method router from a problem descriptor"
labels: [agents, enhancement, area/core, difficulty/medium]
milestone: v0.6
---
## Context
An agent can only choose a method by reading the docs, and #70 adds a docs page for humans. Agents need the same decision as data: given a short description of the situation, which method fits and why, or none. Tool overload is a known MCP problem: clients do better when the server helps them pick fewer tools.

## Objective
`clarent route problem.json` reads a small descriptor (`kind`: `bug | flaky | incident | decision | estimate | design | review`, plus booleans such as `has_ci_history`, `has_hypotheses`, `has_options`) and prints the matching methods with the rule that fired, in text or `--format json`. It is a rule table, not a model, and it can answer "no method fits".

## Files to touch
- `src/clarent/route.py`: new; rules as data (a list of dicts), one function that evaluates them.
- `src/clarent/cli.py`: the `route` subcommand and usage line.
- `src/clarent/mcp_server.py`: expose `route` as a tool next to `list_methods`.
- `tests/test_route.py`: new; at least one test per rule and one for "none".
- `docs/` page from #70, if merged: link to the command.

## Acceptance criteria
- [ ] The rule table only names methods that are not experimental, and a test checks that every method it names exists.
- [ ] Output includes the rule id and a one-line reason per suggestion.
- [ ] An empty or unknown `kind` returns "none" with exit code 0, not an error.
- [ ] No claim in docs or output that routing improves results; the evaluation is a separate issue in the clarent-bench epic.

## How to test
```bash
echo '{"kind": "flaky", "has_ci_history": true}' > /tmp/p.json
PYTHONPATH=src python -m clarent route /tmp/p.json --format json
python tools/test_all.py
```

## References
- #70 ("Which method should I use?"), the human-facing version.
- [MCP SEP-1300: tool filtering](https://github.com/modelcontextprotocol/modelcontextprotocol/issues/1300)
- [cc-thinking-skills](https://github.com/tjboudreaux/cc-thinking-skills), a router built from prompts, for contrast.
