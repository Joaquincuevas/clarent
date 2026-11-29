# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (0 verified, 4 unverified, 1 contradicted).
- Attacks: 6 accepted, ranked by risk = impact × plausibility.
- Highest severity: S1.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** Giving the first attempt the available definitions makes more unions resolve early, but any union that still has to be deferred and whose referenced schema is later inlined silently loses its discriminator. The result is a plain union that validates by trying each member in order. Error messages and performance change, and a payload can match the wrong member without any error. | Key assumptions | A2 (contradicted) | 20 (S1) | `change.diff:79` | Build the xfail scenario through the public API (TypeAliasType plus a model used in two places) and assert final_schema['type'] == 'tagged-union'. |
| 2 | **X6** The PR documents a known-broken path only as a code comment and an xfail test, with no tracking issue or removal plan. If the new early application makes cached core schemas differ from before, reverting later changes schemas that downstream users may already have serialized or snapshot-tested. A revert is not purely neutral once the release ships. | Reversibility | A2 (contradicted) | 10 (S3) | `change.diff:17` | Compare model_json_schema() output for a set of discriminated-union models between the previous release and this change, and confirm whether a follow-up issue exists. |
| 3 | **X4** The description says that before this change the deferred metadata key was almost always set, meaning most discriminated unions took the deferred path. After the change most take the immediate path. That is a large shift in which code runs for common schemas, yet only one new passing test covers it. Regressions in other shapes (generics, dataclasses, TypedDict members) would go unnoticed. | Key assumptions | A4 (unverified) | 9 (S3) | `description.md:5` | Run the full test suite and the JSON-schema snapshot tests, and diff generated core schemas for a corpus of discriminated unions before and after the change. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Passing self.defs._definitions at the first application attempt contains every definition a discriminated union needs, so the MissingDefinitionForUnionRef fallback is hit only when the definition really is not available yet. (`change.diff:9`) | unverified | · | X2 | · | · | X5 | · | — |
| **A2** The schema cleaning logic handles deferred discriminator metadata correctly once definitions are provided. (`description.md:7`) | contradicted | X1 | · | · | · | · | X6 | `change.diff:79` |
| **A3** The unsound scenario cannot occur in real user code, so leaving it unfixed is acceptable. (`change.diff:59`) | unverified | · | X3 | · | · | · | · | — |
| **A4** The single regression test (TypeAliasType with a one-member discriminated union) represents the class of bugs the fix targets. (`change.diff:66`) | unverified | X4 | · | · | · | · | · | — |
| **A5** Asserting only on the JSON schema is enough to prove validation behaviour is correct. (`change.diff:71`) | unverified | · | · | · | · | · | · | — |

- **A2** (contradicted): `change.diff:79` — The new test is marked xfail with the reason that deferred discriminated union info is lost on core schemas that are inlined, so the PR itself documents that cleaning is still wrong.

## Verify next

- **A4** The single regression test (TypeAliasType with a one-member discriminated union) represents the class of bugs the fix targets. (highest linked risk 9) — Add cases with multi-member unions, nested aliases, generic models and forward references and compare behaviour before and after the change.
- **A1** Passing self.defs._definitions at the first application attempt contains every definition a discriminated union needs, so the MissingDefinitionForUnionRef fallback is hit only when the definition really is not available yet. (highest linked risk 8) — Grep for other callers of apply_discriminator and check whether they also pass definitions; add a test where a union member is defined after the union.
- **A3** The unsound scenario cannot occur in real user code, so leaving it unfixed is acceptable. (highest linked risk 8) — Try to build a real model: a TypeAliasType that is inlinable and wraps a discriminated union, referenced from several models, and compare the resulting core schema.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A2 | 4 | 2→5 | 20 | S1 |
| 2 | X6 | Reversibility | A2 | 2 | 2→5 | 10 | S3 |
| 3 | X4 | Key assumptions | A4 | 3 | 3 | 9 | S3 |
| 4 | X2 | Failure modes | A1 | 4 | 2 | 8 | S3 |
| 5 | X3 | Failure modes | A3 | 4 | 2 | 8 | S3 |
| 6 | X5 | Dependency | A1 | 2 | 3 | 6 | S3 |

- **X1**: plausibility 2 → 5 (assumption contradicted)
- **X6**: plausibility 2 → 5 (assumption contradicted)

## Class coverage

- Key assumptions: 2 attack(s): X1, X4
- Failure modes: 2 attack(s): X2, X3
- Abuse: skipped — The change is internal schema generation run on developer-authored models; the diff adds no input surface an untrusted party controls.
- Scale: skipped — The diff passes an existing dict by reference once per union application; no loop, copy or volume-sensitive path is added.
- Dependency: 1 attack(s): X5
- Reversibility: 1 attack(s): X6

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- assumption A5 has no accepted attack.
- Top attacks rest on unverified assumptions (A4): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
