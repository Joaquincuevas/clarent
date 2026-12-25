# Clarent<!-- id: title -->

English | [Español](https://github.com/Joaquincuevas/clarent/blob/main/README.es.md)

[![ci](https://github.com/Joaquincuevas/clarent/actions/workflows/ci.yml/badge.svg)](https://github.com/Joaquincuevas/clarent/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/clarent-methods.svg)](https://pypi.org/project/clarent-methods/)
[![docs](https://img.shields.io/badge/docs-joaquincuevas.github.io%2Fclarent-informational)](https://joaquincuevas.github.io/clarent/)
[![try it in your browser](https://img.shields.io/badge/playground-try%20in%20browser-ff8c00)](https://joaquincuevas.github.io/clarent/playground/)
[![MCP server](https://img.shields.io/badge/MCP-server-6e56cf)](https://joaquincuevas.github.io/clarent/integrations/mcp/)
[![clarent MCP server – quality and maintenance score on Glama](https://glama.ai/mcp/servers/Joaquincuevas/clarent/badges/score.svg)](https://glama.ai/mcp/servers/Joaquincuevas/clarent)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](#install)
[![license: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![python: >=3.11](https://img.shields.io/badge/python-%E2%89%A53.11-blue.svg)](pyproject.toml)
[![good first issues](https://img.shields.io/github/issues/Joaquincuevas/clarent/good%20first%20issue?color=7057ff&label=good%20first%20issues)](https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
<!-- ALL-CONTRIBUTORS-BADGE:START - Do not remove or modify this section -->
[![All Contributors](https://img.shields.io/badge/all_contributors-13-orange.svg?style=flat-square)](#contributors-)
<!-- ALL-CONTRIBUTORS-BADGE:END -->

**Classic decision, optimization and engineering methods — as tools that compute, not prompts that sound smart.**

When a flaky test, an outage or a design trade-off has several plausible answers, Clarent runs the classic method on your evidence (ACH, Kepner-Tregoe, TRIZ, SPC and more) and returns a result you can check: which hypothesis survives, where the failure lives, which test to run next.

Try it in one command, nothing to install but [uv](https://docs.astral.sh/uv/):

```bash
uvx --from clarent-methods clarent triz-matrix lookup latency "Device complexity"
```

No terminal? The same engines run in the [browser playground](https://joaquincuevas.github.io/clarent/playground/).

Need an [ACH matrix online](https://joaquincuevas.github.io/clarent/ach-matrix-online/) with no code or install? Build, score and share one in your browser.

![clarent ach scoring the flaky-test example, then listing the next tests to run](https://raw.githubusercontent.com/Joaquincuevas/clarent/main/docs/demo/ach.gif)

<sub>Real output of `clarent ach` on the synthetic flaky-test example; only typing speed and pauses are staged ([`docs/demo/make_ach_gif.py`](docs/demo/make_ach_gif.py) regenerates it).</sub>

## Contribute<!-- id: contribute-now -->

Clarent has outside contributors and wants more. **A method, a fix, a translation, a docs page or a real example
all count**, and every contributor is listed below.

- 🟢 [Good first issues](https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue): new methods (Pugh,
  Key Assumptions Check, Delphi, Ishikawa, bow-tie, House of Quality, Design Structure Matrix…), docs and Spanish
  translations, each with acceptance criteria.
- 🌱 [First-timers-only](https://github.com/Joaquincuevas/clarent/labels/first-timers-only): issues kept for people
  who have never contributed here. Comment to claim one before you start.
- ⚡ [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Joaquincuevas/clarent?quickstart=1):
  the tests run when the container starts.
- 🗺️ [ROADMAP.md](ROADMAP.md) · [CONTRIBUTING.md](CONTRIBUTING.md) ·
  [Discussions](https://github.com/Joaquincuevas/clarent/discussions)

## Quick start<!-- id: quickstart -->

```bash
pip install clarent-methods                  # Python >= 3.11, no dependencies
curl -O https://raw.githubusercontent.com/Joaquincuevas/clarent/main/methods/ach/examples/flaky-test.json
clarent ach score flaky-test.json            # rank the rival causes of a flaky test by contradicting evidence
clarent ach next flaky-test.json             # the next experiment that tells the leaders apart
clarent triz-matrix lookup latency "Device complexity"   # no input file needed
```

Real output of `ach score` (excerpt) and `ach next`, on the synthetic flaky-test example:

```text
Leader(s): H1, H5 (margin over the next: 21)
This is a ranking of inconsistencies, **not a probability**.

T1  priority=36.0  for=H5  against=H1
    Reproducing serially with the same random order as the failure (pytest-randomly --randomly-seed=<seed of run #8812>) also fails
T2  priority=9.0  for=H1  against=-
    Changing the fixture from scope=session to scope=function removes the failures in 200 runs with '-n 4'
```

### ▶ [Try it in your browser](https://joaquincuevas.github.io/clarent/playground/)<!-- id: try-it -->

ACH, TRIZ, red team and kt run on the real Python engines inside your browser tab (Pyodide): ten real ACH bugs and a real pytest CI failure are preloaded, nothing is installed and nothing is uploaded.

## What is Clarent?<!-- id: what-is -->

People and AI agents tend to anchor on the first plausible hypothesis. Proven methods exist (CIA, army, Toyota, NASA, Soviet TRIZ), but they live in manuals.
Clarent turns them into commands that compute (a deterministic engine, no LLM involved), not prompts:

| Command | Origin | What it does |
|---|---|---|
| `clarent ach` | Analysis of Competing Hypotheses, CIA (Heuer) | Ranks rival causes by how much evidence contradicts them and suggests the next test to run. |
| `clarent redteam` | Red Teaming, US Army (UFMCS) | Attacks a design doc or PR and rejects every attack that is not quoted from the text. |
| `clarent triz-matrix` | TRIZ contradiction matrix, Altshuller (USSR) | Given "improve X without worsening Y", returns the inventive principles from the 1973 table. |
| `clarent spc` | Statistical Process Control, Shewhart / Western Electric | Tells a real shift in CI duration or failure rate from noise and names the candidate commits. |
| `clarent intent` | Commander's Intent, US Army (ADP 6-0) | Delegates with purpose, end state and limits, then checks the change stayed inside them. |
| `clarent rcf` | Reference Class Forecasting (Kahneman & Tversky; Flyvbjerg) | "How long will this take?" from your own PR history, outside view first. |
| `clarent aar` | After Action Review, US Army (TC 25-20) | Reviews a release or incident with computed verdicts and no action without an owner and a check. |
| `clarent kt` | Kepner-Tregoe Problem Analysis (IS / IS NOT) | Specifies an intermittent CI failure: where it fails and where it could but does not, since when, and the changes before it; feeds `ach`. |

The difference: the AI proposes; the engine scores, validates and rejects whatever has no evidence.

> **Status: v0.4 (beta).** Eight methods are implemented end-to-end (`ach`, 31 tests; `redteam`, 95; `triz-matrix`, 38; `spc`, 15; `intent`, 16; `rcf`, 10; `aar`, 13; `kt`, 24; core and integrations, 55), and evaluated on real bugs and PRs — [see what worked and what did not](#does-it-help). Documentation: [https://joaquincuevas.github.io/clarent/](https://joaquincuevas.github.io/clarent/). Nothing here claims to make your agent fix more bugs — see [What we do not claim](#what-we-do-not-claim).

## Install<!-- id: install -->

```bash
pip install clarent-methods                                        # the `clarent` CLI; Python >= 3.11, no dependencies
# or the development version:  pip install git+https://github.com/Joaquincuevas/clarent
```

```text
/plugin marketplace add Joaquincuevas/clarent                      # in Claude Code: add the marketplace...
/plugin install clarent-methods@clarent                            # ...and install the skills
```

The [`skills` CLI](https://github.com/vercel-labs/skills) installs the same skills, all or one at a time:

```bash
npx skills add Joaquincuevas/clarent --skill ach -a claude-code     # only ach; drop --skill to choose from the list
```

### Shell completion<!-- id: shell-completion -->

Load completion for Clarent commands and installed method names in Bash.

```bash
source <(clarent completion bash)
```

In Zsh, load it after `compinit`.

```zsh
autoload -Uz compinit && compinit
source <(clarent completion zsh)
```

For new shells, put the Bash command in `.bashrc` or the Zsh setup in `.zshrc`.
The script takes a snapshot of the method registry. Run the line again in any
open shell after adding or removing methods.

### CLI argument errors<!-- id: cli-errors -->

`clarent list --format` accepts `text` or `json`; unsupported formats and
unknown list arguments exit with status 2. An unknown method suggests a
close match when available and lists installed methods. A method invoked
without a subcommand shows `<command>` and its available choices.
Argparse usage and validation errors remain in English, including with
`--lang es`; that flag selects translated method messages, not argparse's
structural error messages.

## Does it help?<!-- id: eval -->

Measured on real, already-solved problems, with the failures included ([`evals/RESULTS.md`](evals/RESULTS.md), reproducible with `python evals/run.py`). Inputs were written blind by a model from what existed before each fix; one model, one run per case, so these are anecdotes with numbers, not a benchmark.

| Method | Real cases | Result |
|---|---|---|
| `ach` | 10 closed bugs (numpy, webpack, axios, jest, pytest, CPython, pydantic) | The real cause was among the hypotheses in 10/10 and still alive in 10/10 (7/10 before the v0.2 fixes), but it **led in only 5/10**; maintainers who knew the code were faster. |
| `redteam` | 5 merged PRs that later needed a fix | The assumption that later failed was named in **3/5** (rank 1 in two); a 1000x slowdown and a PyPy-only bug were missed. |
| `spc` | pytest's CI, 228 runs | One signal, in the window of the first run after a PR that removed quadratic work (15.5 → 13.4 min median). Pure noise alarms in 49% of 50-point series with all four rules. |
| `rcf` | 400 pytest PRs, backtest | Forecasts were optimistic (66% of real durations under P80) and the **similarity added nothing** over the whole history; it is now optional. |
| `intent` | a real subagent | Blocked once for writing a forbidden path; it deleted the file and passed. |
| `aar` | the axios 1.15.1 listener leak | Verdicts and intervals computed; the first draft was refused for a missing cause. |
| `kt` | pytest's CI, 642 job results | Found the 2 failing runs (48/54 vs 0/588), not specific to os or python, and put the culprit PR among 6 of 30 commits in the window; it **cannot pick it out of the six**. |

## Integrations<!-- id: integrations -->

```bash
clarent init --dry-run                      # detects the project; then `clarent init` asks before each change
pip install 'clarent-methods[mcp]' && claude mcp add --scope project clarent -- clarent mcp   # every method as an MCP tool
```

- **MCP server** (optional extra): one tool per method for Claude Code, Cursor and other clients — [docs](https://joaquincuevas.github.io/clarent/integrations/mcp/).
- **GitHub Action** (`uses: Joaquincuevas/clarent@v0.4.1`): one PR comment with red team findings checked against the code and an SPC chart of CI duration — [docs](https://joaquincuevas.github.io/clarent/integrations/github-action/).
- **Claude Code hooks** (optional): suggest `ach` after the same test fails twice, `aar` when an incident closes, and keep a subagent inside its `intent` contract — [docs](https://joaquincuevas.github.io/clarent/integrations/hooks/).

## Why another methods repo?<!-- id: why -->

Military doctrine, Toyota's shop floor, Soviet inventors' algorithms, NASA safety engineering: decades of method for finding root causes, attacking plans and estimating honestly. Clarent turns them into small, auditable tools for developers and their coding agents: Claude Code skills, a CLI, an MCP server, a GitHub Action and optional hooks.

Collections of "thinking frameworks as prompts" already exist (the biggest we found has ~1.7k stars; see [`research/novelty.md`](research/novelty.md)). They give an agent a checklist. Clarent's rule is stricter: **every method must have a deterministic core** — something the code computes or rejects with no LLM involved — plus evidence discipline:

- the agent **proposes**, the engine **scores, validates and can say no**;
- every observed fact needs a `ref` (the command, `file:line` or log that produced it);
- reports say what they are: an ACH score is a *ranking of inconsistencies*, never a probability.

## Demo<!-- id: demo -->

Everything below is the real output of the command shown, on the synthetic examples shipped in [`methods/`](methods/). The files in [`docs/demo/`](docs/demo/) hold the complete outputs and are regenerated by `python tools/gen_demo.py` (CI fails if they drift).

[![Clarent in 48 seconds: the problem, how it works, the twelve methods, a real TRIZ example, the roadmap](https://raw.githubusercontent.com/Joaquincuevas/clarent/main/docs/assets/promo.gif)](https://joaquincuevas.github.io/clarent/assets/clarent-demo.mp4)

<sub>Click for the full 48-second video. Every line in it comes from this repository; [`demo-video/`](demo-video/) (Remotion) regenerates it.</sub>

[![A 62-second outage story: ACH rules out two of three hypotheses, Kepner-Tregoe narrows where it fails, ach next picks the test (Spanish captions)](https://raw.githubusercontent.com/Joaquincuevas/clarent/main/docs/assets/promo-story.gif)](https://joaquincuevas.github.io/clarent/assets/clarent-demo-story.mp4)

<sub>Click for the 62-second outage story (Spanish captions): `ach score`, `kt analyze` and `ach next` on a SYNTHETIC incident, real CLI output ([`demo-video/story/`](demo-video/story/) regenerates it).</sub>

### `ach` — debugging with competing hypotheses<!-- id: demo-ach -->

A test, `test_checkout_total`, fails about 1 run in 8 on CI. Five rival causes and a catch-all, five pieces of evidence, each rated against *every* hypothesis:

```console
$ clarent ach score methods/ach/examples/flaky-test.json
```

Excerpt (the full report also has the evidence matrix, diagnosticity, sensitivity and warnings — [`docs/demo/ach-score.md`](docs/demo/ach-score.md)):

```markdown
## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H5 (margin over the next: 21)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Race condition between xdist workers on a session-scoped fixture | 0 | alive | — |
| 1 | **H5** Leftover DB state from another test that ran earlier on the same worker | 0 | alive | — |
| 1 | **H6** Something else I am not considering | 0 | catch-all | — |
| 2 | **H2** Clock/timezone dependence (datetime.now near a day boundary) | 21 | refuted | E2, E1 |
| 3 | **H3** Real, unmocked network call that sometimes answers slowly or errors | 27 | refuted | E4, E1 |
| 4 | **H4** Non-deterministic set/dict ordering (PYTHONHASHSEED) changes a float sum | 33 | refuted | E3, E1, E5 |
```

Clock, network and hash-seed causes are refuted by cited evidence; two causes tie. Which single experiment separates them?

```console
$ clarent ach next methods/ach/examples/flaky-test.json
T1  priority=36.0  for=H5  against=H1
    Reproducing serially with the same random order as the failure (pytest-randomly --randomly-seed=<seed of run #8812>) also fails
T2  priority=9.0  for=H1  against=-
    Changing the fixture from scope=session to scope=function removes the failures in 200 runs with '-n 4'
```

### `redteam` — attack a design or a PR; the engine refuses what it cannot anchor<!-- id: demo-redteam -->

A synthetic design doc moves notifications from a cron job to a stream consumer ([`design.md`](methods/redteam/examples/design-doc/design.md)). A model proposes assumptions and attacks as JSON, each quoting the passage it rests on; the engine checks them against the text:

```console
$ clarent redteam check methods/redteam/examples/design-doc/findings.json
```

Excerpt (the full report also has the assumption matrix, what to verify next, class coverage and warnings — [`docs/demo/redteam-check.md`](docs/demo/redteam-check.md)):

```markdown
## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X3** After the rollout there is no way back: the flag cannot bring back the cron job or the sent_at column, so a bad release can only be fixed by shipping another one while notifications are being lost. | Reversibility | A5 (contradicted) | 25 (S1) | `design.md:26` | Apply the migration in staging, then try to revert to the previous release and send a notification. |
| 2 | **X1** If Redis is down when the API publishes, the row stays in the table but nothing reads it once the cron job is gone: those notifications are never sent and nobody is told. | Failure modes | A1 (contradicted) | 20 (S1) | `design.md:19` | Stop Redis in staging, create 20 notifications, restart Redis and count how many are sent. |
| 3 | **X2** A consumer that crashes after the read and before the provider answers loses the notification: acknowledging on read gives at-most-once delivery, and the row stays pending for ever. | Failure modes | A6 (unverified) | 16 (S2) | `design.md:14` | In staging, kill -9 a consumer between the read and the provider call; count the rows still pending after 10 minutes. |
```

`Where` is the line of the design the attack quotes; `contradicted` means the assumption was checked and the evidence says it is false (here, `design.md:15` deletes the only reader of the table), which raises the plausibility of every attack that depends on it. X2 rests on an *unverified* assumption, so the report lists it first under "Verify next".

The same design with findings the engine must refuse (an invented quote, "verified" with no evidence, a ref to a line that does not exist, a duplicate, an attack with no way to check it) exits 1 and says why:

```console
$ clarent redteam check methods/redteam/examples/design-doc/findings.rejected.json
```

```markdown
## Rejected findings

| Kind | ID | Reason |
|---|---|---|
| assumption | A3 | the quote does not appear in the target (compared literally, ignoring only whitespace) |
| assumption | A4 | status 'verified' needs at least one evidence item with a ref and an observation |
| assumption | A5 | evidence ref 'design.md:99' is not valid: line out of range (the file has 27 lines) |
| attack | X3 | its assumption A3 was rejected |
| attack | X4 | the quote has 5 characters; at least 12 are required to anchor a finding |
| attack | X5 | duplicate of X2 (same class and assumption, near-identical text) |
| attack | X6 | no 'check': say how to verify this attack (a command or a concrete question) |
| attack | X7 | its assumption A4 was rejected |
| attack | X8 | its assumption A5 was rejected |
```

The engine proves a finding is anchored and backed, not that it is right. It also works on PRs (description plus `gh pr diff`): [`docs/demo/redteam-pr.md`](docs/demo/redteam-pr.md).

### `triz-matrix` — a design trade-off, resolved against the 1973 table<!-- id: demo-triz -->

"Make `/search` faster without making the system harder to run":

```console
$ clarent triz-matrix lookup latency "Device complexity"
```

```markdown
# TRIZ contradiction: improve «Speed» without worsening «Device complexity»

- **Improving:** 9. Speed — _software reading: latency, response time or throughput of an operation_
- **Worsening:** 36. Device complexity — _software reading: system complexity: number of components, dependencies, code paths_
- «latency» was interpreted as parameter 9 (Speed) by software-reading match

> Cell verified: the consensus of 4 independent transcriptions equals the Altshuller Foundation 1973 table.

## Principles (in the order the matrix lists them)

| # | Principle | What it means | Software example |
|--:|---|---|---|
| 10 | **Preliminary action** | Carry out the required change, fully or partly, before it is needed. | Precompute results; warm caches; ahead-of-time compilation; pre-pulled images and pre-provisioned environments. |
| 28 | **Mechanics substitution** | Replace the way the parts interact with a different kind of channel or field. | Replace polling with events or webhooks; replace manual review with automated static analysis. |
| 4 | **Asymmetry** | Replace a symmetrical form with an asymmetrical one, or increase existing asymmetry. | Separate read and write paths (CQRS); one writer with many read replicas; asymmetric roles in a protocol. |
| 34 | **Discarding and recovering** | Let parts that have done their job go away or change during operation, and restore used-up parts straight away. | Garbage collection; cache eviction and TTLs; log rotation; automatic cleanup of ephemeral environments; compaction. |
```

The report goes on with a reminder that principles are prompts for ideas, not solutions, and the reverse cell. `triz-matrix analyze methods/triz-matrix/examples/search-api.json` does the same for several contradictions at once and ranks the principles that recur ([`docs/demo/triz-analyze.md`](docs/demo/triz-analyze.md)). Ambiguous names are rejected with the candidates listed, never guessed.

### In Claude Code<!-- id: claude-code -->

```text
/clarent-methods:ach test_checkout_total fails ~1 in 8 CI runs
/clarent-methods:redteam docs/adr-014-event-sourcing.md
/clarent-methods:triz-matrix make /search faster without making it harder to run
/clarent-methods:spc .github/workflows/ci.yml
/clarent-methods:intent migrate the HTTP client to httpx
/clarent-methods:rcf add pagination to /orders
/clarent-methods:aar the 2.4 release
/clarent-methods:kt test_upload fails on some CI jobs
```

The skills are manual-only (`disable-model-invocation`), so they cost no context until you call them. `ach` makes the agent list rival causes first, gather evidence by running commands, rate each item against *all* hypotheses, and re-score until one explanation survives or the diagnosis is declared unresolved.

## Methods<!-- id: methods -->

| Method | Tool | Status |
|--------|------|--------|
| Analysis of Competing Hypotheses (Heuer, CIA) | `ach` | **implemented** (reference) |
| Red Teaming (UFMCS) | `redteam` | **implemented** (beta) |
| TRIZ contradiction matrix (Altshuller) | `triz-matrix` | **implemented** (beta); additional method, outside the top-10 ranking |
| Statistical Process Control (Shewhart) on CI | `spc` | **implemented** (beta) |
| Commander's Intent / Mission Command | `intent` | **implemented** (beta) |
| Reference Class Forecasting | `rcf` | **implemented** (beta) |
| Kepner-Tregoe IS / IS-NOT | `kt` | **implemented** (beta) |
| Fermi estimation (Weinstein & Adam) | `fermi` | **experimental**: CLI engine and tests only; not in the plugin or the counts yet ([#40](https://github.com/Joaquincuevas/clarent/issues/40)) |
| Brier score and calibration (Brier; Tetlock) | `brier` | **experimental**: CLI engine and tests only; not in the plugin or the counts yet ([#43](https://github.com/Joaquincuevas/clarent/issues/43)) |
| Heilmeier Catechism | `gate` | spec |
| Fault Tree Analysis | `fta` | spec |
| HAZOP (guide words on APIs and data flows) | `hazop` | spec |
| After Action Review (US Army TC 25-20) | `aar` | **implemented** (beta) |
| FMEA, STAMP / STPA | `fmea`, `stpa` | deferred to v2 |

The ranking is the author's judgment, not a measurement; scores, criteria and the corrections made along the way are in [`research/ranking.md`](research/ranking.md). 63 methods were catalogued, each source marked `read / exists / blocked / unverified`: [`research/`](research/).

## What we do not claim<!-- id: no-claims -->

- That a skill makes an agent solve more tasks. Our eval ([`evals/RESULTS.md`](evals/RESULTS.md)) measures what the engines do with model-written inputs on real cases; it does not compare agents with and without Clarent.
- That the numbers are Heuer's, Shewhart's or Goldratt's. Where a constant is ours (weights, thresholds) the method card says so.
- That the catalog's sources are all verified. Each one carries its verification level.
- That the TRIZ matrix data has a clean chain of title. Its licenses and gaps are written down in [`DATA_LICENSE.md`](methods/triz-matrix/clarent_triz/data/DATA_LICENSE.md); 29 of its 1 248 cells are contested between transcriptions, and you can supply your own matrix with `--data`.
- That the examples are real incidents. Files in `methods/*/examples/` are synthetic and labelled so; the real cases are in `evals/`, each with its source links.
- That the specified methods exist. `gate`, `fta` and `hazop` are specifications; nothing is promised about when they ship.
- That the red team's findings are correct. The engine rejects findings that are not quoted from the text or not backed by evidence; whether an attack is right is still a judgment. Three of its six attack classes (`scale`, `dependency`, `reversibility`) are Clarent's own and are not in the UFMCS handbook it draws on.
- That it works in agents other than Claude Code. The plugin is validated with `claude plugin validate` and the MCP server is tested with the official MCP client; Cursor, Codex and others have not been tested.
- That the ranking of methods is a measurement, or that its "no existing repo" findings are proof of absence: they are lower bounds from GitHub search.

## Contributors<!-- id: contributors -->

- [mamoun123121314](https://github.com/mamoun123121314) — Spanish translation of the red team PR example ([#15](https://github.com/Joaquincuevas/clarent/pull/15)).
- [arin30](https://github.com/arin30) — CLI argument validation and error messages ([#22](https://github.com/Joaquincuevas/clarent/pull/22)).
- [haseemajaz](https://github.com/haseemajaz) — `kt`: count a two-valued dimension once in Holm's correction ([#27](https://github.com/Joaquincuevas/clarent/pull/27)).
- [maoji-y](https://github.com/maoji-y) — a real `ach` example from a closed scikit-learn float32 regression ([#53](https://github.com/Joaquincuevas/clarent/pull/53)); `clarent doctor --format json` ([#58](https://github.com/Joaquincuevas/clarent/pull/58)); Bash and Zsh completion ([#59](https://github.com/Joaquincuevas/clarent/pull/59)); Spanish output for `brier` ([#62](https://github.com/Joaquincuevas/clarent/pull/62)).
- [omarelshamy25x](https://github.com/omarelshamy25x) — `fermi`, interval estimates with the factor that dominates the spread ([#35](https://github.com/Joaquincuevas/clarent/pull/35)); `brier`, calibration of yes/no predictions with a resolution ledger ([#36](https://github.com/Joaquincuevas/clarent/pull/36)); `redteam compare`, Team A / Team B ([#34](https://github.com/Joaquincuevas/clarent/pull/34)).
- [mir-ashiq](https://github.com/mir-ashiq) — `CITATION.cff`, so Clarent can be cited ([#56](https://github.com/Joaquincuevas/clarent/pull/56)).
- [KiranSinha872](https://github.com/KiranSinha872) — `brier`: a seeded bootstrap interval gates the base-rate verdict ([#57](https://github.com/Joaquincuevas/clarent/pull/57)).
- [ktwu1997](https://github.com/ktwu1997) — `brier`: the bootstrap recomputes the base rate in each resample, so the interval includes its uncertainty ([#61](https://github.com/Joaquincuevas/clarent/pull/61)).
- [priyanshiranawat15](https://github.com/priyanshiranawat15) — `delphi`, anonymous estimate rounds with IQR convergence and outliers that must explain themselves ([#77](https://github.com/Joaquincuevas/clarent/pull/77)); `carver`, defensive prioritization of your own assets with a ±1 sensitivity check on the top rank ([#78](https://github.com/Joaquincuevas/clarent/pull/78)).
- [hunkyukang](https://github.com/hunkyukang) — `redteam`: `skipped_classes` written as a class-to-reason object no longer refuses the whole findings file ([#72](https://github.com/Joaquincuevas/clarent/pull/72)).
- [lowjiahao727-star](https://github.com/lowjiahao727-star) — every method's `--out` and `--svg` report an unwritable path as exit 2 without a traceback ([#99](https://github.com/Joaquincuevas/clarent/pull/99)).
- [Alper-YLMZ](https://github.com/Alper-YLMZ) — a regression test for `spc chart --out` alone on an unwritable path ([#116](https://github.com/Joaquincuevas/clarent/pull/116)).

<!-- ALL-CONTRIBUTORS-LIST:START - Do not remove or modify this section -->
<!-- prettier-ignore-start -->
<!-- markdownlint-disable -->
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/Joaquincuevas"><img src="https://avatars.githubusercontent.com/u/104908303?v=4&size=80" width="80px" height="80px" alt="Joaquín Cuevas"/><br /><sub><b>Joaquín Cuevas</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=Joaquincuevas" title="Code">💻</a> <a href="https://github.com/Joaquincuevas/clarent/commits?author=Joaquincuevas" title="Documentation">📖</a> <a href="#research-Joaquincuevas" title="Research">🔬</a> <a href="https://github.com/Joaquincuevas/clarent/commits?author=Joaquincuevas" title="Tests">⚠️</a> <a href="#maintenance-Joaquincuevas" title="Maintenance">🚧</a> <a href="#translation-Joaquincuevas" title="Translation">🌍</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/mamoun123121314"><img src="https://avatars.githubusercontent.com/u/208660173?v=4&size=80" width="80px" height="80px" alt="Alima"/><br /><sub><b>Alima</b></sub></a><br /><a href="#translation-mamoun123121314" title="Translation">🌍</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://arin30.github.io/"><img src="https://avatars.githubusercontent.com/u/43118055?v=4&size=80" width="80px" height="80px" alt="Arin Aeruva"/><br /><sub><b>Arin Aeruva</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=arin30" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://haseemajaz.com"><img src="https://avatars.githubusercontent.com/u/41672065?v=4&size=80" width="80px" height="80px" alt="Haseem Ajaz"/><br /><sub><b>Haseem Ajaz</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=haseemajaz" title="Code">💻</a> <a href="https://github.com/Joaquincuevas/clarent/issues?q=author%3Ahaseemajaz" title="Bug reports">🐛</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/maoji-y"><img src="https://avatars.githubusercontent.com/u/255648417?v=4&size=80" width="80px" height="80px" alt="maoji-y"/><br /><sub><b>maoji-y</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=maoji-y" title="Documentation">📖</a> <a href="https://github.com/Joaquincuevas/clarent/commits?author=maoji-y" title="Code">💻</a> <a href="#translation-maoji-y" title="Translation">🌍</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/omarelshamy25x"><img src="https://avatars.githubusercontent.com/u/154748714?v=4&size=80" width="80px" height="80px" alt="Omar Elshamy"/><br /><sub><b>Omar Elshamy</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=omarelshamy25x" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/mir-ashiq"><img src="https://avatars.githubusercontent.com/u/128612922?v=4&size=80" width="80px" height="80px" alt="Ashiq Hussain Mir"/><br /><sub><b>Ashiq Hussain Mir</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=mir-ashiq" title="Documentation">📖</a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/KiranSinha872"><img src="https://avatars.githubusercontent.com/u/231606215?v=4&size=80" width="80px" height="80px" alt="KiranSinha"/><br /><sub><b>KiranSinha</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=KiranSinha872" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/ktwu1997"><img src="https://avatars.githubusercontent.com/u/136313490?v=4&size=80" width="80px" height="80px" alt="ktwu1997"/><br /><sub><b>ktwu1997</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=ktwu1997" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/priyanshiranawat15"><img src="https://avatars.githubusercontent.com/u/147159890?v=4&size=80" width="80px" height="80px" alt="priyanshiranawat15"/><br /><sub><b>priyanshiranawat15</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=priyanshiranawat15" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/hunkyukang"><img src="https://avatars.githubusercontent.com/u/53483069?v=4&size=80" width="80px" height="80px" alt="hunkyukang"/><br /><sub><b>hunkyukang</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=hunkyukang" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/lowjiahao727-star"><img src="https://avatars.githubusercontent.com/u/246082724?v=4&size=80" width="80px" height="80px" alt="lowjiahao727-star"/><br /><sub><b>lowjiahao727-star</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=lowjiahao727-star" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/Alper-YLMZ"><img src="https://avatars.githubusercontent.com/u/168275975?v=4&size=80" width="80px" height="80px" alt="Alper-YLMZ"/><br /><sub><b>Alper-YLMZ</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=Alper-YLMZ" title="Tests">⚠️</a></td>
    </tr>
  </tbody>
</table>

<!-- markdownlint-restore -->
<!-- prettier-ignore-end -->

<!-- ALL-CONTRIBUTORS-LIST:END -->

## Contributing<!-- id: contributing -->

A new method is one folder, one card, one engine, tests and an example. Start with [`CONTRIBUTING.md`](CONTRIBUTING.md); `clarent doctor` tells you what is missing.

## Sibling projects<!-- id: siblings -->

- [**ridgehop**](https://github.com/Joaquincuevas/ridgehop): an MCP server that tells AI agents whether a LoRa /
  Meshtastic link will reach, over real terrain with the ITM model, and where to put a repeater.
- [**esp32-iot-kit**](https://github.com/Joaquincuevas/esp32-iot-kit): ESP32 + DHT22 telemetry over MQTT into
  InfluxDB and Grafana, with the server stack in one `docker compose` command.

## License<!-- id: license -->

Apache-2.0. See [`LICENSE`](LICENSE).

<!-- mcp-name: io.github.Joaquincuevas/clarent -->
