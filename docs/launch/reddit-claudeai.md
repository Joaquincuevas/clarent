# r/ClaudeAI

Check the flair rules (e.g. "Built with Claude"). Lead with a case, not the repo. Post it as a video post: upload
`docs/assets/clarent-demo.mp4` and use the body below as the text.

**Title**

```
I turned the CIA's "Analysis of Competing Hypotheses" into a Claude Code skill that can say no, then ran it on 10 real bugs
```

**Body**

```markdown
Claude (like me) tends to lock onto the first plausible cause of a bug. Heuer's Analysis of Competing Hypotheses
(written for CIA analysts) forces the opposite: list rival causes, score each piece of evidence against all of them,
and keep the hypothesis that the *least* evidence contradicts.

Clarent makes that a deterministic engine (`clarent ach`), so Claude proposes and the engine scores, refuses evidence
without a reference, and suggests the most informative next test. It ships as a Claude Code plugin plus a plain
CLI and an MCP server; there are 8 methods now (Kepner-Tregoe, TRIZ, control charts, red team, AAR, …) plus 4 experimental ones.

Honest results on 10 closed bugs from numpy, webpack, jest, CPython and others: the real cause was among the
hypotheses in 10/10 but **led in only 5/10**. It's a discipline, not magic, and the full eval with its failures is
in the repo.

Repo: https://github.com/Joaquincuevas/clarent (Apache-2.0, stdlib only). New methods are open as good first
issues if you want to build one.
```
