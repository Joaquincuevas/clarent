# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (1 verified, 3 unverified, 1 contradicted).
- Attacks: 5 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** The description says classes are handled, but the diff only sets the flag in the function-definition decorator loop. The committed snapshots show F722/F821 still firing inside a @no_type_check class. A reviewer who trusts the description would believe class-level suppression ships when it does not. The snapshots lock in the opposite behaviour, and the test plan's "class variants" only assert that errors remain. | Key assumptions | A1 (contradicted) | 15 (S2) | `description.md:15` | Run `ruff check --select F821,F722` on F821_30.py and compare against the description. Either fix the description or add class handling and update the snapshots. |
| 2 | **X3** visit_type_definition returns early, so the annotation expression is never visited. Names used only inside those annotations are never resolved, so their bindings are never marked used. An import used only in a @no_type_check annotation can then raise a new F401 false positive, which trades one false positive for another. Other annotation-driven rules (TCH, UP037) also skip these annotations. | Failure modes | A3 (unverified) | 9 (S3) | `change.diff:80` | Fixture: `from foo import A` plus `@no_type_check def f(x: "A"): ...`. Run F401. |
| 3 | **X2** The flag is OR-ed into the shared semantic flags inside the decorator loop, and the diff shows no restore. If the enclosing visit does not snapshot and restore flags, every later function, annotation and class in the module is silently exempt from F821/F722. Real undefined-name bugs would then go unreported after the first @no_type_check. Within the same decorator list, any decorator visited after no_type_check is also visited under the flag. | Failure modes | A2 (unverified) | 8 (S3) | `change.diff:71` | Fixture: a @no_type_check function followed by `def g(a: "Undefined"): ...`. Expect F821 on g. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** A class decorated with @no_type_check suppresses F821/F722 for the annotations inside it, as the description says. (`description.md:15`) | contradicted | X1 | · | · | · | · | · | `change.diff:142`; `change.diff:177` |
| **A2** The NO_TYPE_CHECK flag is restored after the decorated function is visited, so it does not leak to sibling or later definitions. (`change.diff:71`) | unverified | · | X2 | · | · | · | · | — |
| **A3** Skipping visit_type_definition only affects F821/F722. It does not change binding resolution or other rules that depend on annotations being visited. (`description.md:15`) | unverified | · | X3 | · | · | · | · | — |
| **A4** match_typing_expr recognises every spelling of the decorator that users write (aliased module, typing_extensions, from-import alias). (`change.diff:69`) | unverified | · | · | · | · | X5 | · | — |
| **A5** Deferred function bodies inherit the flag, so annotated assignments in the body are also suppressed. (`description.md:20`) | verified | · | · | X4 | · | · | · | `change.diff:142-166` |

- **A1** (contradicted): `change.diff:142` — F722_1 snapshot still reports F722 at 20:16, inside the @no_type_check class C. `change.diff:177` — F821_30 snapshot still reports F821 for `B` inside the @no_type_check class C. The only visitor change in the diff is in the function-definition decorator loop (change.diff:64-73).
- **A5** (verified): `change.diff:142-166` — The F722_1 snapshot lists errors only for class C (lines 20-21). Nothing is reported for the decorated module-level function's body.

## Verify next

- **A3** Skipping visit_type_definition only affects F821/F722. It does not change binding resolution or other rules that depend on annotations being visited. (highest linked risk 9) — Write a fixture where an import is used only in an annotation of a @no_type_check function and run F401, then the TCH and UP rules. See whether the import is reported as unused.
- **A2** The NO_TYPE_CHECK flag is restored after the decorated function is visited, so it does not leak to sibling or later definitions. (highest linked risk 8) — Add a fixture with an undecorated `def g(a: "Undefined")` after a @no_type_check function and run F821; confirm F821 is still reported for g. Read where Checker restores semantic.flags around function definitions.
- **A4** match_typing_expr recognises every spelling of the decorator that users write (aliased module, typing_extensions, from-import alias). (highest linked risk 6) — Run F821 on fixtures using `import typing as t; @t.no_type_check`, `from typing import no_type_check as ntc`, and `from typing_extensions import no_type_check`.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A1 | 3 | 5 | 15 | S2 |
| 2 | X3 | Failure modes | A3 | 3 | 3 | 9 | S3 |
| 3 | X2 | Failure modes | A2 | 4 | 2 | 8 | S3 |
| 4 | X5 | Dependency | A4 | 2 | 3 | 6 | S3 |
| 5 | X4 | Abuse | A5 | 2 | 3→2 | 4 | S4 |

- **X4**: plausibility 3 → 2 (assumption verified)

## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 2 attack(s): X3, X2
- Abuse: 1 attack(s): X4
- Scale: skipped — The change adds one bitflag check per type definition and one decorator match per function; there is no volume or complexity dimension to attack.
- Dependency: 1 attack(s): X5
- Reversibility: skipped — A pure lint-behaviour change with no persisted state or migration; the file renames and snapshots revert with a plain git revert.

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A2, A3): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
