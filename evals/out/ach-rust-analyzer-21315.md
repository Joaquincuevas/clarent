# ACH: rust-analyzer #21315: type inference fails with braces in const generics

**Question:** Why does rust-analyzer fail to resolve `sep_once` on the value returned by `'9'.at_least::<1>()`, whose return type contains the braced const `{ usize::MAX }`, while the same call on `'9'.at_most::<1>()` works?

## Conclusion

- No discrimination: the observed evidence does not separate the hypotheses.
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** The braced const `{ usize::MAX }` in the return type of `at_least` stays unevaluated (an unknown or inference-variable const), and the method probe discards `sep_once` candidates when the receiver type contains such a const. | 0 | alive | — |
| 1 | **H2** Const lowering in `TyLoweringContext` does not evaluate block-expression const arguments like `{ usize::MAX }`, so the receiver type becomes `Between<1, {error/unknown}, ...>`. This is a lowering problem independent of the method probe. | 0 | alive | — |
| 1 | **H3** Method candidates are found, but trait solving for the `sep_once` impl or where-clauses cannot prove the goal because the const argument is unevaluated. The candidate is rejected or ambiguous at the obligation stage. | 0 | alive | — |
| 1 | **H4** Method probing itself (receiver type matching and autoderef steps) compares the const arguments structurally and rejects the candidate on mismatch, regardless of whether the const could be computed. Const evaluation is not the real cause. | 0 | alive | — |
| 1 | **H5** Each use of `{ usize::MAX }` is lowered to a distinct anonymous const, so the two arguments of `num.sep_once(".", num)` have types that do not unify with each other. The failure is a type-equality problem at the call, not a failure to find the method. | 0 | alive | — |
| 1 | **H6** Something else, such as a problem in the `between` or `sep_once` definitions, the macro or trait setup in the example repo, or a different interaction. | 0 | catch-all | — |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** With `let num = '9'.at_least::<1>(); let ver = num.sep_once(".", num);` rust-analyzer reports a type inference failure on the `sep_once` line. _(https://github.com/rust-lang/rust-analyzer/issues/21315)_ | 9 | C | C | C | C | C | N |
| **E2** With `let num = '9'.at_most::<1>(); let ver = num.sep_once(".", num);` the same call is reported as okay. This shows that the second argument having the same type as the receiver is not by itself a problem. _(https://github.com/rust-lang/rust-analyzer/issues/21315)_ | 9 | CC | CC | C | C | C | N |
| **E3** The only visible difference between the two signatures is that `at_least` returns `Between<M, { usize::MAX }, C, Self>` (a braced non-parameter const), while `at_most` returns `Between<0, N, C, Self>` (a literal and a const parameter). _(https://github.com/rust-lang/rust-analyzer/issues/21315)_ | 9 | CC | CC | C | C | CC | N |
| **E4** A maintainer states this is the same as #21162: the presence of the unevaluated const prevents method resolution from picking the method. _(https://github.com/rust-lang/rust-analyzer/issues/21315#issuecomment-3678768494)_ | 6 | CC | C | C | C | N | N |
| **E5** A maintainer says there are two separate things: (a) inferring and computing the constant, part of unifying `TyLoweringContext` and `InferenceContext`, and (b) why the method cannot be resolved when the constant is not inferred. _(https://github.com/rust-lang/rust-analyzer/issues/21315#issuecomment-3687937834)_ | 4 | C | C | C | CC | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E3, E4, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T2** PROPOSED: Hover over `sep_once` in `num.sep_once(".", ".")`, with an argument whose type differs from `num`, and see whether the method signature resolves with only an argument mismatch reported. Outcome rated: the method resolves. | 12.0 | H5 | H1, H3, H4 |
| **T4** PROPOSED: Call the method with fully qualified syntax (`Trait::sep_once(num, ".", num)`, or `Between::<1, { usize::MAX }, _, _>::sep_once`), which bypasses method probing but still needs trait solving. Outcome rated: it resolves without inference errors. | 12.0 | H4 | H1, H2, H3, H5 |
| **T3** PROPOSED: Hover over `num` (or use 'Show inferred types') after `'9'.at_least::<1>()` and read the displayed type. Outcome rated: it shows an unknown or error const in the second const position, e.g. `Between<1, _, ...>`. | 6.0 | H1, H2, H3, H4 | H5 |
| **T5** PROPOSED: Change `at_least`'s return type to use a literal instead of a block (`Between<M, 5, C, Self>`) and re-check the call. Outcome rated: the method resolves. | 6.0 | H1, H2, H3 | H4, H5 |
| **T1** PROPOSED: In the example repo, replace `{ usize::MAX }` in `at_least`'s return type with a path to a named const (`const MAXU: usize = usize::MAX;`) and re-check `num.sep_once(".", num)`. Outcome rated: the method resolves. | 6.0 | H1, H2, H5 | — |

## Warnings

- No observed evidence is inconsistent with any hypothesis: the matrix only confirms. ACH seeks to refute, not to confirm.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Observed evidence does not discriminate between hypotheses: gather diagnostic evidence (see 'next').

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
