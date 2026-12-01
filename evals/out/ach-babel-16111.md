# ACH: Babel drops parentheses after a leading type-cast comment (return /** @type {T} */ (expr))

**Question:** Which component change causes `return /** @type {T} */ (cond ? a : b)` to lose its parentheses (and sometimes become `return;`) in Babel 7.23.x output when it did not with @babel/parser 7.19.0?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Regression in @babel/parser (somewhere between 7.19.0 and 7.23.x) in how parenthesized expressions preceded by a comment are parsed or have comments attached (e.g. extra.parenthesized or leadingComments placement). | 0 | alive | — |
| 2 | **H6** The regression was introduced only by the most recent parser release (7.23.4, the version in the lockfile), not by earlier versions. | 6 | contested | E3 |
| 3 | **H2** @babel/generator drops the parentheses when a leading comment is attached to the inner expression, and then prints `return;` as ASI protection; the AST from the parser is fine. | 9 | contested | E5 |
| 3 | **H7** Something else (e.g. interaction of several packages' versions, or a change in @babel/types/traverse comment handling). | 9 | catch-all | E5 |
| 4 | **H3** Behaviour follows from `createParenthesizedExpressions` defaulting to false, so the parens are legitimately not represented in the AST and the output is expected. | 13 | refuted | E5, E4 |
| 5 | **H4** A transform plugin (plugin-transform-modules-commonjs / preset-env) rewrites the return statement or its comments and loses the parentheses. | 19 | refuted | E5, E3, E2 |
| 6 | **H5** The problem is specific to the reporter's environment or configuration (Windows 11, Node 18.6, local config) rather than to Babel's code. | 29 | refuted | E3, E5, E6, E7 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 | H7 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Input `return /** @type {SomeType} */ (bool ? something.a() : something.b())` is reported to output `return; /** @type {SomeType} */ bool ? ... : ...`, i.e. parentheses lost and return broken, using core 7.23.2 + commonjs plugin on Node 18.6 / Windows. _(https://github.com/babel/babel/issues/16111)_ | 6 | C | C | C | C | C | C | N |
| **E2** A maintainer could not reproduce the problem in the REPL with Babel 7.23.3 and plugin-transform-modules-commonjs 7.23.3, using the reporter's input. _(https://github.com/babel/babel/issues/16111#issuecomment-1818840949)_ | 4 | N | N | N | I | C | C | N |
| **E3** Another user shows in the REPL (7.23.3+pr.16104, no external plugins) that `return /** @type {number} */ (bool ? 1 : 2)` with a single-line cast comment outputs `return /** @type {number} */bool ? 1 : 2;`; the parentheses are lost without the commonjs plugin and without Windows/Node 18. _(https://github.com/babel/babel/issues/16111#issuecomment-1819284539)_ | 6 | C | C | N | I | II | I | N |
| **E4** A maintainer states that losing the parens is unexpected even with `createParenthesizedExpressions: false`, because the AST is meant to differ from the CST only in representation, not in semantics. _(https://github.com/babel/babel/issues/16111#issuecomment-1819122200)_ | 4 | C | C | I | N | N | N | N |
| **E5** In the independent reproduction repo (ol-issue-15358), editing the lockfile to use @babel/parser 7.19.0 (leaving the other Babel packages as they were) makes the problem go away. _(https://github.com/babel/babel/issues/16111#issuecomment-1825348418)_ | 9 | CC | I | I | I | I | N | I |
| **E6** The original reporter confirms that downgrading @babel/parser fixes the runtime behaviour (the return statement works) but says the type casts are still lost in the output. _(https://github.com/babel/babel/issues/16111#issuecomment-1825496629)_ | 4 | C | N | N | N | I | N | C |
| **E7** A second person produced a separate reproduction (OpenLayers issue 15358, repo ol-issue-15358), showing the failure outside the original reporter's project. _(https://github.com/babel/babel/issues/16111#issuecomment-1825331645)_ | 4 | C | C | C | N | I | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 2 | 12 |
| E5 | diagnostic | 1 | 9 |
| E2 | diagnostic | 1 | 4 |
| E4 | diagnostic | 1 | 4 |
| E6 | diagnostic | 1 | 4 |
| E7 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E3** the leader becomes: H1, H6
- Without **E5** the leader becomes: H1, H2

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: Bisect @babel/parser versions from 7.19.0 to 7.23.4 (keeping the rest fixed) on the minimal sample, and record the first version where output breaks. Ratings assume the outcome: it flips at one version earlier than 7.23.4. | 18.0 | H1 | H6, H2 |
| **T3** PROPOSED: Feed the AST produced by the new parser into an older @babel/generator (from the era of parser 7.19.0), and the old parser's AST into the new generator. Ratings assume the outcome: output is wrong whenever the new parser is used, regardless of generator version. | 18.0 | H1, H6 | H2 |
| **T2** PROPOSED: Run @babel/parser alone on the sample with 7.19.0 and 7.23.4 and diff the ASTs (extra.parenthesized, location of leadingComments on ReturnStatement vs ConditionalExpression). Ratings assume the outcome: the ASTs differ in parenthesized flag or comment placement. | 13.5 | H1, H6 | H2 |

## Warnings

- H6 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- H2 passes the refutation threshold on a single item (E5), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E5 and its rating.
- Fragile conclusion: removing E3, E5 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
