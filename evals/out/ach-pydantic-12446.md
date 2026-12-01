# ACH: Memory leak in model_rebuild(force=True) for mutually recursive discriminated-union models (pydantic #12446)

**Question:** Why do SchemaValidator and SchemaSerializer objects accumulate without being freed when mutually recursive Pydantic models are repeatedly rebuilt with model_rebuild(force=True)?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): h4 (margin over the next: 4)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **catch_all** Something else causes the accumulation. | 0 | catch-all | — |
| 1 | **h4** PrebuiltValidator holds strong Py<SchemaValidator> references to other models' validators. These Python-level references keep old validators alive across rebuilds. | 0 | alive | — |
| 2 | **h1** Sequential, non-atomic rebuilds make each new validator capture the old-generation validators of models not yet rebuilt. Each generation then pins the previous one and none can be freed. | 4 | alive | e4 |
| 3 | **h3** The leak is a regression introduced in pydantic 2.12.4 by a specific pydantic-core change (reported bisect: commit 4c9bec8a). Earlier versions such as 2.12.3 do not retain old validators. | 6 | contested | e1 |
| 4 | **h2** Strong Arc references inside pydantic-core's Definitions (Arc<OnceLock<..>>) form reference cycles between validators of mutually recursive models, and Rust Arc has no cycle collection. | 21 | refuted | e6, e8 |
| 5 | **h6** pydantic-core objects hold references that Python's GC cannot see (no traversal of Rust-held references), so cycles through them are uncollectable even though they are ordinary garbage. | 30 | refuted | e8, e9 |
| 6 | **h5** The retention is in Python-side pydantic state (for example class attributes, __pydantic_core_schema__, namespace or schema caches, or generated schema objects). pydantic-core validators are only kept alive indirectly. | 35 | refuted | e8, e10, e3, e9, e11, e4 |

## Matrix

| Evidence | weight | h1 | h2 | h3 | h4 | h5 | h6 | catch_all |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **e1** Reporter states that repeatedly calling model_rebuild(force=True) on models with recursive dependencies makes process memory gradually increase. Version shown: pydantic 2.12.3, pydantic-core 2.41.4, Python 3.13.5, macOS arm64. _(https://github.com/pydantic/pydantic/issues/12446)_ | 6 | C | C | I | C | C | C | N |
| **e2** After gc.collect() every 1000 rebuild cycles, SchemaSerializer count goes 3016, 6016, 9016 and SchemaValidator count goes 3014, 6014, 9014 (about 3 of each per cycle). RSS goes 159 MB, 212 MB, 264 MB. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3466524015)_ | 9 | C | C | N | C | C | C | N |
| **e3** Commenter reports that removing "Collection" and "BlockGroup" from the Block union (leaving no recursion) makes the issue not occur ("does not seem to occur"). _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3466524015)_ | 6 | C | C | N | C | I | N | N |
| **e4** memalot could not find referrers of the leaked SchemaValidator instances. The commenter speculates they may be kept alive by native code. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3466524015)_ | 4 | I | C | N | N | I | C | N |
| **e5** Commenter quotes pydantic-core definitions.rs showing Definitions<T> as a map to Definition<T> { value: Arc<OnceLock<T>> } (strong Arc) and argues validators of Collection and BlockGroup hold Arcs to each other. They say they are unsure the approach fully addresses the leak. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3469449997)_ | 2 | N | C | N | N | N | N | N |
| **e6** Another commenter states the Arc-cycle problem in Definitions was solved in 2023 (pydantic-core PR 1125) and that DefinitionRef already uses Weak references. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3732773271)_ | 6 | N | II | N | N | N | N | N |
| **e7** A maintainer says they can confirm the leak using memray and will look into it. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3513699838)_ | 6 | N | N | N | N | N | N | N |
| **e8** After rebuilding Collection, BlockGroup and PredictiveModel in that order and calling gc.collect(), gc.get_referents() on the new Collection validator shows it references the OLD PredictiveModel validator (id matched to the pre-rebuild one). Version tested: 2.12.4. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3732773271)_ | 9 | CC | I | C | C | I | II | N |
| **e9** Commenter reports that tracing gc.get_referents() shows each rebuild cycle adds about 3 validators that can never be freed because they are referenced by the next generation's validators. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3732773271)_ | 6 | CC | N | N | C | I | II | N |
| **e10** With pydantic==2.12.3 the commenter's script prints no validator references from the new Collection validator. With pydantic==2.12.4 it prints 'PredictiveModel: OLD (leaked!)'. They call this a 2.12.4 regression. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3732773271)_ | 6 | N | N | CC | N | I | N | N |
| **e11** Commenter reports the regression bisects to pydantic-core commit 4c9bec8a. The rest of the comment is cut off in the provided material. _(https://github.com/pydantic/pydantic/issues/12446#issuecomment-3732773271)_ | 4 | C | N | C | N | I | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| e8 | diagnostic | 2 | 18 |
| e6 | diagnostic | 2 | 12 |
| e9 | diagnostic | 2 | 12 |
| e1 | diagnostic | 1 | 6 |
| e10 | diagnostic | 1 | 6 |
| e3 | diagnostic | 1 | 6 |
| e11 | diagnostic | 1 | 4 |
| e4 | diagnostic | 1 | 4 |
| e2 | supports-only | 0 | 0 |
| e5 | supports-only | 0 | 0 |
| e7 | non-diagnostic | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: e2, e5, e7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **e1** the leader becomes: h3, h4
- Without **e4** the leader becomes: h1, h4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **t1** PROPOSED: Run the comment-1 loop (count SchemaValidator and SchemaSerializer after gc.collect() every 1000 cycles) pinned to pydantic 2.12.3 and 2.12.4 with their matching pydantic-core. Rated on the outcome 'counts keep growing on 2.12.3 as well as 2.12.4'. The issue was reported on 2.12.3, but comment 4's 2.12.3 check showed no old reference, so this resolves the conflict. | 9.0 | — | h3 |
| **t2** PROPOSED: Rebuild only one model (for example Collection.model_rebuild(force=True) alone) in the loop and count validators after gc.collect(). Rated on the outcome 'no unbounded growth', because the other models' validators stay a single fixed generation. | 9.0 | h4, h1 | — |
| **t3** PROPOSED: Keep a handle on the old PredictiveModel validator, run N rebuild cycles, then list its holders with gc.get_referrers() and gc.get_referents() along the chain. Rated on the outcome 'the only holders are next-generation SchemaValidator objects (no Python-side dict, cache or class attribute)'. | 9.0 | h4, h1 | — |
| **t4** PROPOSED: Build pydantic-core at the parent of commit 4c9bec8a and at 4c9bec8a, then run the comment-1 loop on both. Rated on the outcome 'validator count grows only at and after that commit'. | 9.0 | h1, h3 | — |
| **t5** PROPOSED: Run the loop under tracemalloc and compare Python-allocated memory with RSS and the validator count. Rated on the outcome 'tracemalloc stays flat while RSS and validator count grow', meaning the retained memory is native, owned by validators and not Python-level caches. | 2.0 | h4, h1 | — |

## Warnings

- h3 passes the refutation threshold on a single item (e1), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check e1 and its rating.
- catch_all (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing e1, e4 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
