# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (0 verified, 5 unverified, 0 contradicted).
- Attacks: 5 accepted, ranked by risk = impact × plausibility.
- Highest severity: S3.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** The case label above this check was changed from SlashToken to LessThanSlashToken. A self-closing element's `/>` slash has a JsxSelfClosingElement parent but is still a plain SlashToken, while `</` only appears in closing elements. The branch can therefore never fire, and completions at `<div /\|>` silently lose the location adjustment. | Key assumptions | A2 (unverified) | 9 (S3) | `change.diff:32` | Add a fourslash test with completions at `<div /\|>` in a tsx file; compare the result before and after the PR. |
| 2 | **X3** The text is taken from `(sourceFile \|\| node.getSourceFile())` but the variant only from `sourceFile`. When sourceFile is undefined, or is a SourceFileLike without languageVariant, a JSX file is still scanned as Standard. The bug in the description survives on those paths, and Strada and Corsa can still diverge. | Key assumptions | A1 (unverified) | 9 (S3) | `change.diff:62` | Grep callers that reach createChildren with sourceFile undefined and run them on a .tsx file with a closing tag. |
| 3 | **X5** The visible token stream for JSX closing tags changes from `<`,`/` to `</`. This is shipped API behaviour for getChildren and classification. Plugins and tooling that matched the old tokens break, and a rollback would break any consumer that adapted in the meantime. The change is hard to revert cleanly because of the new public member and the changed baselines. | Reversibility | A5 (unverified) | 9 (S3) | `change.diff:118` | Run the full fourslash and API-consumer test suites, then review other SlashToken uses near JsxClosingElement. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** When sourceFile is undefined, falling back to Standard is correct, even though the scanned text comes from node.getSourceFile() (`change.diff:62`) | unverified | X3 | · | · | · | · | · | — |
| **A2** In JSX variant the slash of a self-closing tag `/>` is no longer SlashToken, so every SlashToken check can be swapped for LessThanSlashToken (`change.diff:32`) | unverified | X1 | · | · | · | · | · | — |
| **A3** The shared global scanner is always restored to Standard after createChildren, so later scanner users are not affected (`change.diff:72`) | unverified | · | X2 | · | · | · | · | — |
| **A4** Adding languageVariant to the public SourceFileLike interface is compatible with all implementers and consumers of the API (`change.diff:9`) | unverified | · | · | · | · | X4 | · | — |
| **A5** No consumer of getChildren/token streams relies on JSX closing tags being split into `<` and `/` (`change.diff:118`) | unverified | · | · | · | · | · | X5 | — |

## Verify next

- **A1** When sourceFile is undefined, falling back to Standard is correct, even though the scanned text comes from node.getSourceFile() (highest linked risk 9) — Grep callers of createChildren/getChildren that pass undefined or a bare SourceFileLike, and check whether any of them scans a .tsx/.jsx file.
- **A2** In JSX variant the slash of a self-closing tag `/>` is no longer SlashToken, so every SlashToken check can be swapped for LessThanSlashToken (highest linked risk 9) — Run a fourslash completion test at `<div /\|>` and print the token kind and parent of `/>`; `</` is only produced inside closing elements, so a JsxSelfClosingElement parent should be SlashToken.
- **A5** No consumer of getChildren/token streams relies on JSX closing tags being split into `<` and `/` (highest linked risk 9) — Grep services (classifier, formatting, smart select, outlining, rename) for SlashToken/LessThanToken handling next to JsxClosingElement, and run the full fourslash suite.
- **A3** The shared global scanner is always restored to Standard after createChildren, so later scanner users are not affected (highest linked risk 6) — Check whether forEachChild/processNode can throw (cancellation, debug assertions) and whether the reset sits in a finally; also check for early returns between setLanguageVariant and the reset.
- **A4** Adding languageVariant to the public SourceFileLike interface is compatible with all implementers and consumers of the API (highest linked risk 4) — Search for third-party and internal SourceFileLike object literals, and check whether the API baseline change is intentional and non-breaking.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A2 | 3 | 3 | 9 | S3 |
| 2 | X3 | Key assumptions | A1 | 3 | 3 | 9 | S3 |
| 3 | X5 | Reversibility | A5 | 3 | 3 | 9 | S3 |
| 4 | X2 | Failure modes | A3 | 3 | 2 | 6 | S3 |
| 5 | X4 | Dependency | A4 | 2 | 2 | 4 | S4 |


## Class coverage

- Key assumptions: 2 attack(s): X1, X3
- Failure modes: 1 attack(s): X2
- Abuse: skipped — The change only alters the internal scanner mode for local source text. It adds no new input surface, privilege or external trust boundary that an attacker could exploit.
- Scale: skipped — setLanguageVariant is a constant-time field assignment per createChildren call, so there is no new volume or complexity concern in the diff.
- Dependency: 1 attack(s): X4
- Reversibility: 1 attack(s): X5

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A2, A5): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
