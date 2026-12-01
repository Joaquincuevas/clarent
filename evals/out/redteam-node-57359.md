# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 6 accepted (0 verified, 4 unverified, 2 contradicted).
- Attacks: 6 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **T1** A project with `src/foo.test.ts` or `test-foo.ts` that ran under `node --test` now has those files silently skipped. If another .js test still matches, CI stays green while the TypeScript tests no longer run. If no file matches, the runner reports zero tests, and the exit code depends on the version. | Failure modes | A1 (unverified) | 16 (S2) | `description.md:7` | In a scratch dir with only `src/foo.test.ts` containing a failing assertion, run `node --test` before and after the change and compare exit codes and test counts. |
| 2 | **T3** The description and the code disagree. A reviewer who approves on the description expects `test/mytest.ts` and `test/test.ts` to match, but the glob requires a separator before `test`. Those files are silently ignored, and the docs, description and code say three different things. | Key assumptions | A3 (contradicted) | 15 (S2) | `description.md:6` | Evaluate `**/test/**/*{-,.,_}test.{cts,mts,ts}` against test/test.ts and test/mytest.ts with the Glob implementation. |
| 3 | **T4** Coverage excludes reuse the run-time test glob. Before the change, `*.test.ts`, `test-*.ts` and `test.ts` were excluded everywhere. Now they match neither the run nor the exclusion, so unrun TypeScript test files are counted as source and lower coverage. Helper `.ts` files under test/ were also excluded before and now are not. The same array reference is shared with the runner, so any mutation affects both. | Dependency | A5 (unverified) | 12 (S2) | `change.diff:56` | Run coverage on a project with `src/a.test.ts` and `test/helper.ts` and diff the coverage report before and after. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Narrowing the TypeScript default glob will not break users, so it is the safe option. (`description.md:7`) | unverified | · | T1 | · | · | · | · | — |
| **A2** The experimental status of TypeScript support makes this change non-breaking for the v23 release line. (`description.md:8`) | unverified | T2 | · | · | · | · | T6 | — |
| **A3** The description of the new behaviour matches what the code matches. (`description.md:6`) | contradicted | T3 | · | · | · | · | · | `change.diff:45`; `change.diff:15` |
| **A4** Pushing onto kDefaultPattern at module load is safe, and the same array can be shared with other consumers. (`change.diff:45`) | unverified | · | · | · | · | T5 | · | — |
| **A5** Using the same list for the coverage exclusion default is still correct after the TypeScript patterns were narrowed. (`change.diff:56`) | unverified | · | · | · | · | T4 | · | — |
| **A6** Dropping the root-level and non-test-dir TypeScript patterns loses nothing that users rely on. (`change.diff:12`) | contradicted | · | · | · | · | · | · | `change.diff:12`; `change.diff:45` |

- **A3** (contradicted): `change.diff:45` — The code pattern is `**/test/**/*{-,.,_}test.{cts,mts,ts}`, which requires a `-`, `.` or `_` separator before `test`, so `mytest.ts` and `test.ts` do not match. The description's `*test` implies they would. `change.diff:15` — The docs list `-test`, `.test` and `_test` suffixes only, which differs from the description's wording.
- **A6** (contradicted): `change.diff:12` — The `test-*`, `test.` and `*.test` patterns for ts/mts/cts are removed from the docs. `change.diff:45` — The only TypeScript pattern left requires the file to be inside a `test/` directory.

## Verify next

- **A1** Narrowing the TypeScript default glob will not break users, so it is the safe option. (highest linked risk 16) — Search public repos for .ts test files named *.test.ts, test-*.ts or test.ts outside a test/ directory that rely on `node --test` auto-discovery.
- **A5** Using the same list for the coverage exclusion default is still correct after the TypeScript patterns were narrowed. (highest linked risk 12) — Run `--experimental-test-coverage` on a project with `src/foo.test.ts` and `test/helper.ts` and compare the reported files before and after the change.
- **A2** The experimental status of TypeScript support makes this change non-breaking for the v23 release line. (highest linked risk 9) — Check how the Node release policy treats behaviour changes in experimental features, and whether the change is flagged in the changelog or release notes.
- **A4** Pushing onto kDefaultPattern at module load is safe, and the same array can be shared with other consumers. (highest linked risk 4) — Grep for every consumer of kDefaultPattern and check whether any mutates or reuses the array, and whether Glob keeps a reference to it.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | T1 | Failure modes | A1 | 4 | 4 | 16 | S2 |
| 2 | T3 | Key assumptions | A3 | 3 | 4→5 | 15 | S2 |
| 3 | T4 | Dependency | A5 | 3 | 4 | 12 | S2 |
| 4 | T2 | Key assumptions | A2 | 3 | 3 | 9 | S3 |
| 5 | T6 | Reversibility | A2 | 2 | 3 | 6 | S3 |
| 6 | T5 | Dependency | A4 | 2 | 2 | 4 | S4 |

- **T3**: plausibility 4 → 5 (assumption contradicted)

## Class coverage

- Key assumptions: 2 attack(s): T3, T2
- Failure modes: 1 attack(s): T1
- Abuse: skipped — The change only alters local default test discovery for a CLI the user runs on their own tree. It adds no new input or trust boundary, so there is no adversarial actor to model.
- Scale: skipped — The change reduces the set of patterns matched for TypeScript. Nothing in the diff changes volume, concurrency or file-system traversal cost in a way the text lets me attack.
- Dependency: 2 attack(s): T4, T5
- Reversibility: 1 attack(s): T6

## Warnings

- assumption A6 has no accepted attack.
- Top attacks rest on unverified assumptions (A1, A5): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
