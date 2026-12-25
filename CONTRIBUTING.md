# Contributing to Clarent

Thanks for helping! Clarent already has outside contributors. Methods, fixes, translations, docs and real worked
examples all count, and everyone is listed in the README's contributors table.

## From zero to your first PR (~15 minutes)

1. **Pick an issue** from the [good first issues](https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue)
   and comment to claim it. Each issue has acceptance criteria; new methods follow the template in #30.
2. **Get an environment.** Either:
   - [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Joaquincuevas/clarent?quickstart=1)
     (the devcontainer installs Clarent in editable mode and runs the whole test suite on startup), or
   - locally, with Python ≥ 3.11 and nothing else:
     ```bash
     git clone https://github.com/<you>/clarent && cd clarent
     python -m pip install -e ".[mcp]"     # the extra is only for the MCP server tests
     ```
3. **Run the checks: one command each.**
   ```bash
   python tools/test_all.py                     # core + every method, stdlib unittest
   PYTHONPATH=src python -m clarent doctor      # manifests, cards, sources
   ```
4. **Change, test, commit** on a branch, signing off each commit (`git commit -s`, see *Commits and sign-off*).
5. **Open the PR** with `Closes #N`. CI runs the tests on Linux and Windows, `doctor`, the plugin/demo/README checks
   and the evals check. Fork PRs need a maintainer click to start CI; you'll get a first review within 48 hours.

