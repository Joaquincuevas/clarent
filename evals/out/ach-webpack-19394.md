# ACH: webpack 5.99.0 regression: runtime ReferenceError ([something] not defined) that 5.98.0 does not show

**Question:** What change or condition in webpack 5.99.0 makes the built app throw a ReferenceError at runtime in both dev and prod, when the same app built with 5.98.0 runs correctly?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H3 (margin over the next: 4)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** A change in 5.99.0 to module concatenation / scope hoisting renames or drops a top-level binding, so the emitted code references an identifier that is never declared. | 0 | alive | — |
| 1 | **H2** A new 5.99.0 optimization (e.g. export or constant inlining, or changed tree-shaking) removes a declaration while a reference to it is still emitted. | 0 | alive | — |
| 1 | **H3** A specific third-party library code pattern (a tanstack package was raised in the thread) is mishandled by the 5.99.0 parser or code generation, producing an undeclared reference. | 0 | alive | — |
| 1 | **H6** Something else (e.g. a changed runtime-requirement or chunk-graph behaviour not covered above). | 0 | catch-all | — |
| 2 | **H5** A custom plugin, loader or configuration in the affected apps depends on webpack internals that changed in 5.99.0 and produces broken output. | 4 | alive | E4 |
| 3 | **H4** The minifier (e.g. terser) mangles or drops a binding, and the 5.99.0 output merely exposes it. | 12 | contested | E3 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says downgrading from 5.99.0 to 5.98.0 makes the app work as expected, so 5.99.0 is affected. _(https://github.com/webpack/webpack/issues/19394)_ | 6 | C | C | C | N | C | C |
| **E2** Reporter says the build completes without errors and the ReferenceError appears only when running the app. _(https://github.com/webpack/webpack/issues/19394)_ | 4 | C | C | C | C | C | C |
| **E3** Reporter says the behaviour is the same in production and development builds, including the hot-reload setup, and confirms dev and prod mode again after being asked whether it was production-only. _(https://github.com/webpack/webpack/issues/19394#issuecomment-2784201092)_ | 6 | C | C | C | II | C | C |
| **E4** A second user (sgilberg) says they were investigating the same issue in their own app and reached the same conclusion. _(https://github.com/webpack/webpack/issues/19394#issuecomment-2784165886)_ | 4 | C | C | C | N | I | C |
| **E5** Reporter lists Node.js v22.14.0 and says the issue occurs on both MacOS and Ubuntu. _(https://github.com/webpack/webpack/issues/19394)_ | 2 | C | C | C | C | C | C |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 2 | 12 |
| E4 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E2 | non-diagnostic | 0 | 0 |
| E5 | non-diagnostic | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E3** the leader becomes: H1, H2, H3, H4
- Without **E4** the leader becomes: H1, H2, H3, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T2** Proposed: git bisect webpack between v5.98.0 and v5.99.0 against the affected app, and inspect the first bad commit. Rated for the outcome that it touches export/constant inlining or tree-shaking code. | 18.0 | H2 | H1, H5, H4 |
| **T1** Proposed: build with 5.99.0 and optimization.concatenateModules set to false (dev and prod). Rated for the outcome that the ReferenceError still occurs. | 13.5 | H2, H3, H5, H4 | H1 |
| **T5** Proposed: diff the unminified 5.98.0 and 5.99.0 bundles for the undefined identifier named in the error. Rated for the outcome that its declaration is missing or renamed inside a concatenated module group in the 5.99.0 output. | 18.0 | H1, H2 | H4 |
| **T3** Proposed: build a minimal entry that imports only the suspected tanstack package(s) with 5.99.0 and run it. Rated for the outcome that the ReferenceError reproduces. | 18.0 | H1, H2, H3 | H5 |
| **T4** Proposed: build the affected app with 5.99.0 using a stripped-down config (no custom plugins or loaders, optimization.minimize false). Rated for the outcome that the ReferenceError still occurs. | 13.5 | H1, H2, H3 | H5, H4 |

## Warnings

- H4 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E3, E4 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
