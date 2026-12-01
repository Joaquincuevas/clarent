# ACH: ruff F821 false positive on forward references in class bodies (0.3.3+), issue #10451

**Question:** Why does ruff 0.3.3 report F821 (undefined name) for names used in annotations that are defined later, when `from __future__ import annotations` is active and the class inherits from certain bases such as DeclarativeBase or pydantic BaseModel?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H2, H4 (margin over the next: 12)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H2** The bug depends on the base class. Ruff treats annotations in classes with certain bases (e.g. pydantic BaseModel, sqlalchemy DeclarativeBase) as runtime-evaluated, so they are not deferred and later-defined names are reported as undefined. | 0 | alive | — |
| 1 | **H4** Project or user configuration (pyproject/ruff.toml settings, e.g. runtime-evaluated base classes) that the playground does not apply is what triggers the diagnostic. | 0 | alive | — |
| 1 | **H7** Something else not covered by H1-H6. | 0 | catch-all | — |
| 2 | **H3** Stale or incompatible ruff cache on the reporters' machines produces the false positives. | 12 | refuted | E2, E7 |
| 2 | **H6** The bug is specific to `X | None` union annotations on class-body variables under `from __future__ import annotations`. | 12 | refuted | E2, E3 |
| 3 | **H1** Regression in 0.3.3 (possibly related to #10340) in how ruff resolves deferred or forward-reference annotations in class scope. The base class is incidental. | 22 | refuted | E2, E3, E5, E8 |
| 3 | **H5** The behavior depends on the environment, i.e. on the third-party package (sqlalchemy/pydantic) being installed and resolvable, not only on the source text. | 22 | refuted | E9, E5, E8 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 | H7 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says F821 on `Bar` appears since 0.3.3 for annotations `Mapped[list[Bar]] | None` and `list[Bar] | None` in a class inheriting DeclarativeBase, with `from __future__ import annotations`, where `Bar` is defined later. _(https://github.com/astral-sh/ruff/issues/10451)_ | 6 | C | C | N | N | N | C | N |
| **E2** Reporter says the error only triggers when inheriting from DeclarativeBase; without this inheritance, or with another base class, there is no error. _(https://github.com/astral-sh/ruff/issues/10451)_ | 6 | I | CC | I | N | C | I | N |
| **E3** A commenter cannot reproduce the error locally or in the Ruff playground with the snippet. _(https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004384621)_ | 6 | I | N | C | C | C | I | N |
| **E4** Reporter says they reproduce it locally only with the real sqlalchemy.orm.DeclarativeBase; other base classes are fine. _(https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004448501)_ | 6 | N | N | C | C | CC | N | N |
| **E5** A commenter cannot reproduce locally with SQLAlchemy installed either, and asks whether it still reproduces after `ruff clean`. _(https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004467932)_ | 6 | I | N | C | C | I | N | N |
| **E6** Another user reports that running `ruff check` on the anta project with 0.3.3 gives 24 F821 errors for names such as ResultOverwrite, Filters, BFDPeer and Host. _(https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004475692)_ | 6 | C | C | N | C | N | N | N |
| **E7** A commenter reproduces by running `cargo run check anta/anta/models.py --select F821 -n` locally in the anta project. _(https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004529813)_ | 6 | C | C | I | C | N | N | N |
| **E8** The same commenter says they cannot reproduce by running locally over the originating snippet. _(https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004530542)_ | 4 | I | N | C | C | I | N | N |
| **E9** A commenter posts a snippet that reproduces, using `from __future__ import annotations`, pydantic BaseModel, annotations `ResultOverwrite | None` and `Filters | None`, with nested classes ResultOverwrite and Filters defined after the annotations in the same class body. No sqlalchemy is involved. _(https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004537733)_ | 6 | C | C | N | N | II | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E9 | diagnostic | 2 | 12 |
| E2 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 6 |
| E5 | diagnostic | 1 | 6 |
| E7 | diagnostic | 1 | 6 |
| E8 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E4, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Run `ruff clean`, then `ruff check --isolated --no-cache --select F821` on the comment-8 pydantic snippet. Rated against the outcome: F821 is still reported. | 6.0 | H2 | H4 |
| **T6** Run `ruff check --isolated --select F821 anta/models.py` in the anta project, ignoring its pyproject. Rated against the outcome: F821 is still reported. | 6.0 | H2 | H4 |
| **T2** Run `ruff check --isolated --select F821` on the comment-8 snippet with `class Input(BaseModel)` changed to a plain `class Input:`. Rated against the outcome: F821 disappears. | 4.0 | H2 | — |
| **T3** Run the comment-8 snippet with `| None` removed from the annotations. Rated against the outcome: F821 is still reported. | 2.0 | H2 | — |
| **T4** Run the comment-8 snippet with `--isolated` against ruff 0.3.2, 0.3.3 and the latest release. Rated against the outcome: 0.3.2 is clean, 0.3.3 reports F821. | 2.0 | H2 | — |
| **T5** Run the comment-8 snippet with `--isolated` in a clean virtualenv where pydantic and sqlalchemy are not installed. Rated against the outcome: F821 is still reported. | 2.0 | H2 | — |

## Warnings

- H7 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
