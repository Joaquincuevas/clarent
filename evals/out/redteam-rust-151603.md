# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (1 verified, 4 unverified, 0 contradicted).
- Attacks: 5 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** The new inherent `<[T]>::as_slice` shadows any trait method of the same name that downstream code implements on `[T]` or reaches through autoderef. A crate with an extension trait providing `as_slice` or `as_str` on these types, possibly returning a different type, silently resolves to the new inherent method after upgrading the compiler. That produces type errors or a behavior change in code that was not touched. The PR text gives no evidence that compatibility was measured. | Key assumptions | A1 (unverified) | 12 (S2) | `change.diff:58` | Look for a crater run on rust-lang/rust#151603 or #130366. Otherwise grep a crates.io corpus for `fn as_str(&self)`, `fn as_slice(&self)` and `fn as_path(&self)` in trait impls for str, slices, Path, OsStr and CStr. |
| 2 | **X5** Once stable, the names, signatures and const-stability of the six methods cannot be removed or narrowed without breaking users. If the team later prefers a trait-based or `Deref`-based solution, or discovers that the inherent names block a better API, this change locks the choice in permanently. The description shows no alternatives considered and no rollback story beyond the pending FCP. | Reversibility | A4 (unverified) | 8 (S3) | `change.diff:43` | Read the FCP thread on rust-lang/rust#130366 for alternatives and objections, particularly on const-stability of `as_mut_slice`. |
| 3 | **X2** The diff removes the gate from only one file, library/alloctests/tests/lib.rs. Any other crate, tool or test that still enables `str_as_str` now hits the `stable_features` lint. If the build treats warnings as errors, stage builds or tool builds fail. Doc or feature-gate UI tests that expect the old unstable error would also fail. | Failure modes | A2 (unverified) | 6 (S3) | `change.diff:9` | Run `grep -rn str_as_str .` at the PR head and build the library, tools and ui tests with warnings denied. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Adding stable inherent identity methods (`as_str`, `as_slice`, `as_mut_slice`, `as_c_str`, `as_os_str`, `as_path`) does not collide with same-named methods in downstream crates (extension traits on `str`/`[T]`/`Path`/`OsStr`/`CStr`), which would change method resolution because inherent methods win over trait methods at the same autoderef step. The description never mentions a crater run or an ecosystem search. (`change.diff:58`) | unverified | X1 | · | · | · | · | · | — |
| **A2** The only remaining use of the `str_as_str` feature gate in the repository is the one removed from alloctests; no other crate, tool or test still has `#![feature(str_as_str)]`. (`change.diff:9`) | unverified | · | X2 | · | · | · | · | — |
| **A3** The `CURRENT_RUSTC_VERSION` placeholder is rewritten to the correct release version by the release tooling, and the PR lands before the relevant beta branch cut, so the `since` value on all 7 stable attributes is right. (`change.diff:42`) | unverified | · | · | · | · | X4 | · | — |
| **A4** Const-stability of every method, including the `&mut self` one, is something the team is willing to commit to forever, with no change to the signatures or the shared feature name. (`change.diff:68`) | unverified | · | · | · | · | · | X5 | — |
| **A5** The ByteStr counterparts stay gated behind `bstr` and are not accidentally stabilized by this change. (`description.md:7`) | verified | · | X3 | · | · | · | · | `change.diff:22`; `description.md:7` |

- **A5** (verified): `change.diff:22` — `as_byte_str` keeps `#[unstable(feature = "bstr", issue = "134915")]`; only the commented-out `str_as_str` line was removed. `description.md:7` — The description states that the ByteStr methods remain gated behind the `bstr` feature gate.

## Verify next

- **A1** Adding stable inherent identity methods (`as_str`, `as_slice`, `as_mut_slice`, `as_c_str`, `as_os_str`, `as_path`) does not collide with same-named methods in downstream crates (extension traits on `str`/`[T]`/`Path`/`OsStr`/`CStr`), which would change method resolution because inherent methods win over trait methods at the same autoderef step. The description never mentions a crater run or an ecosystem search. (highest linked risk 12) — Look for a crater report on the PR or tracking issue rust-lang/rust#130366. If there is none, grep a crates.io corpus for `fn as_str(&self)`, `fn as_slice(&self)` and `fn as_path(&self)` inside `impl ... for str`/`[T]`/`Path`.
- **A4** Const-stability of every method, including the `&mut self` one, is something the team is willing to commit to forever, with no change to the signatures or the shared feature name. (highest linked risk 8) — Ask whether the FCP discussion covered const-stability of `as_mut_slice` and whether any in-tree or ecosystem use depends on it.
- **A2** The only remaining use of the `str_as_str` feature gate in the repository is the one removed from alloctests; no other crate, tool or test still has `#![feature(str_as_str)]`. (highest linked risk 6) — Run `grep -rn str_as_str .` at the PR head, covering library/, compiler/, src/tools, tests/ui and the feature-gate tests. Any hit is a stale gate or a `stable_features` warning.
- **A3** The `CURRENT_RUSTC_VERSION` placeholder is rewritten to the correct release version by the release tooling, and the PR lands before the relevant beta branch cut, so the `since` value on all 7 stable attributes is right. (highest linked risk 4) — Confirm the merge date (2026-02-21) against the beta branch date for that release and check that the placeholder is replaced in the release branch.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A1 | 4 | 3 | 12 | S2 |
| 2 | X5 | Reversibility | A4 | 4 | 2 | 8 | S3 |
| 3 | X2 | Failure modes | A2 | 2 | 3 | 6 | S3 |
| 4 | X3 | Failure modes | A5 | 2 | 2 | 4 | S4 |
| 5 | X4 | Dependency | A3 | 2 | 2 | 4 | S4 |


## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 2 attack(s): X2, X3
- Abuse: skipped — The methods are pure identity functions (`self`) that take no input, perform no I/O, touch no privileges and contain no unsafe code, so there is no attacker-controlled surface in this diff.
- Scale: skipped — Each method is an `#[inline]` identity function with no allocation, loops or shared state, so there is no volume-dependent behavior. Ecosystem-scale name collisions are covered under key-assumptions.
- Dependency: 1 attack(s): X4
- Reversibility: 1 attack(s): X5

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A2, A4): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
