---
key: p1-mcp-structured
pillar: 1
epic: 80
title: "mcp: return the method's JSON report as `structuredContent` and declare `outputSchema`"
labels: [agents, enhancement, area/core, difficulty/medium]
milestone: v0.6
---
## Context
`run_method()` in `src/clarent/mcp_server.py` returns `exit_code`, `stdout` and `stderr`, so an MCP client gets a report as a string even when the method can print JSON. The MCP specification lets a tool declare an `outputSchema` and return the matching object as `structuredContent`, next to a text block for clients that do not read it.

## Objective
When the call asks for `--format json` (or a new `structured: true` argument adds it), the tool returns the parsed report as `structuredContent` and keeps the text block. Tools declare an `outputSchema` built from the files under `schemas/`.

## Files to touch
- `src/clarent/mcp_server.py`: parse stdout as JSON when the format is JSON, return both forms; declare `outputSchema` per tool.
- `tests/test_mcp.py`: cover a structured and a text call, and a JSON-parse failure (falls back to text, no crash).
- `docs/integrations/mcp.md`, `docs/integrations/mcp.es.md`: describe the structured result.

## Acceptance criteria
- [ ] A structured call to `ach` with `score <file> --format json` returns `structuredContent` that equals `json.loads(stdout)`.
- [ ] Text-only calls return exactly what they return today.
- [ ] Tests that need the `mcp` package are skipped when it is not installed, as the current MCP tests are.
- [ ] Depends on the schema issue in this epic; if it has not landed, open the PR as a draft.

## How to test
```bash
pip install -e '.[mcp]'
python tools/test_all.py
npx @modelcontextprotocol/inspector --cli clarent mcp --method tools/list
```

## References
- [MCP spec: tools, structured content and output schema](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [MCP Inspector CLI smoke testing](https://github.com/modelcontextprotocol/inspector/blob/main/docs/cli-smoke-testing.md)
