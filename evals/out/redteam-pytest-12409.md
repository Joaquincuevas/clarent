# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 7 accepted (0 verified, 7 unverified, 0 contradicted).
- Attacks: 9 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X2** The author states they don't understand the algorithm yet rewrote its queue semantics. The only added test uses three identical items and asserts nothing about order, so a subtle ordering regression (items from one param group split apart, causing extra teardown/setup of expensive module or session fixtures) would pass CI and ship. | Key assumptions | A2 (unverified) | 16 (S2) | `description.md:11` | Mutate the new code (e.g. last=True in move_to_end) and run the test suite; if everything still passes, order is untested. |
| 2 | **X1** The old code did appendleft and let duplicates accumulate; the new code moves the item to the front of every argkey queue across all HIGH_SCOPES. When an item shares several argkeys, the last move wins, so the relative order of items inside other keys' queues can differ from before. The visible effect is a different test execution order, and possibly more session/module fixture setups and teardowns for some parametrization patterns, with no test pinning it. | Key assumptions | A1 (unverified) | 12 (S2) | `change.diff:208` | Generate suites with 2-3 overlapping parametrized fixtures at module and session scope; record the order and the number of fixture setups with the old and the new code, and diff them. |
| 3 | **X5** The regression test generates only 3 items, so it measures the number of parameters (26) rather than item count. If the slowdown returns it may take minutes or run out of memory instead of failing, with no timeout; conversely it does not cover growth in item count, so a different quadratic pattern would be undetected. | Scale | A4 (unverified) | 12 (S2) | `change.diff:246` | Revert the fix and run the test with a stopwatch; add pytest-timeout or an assertion on queue sizes and see whether it fails cleanly. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Moving an already-queued item to the front is the semantically correct replacement for the old appendleft-with-duplicates behavior, and the resulting test order is equivalent where it matters (fewest high-scope setups/teardowns). (`description.md:11`) | unverified | X1 | · | · | · | · | X9 | — |
| **A2** The author's own understanding of the algorithm is sufficient to change its core data structure without a spec or an order-asserting test. (`description.md:11`) | unverified | X2 | · | · | · | · | · | — |
| **A3** Items in the same group are few enough that the per-slice list comprehension over every item sharing a key stays cheap. (`change.diff:198`) | unverified | · | · | X6 | X4 | · | · | — |
| **A4** The regression test would detect a return of the slowdown. (`change.diff:253`) | unverified | · | · | · | X5 | · | · | — |
| **A5** Nothing outside this file imports the renamed or removed helpers (get_parametrized_fixture_keys, fix_cache_order). (`change.diff:50`) | unverified | · | · | · | · | X7 | · | — |
| **A6** typing.OrderedDict can be imported and used at runtime (including as defaultdict factory and in subscripted annotations) on every Python version pytest supports, and dict insertion order is guaranteed. (`change.diff:20`) | unverified | · | · | · | · | X8 | · | — |
| **A7** Skipping ignore.add when slicing_argkey is None leaves the loop behavior unchanged for the no-argkey-only case and cannot cause an infinite loop. (`change.diff:223`) | unverified | · | X3 | · | · | · | · | — |

## Verify next

- **A2** The author's own understanding of the algorithm is sufficient to change its core data structure without a spec or an order-asserting test. (highest linked risk 16) — Does any existing or new test assert the exact resulting order for a case where an item is re-queued under several argkeys? grep testing/python/fixtures.py for reorder assertions.
- **A1** Moving an already-queued item to the front is the semantically correct replacement for the old appendleft-with-duplicates behavior, and the resulting test order is equivalent where it matters (fewest high-scope setups/teardowns). (highest linked risk 12) — Run the full pytest suite plus a before/after comparison of the collected order (--collect-only -q) on several parametrized suites with module/class/package/session scoped params and diff the results.
- **A4** The regression test would detect a return of the slowdown. (highest linked risk 12) — Revert only the fix and run the new test: does it fail quickly, hang, or still pass? Is there a timeout or a bounded-size assertion?
- **A7** Skipping ignore.add when slicing_argkey is None leaves the loop behavior unchanged for the no-argkey-only case and cannot cause an infinite loop. (highest linked risk 10) — Test with items that have no argkeys at the scope plus a mix of keyed items; confirm the outer while terminates and every item ends in items_done exactly once.
- **A3** Items in the same group are few enough that the per-slice list comprehension over every item sharing a key stays cheap. (highest linked risk 9) — Benchmark reorder_items with e.g. 50k items sharing one session-scoped param and with many distinct keys; compare against the pre-change code.
- **A5** Nothing outside this file imports the renamed or removed helpers (get_parametrized_fixture_keys, fix_cache_order). (highest linked risk 6) — grep the repo and popular plugins (pytest-xdist, pytest-django, pytest-order, pytest-randomly) for get_parametrized_fixture_keys and fix_cache_order.
- **A6** typing.OrderedDict can be imported and used at runtime (including as defaultdict factory and in subscripted annotations) on every Python version pytest supports, and dict insertion order is guaranteed. (highest linked risk 4) — Check the minimum Python in pyproject.toml/tox.ini and run the suite on that interpreter; confirm typing.OrderedDict exists and is instantiable there.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X2 | Key assumptions | A2 | 4 | 4 | 16 | S2 |
| 2 | X1 | Key assumptions | A1 | 4 | 3 | 12 | S2 |
| 3 | X5 | Scale | A4 | 3 | 4 | 12 | S2 |
| 4 | X3 | Failure modes | A7 | 5 | 2 | 10 | S3 |
| 5 | X4 | Scale | A3 | 3 | 3 | 9 | S3 |
| 6 | X6 | Abuse | A3 | 3 | 2 | 6 | S3 |
| 7 | X7 | Dependency | A5 | 3 | 2 | 6 | S3 |
| 8 | X9 | Reversibility | A1 | 2 | 3 | 6 | S3 |
| 9 | X8 | Dependency | A6 | 4 | 1 | 4 | S4 |


## Class coverage

- Key assumptions: 2 attack(s): X2, X1
- Failure modes: 1 attack(s): X3
- Abuse: 1 attack(s): X6
- Scale: 2 attack(s): X5, X4
- Dependency: 2 attack(s): X7, X8
- Reversibility: 1 attack(s): X9

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- attacks[6]: no id, numbered X7; give each attack an id so it can be referred to
- attacks[7]: no id, numbered X8; give each attack an id so it can be referred to
- attacks[8]: no id, numbered X9; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A2, A4): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
