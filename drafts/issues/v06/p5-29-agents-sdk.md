---
key: p5-agents-sdk
pillar: 5
epic: 84
title: "examples: use the Clarent MCP server from the OpenAI Agents SDK"
labels: [integration, documentation, area/docs, difficulty/medium]
milestone: v0.6
---
## Context
Clarent's MCP server is only documented and tested with Claude Code (#73 and #74 cover other editors). Agent frameworks can use MCP servers too: the OpenAI Agents SDK connects to a stdio server with `MCPServerStdio`. A short, runnable example is the quickest way to show that Clarent is not tied to one client.

## Objective
An example script in which an Agents SDK agent gets a flaky-test problem, calls Clarent's `kt` and `ach` tools through `clarent mcp`, and prints the next test to run.

## Files to touch
- `examples/openai-agents-sdk/agent.py`: new.
- `examples/openai-agents-sdk/README.md`: setup (`pip install openai-agents 'clarent-methods[mcp]'`), the API key it needs, and the output of one real run.
- `docs/integrations/mcp.md`, `docs/integrations/mcp.es.md`: link the example.

## Acceptance criteria
- [ ] The example runs against the files in `methods/kt/examples/` and `methods/ach/examples/`.
- [ ] The README shows the output of a real run, with the SDK and model versions used.
- [ ] The example's dependencies are not added to `pyproject.toml`; Clarent stays stdlib-only.
- [ ] No claim that the agent does better with Clarent; that is the clarent-bench epic's job.

## How to test
```bash
pip install openai-agents 'clarent-methods[mcp]'
OPENAI_API_KEY=... python examples/openai-agents-sdk/agent.py
```

## References
- [OpenAI Agents SDK: MCP](https://openai.github.io/openai-agents-python/mcp/)
- [`docs/integrations/mcp.md`](https://github.com/Joaquincuevas/clarent/blob/main/docs/integrations/mcp.md), #73, #74