Stuck? Ask in the issue or in [Discussions → Q&A](https://github.com/Joaquincuevas/clarent/discussions/categories/q-a).

## Architecture in one page

```
methods/<id>/                 one self-contained method
├── method.toml               id, status, surfaces (cli/skill/mcp/action), sources with verification levels
├── CARD.md                   what it solves, procedure, limitations, sources (doctor checks the sections)
├── clarent_<id>/             the engine: stdlib only, exposes main(argv) -> int
├── tests/  examples/         unittest + runnable examples (SYNTHETIC ones are labelled)
└── skill/                    Claude Code skill (optional; required for beta)

src/clarent/
├── registry.py               discovers methods/*/method.toml, validates manifests (doctor)
├── cli.py                    `clarent list | doctor | init | hook | mcp | <method> …` → dispatches to the engine
├── mcp_server.py             exposes methods with surfaces.mcp = true as MCP tools (optional `mcp` extra)
├── hooks.py, init.py         optional Claude Code hooks and `clarent init`
tools/build_plugin.py         generates plugins/claude-code/ from the methods (never edit the plugin by hand)
action.yml                    GitHub Action that runs methods on pull requests
docs/ (MkDocs) · docs/playground/ (Pyodide, in-browser) · evals/ (published evals) · research/ (catalog, in Spanish)
```

- **The method is the unit.** Almost every contribution touches one `methods/<id>/` folder and nothing else.
  `clarent doctor <id>` tells you what is missing.
- **Determinism is the rule:** an engine validates, computes or rejects; there is no LLM call in any engine.
- **Surfaces are generated or thin:** the CLI dispatches to `main(argv)`, the MCP server and the plugin read
  `method.toml`. That's why the plugin is built, not edited.
- **Bilingual by design:** user-facing output goes through each method's `i18n.py`, and README/README.es and the docs
  are checked to stay in sync (`tools/check_readmes.py`).

## Playground development

The static Playground lives at `docs/playground/index.html`, served at
`/clarent/playground/` by the existing MkDocs deployment. It runs the unmodified
ACH, TRIZ matrix, redteam, and kt packages in Pyodide 0.27.7 in a Web Worker.
There is no server-side execution or analytics. Runtime files download from
jsDelivr (so the first visit needs a connection); analysis inputs are not sent
to the CDN or persisted. The UI supports English and Spanish (`?lang=es`),
light/dark mode, and narrow screens. Case text stays in its original language.

After changing any bundled method, ACH eval, package version, or the browser
adapter, regenerate and commit the assets:

```bash
python tools/build_playground.py
python tools/build_playground.py --check
```

The reproducible archive contains the exact repository bytes, including TRIZ's
data and license. Its manifest records the package version, each source hash,
and the archive hash; the worker checks the archive hash before importing it.
The check detects modified, added, and removed sources and stale cases.
Only `bridge.py` adapts JSON transport and the browser's virtual filesystem;
all validation, scoring, sensitivity, and principle lookup stay in the engines.
For redteam, paste the real target file texts as a filename-to-text JSON map:
quotes and `file:line` references cannot be checked from findings alone.
The browser ignores the findings' host `root` and uses an isolated, freshly
cleared virtual directory for every run.

Run the browser smoke test with the same dependencies and site as CI:

```bash
python -m pip install -r docs/requirements.txt -r tests/playground-requirements.txt
python -m playwright install --with-deps chromium
mkdocs build --strict
python tools/playground_smoke.py
```

The smoke test serves the built site under `/clarent/`, downloads real Pyodide,
compares every real ACH case and the TRIZ/redteam reports to native Python,
and checks CLI export, rejected findings, invalid input, mobile layout,
language/theme controls, no analysis uploads, and runtime download failure.
It does not mock the engines or depend on a deployed Pages site.

Thanks for helping. Clarent grows by **one method at a time**, and each method is a self-contained folder.

## The house rules

1. **Deterministic core.** The method must compute, validate or reject something with no LLM involved. If it cannot, it is a prompt — good prompts belong in a prompt collection, not here.
2. **No invented sources.** Every source in `method.toml` is marked `read`, `exists`, `blocked` or `unverified`. If you did not open it, say so. `clarent doctor` enforces the vocabulary.
3. **Evidence discipline.** Anything a method treats as a fact must carry a `ref` the reader can follow.
4. **Say what is yours.** Constants, weights and thresholds that are not in the original source must be listed under *Limitations* in the card.
5. **Prior art first.** Re-run `tools/github_scan2.py` for your method and record the result in the card. Duplicating a well-maintained repo is not a contribution we can merge.
6. **No performance claims without an eval.** A null result is welcome.

## Add a method (about an afternoon for a small one)

```bash
# 1. open a "New method" issue first, so nobody duplicates your work
mkdir -p methods/<id>/{<module>,skill,tests,examples}
cp templates/methodology-card.md methods/<id>/CARD.md      # fill every section
cp methods/ach/method.toml methods/<id>/method.toml         # edit: id, name, sources, novelty, surfaces
# 2. write the engine in methods/<id>/<module>/ (stdlib only) exposing main(argv) -> int
# 3. write tests (unittest) and at least one runnable example
# 4. check everything
python tools/test_all.py
PYTHONPATH=src python -m clarent doctor <id>
# 5. if you ship a skill, regenerate the Claude Code plugin and commit the result
python tools/build_plugin.py
```

Use `methods/ach/` as the reference layout. Skill descriptions must stay under 300 characters: they are loaded into the context of every session.

A method merged with only its engine, tests and card gets `status = "experimental"`: `clarent list` and `doctor` show it, but it stays out of the Claude Code plugin and the README method counts. It moves to `beta` once it has a skill, Spanish output and a Spanish example, the MCP surface, a docs page in the nav (en/es) and a demo in `tools/gen_demo.py`.

## Smaller contributions (good first issues)

Open ones are listed under the [`good first issue` label](https://github.com/Joaquincuevas/clarent/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). Larger pieces of work, one issue per method that is specified but not yet implemented, carry [`new-method`](https://github.com/Joaquincuevas/clarent/issues?q=is%3Aissue+is%3Aopen+label%3Anew-method) and [`help wanted`](https://github.com/Joaquincuevas/clarent/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22). Comment on an issue to claim it. The drafts those issues were created from are in [`research/issues/`](research/issues/).

- Add a **translation** of a method's messages (see `methods/ach/clarent_ach/i18n.py`).
- Add a **worked example** from a real, public, closed bug (link the issue; no private data).
- **Verify a source** currently marked `unverified` in `research/catalog.md`, and upgrade its level with the passage you read.
- Add a **worked example** for `redteam`: a real, public design doc or PR (saved as files) with a `findings.json` whose quotes the engine accepts; or a **rule** (for `spc`, once it exists) — each one is a small set of files.
- Challenge the **attack catalog** of `redteam` (`methods/redteam/clarent_redteam/catalog.py`): the six classes are fixed on purpose, so a proposed change starts with an issue showing a design where the six classes missed something that mattered.
- Improve a **limitation**: found a case where a method misleads? Open an issue with the input that shows it.

## Commits and sign-off

Use the [Developer Certificate of Origin](https://developercertificate.org/): sign commits with `git commit -s`. Keep commits small and the message focused on *why*.

## Tests

`python tools/test_all.py` runs the core tests and every method's tests (stdlib `unittest`, no installs). CI also runs `clarent doctor` and checks that `plugins/claude-code/` is up to date.
