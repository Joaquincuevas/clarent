# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (0 verified, 5 unverified, 0 contradicted).
- Attacks: 6 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** Previously `dbg!(a, b)` expanded to `(dbg!(a), dbg!(b))`. Each scrutinee's temporaries (a MutexGuard, RefCell borrow or similar) were dropped at the end of its own match, before `b` was evaluated. Now `b` is evaluated inside the arm of the match on `a`, so temporaries from `a` stay alive while `b` runs. `dbg!(*m.lock().unwrap(), *m.lock().unwrap())` can newly deadlock, and `dbg!(cell.borrow_mut().x, cell.borrow().y)` can newly panic with BorrowMutError. Code that compiled and ran before the PR breaks, and only in debug-print code. | Key assumptions | A1 (unverified) | 16 (S2) | `change.diff:85` | Build the old and new std and run the Mutex and RefCell examples. Add a UI or run-pass test for temporaries across multiple dbg! arguments. |
| 2 | **X2** All expressions are evaluated first and nothing is printed until the innermost match. If a later argument panics, loops forever, calls process::exit or uses `?`/`return`, none of the earlier values are printed. `dbg!(step1(), step2_that_hangs())` used to show step1's output before the hang. Now the user sees nothing, which defeats the main use of dbg! for locating where a program dies. | Failure modes | A2 (unverified) | 15 (S2) | `change.diff:42` | Run `dbg!(1, panic!())` and `dbg!(1, loop {})` on the old and new toolchain and compare stderr. |
| 3 | **X6** The PR changes the user-visible output of every dbg! expansion and every diagnostic that goes through it (the many stderr updates to `$crate::macros::dbg_internal`). It also makes std's `macros` module public, with the reachable path `std::macros::dbg_internal` baked into user crates' expansions. Once this ships to stable, crates and snapshot tests depend on the new diagnostic wording and on the evaluation-then-print order. Reverting would change behaviour again and invalidate downstream UI snapshots, so rollback is not free. | Reversibility | A5 (unverified) | 9 (S3) | `change.diff:12` | Count the stderr snapshot files changed in the diff. Check whether `std::macros` appears in rustdoc JSON or the public API listing. Decide whether a crater run is needed before stabilizing. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Nesting the matches keeps the temporary-lifetime behaviour of the old per-expression dbg!(..) calls. Each scrutinee temporary must be dropped before the next expression is evaluated. (`change.diff:85`) | unverified | X1 | · | · | · | · | · | — |
| **A2** Printing all values only once at the end is acceptable. Nobody relies on the first value being printed before the second expression is evaluated, for example when the second expression panics, diverges, exits or returns early. (`change.diff:42`) | unverified | · | X2 | X5 | · | · | · | — |
| **A3** Macro recursion depth and the accumulating $processed/$bound lists stay within the compiler recursion limit and compile time stays acceptable for realistic argument counts. (`description.md:7`) | unverified | · | · | · | X3 | · | · | — |
| **A4** The clippy lint can assume the dbg! expansion is always a chain of single-arm matches ending in a block. No other expansion shape can reach it, including when the user's own tokens or nested dbg! calls interact with it. (`change.diff:210`) | unverified | · | · | · | · | X4 | · | — |
| **A5** Exposing the module publicly as unstable and hidden is enough to keep dbg_internal from becoming a de-facto API, and the new diagnostic text is acceptable to users. (`change.diff:12`) | unverified | · | · | · | · | · | X6 | — |

## Verify next

- **A1** Nesting the matches keeps the temporary-lifetime behaviour of the old per-expression dbg!(..) calls. Each scrutinee temporary must be dropped before the next expression is evaluated. (highest linked risk 16) — Compile and run `let m = Mutex::new(1); dbg!(*m.lock().unwrap(), *m.lock().unwrap());` before and after the PR. Compare whether it deadlocks or fails to borrow-check.
- **A2** Printing all values only once at the end is acceptable. Nobody relies on the first value being printed before the second expression is evaluated, for example when the second expression panics, diverges, exits or returns early. (highest linked risk 15) — Run `dbg!(1, panic!())` and `dbg!(compute(), std::process::exit(1))` on the old and new macro and compare stderr.
- **A5** Exposing the module publicly as unstable and hidden is enough to keep dbg_internal from becoming a de-facto API, and the new diagnostic text is acceptable to users. (highest linked risk 9) — Check whether `std::macros` shows in rustdoc, in std's public item list or in tab completion. Check which other items in that module become reachable. Check how many UI stderr files across the repo changed.
- **A4** The clippy lint can assume the dbg! expansion is always a chain of single-arm matches ending in a block. No other expansion shape can reach it, including when the user's own tokens or nested dbg! calls interact with it. (highest linked risk 6) — Run clippy::dbg_macro over dbg! used inside async blocks, closures, nested dbg!(dbg!(x)) and macro-generated code. Look for ICEs from the unreachable! arms.
- **A3** Macro recursion depth and the accumulating $processed/$bound lists stay within the compiler recursion limit and compile time stays acceptable for realistic argument counts. (highest linked risk 4) — Generate dbg! calls with 10, 50, 100 and 200 arguments. Record whether the recursion_limit error appears and how long compilation takes (expected to be quadratic).

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A1 | 4 | 4 | 16 | S2 |
| 2 | X2 | Failure modes | A2 | 3 | 5 | 15 | S2 |
| 3 | X6 | Reversibility | A5 | 3 | 3 | 9 | S3 |
| 4 | X4 | Dependency | A4 | 3 | 2 | 6 | S3 |
| 5 | X5 | Abuse | A2 | 3 | 2 | 6 | S3 |
| 6 | X3 | Scale | A3 | 2 | 2 | 4 | S4 |


## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 1 attack(s): X2
- Abuse: 1 attack(s): X5
- Scale: 1 attack(s): X3
- Dependency: 1 attack(s): X4
- Reversibility: 1 attack(s): X6

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A2, A5): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
