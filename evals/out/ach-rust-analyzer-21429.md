# ACH: rust-analyzer E0308 false positives on nested associated-type projections since 0.3.2735

**Question:** Why does rust-analyzer 0.3.2735 and later report E0308 type mismatches on nested associated-type projections that cargo check accepts, when 0.3.2727 and earlier did not?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H3, H4 (margin over the next: 2)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Not a new inference bug: the type-mismatch diagnostic was enabled by default in 0.3.2735, exposing an older inference imprecision with associated types (matching the 2023/2024 issues). | 0 | alive | — |
| 1 | **H3** Region handling is the cause: &'db <Self as ColumnLike>::DB is compared against a projection with an erased or elided lifetime, and the mismatch comes from the 'db / Self: 'db bounds. | 0 | alive | — |
| 1 | **H4** Inference of `.map(Borrow::borrow)` with the closure annotation `|col: &Self|` picks the wrong Borrow impl (for &T instead of T), producing the extra reference layers in the expected type. | 0 | alive | — |
| 1 | **H5** Something else (e.g. a project-specific trait setup, a specific dependency, or an editor or extension configuration difference). | 0 | catch-all | — |
| 2 | **H2** A change between 0.3.2727 and 0.3.2735 in trait solving or projection normalization stopped equating associated types that the DatabaseLike/ColumnLike bounds make identical (e.g. <Self as ColumnLike>::DB vs <<&ForeignKey as ForeignKeyLike>::DB). | 2 | alive | E7 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** The reporter says 0.3.2711, 0.3.2719 and 0.3.2727 show no false positives, while 0.3.2735, 0.3.2743 and 0.4.2747 show E0308 errors. cargo check passes on stable and nightly. _(https://github.com/rust-lang/rust-analyzer/issues/21429)_ | 9 | C | C | C | C | C |
| **E2** A commenter says the E0308 diagnostic was recently enabled by default, and that if the reporter has not enabled experimental diagnostics this is not a regression. _(https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728015581)_ | 6 | CC | N | N | N | N |
| **E3** The reporter does not know whether experimental diagnostics are enabled and posts a screenshot of settings. A commenter then states the experimental diagnostics are disabled for the reporter. _(https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728039989)_ | 4 | C | N | N | N | N |
| **E4** The reported messages all involve nested projections or references, e.g. expected `&<&<<Self as ColumnLike>::DB as DatabaseLike>::ForeignKey as ForeignKeyLike>::DB`, found `&'db <Self as ColumnLike>::DB`. The reporter says the DatabaseLike trait bounds make these the same type. _(https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728063604)_ | 9 | C | CC | C | C | N |
| **E5** The failing code uses `fk.host_columns(database).map(Borrow::borrow).any(|col: &Self| col == self)` inside a `filter(move |fk| ...)` closure on a function returning `impl Iterator` with `Self: 'db` and `database: &'db Self::DB`. _(https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728063604)_ | 6 | C | C | C | CC | N |
| **E6** The reporter confirms the error also reproduces in the pre-release 0.4.2747. _(https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728072918)_ | 6 | C | C | C | C | N |
| **E7** The reporter says several much older closed issues from 2023/2024 describe the same symptom. No links are given. _(https://github.com/rust-lang/rust-analyzer/issues/21429)_ | 2 | C | I | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E7 | diagnostic | 1 | 2 |
| E1 | non-diagnostic | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E3, E4, E5, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E7** the leader becomes: H1, H2, H3, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Run 0.3.2727 with the type-mismatch diagnostic force-enabled (experimental diagnostics on). Prediction tested: the same E0308 errors appear in 0.3.2727. | 18.0 | H1 | H3, H4, H2 |
| **T2** Bisect rust-analyzer between the 0.3.2727 and 0.3.2735 tags and inspect the first bad commit. Prediction tested: the commit changes trait solving, normalization or inference code rather than diagnostic defaults. | 18.0 | H3, H4, H2 | H1 |
| **T4** Build a minimal repro with the traits ColumnLike, DatabaseLike and ForeignKeyLike, with no `'db` lifetimes and no `Borrow`. Prediction tested: the mismatch persists on nested projections alone. | 13.5 | H1, H2 | H3, H4 |
| **T3** Replace `.map(Borrow::borrow)` with an explicit `.map(|c| -> &Self { c.borrow() })` or remove the map. Prediction tested: the E0308 error disappears. | 9.0 | H4 | H1, H3, H2 |
| **T5** Drop the explicit `'db` lifetime and the `Self: 'db` bound (or use `'static`-free elided forms) in the repro. Prediction tested: the error disappears. | 6.0 | H3 | H1, H4, H2 |

## Warnings

- H5 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E7 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
