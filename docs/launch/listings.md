# Listings: registries, directories and beginner-issue sites

One submission each; none of these has been sent yet. The repo URL everywhere is
`https://github.com/Joaquincuevas/clarent`.

**One-liner (use it wherever a short description is asked for):**

```
Classic decision and engineering methods (CIA's ACH, Kepner-Tregoe, TRIZ, control charts) as deterministic, stdlib-only Python tools for developers and AI agents: CLI, MCP server, Claude Code plugin and GitHub Action.
```

## goodfirstissue.dev

Submit through the form on the site. Clarent meets its requirements: 11 contributors (≥ 10), about 30 open
`good first issue` issues (≥ 3), README with setup, CONTRIBUTING.md, Apache-2.0, commits this week.

## up-for-grabs.net

New file `_data/projects/clarent.yml` on the `gh-pages` branch of `up-for-grabs/up-for-grabs.net` (GitHub web
editor → Create new file → Propose changes):

```yaml
name: Clarent
desc: Classic decision and engineering methods (CIA's ACH, Kepner-Tregoe, TRIZ, control charts) as deterministic Python tools for developers and AI agents.
site: https://github.com/Joaquincuevas/clarent
tags:
  - python
  - cli
  - mcp
  - ai-agents
  - decision-making
  - documentation
upforgrabs:
  name: good first issue
  link: https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue
```

PR title: `Add Clarent`

## awesome-for-beginners

One entry in `data.json` of `MunGell/awesome-for-beginners`, in `repositories`, alphabetically:

```json
{
  "name": "Clarent",
  "link": "https://github.com/Joaquincuevas/clarent",
  "label": "good first issue",
  "technologies": ["Python"],
  "description": "Classic decision and engineering methods (CIA's ACH, Kepner-Tregoe, TRIZ) as small, tested Python tools for developers and AI agents. Issues spell out the core, the sources and the acceptance criteria."
}
```

PR title: `Add Clarent (Python)`

## awesome-claude-code

They take submissions through their resource form, not PRs. Clarent is older than their 14-day minimum.

- **Name:** Clarent
- **Category:** Agent Skills (it also ships as a plugin and an MCP server)
- **Link:** https://github.com/Joaquincuevas/clarent
- **Author:** Joaquin Cuevas · https://github.com/Joaquincuevas
- **License:** Apache-2.0
- **Description:**

```
Classic methods as skills that call deterministic engines: CIA's Analysis of Competing Hypotheses ranks rival causes of a bug and refuses evidence without a reference, Kepner-Tregoe narrows an intermittent CI failure, TRIZ answers "improve X without worsening Y", control charts tell a real CI shift from noise. The engines are stdlib Python with tests; the eval on real bugs, failures included, is in the repo.
```

The form's checklist items are statements about you and the project; tick them yourself.

## Official MCP Registry

After releasing 0.4.1 to PyPI (the README with the `mcp-name` line must be on PyPI), from the repo root:

```bash
mcp-publisher login github
mcp-publisher publish
```

Check: `curl "https://registry.modelcontextprotocol.io/v0.1/servers?search=clarent"`.

## MCP directories

Glama (glama.ai), Smithery (smithery.ai), PulseMCP (pulsemcp.com) and mcp.so each have a submit or "add server"
page. Use the one-liner and:

- **Install:** `pip install 'clarent-methods[mcp]'`, then `clarent mcp` (stdio), or
  `uvx --from 'clarent-methods[mcp]' clarent-methods mcp`
- **Tools:** one per method; no API keys, no network.
- **Docs:** https://joaquincuevas.github.io/clarent/integrations/mcp/

## awesome-mcp-servers

`punkpeye/awesome-mcp-servers` asks for a Glama listing first. Once Glama lists Clarent, add this line under the
category that fits best (developer tools), alphabetically, with the Glama badge their guide gives:

```markdown
- [Joaquincuevas/clarent](https://github.com/Joaquincuevas/clarent) 🐍 🏠 🍎 🪟 🐧 - Classic decision and engineering methods (CIA's ACH, Kepner-Tregoe, TRIZ, control charts) as deterministic tools: the agent proposes, the engine scores and can refuse.
```
