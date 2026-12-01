# ACH: artifact-dir was not locked panic in cargo check --workspace since nightly-2025-11-21 (rust-lang/cargo#16297)

**Question:** Why does `cargo check --workspace` panic with 'artifact-dir was not locked' at compilation_files.rs:467 on nightly-2025-11-21 but not on nightly-2025-11-20 in this reporter's workspace?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H3 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** The per-package codegen-backend (cranelift) profile overrides give some units a different config, so a code path under `check --workspace` creates or uplifts a unit with CompileMode::Build that was never locked. Prediction: removing the overrides makes the panic disappear. | 0 | alive | — |
| 1 | **H2** A regression in cargo's artifact-dir/uplift locking logic, merged between the 2025-11-20 and 2025-11-21 nightlies, affects any multi-root `--workspace` check, independent of cranelift. Prediction: a minimal multi-member workspace without cranelift also panics, and bisecting cargo commits finds a change in this area. | 0 | alive | — |
| 1 | **H3** A specific workspace member or target (build script, proc-macro, or a dependency unit that is also a root) is scheduled with CompileMode::Build during a check, so `uplift_to` is reached without the early return for check mode. Prediction: `cargo check -p <member>` panics only for that member. | 0 | alive | — |
| 1 | **H5** Something else (for example a toolchain packaging issue, or a bug in the mix of unstable features). | 0 | catch-all | — |
| 2 | **H4** Reporter-specific cargo configuration (custom artifact-dir/build-dir/target-dir settings or unstable flags in .cargo/config.toml) interacts badly with the new layout/locking code. Prediction: the panic disappears with a clean config and CARGO_* env overrides unset. | 6 | contested | E2 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** After `cargo clean`, `cargo check --workspace` succeeds on nightly-2025-11-20 and panics with 'artifact-dir was not locked' at compilation_files.rs:467:18 on nightly-2025-11-21. _(https://github.com/rust-lang/cargo/issues/16297)_ | 9 | C | CC | C | N | C |
| **E2** `cargo build`, `cargo run` and `cargo check` without --workspace are reported as unaffected; only `check --workspace` panics. _(https://github.com/rust-lang/cargo/issues/16297)_ | 6 | C | C | C | I | N |
| **E3** The reproduction runs `cargo clean` before each toolchain switch, so the failure is not caused by stale target state from the other nightly. _(https://github.com/rust-lang/cargo/issues/16297)_ | 4 | N | N | N | N | N |
| **E4** The reporter says the workspace is complex: it uses the unstable codegen-backend feature for cranelift, with per-package overrides because not all members are cranelift-compatible. They suspect this is related. _(https://github.com/rust-lang/cargo/issues/16297#issuecomment-3574990357)_ | 4 | CC | N | N | N | N |
| **E5** A reading of the code shows that a few lines above the panic, the function returns early for check-mode builds (compilation_files.rs L427-430), so reaching L467 implies `uplift_to` was called with CompileMode::Build during `cargo check`. _(https://github.com/rust-lang/cargo/issues/16297#issuecomment-3575718038)_ | 9 | N | C | CC | N | N |
| **E6** rust-analyzer in VS Code also crashes on launch for the reporter, which is consistent with it running a workspace-wide check. _(https://github.com/rust-lang/cargo/issues/16297)_ | 1 | C | C | C | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E2 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E3 | non-diagnostic | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E3, E4, E5, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E2** the leader becomes: H1, H2, H3, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Remove the per-package codegen-backend (cranelift) overrides and re-run `cargo check --workspace` on nightly-2025-11-21. If the panic disappears, cranelift is implicated. | 13.5 | H2, H3, H4 | H1 |
| **T3** Run `cargo check -p <member>` for each workspace member individually and see whether only one member (for example one with a build script or proc-macro) triggers the panic. | 13.5 | H3 | H2, H4 |
| **T4** Create a minimal multi-member workspace (a library, a proc-macro and a crate with a build script) with no cranelift or other unstable config and run `cargo check --workspace` on nightly-2025-11-21. | 13.5 | H2, H3 | H1, H4 |
| **T6** Bisect cargo commits between the 2025-11-20 and 2025-11-21 nightlies (for example with cargo-bisect-rustc) and inspect the culprit change for artifact-dir or uplift logic. | 3.0 | H2, H3 | — |
| **T5** Run `cargo check --workspace` with all .cargo/config.toml files and CARGO_* environment overrides neutralised (clean CARGO_HOME, no artifact-dir/build-dir settings). | 6.0 | H1, H2, H3 | H4 |

## Warnings

- H4 passes the refutation threshold on a single item (E2), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E2 and its rating.
- H5 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E2 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
