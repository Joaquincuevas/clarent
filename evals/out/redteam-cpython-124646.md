# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (0 verified, 5 unverified, 0 contradicted).
- Attacks: 7 accepted, ranked by risk = impact × plausibility.
- Highest severity: S3.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X6** Several interpreters now read and write one dict. If two such interpreters can run on different threads without a common GIL, concurrent PyDict_SetDefault on the interned dict corrupts it or races on refcounts, giving crashes that are harder to diagnose than the original bug. The text never states the locking guarantee. | Key assumptions | A1 (unverified) | 10 (S3) | `change.diff:34` | Verify GIL ownership for interpreters with shared obmalloc, and run a threaded stress test interning strings from main and sub-interpreters under ThreadSanitizer. |
| 2 | **X4** Interned strings created by sub-interpreters now live in the main interpreter's dict and are only released at the end of the process. An application that repeatedly creates and destroys sub-interpreters that intern distinct strings grows the main dict and memory without bound, and the dict gets slower to resize. | Scale | A4 (unverified) | 9 (S3) | `change.diff:28` | Create and destroy 10k shared-obmalloc sub-interpreters, each interning unique strings, and chart RSS and len of the main interned dict. |
| 3 | **X5** Code running in a sub-interpreter can intern arbitrary strings (for example by setting many unique attribute names via sys.intern), and these now land in the main interpreter's dict. This lets less-trusted sub-interpreter code inflate the main interpreter's memory and contend on its dict, so a sandboxed sub-interpreter is no longer isolated on this resource. | Abuse | A1 (unverified) | 9 (S3) | `description.md:9` | From a sub-interpreter call sys.intern on millions of unique strings and measure the main interpreter's interned dict size and memory after the sub-interpreter exits. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Sub-interpreters that share obmalloc state never run concurrently with the main interpreter without a shared GIL, so mutating one interned dict from several interpreters is safe. (`change.diff:34`) | unverified | X6 | · | X5 | · | · | · | — |
| **A2** The main interpreter's interned dict exists (non-NULL) and the main interpreter is alive whenever a sub-interpreter initializes or clears its interned dict. (`change.diff:46`) | unverified | · | X2 | · | · | X7 | · | — |
| **A3** Only interpreters that share obmalloc can receive immortal interned strings from single-phase init modules, so interpreters with their own obmalloc need no fix. (`description.md:8`) | unverified | X1 | · | · | · | · | · | — |
| **A4** Keeping sub-interpreter interned strings in the main dict until all interpreters are freed has no unacceptable memory cost. (`change.diff:28`) | unverified | · | · | · | X4 | · | · | — |
| **A5** Skipping the clear and the debug assert for shared-dict interpreters loses no important checking or cleanup, and the Py_INCREF/Py_DECREF pair stays balanced on every path. (`change.diff:63`) | unverified | · | X3 | · | · | · | · | — |

## Verify next

- **A1** Sub-interpreters that share obmalloc state never run concurrently with the main interpreter without a shared GIL, so mutating one interned dict from several interpreters is safe. (highest linked risk 10) — Confirm in the runtime whether Py_RTFLAGS_USE_MAIN_OBMALLOC always implies a shared GIL, and whether PyDict_SetDefault on the interned dict is reachable from two threads in different interpreters.
- **A4** Keeping sub-interpreter interned strings in the main dict until all interpreters are freed has no unacceptable memory cost. (highest linked risk 9) — Loop create/intern many unique strings/destroy sub-interpreters in a long-lived main interpreter and watch RSS and the size of the main interned dict.
- **A2** The main interpreter's interned dict exists (non-NULL) and the main interpreter is alive whenever a sub-interpreter initializes or clears its interned dict. (highest linked risk 8) — Trace the init and finalization order of _PyUnicode_InitGlobalObjects and init_interned_dict against main interpreter startup and teardown, and test creating a sub-interpreter during early init or late finalization.
- **A3** Only interpreters that share obmalloc can receive immortal interned strings from single-phase init modules, so interpreters with their own obmalloc need no fix. (highest linked risk 8) — Check whether an interpreter with its own obmalloc can still load a basic single-phase init (m_size == -1) module, and whether m_copy strings can reach it through import_find_extension().
- **A5** Skipping the clear and the debug assert for shared-dict interpreters loses no important checking or cleanup, and the Py_INCREF/Py_DECREF pair stays balanced on every path. (highest linked risk 6) — Run a debug build with subinterpreter create/destroy tests under refleak checking and verify the main interned dict refcount returns to baseline.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X6 | Key assumptions | A1 | 5 | 2 | 10 | S3 |
| 2 | X4 | Scale | A4 | 3 | 3 | 9 | S3 |
| 3 | X5 | Abuse | A1 | 3 | 3 | 9 | S3 |
| 4 | X1 | Key assumptions | A3 | 4 | 2 | 8 | S3 |
| 5 | X2 | Failure modes | A2 | 4 | 2 | 8 | S3 |
| 6 | X7 | Dependency | A2 | 4 | 2 | 8 | S3 |
| 7 | X3 | Failure modes | A5 | 2 | 3 | 6 | S3 |


## Class coverage

- Key assumptions: 2 attack(s): X6, X1
- Failure modes: 2 attack(s): X2, X3
- Abuse: 1 attack(s): X5
- Scale: 1 attack(s): X4
- Dependency: 1 attack(s): X7
- Reversibility: skipped — The change is an internal runtime fix with no persisted data, public API or ABI change, so a plain revert of the commit undoes it; no migration or rollout state exists.

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- attacks[6]: no id, numbered X7; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A4): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
