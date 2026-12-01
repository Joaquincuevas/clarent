# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 6 accepted (1 verified, 5 unverified, 0 contradicted).
- Attacks: 6 accepted, ranked by risk = impact × plausibility.
- Highest severity: S3.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X3** `ManuallyDrop` is now imported at module level, but the visible users (`WakerRef` and `waker_ref`) moved inside `cfg_rt!`. Without the `rt` feature the import, and possibly the unconditional `waker` helper, can trigger unused-import or dead_code warnings. Under `-D warnings` that breaks the build for users or CI jobs with narrow feature sets. | Failure modes | A3 (unverified) | 9 (S3) | `change.diff:208` | Run `RUSTFLAGS=-Dwarnings cargo check -p tokio --no-default-features` and with only `--features sync`, `net` or `time`. |
| 2 | **X5** The `wake` module and the `Wake` trait were previously compiled only under `cfg_rt!`. They are now always compiled and always re-exported. Any feature set where neither `waker` nor `Wake` has a caller gets an unused-import or dead_code failure. The park.rs import `use crate::util::{waker, Wake};` also couples it to this unconditional export. | Dependency | A3 (unverified) | 9 (S3) | `change.diff:184` | grep -rn 'util::{waker\\|util::Wake\\|waker(' tokio/src and check every feature combination in the CI feature matrix (`cargo hack check --each-feature -p tokio`). |
| 3 | **X4** The description presents this as a mechanical swap, yet the diff rewrites unsafe waker construction in the runtime park path and in tokio-test. It also restructures cfg gating in util/mod.rs. No test changes appear in the diff and no loom or miri run is mentioned, so a subtle refcount or wake-ordering regression would not be caught by this PR's own evidence. | Failure modes | A6 (unverified) | 8 (S3) | `description.md:5` | Confirm the loom, miri and feature-matrix CI jobs ran green on this PR. Check whether any test covers wake_by_ref on UnparkThread. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** The new generic `waker::<W>` plus the existing `waker_vtable::<W>()` produce a vtable whose clone/wake/wake_by_ref/drop correctly pair with a pointer obtained from `Arc::into_raw`. The vtable body is not in the diff, so it is never shown. (`change.diff:271`) | unverified | X1 | · | · | · | · | · | — |
| **A2** `MockTask::clone()` only clones the Arc, so `self.clone().into_waker()` has the same refcount behavior as the old `self.waker.clone()`. Tests that use `waker_ref_count` depend on this. (`change.diff:23`) | unverified | X2 | · | · | · | · | · | — |
| **A3** Removing `cfg_rt!` from the `wake` module declaration and re-export is warning-free in every feature combination. `ManuallyDrop` and `waker` must be used (or allowed) even when `rt` is off. (`change.diff:208`) | unverified | · | X3 | · | · | X5 | · | — |
| **A4** `Inner::unpark` has the same semantics whether it is reached through `wake` (which consumes the Arc) or through `wake_by_ref`, and no caller relied on the old raw vtable's refcount handling. (`change.diff:136`) | unverified | · | · | · | · | X6 | · | — |
| **A5** The loom `Arc` supports `into_raw`/`from_raw`, so routing park.rs through the shared `waker()` helper still compiles under `cfg(loom)`. (`change.diff:104`) | verified | · | · | · | · | · | · | `change.diff:104`; `change.diff:133` |
| **A6** The refactor is purely behavior-preserving and needs no new tests. The description gives no testing or loom evidence. (`description.md:5`) | unverified | · | X4 | · | · | · | · | — |

- **A5** (verified): `change.diff:104` — park.rs imports Arc from crate::loom::sync. `change.diff:133` — The removed code already called Arc::into_raw on that Arc, so loom support for raw conversion was already relied on.

## Verify next

- **A3** Removing `cfg_rt!` from the `wake` module declaration and re-export is warning-free in every feature combination. `ManuallyDrop` and `waker` must be used (or allowed) even when `rt` is off. (highest linked risk 9) — Run `cargo check -p tokio --no-default-features` and `cargo check -p tokio --no-default-features --features sync`, with RUSTFLAGS=-Dwarnings. Check whether `waker` and `ManuallyDrop` are used outside the cfg_rt block.
- **A6** The refactor is purely behavior-preserving and needs no new tests. The description gives no testing or loom evidence. (highest linked risk 8) — Look at CI results for this PR (loom job, miri, feature-matrix job) and check whether the diff adds or changes any tests.
- **A1** The new generic `waker::<W>` plus the existing `waker_vtable::<W>()` produce a vtable whose clone/wake/wake_by_ref/drop correctly pair with a pointer obtained from `Arc::into_raw`. The vtable body is not in the diff, so it is never shown. (highest linked risk 5) — Read waker_vtable, clone_arc_raw, wake_arc_raw, wake_by_ref_arc_raw and drop_arc_raw in tokio/src/util/wake.rs. Confirm that each treats the pointer as the one from Arc::into_raw, and that wake_by_ref does not decrement the count.
- **A2** `MockTask::clone()` only clones the Arc, so `self.clone().into_waker()` has the same refcount behavior as the old `self.waker.clone()`. Tests that use `waker_ref_count` depend on this. (highest linked risk 4) — grep 'impl Clone for MockTask\|derive.*Clone' tokio-test/src/task.rs and check whether any other field is cloned. Run the tokio-test tests that call waker_ref_count.
- **A4** `Inner::unpark` has the same semantics whether it is reached through `wake` (which consumes the Arc) or through `wake_by_ref`, and no caller relied on the old raw vtable's refcount handling. (highest linked risk 4) — Read Inner::unpark in tokio/src/runtime/park.rs and compare it with the removed unsafe wake and wake_by_ref. Run the park and block_on tests, including the loom ones.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X3 | Failure modes | A3 | 3 | 3 | 9 | S3 |
| 2 | X5 | Dependency | A3 | 3 | 3 | 9 | S3 |
| 3 | X4 | Failure modes | A6 | 4 | 2 | 8 | S3 |
| 4 | X1 | Key assumptions | A1 | 5 | 1 | 5 | S4 |
| 5 | X2 | Key assumptions | A2 | 2 | 2 | 4 | S4 |
| 6 | X6 | Dependency | A4 | 2 | 2 | 4 | S4 |


## Class coverage

- Key assumptions: 2 attack(s): X1, X2
- Failure modes: 2 attack(s): X3, X4
- Abuse: skipped — Internal refactor of pub(crate) waker helpers and a test-utility crate. There is no untrusted input, privilege boundary or new public API surface for a hostile caller.
- Scale: skipped — Neither the number of wakers nor the work done per wake changes. `wake_by_ref` still takes `&Arc` without touching the refcount, and the generic vtable is monomorphized per type. No new loops, allocations or contention appear in the diff.
- Dependency: 2 attack(s): X5, X6
- Reversibility: skipped — A pure code refactor with no persisted state, migration, wire format or public API change. `git revert` restores the previous behavior, and the only residual risk is the soundness question already covered in A1.

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- assumption A5 has no accepted attack.
- Top attacks rest on unverified assumptions (A3, A6): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
