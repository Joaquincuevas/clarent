# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 4 accepted (0 verified, 4 unverified, 0 contradicted).
- Attacks: 6 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** slice(i) allocates a new array and copies the N-i surviving elements, so the work is still O(N-i). It trades in-place shifting for a copy plus an allocation. For a buffer with few removed entries (i just over 256) and many remaining, this is more expensive than splice. The claim of 'eliminates' is wrong in the case that matters most. | Key assumptions | A1 (unverified) | 12 (S2) | `description.md:5` | Microbenchmark splice(0,i) against slice(i) for i=257 and N in {1e3, 1e5, 1e6}. Compare time and heap allocation. |
| 2 | **X2** splice mutated the shared array in place. Now the state points at a new array while the local `buffered` and any other holder keep the old one. If code after this branch, a re-entrant write from a callback, or a getter reads or appends through the stale reference, writes are lost or chunks are duplicated or dropped. This corrupts stream data silently. | Failure modes | A2 (unverified) | 10 (S3) | `change.diff:10` | Read the rest of clearBuffer and every use of `buffered` after this branch. Write a test that writes from inside a write callback while the buffer is above 256 entries and verify the order and count of chunks. |
| 3 | **X4** With a slow consumer and a fast producer the buffer grows large and each clearBuffer with i > 256 allocates a fresh array of the remaining size. Old and new arrays coexist until GC, so peak memory rises and GC pressure goes up, the opposite of the stated benefit. Repeated drains in large steps make this quadratic in allocated bytes. | Scale | A4 (unverified) | 9 (S3) | `description.md:5` | Run a stream with a slow writev sink and 1e6 queued chunks under --trace-gc before and after, and compare peak RSS and total GC pause. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Slicing is cheaper than splicing for the removed prefix, so the O(N) cost disappears. (`description.md:5`) | unverified | X1 | · | · | · | · | · | — |
| **A2** Replacing the array object in state is safe because no other code holds a reference to the old `buffered` array and expects in-place mutation. (`change.diff:10`) | unverified | · | X2 | · | · | · | · | — |
| **A3** `ArrayPrototypeSlice` is already imported from primordials in writable.js and `kBufferedValue` is already defined there. (`description.md:5`) | unverified | · | · | · | · | X3 | · | — |
| **A4** A single profile of 90 to 1 ticks represents real workloads, and the reduced GC overhead claim holds even though slice allocates a new array. (`description.md:7`) | unverified | X6 | · | X5 | X4 | · | · | — |

## Verify next

- **A1** Slicing is cheaper than splicing for the removed prefix, so the O(N) cost disappears. (highest linked risk 12) — Read the V8 implementation of Array.prototype.slice and splice. Does slice(i) copy the remaining N-i elements into a new backing store, making it O(N-i)? Microbenchmark both at i=257 and N=1e3, 1e5 and 1e6.
- **A2** Replacing the array object in state is safe because no other code holds a reference to the old `buffered` array and expects in-place mutation. (highest linked risk 10) — grep -n 'kBufferedValue\\|state.buffered\\|buffered\b' lib/internal/streams/writable.js and the callers of clearBuffer, including the `buffered` getter and the code after this branch. Does anything cache the old array across this call?
- **A4** A single profile of 90 to 1 ticks represents real workloads, and the reduced GC overhead claim holds even though slice allocates a new array. (highest linked risk 9) — Ask for the benchmark script and the profile command. Run benchmark/streams/writable-* before and after with --trace-gc and compare allocation volume and GC time.
- **A3** `ArrayPrototypeSlice` is already imported from primordials in writable.js and `kBufferedValue` is already defined there. (highest linked risk 8) — grep -n 'ArrayPrototypeSlice' lib/internal/streams/writable.js. Is it in the primordials destructuring at the top of the file? The diff touches only one hunk.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A1 | 3 | 4 | 12 | S2 |
| 2 | X2 | Failure modes | A2 | 5 | 2 | 10 | S3 |
| 3 | X4 | Scale | A4 | 3 | 3 | 9 | S3 |
| 4 | X3 | Dependency | A3 | 4 | 2 | 8 | S3 |
| 5 | X6 | Key assumptions | A4 | 2 | 4 | 8 | S3 |
| 6 | X5 | Abuse | A4 | 3 | 2 | 6 | S3 |


## Class coverage

- Key assumptions: 2 attack(s): X1, X6
- Failure modes: 1 attack(s): X2
- Abuse: 1 attack(s): X5
- Scale: 1 attack(s): X4
- Dependency: 1 attack(s): X3
- Reversibility: skipped — The change is one internal line in lib/internal/streams/writable.js with no data format, API or migration, so a revert is a trivial one-line diff.

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A2, A4): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
