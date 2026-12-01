# ACH: numpy 2.4.0rc1: np.generic no longer assignable to Hashable (typing regression?)

**Question:** Why does a type checker accept `np.generic` as `Hashable` with numpy 2.3.5 but reject it with 2.4.0rc1, and is that a stub bug or an accurate reflection of runtime behavior?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H4 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Intentional and correct: PR #29964 removed `__hash__` from the `np.generic` stubs so they match runtime, where `np.generic.__hash__` is None. The 'regression' is the stubs becoming accurate for the base class. | 0 | alive | — |
| 1 | **H2** Stub bug for concrete subclasses: removing `__hash__` from `generic` also made hashable scalar types (np.float64, np.int64, ...) and their intermediate bases look unhashable to checkers, although they define `__hash__` at runtime. | 0 | alive | — |
| 1 | **H4** The reporter's annotation is too broad: abstract bases such as `np.generic`, `np.inexact` and `np.integer` are not hashable at runtime, only concrete scalar classes are. The stubs are right and the downstream annotation should name concrete types or a hashable union. | 0 | alive | — |
| 2 | **H3** Checker-specific behavior: the error comes from how pyright/basedpyright treat a `__hash__: None` declaration against the `Hashable` protocol, and other checkers (e.g. mypy) would accept the same code. | 6 | contested | E6 |
| 2 | **H5** Something else (e.g. an unrelated stub change in 2.4.0rc1, the generic[Any] parametrization, or a Python 3.14 / typeshed interaction). | 6 | catch-all | E6 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter states the snippet `def f(x: np.generic) -> Hashable: return x` passes on numpy 2.3.5 and errors on 2.4.0rc1 under basedpyright 1.36.1 (pyright 1.1.407), Python 3.14.2. _(https://github.com/numpy/numpy/issues/30445)_ | 9 | C | C | C | C | N |
| **E2** Pyright error text: '__hash__' is an incompatible type and not defined as a ClassVar in protocol; Type 'None' is not assignable to type '() -> int'. This says the stub declares `__hash__` as None on generic. _(https://github.com/numpy/numpy/issues/30445)_ | 6 | C | N | N | C | N |
| **E3** A commenter reports that at runtime `type(np.generic.__hash__)` is `NoneType`. _(https://github.com/numpy/numpy/issues/30445#issuecomment-3661444094)_ | 6 | CC | N | N | C | N |
| **E4** The reporter states that `np.float64.__hash__` is defined at runtime, and that the same applies to np.intXX (no command output shown). _(https://github.com/numpy/numpy/issues/30445#issuecomment-3661485033)_ | 6 | N | C | N | C | N |
| **E5** The reporter's downstream package (pymbolic) uses `np.inexact[Any]` as part of an 'expression node' type whose members are expected to be hashable (used for caching). _(https://github.com/numpy/numpy/issues/30445#issuecomment-3665440367)_ | 4 | N | C | N | C | N |
| **E6** The reporter says `__hash__` was added to the `np.generic` annotations in PR #24630 and removed in PR #29964 (as the reporter recalls; the PR diffs were not quoted). _(https://github.com/numpy/numpy/issues/30445#issuecomment-3665440367)_ | 6 | C | C | I | N | I |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E6 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E3, E4, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E6** the leader becomes: H1, H2, H3, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Run pyright on numpy 2.4.0rc1 with `def g(x: np.float64) -> Hashable: return x` (also np.int64). Outcome considered: it passes with no error. | 13.5 | H1, H4 | H2 |
| **T4** Read the diff of numpy PR #29964 and the 2.4.0rc1 `__init__.pyi` for `class float64`, `integer`, `inexact`. Outcome considered: `__hash__` was removed only from `generic` and concrete scalar stubs still declare or inherit a callable `__hash__`. | 13.5 | H1, H4 | H2 |
| **T3** At runtime on numpy 2.4.0rc1 run `print(np.inexact.__hash__, np.integer.__hash__, np.floating.__hash__, np.float64.__hash__)`. Outcome considered: the abstract bases print None and np.float64 prints a real method. | 9.0 | H1, H4 | — |
| **T2** Run mypy on the original reproducer against numpy 2.4.0rc1. Outcome considered: mypy accepts it without error. | 13.5 | H3 | H1, H4 |

## Warnings

- H3 passes the refutation threshold on a single item (E6), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E6 and its rating.
- Fragile conclusion: removing E6 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
