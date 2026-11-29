# Quick start

Python 3.11 or newer. The core and every method use only the standard library.

```bash
pip install clarent-methods
clarent list
clarent ach init analysis.json && clarent ach score analysis.json
```

## In Claude Code

```text
/plugin marketplace add Joaquincuevas/clarent
/plugin install clarent-methods@clarent
```

Then `/clarent-methods:ach the checkout test fails 1 in 8 runs`, `/clarent-methods:redteam docs/adr-014.md`,
`/clarent-methods:spc .github/workflows/ci.yml` and so on. Skills are manual (`disable-model-invocation`): they cost
no context until you call them.

## Set up the integrations in a project

```bash
clarent init --dry-run      # see what it would do
clarent init                # asks before each change; --yes to accept all
```

It can add the optional [hooks](integrations/hooks.md), register the [MCP server](integrations/mcp.md)
(`pip install 'clarent-methods[mcp]'`) and write the [GitHub Action](integrations/github-action.md) workflow.

## Every method from the command line

```bash
clarent ach init analysis.json && clarent ach score analysis.json
clarent redteam check findings.json
clarent spc chart --from-gh-runs ci.yml --window 5
clarent intent init && clarent intent verify
clarent rcf build history.json --gh OWNER/REPO && clarent rcf forecast history.json --exclude-author 'app/*'
clarent aar init aar.json --kind release && clarent aar report aar.json
clarent triz-matrix lookup latency "Device complexity"
```

Add `--lang es` before the method name for Spanish output.
