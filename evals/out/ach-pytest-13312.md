# ACH: pytest #13312: KeyError during fixture reordering on PyPy

**Question:** What causes pytest 8.x on PyPy to intermittently raise a KeyError while reordering items during collection, apparently because a duplicate key ends up in an ordered dict?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H2, H4, H5 (margin over the next: 2)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H2** A PyPy bug in the underlying dict strategy (not specific to OrderedDict) corrupts key bookkeeping depending on dict size or strategy transitions. It shows up in pytest's reordering dicts only for this specific shape of data. | 0 | alive | — |
| 1 | **H4** The parametrized-fixture param objects (dataclasses with a custom __str__) have unstable or inconsistent __hash__/__eq__. Equal params get distinct keys, or a key's hash changes between insertion and lookup, producing the duplicate or missing key. | 0 | alive | — |
| 1 | **H5** PyPy GC or finalization timing (for example weakref/id-based keys or object moves) makes the outcome nondeterministic, so the crash depends on allocation history. | 0 | alive | — |
| 1 | **H6** Something else: another cause not covered by H1-H5. | 0 | catch-all | — |
| 2 | **H1** A PyPy bug in OrderedDict (app_odict.py: move_to_end implemented as del plus re-set) can leave a duplicate or stale key, so a later lookup raises KeyError. | 2 | alive | E4 |
| 3 | **H3** A pytest bug in the fixture-reordering code (reorder_items / get_parametrized_fixture_keys, the 8.2.2 regression) mutates or relies on dict/OrderedDict state in a way that is only incidentally valid on CPython. PyPy exposes it. | 9 | contested | E1 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** The reporter says the traceback only happens on PyPy (PyPy 3.9.19 / 7.3.16, pytest 8.3.5). The INTERNALERROR occurs in pytest_collection -> session.perform_collect after 'collected 1161 items'. The title attributes it to a KeyError while reordering fixtures. _(https://github.com/pytest-dev/pytest/issues/13312)_ | 9 | C | C | I | N | C | N |
| **E2** The tests worked at first with @pytest.mark.parametrize. The crash appeared after refactoring commits converted the params into a parametrized fixture that depends on request: pytest.FixtureRequest. The params are dataclasses with __str__. _(https://github.com/pytest-dev/pytest/issues/13312)_ | 6 | N | N | C | C | N | N |
| **E3** The reporter could not shrink the reproduction further. At some point deselecting one more test made it work, so the failure is sensitive to the exact set of collected tests. The reporter suspects PyPy's GC but does not know how to check. _(https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792443143)_ | 9 | C | C | N | N | CC | N |
| **E4** A commenter read PyPy's odict implementation. Most of it calls into the dict superclass, move_to_end() is literally del plus set again, and nothing stands out on a first glance. They say they cannot debug RPython and would like to know when the duplicate key gets introduced. _(https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792227618)_ | 2 | I | C | N | N | N | N |
| **E5** The issue is labeled [regression][8.2.2] in its title, implying the same suite did not fail with earlier pytest versions. The title is the reporter's claim and is not verified in the thread. _(https://github.com/pytest-dev/pytest/issues/13312)_ | 4 | N | N | C | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E1 | diagnostic | 1 | 9 |
| E4 | diagnostic | 1 | 2 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E2, E3, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E1** the leader becomes: H2, H3, H4, H5
- Without **E4** the leader becomes: H1, H2, H4, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T4** Log the sequence of operations (insert, move_to_end, delete) and keys that pytest's reorder code performs in the failing run. Replay that sequence with opaque integer keys in a standalone script on PyPy. Ratings are for the outcome: the standalone replay reproduces the duplicate key or KeyError. | 18.0 | H2, H1 | H4, H5, H3 |
| **T2** Replace the dataclass params with plain strings or ints with stable hashes in the failing fixture, keeping the same test set and counts. Ratings are for the outcome: the crash persists. | 13.5 | H2, H5, H1, H3 | H4 |
| **T3** Run the identical command on PyPy at least 20 times with the same test set and no changes. Ratings are for the outcome: it fails deterministically every time. | 13.5 | H2, H4, H1, H3 | H5 |
| **T1** Patch pytest's reorder code on PyPy to use a plain dict with d[k] = d.pop(k) instead of OrderedDict.move_to_end (the hack in comment 9). Run the failing suite. Ratings are for the outcome: the crash persists. | 13.5 | H2, H4, H5, H3 | H1 |
| **T5** On PyPy, bisect pytest versions and commits between 8.2.1 and 8.2.2 with the failing suite. Ratings are for the outcome: the bisect lands on a commit that changes the reordering or fixture-key code. | 6.0 | H3 | — |

## Warnings

- H3 passes the refutation threshold on a single item (E1), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E1 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E1, E4 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
