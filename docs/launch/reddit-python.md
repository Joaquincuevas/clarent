# r/Python (Showcase)

r/Python asks showcase posts to use these three headings; check the current rules and flair before posting.

**Title**

```
Clarent: CIA, US Army and Toyota decision methods as small stdlib-only Python tools (ACH, Kepner-Tregoe, TRIZ)
```

**Body**

```markdown
## What My Project Does

Clarent turns classic methods into commands that compute: `clarent ach` ranks rival causes of a bug by how much
evidence contradicts each one and refuses evidence without a reference; `kt` narrows an intermittent CI failure
with IS / IS NOT; `triz-matrix` returns Altshuller's inventive principles for "improve X without worsening Y"; `spc`
tells a real shift in CI duration from noise. Eight methods plus four experimental ones, about 390 tests, Python
≥ 3.11 with no dependencies.

## Target Audience

Developers debugging hard problems or making design decisions, and people building AI agents who want a step that
the model can't talk its way past. It works as a CLI on its own, and also as an MCP server, a Claude Code plugin and
a GitHub Action. Alpha, used on real bugs; the eval with failures is in the repo.

## Comparison

Prompt libraries and "thinking skills" describe these methods to a model; Clarent's engines do the scoring and
validation deterministically, with no model inside. Compared with general decision-matrix tools, each command
implements one documented method with its sources and refuses input that doesn't meet it.

Repo: https://github.com/Joaquincuevas/clarent (Apache-2.0). 48-second video: https://joaquincuevas.github.io/clarent/assets/clarent-demo.mp4
New methods are open as good first issues with acceptance criteria.
```
