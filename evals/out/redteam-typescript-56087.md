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
| 1 | **X1** The helper is documented as an aliasing/merging identity check. The patch makes two distinct type-alias symbols count as 'the same reference', and because s1 or s2 is reassigned, the function can return the aliasSymbol instead of the original. Any caller that uses the returned symbol for something other than declaration emit, such as name lookup or accessibility, then gets a different symbol and could report a wrong 'cannot be named' error or emit the wrong name. | Key assumptions | A2 (unverified) | 12 (S2) | `change.diff:6` | grep callers of getSymbolIfSameReference and run the full compiler test suite with baseline diffs reviewed, looking for emit changes outside the new test. |
| 2 | **X2** For generic aliases, aliases of primitives, or aliases that resolve to a type with a different aliasSymbol, the declared type's aliasSymbol may be a different alias than the one the user imported. Declaration emit then prints a name the user never wrote, or one that is not exported from the entry point, producing a .d.ts that fails to compile. The new baseline already shows `bar` emitting OtherType, a name that does not appear in the source. | Failure modes | A1 (unverified) | 12 (S2) | `change.diff:10` | Add tests with a generic alias (type G<T> = import('./inner').Box<T>), an alias whose target is not exported from the package entry point, and an alias chain. Compile the emitted .d.ts in a second project. |
| 3 | **X3** find returns only the first type-alias declaration, and the guard tests flags on one symbol but declarations on the other. When an import-alias symbol or a merged value+type symbol reaches this branch the replacement is skipped or applied to the wrong side. The original bug (issue 49171) then still reproduces in those variants, or the result depends on argument order. | Failure modes | A3 (unverified) | 9 (S3) | `change.diff:9` | Call the helper in both argument orders in tests: alias-vs-import-specifier, alias-vs-merged const+type. Confirm the results are symmetric. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Replacing a type-alias symbol with the aliasSymbol of its declared type always yields a symbol that is the correct one to reference in emitted declarations. (`change.diff:10`) | unverified | · | X2 | · | · | · | X6 | — |
| **A2** Every caller of getSymbolIfSameReference tolerates getting back a reassigned s1 (the alias target) instead of the symbol it passed in. (`change.diff:15`) | unverified | X1 | · | · | · | · | · | — |
| **A3** The asymmetric guard (flags tested on one symbol, declarations tested on the other) covers every case where two symbols are type aliases of each other, including import-alias symbols whose declarations are not type aliases. (`change.diff:9`) | unverified | · | X3 | · | · | · | · | — |
| **A4** getDeclaredTypeOfTypeAlias is cheap and safe to call from this accessibility path, including for circular or not-yet-resolved aliases. (`change.diff:10`) | unverified | · | · | · | X4 | · | · | — |
| **A5** One nodenext scenario with one re-exporting dependency is enough to cover the new behaviour. (`change.diff:180`) | unverified | · | · | · | · | X5 | · | — |

## Verify next

- **A1** Replacing a type-alias symbol with the aliasSymbol of its declared type always yields a symbol that is the correct one to reference in emitted declarations. (highest linked risk 12) — Write declaration-emit tests where the alias target is generic, an intersection or union, a primitive, or an alias of another alias, and check that aliasSymbol is the expected symbol in each.
- **A2** Every caller of getSymbolIfSameReference tolerates getting back a reassigned s1 (the alias target) instead of the symbol it passed in. (highest linked risk 12) — grep every caller of getSymbolIfSameReference in checker.ts and check whether any uses the returned symbol for something other than declaration-emit accessibility.
- **A3** The asymmetric guard (flags tested on one symbol, declarations tested on the other) covers every case where two symbols are type aliases of each other, including import-alias symbols whose declarations are not type aliases. (highest linked risk 9) — Test with s2 being an import-specifier alias (SymbolFlags.Alias) of a type alias, and with a symbol that merges a type alias with a value of the same name.
- **A5** One nodenext scenario with one re-exporting dependency is enough to cover the new behaviour. (highest linked risk 9) — Add cases for module commonjs, bundler and classic resolution, for a local (non node_modules) alias, and for a three-level re-export chain.
- **A4** getDeclaredTypeOfTypeAlias is cheap and safe to call from this accessibility path, including for circular or not-yet-resolved aliases. (highest linked risk 6) — Run a self-referential alias (type A = B; type B = A) and a large project through declaration emit, comparing diagnostics and timing before and after.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A2 | 4 | 3 | 12 | S2 |
| 2 | X2 | Failure modes | A1 | 4 | 3 | 12 | S2 |
| 3 | X3 | Failure modes | A3 | 3 | 3 | 9 | S3 |
| 4 | X5 | Dependency | A5 | 3 | 3 | 9 | S3 |
| 5 | X6 | Reversibility | A1 | 4 | 2 | 8 | S3 |
| 6 | X4 | Scale | A4 | 3 | 2 | 6 | S3 |


## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 2 attack(s): X2, X3
- Abuse: skipped — This is an internal compiler symbol-resolution change with no new input surface, permissions, or user-facing API. The only attacker-controlled input is third-party .d.ts content, which is already untrusted compiler input, and no concrete misuse path is visible in the text provided.
- Scale: 1 attack(s): X4
- Dependency: 1 attack(s): X5
- Reversibility: 1 attack(s): X6

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A2, A3): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
