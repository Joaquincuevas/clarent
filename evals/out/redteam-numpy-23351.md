# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 6 accepted (0 verified, 5 unverified, 1 contradicted).
- Attacks: 9 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** The measured maxima are rounded up before they are used as the bound (arcsin 3.06 becomes 4, expm1 0.53 becomes 1, tanh 3.00 stays 3). The reference is the FP32 path rather than a correctly rounded result. A regression of about 1 ULP in any function passes silently, and the 1 ULP guarantee on SPR hardware is replaced by one that CI cannot defend. | Key assumptions | A1 (contradicted) | 15 (S2) | `change.diff:180` | Compute true correctly rounded float16 references (for example with mpmath) for all 65536 inputs and compare the actual ULP error of each function with the unrounded table and with the ceil'd bound. |
| 2 | **X4** The special-value test for tanh (NaN, inf, signed values) goes from exact equality to a 3 ULP tolerance for every dtype in ['e', 'f', 'd'], not just float16. Wrong results for float32 or float64 inputs such as inf, -inf or a sign-of-NaN change would now pass. Specially crafted inputs can hit a weaker contract than before on all platforms. | Abuse | A1 (contradicted) | 15 (S2) | `change.diff:116` | Restore assert_equal for 'f' and 'd' (and for the inf cases in 'e'), and run on non-SPR and SPR machines. |
| 3 | **X2** The h_la suffix is appended for every function in the foreach list, but the header only declares 20 half-precision entry points and none for pow. If the submodule has no svml_z0_pow_h_la.s (or any other of the listed files), the build fails on SPR-capable toolchains. If it does exist, an unused object is linked. | Failure modes | A2 (unverified) | 12 (S2) | `change.diff:20` | List the *_h_la.s files in the submodule at the new commit and diff them against the foreach list in meson.build. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** float16 results from the new SVML FP16 path stay close enough to the old FP32-based results that the 1 ULP contract still holds. (`change.diff:146`) | contradicted | X1 | · | X4 | · | · | · | `change.diff:139`; `change.diff:152` |
| **A2** Every function in the SVML foreach list has an h_la object in the bumped submodule, so appending 'h_la' to the suffix list links cleanly. (`change.diff:13`) | unverified | · | X2 | · | · | X7 | · | — |
| **A3** The __svml_*s32 entry points handle any len, including tails that are not a multiple of 32 half-precision lanes. (`change.diff:86`) | unverified | · | X3 | · | · | · | · | — |
| **A4** The benchmark regressions on float32/float64 ufuncs are noise or unrelated to this patch. (`description.md:32`) | unverified | · | · | · | X6 | · | · | — |
| **A5** The build only enables SPR dispatch when the toolchain supports it, and gcc >= 12 is the only requirement. (`description.md:7`) | unverified | · | · | · | · | X8 | X9 | — |
| **A6** Testing on 65536 contiguous float16 values is enough to validate the new path. (`change.diff:175`) | unverified | · | · | · | X5 | · | · | — |

- **A1** (contradicted): `change.diff:139` — The old 1 ULP test is skipped on FP16 hardware with the reason 'SVML FP16 have slightly higher ULP errors'. `change.diff:152` — The new table allows arccos 2.54 and arcsin 3.06 ULP, and tanh 3.00 at line 171, so the 1 ULP bound no longer holds.

## Verify next

- **A2** Every function in the SVML foreach list has an h_la object in the bumped submodule, so appending 'h_la' to the suffix list links cleanly. (highest linked risk 12) — In the submodule at 32bf2a98, run: ls linux/avx512/svml_z0_*_h_la.s and compare against the foreach list, including pow.
- **A4** The benchmark regressions on float32/float64 ufuncs are noise or unrelated to this patch. (highest linked risk 9) — Re-run asv for the f and d rows (log2, expm1, cosh, tanh) on main versus the branch, several repetitions, pinned CPU, and also with the avx512_spr dispatch target disabled.
- **A5** The build only enables SPR dispatch when the toolchain supports it, and gcc >= 12 is the only requirement. (highest linked risk 9) — Build with gcc 11, clang and MSVC, and with -Dcpu-dispatch including and excluding AVX512_SPR, and check the build and import succeed.
- **A6** Testing on 65536 contiguous float16 values is enough to validate the new path. (highest linked risk 8) — Run the same comparison on arrays of odd length, with offset views, and in-place, with strides other than 1.
- **A3** The __svml_*s32 entry points handle any len, including tails that are not a multiple of 32 half-precision lanes. (highest linked risk 6) — Call each ufunc on float16 arrays of length 1, 31, 33 and 65 with a canary after the output buffer, and compare against the FP32 path.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A1 | 3 | 4→5 | 15 | S2 |
| 2 | X4 | Abuse | A1 | 3 | 4→5 | 15 | S2 |
| 3 | X2 | Failure modes | A2 | 4 | 3 | 12 | S2 |
| 4 | X7 | Dependency | A2 | 4 | 3 | 12 | S2 |
| 5 | X6 | Scale | A4 | 3 | 3 | 9 | S3 |
| 6 | X8 | Dependency | A5 | 3 | 3 | 9 | S3 |
| 7 | X9 | Reversibility | A5 | 3 | 3 | 9 | S3 |
| 8 | X5 | Scale | A6 | 4 | 2 | 8 | S3 |
| 9 | X3 | Failure modes | A3 | 3 | 2 | 6 | S3 |

- **X1**: plausibility 4 → 5 (assumption contradicted)
- **X4**: plausibility 4 → 5 (assumption contradicted)

## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 2 attack(s): X2, X3
- Abuse: 1 attack(s): X4
- Scale: 2 attack(s): X6, X5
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
- Top attacks rest on unverified assumptions (A2): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
