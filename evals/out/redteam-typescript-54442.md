# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 4 accepted (0 verified, 4 unverified, 0 contradicted).
- Attacks: 5 accepted, ranked by risk = impact × plausibility.
- Highest severity: S3.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X5** Rollback is only discovered after a user hits the assert, and it needs a revert in a later release. In the meantime the old graceful error is gone. The message also gives no input details, so the triggering case may be hard to reproduce from a crash report. Once released, users on that version cannot get the old behavior back without upgrading. | Reversibility | A1 (unverified) | 9 (S3) | `change.diff:15` | Decide whether the assert is enabled in released builds. If so, consider logging plus the old fallback for one release, or shipping the assert only in debug and test builds first. |
| 2 | **X1** The justification is one sentence of observation with no stated method and no test. If some input does reach the empty-candidates branch, a graceful error becomes an unhandled exception. Dead-looking error paths often exist for malformed types from JS files, unions, or partially resolved symbols in the editor. | Key assumptions | A1 (unverified) | 8 (S3) | `description.md:5` | Ask how it was determined: coverage run or code reading? Instrument the old branch and run the full test suite plus a large real-world corpus to see whether it ever fires. |
| 3 | **X2** If the branch is reachable, the user previously got error 2346 and resolveErrorCall(node). Now the checker throws mid-resolution. In tsserver this can fail the request for the whole file (no diagnostics, hover or completions) or abort a tsc run with a stack trace instead of a normal diagnostic. The failure moves from a local, reported error to a crash. | Failure modes | A4 (unverified) | 8 (S3) | `change.diff:15` | Craft inputs where signatures or candidates could be empty and run them under tsc and tsserver. Confirm how Debug.assert failures are handled in each host. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** The branch where candidates is empty is unreachable for every input, including the ones the existing tests do not cover. The only support is the author's observation of the code and tests. (`description.md:5`) | unverified | X1 | · | · | · | · | X5 | — |
| **A2** reorderCandidates always yields at least one candidate whenever signatures is non-empty, and callers never reach resolveCall with an empty signatures list. This ordering and caller contract is never stated. (`change.diff:8`) | unverified | · | · | X3 | · | · | · | — |
| **A3** Nothing outside the checker uses diagnostic 2346 or its message: no localization files, no editor code fixes, no baselines, no external tooling or users' suppression lists. (`change.diff:29`) | unverified | · | · | · | · | X4 | · | — |
| **A4** A Debug.assert failure is an acceptable way to discover a wrong assumption. This presumes the assert is a no-op or harmless in shipped builds, or that a crash in the compiler or language server is tolerable. (`change.diff:15`) | unverified | · | X2 | · | · | · | · | — |

## Verify next

- **A1** The branch where candidates is empty is unreachable for every input, including the ones the existing tests do not cover. The only support is the author's observation of the code and tests. (highest linked risk 9) — Grep every caller of resolveCall and trace what reorderCandidates can return. Fuzz or run the full test suite and a large real-world corpus with the assert enabled. Check whether the observation came from coverage or from reading the code.
- **A4** A Debug.assert failure is an acceptable way to discover a wrong assumption. This presumes the assert is a no-op or harmless in shipped builds, or that a crash in the compiler or language server is tolerable. (highest linked risk 8) — Check whether Debug.assert throws in release builds of tsc and tsserver. Check whether the language service catches the exception per request or the server process dies.
- **A2** reorderCandidates always yields at least one candidate whenever signatures is non-empty, and callers never reach resolveCall with an empty signatures list. This ordering and caller contract is never stated. (highest linked risk 6) — Read reorderCandidates and each resolveCall call site (call, new, tagged template, decorator, JSX). Look for paths where signatures is empty, such as a spread of an empty union or a JS constructor function.
- **A3** Nothing outside the checker uses diagnostic 2346 or its message: no localization files, no editor code fixes, no baselines, no external tooling or users' suppression lists. (highest linked risk 4) — grep -rn 'Call_target_does_not_contain_any_signatures\\|2346' across src, tests/baselines and the localized diagnostic files. Search public repos for ts-ignore lists or tooling that match code 2346.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X5 | Reversibility | A1 | 3 | 3 | 9 | S3 |
| 2 | X1 | Key assumptions | A1 | 4 | 2 | 8 | S3 |
| 3 | X2 | Failure modes | A4 | 4 | 2 | 8 | S3 |
| 4 | X3 | Abuse | A2 | 3 | 2 | 6 | S3 |
| 5 | X4 | Dependency | A3 | 2 | 2 | 4 | S4 |


## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 1 attack(s): X2
- Abuse: 1 attack(s): X3
- Scale: skipped — The change removes a rarely run error branch and adds one length check. It has no volume, throughput or resource implications to attack.
- Dependency: 1 attack(s): X4
- Reversibility: 1 attack(s): X5

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A4): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
