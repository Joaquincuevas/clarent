# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (0 verified, 5 unverified, 0 contradicted).
- Attacks: 5 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **T2** A block scope starts with the parent's `terminated`, and walkStatements breaks after the first statement walked. If the try block returns, the catch and finally blocks inherit "return". Only their first statement is parsed and the rest are dropped. A catch body with `require('./h1'); require('./h2');` loses ./h2, although the catch runs whenever the try throws before the return. | Failure modes | A2 (unverified) | 16 (S2) | `change.diff:251` | Build the try/return/catch and try/return/finally examples with two distinct requires in the handler and check which modules are emitted. |
| 2 | **T1** After a `return` or `throw`, the loop stops walking later statements, including hoisted function declarations. In `function f(){ return g(); function g(){ require('./x') } }`, g is still callable at runtime but its body is never parsed. ./x is left out of the bundle and the app fails at runtime with a missing module. | Failure modes | A1 (unverified) | 16 (S2) | `change.diff:79` | Build the snippet with the patch and grep the output for ./x. Compare with the base commit. |
| 3 | **T5** Pruning is always on for all modules, including node_modules, with no option or escape hatch. The description lists this as no breaking change and nothing to document. If T1 or T2 hit real code, users get missing-module errors or changed output and can only roll back by pinning an older webpack release. | Reversibility | A5 (unverified) | 12 (S2) | `change.diff:41` | Grep the diff for an option or flag gating the behavior. Run it against a large dependency tree to look for newly missing modules. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Nothing after a terminating statement in the same block can matter to the module graph, so the statement loop can stop parsing there. (`change.diff:79`) | unverified | · | T1 | · | · | · | · | — |
| **A2** Copying the parent's `terminated` into every child block scope is safe for catch and finally blocks, which can run after a terminating statement in the try block. (`change.diff:251`) | unverified | · | T2 | · | · | · | · | — |
| **A3** The stats test would notice a wrongly skipped require, so a green test means no dependency is dropped. (`change.diff:612`) | unverified | T3 | · | · | · | · | · | — |
| **A4** The new public `terminate` hook is meant to be tapped only by ConstPlugin, and a SyncBailHook result of false or undefined from another tap is harmless. (`description.md:134`) | unverified | · | · | · | · | T4 | · | — |
| **A5** Every build wants return/throw pruning, so it can be enabled unconditionally with no option and no rollback path. (`change.diff:41`) | unverified | · | · | · | · | · | T5 | — |

## Verify next

- **A1** Nothing after a terminating statement in the same block can matter to the module graph, so the statement loop can stop parsing there. (highest linked risk 16) — Parse `function f(){ return g(); function g(){ require('./x') } }` with this patch and check whether ./x is in the module graph. Function declarations are hoisted, so g is callable.
- **A2** Copying the parent's `terminated` into every child block scope is safe for catch and finally blocks, which can run after a terminating statement in the try block. (highest linked risk 16) — Parse `function f(){ try { a(); return 1; } catch(e){ require('./h1'); require('./h2'); } }` and `try { return } finally { require('./f1'); require('./f2') }`. Check whether ./h2 and ./f2 are in the graph.
- **A3** The stats test would notice a wrongly skipped require, so a green test means no dependency is dropped. (highest linked risk 12) — Replace the second `require('./used')` in the nested finally with a distinct module and re-run the track-returned stats case. Check whether the module count of 8 still holds.
- **A5** Every build wants return/throw pruning, so it can be enabled unconditionally with no option and no rollback path. (highest linked risk 12) — Ask whether any option or flag disables the pruning. Run a large real-world project before and after the patch and diff the emitted module lists.
- **A4** The new public `terminate` hook is meant to be tapped only by ConstPlugin, and a SyncBailHook result of false or undefined from another tap is harmless. (highest linked risk 6) — Check whether any plugin in lib/ or the ecosystem can tap `terminate` before ConstPlugin. Check whether a non-undefined falsy return silently disables termination tracking.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | T2 | Failure modes | A2 | 4 | 4 | 16 | S2 |
| 2 | T1 | Failure modes | A1 | 4 | 4 | 16 | S2 |
| 3 | T5 | Reversibility | A5 | 3 | 4 | 12 | S2 |
| 4 | T3 | Key assumptions | A3 | 3 | 4 | 12 | S2 |
| 5 | T4 | Dependency | A4 | 2 | 3 | 6 | S3 |


## Class coverage

- Key assumptions: 1 attack(s): T3
- Failure modes: 2 attack(s): T2, T1
- Abuse: skipped — There is no new trust boundary or caller-supplied input. The only hostile-source scenario, hiding a require through hoisting, is already covered by T1.
- Scale: skipped — The diff adds one boolean check per statement and O(1) state per scope. It has no new loops, I/O or data growth, so volume does not change behaviour.
- Dependency: 1 attack(s): T4
- Reversibility: 1 attack(s): T5

## Warnings

- Top attacks rest on unverified assumptions (A1, A2, A5): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
