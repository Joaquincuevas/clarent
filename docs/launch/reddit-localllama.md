# r/LocalLLaMA

The sub cares about local models and doesn't want Claude-only tools. Lead with: works with any model, any agent or
none, and the MCP server.

**Title**

```
Deterministic "thinking tools" for any local model via MCP: ACH, Kepner-Tregoe, TRIZ, control charts (stdlib Python, no LLM inside)
```

**Body**

```markdown
Small models are bad at holding several hypotheses at once and at refusing their own weak evidence. Instead of a
longer prompt, I moved the method into code: Clarent is a set of stdlib-only Python engines for classic methods
(CIA's Analysis of Competing Hypotheses, Kepner-Tregoe IS / IS NOT, TRIZ contradiction matrix, Shewhart control
charts, red team, reference-class forecasting, After Action Review, Commander's Intent).

The model only proposes JSON (hypotheses, evidence, findings); the engine scores, validates and rejects. That means
it works the same with a local 8B model through any MCP client (`pip install 'clarent-methods[mcp]'`,
`clarent mcp`), or with no model at all from the CLI.

I haven't benchmarked local models with it (the published evals use one hosted model, one run per case, and include
the failures). If someone wants to run `evals/run.py` with a local model and compare, I'd love that as a PR.

https://github.com/Joaquincuevas/clarent (Apache-2.0)
```
