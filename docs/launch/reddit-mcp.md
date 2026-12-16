# r/mcp

Video post: upload `docs/assets/clarent-demo.mp4`, then this text.

**Title**

```
An MCP server where the tools can say no: CIA's ACH, Kepner-Tregoe and TRIZ as deterministic engines
```

**Body**

```markdown
Most "reasoning" MCP servers hand the model a prompt. Clarent's tools are engines: the model sends hypotheses and
evidence, and `ach` (Heuer's Analysis of Competing Hypotheses) ranks the causes by contradicting evidence, refuses
evidence without a reference and names the most informative next test. Same idea for Kepner-Tregoe on a flaky CI
failure, the TRIZ contradiction matrix, control charts on CI duration, a red-team catalog and After Action Review.

- Stdio server, one tool per method, no API keys, no network, stdlib Python
- `pip install 'clarent-methods[mcp]'` then `clarent mcp`
- Also a plain CLI, a Claude Code plugin and a GitHub Action

On 10 closed bugs the real cause was among the hypotheses 10/10 but ranked first in only 5/10; the eval with its
failures is in the repo.

https://github.com/Joaquincuevas/clarent (Apache-2.0). New methods are open as good first issues.
```
