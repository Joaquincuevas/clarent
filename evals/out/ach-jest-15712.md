# ACH: Jest 30.0.3: "Runner is not a constructor" with nested relative path and Yarn

**Question:** Why does `npx jest` run from foo/bar/dip in the jest-runner-bug repro (installed with Yarn 1.22.22, Jest 30.0.3) fail with "Runner is not a constructor" while `yarn jest` works?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H3, H5 (margin over the next: 9)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** jest-resolve resolves the relative runner path against the wrong base directory or cwd. Under npx this yields a path like `../../../`, so the wrong module (or none) is loaded as the runner. | 0 | alive | — |
| 1 | **H3** npx and yarn launch Jest with different environments (cwd, INIT_CWD, PWD or npm_* variables). Jest computes a different rootDir or runner path from them. | 0 | alive | — |
| 1 | **H5** Yarn classic's install layout (symlinked or linked local package, different hoisting) makes the realpath of the runner differ from its logical path. This breaks resolution only when the directory is deeply nested. | 0 | alive | — |
| 1 | **H6** Something else, not covered by H1-H5. | 0 | catch-all | — |
| 2 | **H2** unrs-resolver mishandles relative or nested paths. With the directory layout Yarn produces, it returns a different file from the one Node's resolution would return. | 9 | contested | E5 |
| 3 | **H4** The runner module loads but its export shape (CJS/ESM interop, namespace object versus default export) is not a constructor. | 36 | refuted | E5, E6, E2 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Following the repro (clone G-Rath/jest-runner-bug, `yarn install`, cd foo/bar/dip, `npx jest`), Jest errors with "Runner is not a constructor" on Jest 30.0.3, Node 20.19.0. _(https://github.com/jestjs/jest/issues/15712)_ | 6 | C | C | C | C | C | C |
| **E2** The reporter says it only seems to happen with Yarn and when the working directory is nested more than two directories deep. _(https://github.com/jestjs/jest/issues/15712)_ | 6 | C | C | C | I | CC | N |
| **E3** The reporter's own digging suggests the problem lies with jest-resolve and/or unrs-resolver (a suspicion, not a demonstrated cause). _(https://github.com/jestjs/jest/issues/15712)_ | 2 | C | C | N | N | N | N |
| **E4** A commenter states the bug only affects the jest-runner-eslint test suite and does not impact using that runner with Jest v30 downstream. _(https://github.com/jestjs/jest/issues/15712#issuecomment-3022090981)_ | 4 | C | N | C | N | C | N |
| **E5** The commenter investigating reports that `yarn jest` works and `npx jest` does not, in the same repro. _(https://github.com/jestjs/jest/issues/15712#issuecomment-3022939123)_ | 9 | C | I | CC | II | N | N |
| **E6** The commenter reports (with screenshots) that the runner path differs between the two launchers: `jest-runner-./` under `yarn jest` versus `jest-runner-../../../` under `npx jest`. They do not know where `../../../` is generated. _(https://github.com/jestjs/jest/issues/15712#issuecomment-3022939123)_ | 6 | CC | C | C | II | N | N |
| **E7** Environment reported: Ubuntu 22.04, Node 20.19.0, Yarn 1.22.22, npm 10.8.2. _(https://github.com/jestjs/jest/issues/15712)_ | 3 | N | N | N | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E5 | diagnostic | 2 | 18 |
| E6 | diagnostic | 2 | 12 |
| E2 | diagnostic | 1 | 6 |
| E1 | non-diagnostic | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E7 | non-diagnostic | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E3, E4, E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E5** the leader becomes: H1, H2, H3, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P4** Repeat the repro with `npm install` instead of Yarn, at the same depth, and run `npx jest`. Outcome rated: the error disappears. | 9.0 | H5, H2 | H3 |
| **P1** In foo/bar/dip run `npx jest --showConfig` and `yarn jest --showConfig` and diff the rootDir, cwd and runner values. Outcome rated: the configs differ in rootDir or runner. | 13.5 | H1, H3 | H2 |
| **P2** Print INIT_CWD, PWD, process.cwd() and npm_config_* variables from inside the Jest process under `npx jest` and under `yarn jest`. Outcome rated: they differ and the `../../../` offset matches the difference. | 13.5 | H1, H3 | H2 |
| **P3** Call unrs-resolver directly with the failing basedir and runner specifier and compare against Node's `require.resolve` with the same inputs. Outcome rated: unrs-resolver returns a different file. | 13.5 | H5, H2 | H1, H3 |
| **P6** Run `npx jest` from directories nested 1, 2, 3 and 4 levels deep in the Yarn-installed repro. Outcome rated: failure begins at depth 3 and grows with depth, with the `../` count in the path tracking depth. | 3.0 | H1, H3, H5, H2 | — |

## Warnings

- H2 passes the refutation threshold on a single item (E5), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E5 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E5 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
