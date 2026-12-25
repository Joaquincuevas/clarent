# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Shareable ACH matrix links in the playground (compressed in the URL fragment, never sent to a server, with `?method=ach&start=blank`) and a bilingual `ach-matrix-online` guide page.
- The playground ACH tab has a table editor: build or edit the matrix as evidence rows and hypothesis columns, start from a blank 4 x 3 matrix, undo the last removal or blank start, keep the JSON in sync under "Edit as JSON", and download the matrix and ranking as CSV or Markdown. Below 640 px the matrix shows as one card per evidence, and engine errors show without the Python traceback.
- `clarent ach next --format json` prints `{"next_tests": [...]}` with the same items as `ach score --format json`, so an agent can ask for the next discriminating test without the full report, by [hunkyukang](https://github.com/hunkyukang) (#114, closes #85).
- A regression test for `spc chart --out` without `--svg` on an unwritable path, by [Alper-YLMZ](https://github.com/Alper-YLMZ) (#116, closes #113).

### Changed

- `clarent mcp` serves only the methods whose manifest sets `surfaces.mcp = true` and that are not experimental (8 tools plus `list_methods`), and `--include-experimental` adds experimental methods that opt in; the MCP docs list the same tools, by [hunkyukang](https://github.com/hunkyukang) (#107, closes #89).
- An unsupported `--lang` or `CLARENT_LANG` prints `warning: <method> has no '<code>' messages; using English` on stderr and the method runs in English instead of failing with a traceback; the usage line shows `[--lang CODE]`, by [hunkyukang](https://github.com/hunkyukang) (#108, closes #87).

### Fixed

- The `rcf` skill header is valid YAML, so installers with a strict parser no longer skip it: `npx skills add Joaquincuevas/clarent` finds the eight skills. A test keeps every skill header that way, and both READMEs show that install.

## [0.4.1] - 2026-12-17

An MCP Registry listing, Spanish output for `brier`, two experimental methods and three fixes; every change except
the registry listing came from an outside contributor: thanks to maoji-y, priyanshiranawat15, ktwu1997, hunkyukang
and lowjiahao727-star.

### Added

- `server.json` and an `mcp-name` marker in the README, so the MCP server can be listed in the official MCP Registry as `io.github.Joaquincuevas/clarent`; a `clarent-methods` alias of the `clarent` command so `uvx --from 'clarent-methods[mcp]' clarent-methods mcp` starts it.
- `brier` speaks Spanish: `--lang en|es` and `CLARENT_LANG` for confirmations, the report and validation messages, plus a Spanish synthetic ledger; JSON output, ledger values and exit codes are unchanged, by [maoji-y](https://github.com/maoji-y) (#62, closes #41).
- `delphi` (experimental): aggregates anonymous estimate rounds with median, IQR, range and IQR change, reports convergence against a required threshold and requires a next-round rationale from 1.5×IQR outliers, by [priyanshiranawat15](https://github.com/priyanshiranawat15) (#77, closes #46).
- `carver` (experimental): ranks owned or authorized assets by reasoned 1–10 CARVER scores, reports dominant factors and ties, and checks whether any one-point change alters the top rank, by [priyanshiranawat15](https://github.com/priyanshiranawat15) (#78, closes #47).

### Changed

- `brier`: the bootstrap behind the base-rate verdict recomputes the base rate in each resample, so the interval includes the uncertainty in the base rate; seed and resample count are unchanged, by [ktwu1997](https://github.com/ktwu1997) (#61, closes #60).
- `redteam`: `skipped_classes` written as an object mapping classes to reasons is converted to the list form with a warning instead of refusing the whole findings file, and a wrong-typed value gets an accurate message, by [hunkyukang](https://github.com/hunkyukang) (#72, closes #26).
- Every method's `--out` and `--svg` report an unwritable path as `error: <path>: <reason>` with exit code 2 instead of a traceback, by [lowjiahao727-star](https://github.com/lowjiahao727-star) (#99, closes #88).

## [0.4.0] - 2026-12-08

Two experimental methods, Team A / Team B for the red team, CLI conveniences and a citation file: every one of them
from an outside contributor.

### Added

- An `experimental` method status: `clarent list` and `doctor` show it, but the method stays out of the Claude Code
  plugin and the README method counts until it has a skill, Spanish output, MCP and docs (CONTRIBUTING.md).
- CI check that `CITATION.cff` matches the release version and date (`tools/check_citation.py`).
- `clarent doctor --format json` for CI and editors, with the same exit codes, by [maoji-y](https://github.com/maoji-y) (#58, closes #48).
- `clarent completion bash` and `clarent completion zsh` generate shell completion for commands and installed methods, by [maoji-y](https://github.com/maoji-y) (#59, closes #49).
- `CITATION.cff` (CFF 1.2.0) so Clarent can be cited, by [mir-ashiq](https://github.com/mir-ashiq) (#56, closes #50).
- `clarent redteam compare a.json b.json` (Team A / Team B): pairs the findings of two independent runs on the same target and reports attacks found by one team only and assumption statuses that differ, flagging contradicted vs verified as a conflict (exit 1); refuses files that target different text or have rejected findings, by [omarelshamy25x](https://github.com/omarelshamy25x) (#34, closes #33).
- Method `brier` (experimental: CLI engine and tests, not in the plugin yet): an append-only ledger of yes/no predictions, the Brier score against the in-sample base rate, a calibration table that skips bins under 5 cases, the Murphy decomposition, and no verdict below 20 resolved predictions, by [omarelshamy25x](https://github.com/omarelshamy25x) (#36, closes #32). #41–#43 and #55 track the rest.
- Method `fermi` (experimental: CLI engine and tests, not in the plugin yet): a formula of factors given as 90% intervals, propagated as lognormals in log space, with the median, the 90% interval and each factor's share of the spread, by [omarelshamy25x](https://github.com/omarelshamy25x) (#35, closes #31). #38–#40 track the rest.
- `ach` example from a real, closed bug: scikit-learn's LinearRegression on a tall float32 matrix (scikit-learn#33032, fixed in scikit-learn#33565), with a golden test on its leader, by [maoji-y](https://github.com/maoji-y) (#53, closes #13).
- Contributor setup: devcontainer / Codespaces that runs the full test suite on startup, a "zero to first PR" and
  architecture section in CONTRIBUTING, ROADMAP, a Code of Conduct, bug and feature issue forms, a welcome message for
  first issues and PRs, an all-contributors table and release-note categories that credit contributors.

### Changed

- `brier`: "better/worse than the base rate" only when a seeded bootstrap interval of the score difference excludes zero; otherwise "no detectable difference", by [KiranSinha872](https://github.com/KiranSinha872) (#57, closes #55).

### Contributors

Thank you to everyone outside the project who contributed to this release:

- [omarelshamy25x](https://github.com/omarelshamy25x) — `redteam compare` (#34), `fermi` (#35) and `brier` (#36).
- [maoji-y](https://github.com/maoji-y) — a real `ach` example from scikit-learn (#53), `doctor --format json` (#58)
  and shell completion (#59).
- [mir-ashiq](https://github.com/mir-ashiq) — `CITATION.cff` (#56).
- [KiranSinha872](https://github.com/KiranSinha872) — `brier`'s bootstrap verdict against the base rate (#57).

## [0.3.0] - 2026-12-03

A new method, a browser playground, and the first fixes from outside contributors.

### Added

- Method `kt` (Kepner-Tregoe IS / IS NOT over CI runs): Fisher exact test per value with Holm correction, refusal
  below `min_n`, distinctions on the IS side only, changes between the last pass and the first failure, and
  `kt to-ach` to seed an ACH analysis; a real case on pytest's CI in `evals/`. Its Kepner-Tregoe source is read
  and cited by page; very small p-values keep 3 significant digits in the JSON report instead of showing as 0 (#4).
- Playground (<https://joaquincuevas.github.io/clarent/playground/>): ACH, TRIZ and red team run in the browser on
  the repository's own engines (Pyodide), with the ten real ACH cases from the eval. A byte-for-byte bundle is
  checked in CI, and a Playwright smoke test compares every result with the native engines.
- Eval: 40 ACH and 16 red team cases curated with frozen pre-fix evidence; `run.py` reports curated cases that
  have no generated inputs yet.

### Changed

- The documentation site contacts no third party: no Google Fonts, and the GitHub repository widget (which called
  api.github.com from every page) is now a static footer link. The playground's Pyodide, from jsDelivr, is the one
  exception (#24 tracks self-hosting it).
- The READMEs open with a runnable quick start and its real output on the first screen.

### Fixed

- CLI argument errors: `clarent list --format` accepts only `text` or `json` (exit 2 otherwise), an unknown method
  gets the closest suggestion and the list of installed methods, and every method named without a subcommand
  shows `<command>` and its choices, by [arin30](https://github.com/arin30) (#22, fixes #14).
- `kt`: a dimension with exactly two values (both tested) counts once in Holm's family instead of twice, so the
  correction is no longer more conservative than needed, by [haseemajaz](https://github.com/haseemajaz) (#27, fixes #23).

### Contributors

Thank you to the outside contributors so far:

- [mamoun123121314](https://github.com/mamoun123121314) — Spanish red team PR example (#15, released in 0.2.0).
- [arin30](https://github.com/arin30) — CLI argument validation and error messages (#22).
- [haseemajaz](https://github.com/haseemajaz) — `kt`: count a two-valued dimension once in Holm's correction (#27).

## [0.2.1] - 2026-11-29

### Changed

- GitHub Action renamed from `Clarent` to `Clarent Method Checks` so it can be listed on GitHub Marketplace, which
  refuses an action name that matches an existing GitHub user or organization (a user named `clarent` exists). The
  reference does not change: `uses: Joaquincuevas/clarent@v0.2.1`. No change to the methods or the CLI.

## [0.2.0] - 2026-11-29

Four new methods, an eval on real bugs and PRs, engine fixes that came out of it, and integrations for daily use.

### Added

- **Eval** (`evals/`, `python evals/run.py`, checked in CI): 10 closed bugs for `ach` and 5 merged PRs that later
  needed a fix for `redteam`, with inputs written blind by a model from the pre-fix material, plus one real case
  each for `spc`, `rcf`, `intent` and `aar`. `evals/RESULTS.md` reports before and after, failures included.
- Method `spc` (Statistical Process Control): XmR and p charts with the four Western Electric rules named by
  definition, configurable run length, candidate commit ranges, averaging windows, `--from-gh-runs` /
  `--gh-json`, SVG output and a false-alarm simulator (#1).
- Method `intent` (Commander's Intent): a TOML front-matter contract with purpose, end state, verification
  commands, stop conditions and path constraints; `lint`, `verify` and a `SubagentStop` hook tested with a real
  subagent (#2).
- Method `rcf` (Reference Class Forecasting): history from merged PRs or merge commits, P50/P80/P90 with bootstrap
  intervals, refusal below 10 cases, inside view after the outside view, a forecast log and calibration score, and
  a backtest (#3).
- Method `aar` (After Action Review): the four TC 25-20 questions as data, a timeline from git, CI and incidents,
  computed verdicts, completeness rules, SHA and `file:line` checks, a blameless warning and `followup` (#8).
- `clarent mcp`: an MCP server exposing every method as a tool (optional extra: `pip install 'clarent-methods[mcp]'`).
- A reusable GitHub Action (`uses: Joaquincuevas/clarent@v0.2.0`): one PR comment with red team findings checked
  against the code and an SPC chart of CI duration; methods are handlers in `tools/action.py` (the extension point
  for `gate`, #5).
- `clarent hook ach-on-repeat-failure` and `clarent hook aar-on-incident-close`: optional Claude Code hooks.
- `clarent init`: detects the project and sets up hooks, the MCP server and the action, asking before each change.
- Documentation site in English and Spanish: <https://joaquincuevas.github.io/clarent/>.
- Spanish translation of the red team PR example (`methods/redteam/examples/pr/*.es.*`) with a test that pins the
  same ranking as the English one, by [mamoun123121314](https://github.com/mamoun123121314) (#15, fixes #12). The first outside contribution.
- CI: `workflow_dispatch`, the MCP extra installed so its stdio test runs, and a docs build.

### Changed

- `ach`: refuting a hypothesis needs at least two contradicting observations (`refute_min_items`, default 2); with
  one it is *contested* and the report says which item to re-check. Proposed tests that separate the current
  leaders rank first, with a warning when none does. An evidence item with no `status` and no `ref` is treated as
  a proposed test, not an observation.
- `redteam`: attacks without an `id` are numbered (X1, X2…) with a warning instead of refusing the whole file.

### Contributors

- [mamoun123121314](https://github.com/mamoun123121314) — Spanish red team PR example (#15).

### Known limits (measured in the eval)

- `ach` kept the real cause alive in 10/10 bugs but led with it in only 5/10.
- `rcf`'s similarity did no better than the whole history on pytest, and forecasts from merged-only history run
  optimistic (66% under P80).
- `spc` with all four rules alarms on pure noise in 49% of 50-point series; the action uses `beyond-3sigma,run`.

## [0.1.1] - 2026-11-26

Documentation and tooling release; no change to the methods or to the `clarent` command.

### Added

- README: a "What is Clarent?" section that explains the problem, what the commands do and how the
  AI-proposes / engine-validates split works, with a table of the three implemented commands.
- `README.es.md`: a Spanish translation of the README, linked from both files.
- CI check (`tools/check_readmes.py`) that fails when `README.md` and `README.es.md` have different sections.

### Changed

- GitHub Actions updated to versions that run on Node 24: `actions/checkout` v7,
  `actions/setup-python` v7, `actions/upload-artifact` v7 and `actions/download-artifact` v8.

## [0.1.0] - 2026-11-26

First public release, published on PyPI as `clarent-methods` (the CLI is still `clarent`).

### Added

- `clarent` command with `list`, `doctor` and delegation to each method's own CLI; `--lang en|es`.
- Method `ach` (Analysis of Competing Hypotheses): scores competing causes by inconsistency, finds
  non-discriminating evidence and recommends the next most informative test.
- Method `redteam`: attacks a design doc or a PR with a fixed catalog of six attack classes; rejects
  findings it cannot anchor in the text and ranks the top attacks.
- Method `triz-matrix`: Altshuller contradiction matrix lookup with software readings of the 39
  parameters; every cell is verified against the 1973 table (data under `DATA_LICENSE.md`).
- Claude Code plugin and marketplace entry generated from the methods.
- Standard-library-only runtime: no dependencies, Python >= 3.11.
- Release workflow publishing to PyPI through Trusted Publishing (OIDC).

[0.4.1]: https://github.com/Joaquincuevas/clarent/releases/tag/v0.4.1
[0.4.0]: https://github.com/Joaquincuevas/clarent/releases/tag/v0.4.0
[0.3.0]: https://github.com/Joaquincuevas/clarent/releases/tag/v0.3.0
[0.2.1]: https://github.com/Joaquincuevas/clarent/releases/tag/v0.2.1
[0.2.0]: https://github.com/Joaquincuevas/clarent/releases/tag/v0.2.0
[0.1.1]: https://github.com/Joaquincuevas/clarent/releases/tag/v0.1.1
[0.1.0]: https://github.com/Joaquincuevas/clarent/releases/tag/v0.1.0
