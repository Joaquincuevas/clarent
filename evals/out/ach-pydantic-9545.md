# ACH: Spurious cyclic-reference / recursion_loop errors on deeply nested acyclic data (pydantic #9545)

**Question:** Why does pydantic report a cyclic reference (validation: recursion_loop; serialization: 'Circular reference detected') for deeply nested input that contains no actual cycle?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** A fixed depth cap in the pydantic-core recursion guard is hit by deep nesting and is reported as a cyclic reference. Failure depends on nesting depth (about 256 for validation, about 128 for serialization), not on content. | 0 | alive | — |
| 1 | **H6** Something else, such as a Python-level or json-parsing effect, a version-specific regression, or an interaction not listed above. | 0 | catch-all | — |
| 2 | **H3** A native stack-safety limit (stack headroom check) in the Rust code is mapped to the same cyclic-reference error. The failing depth would vary with platform, build and thread stack size. | 6 | refuted | E9 |
| 3 | **H5** The failure is specific to schema shape (discriminated unions, forward-ref/definition references, or Optional self-reference) and not to depth in general. | 12 | refuted | E5, E8 |
| 4 | **H2** The recursion guard tracks visited objects by identity (id/address). Reused ids of temporary or interned objects produce false 'already visiting' hits, so failures depend on allocation patterns rather than depth. | 22 | refuted | E5, E8, E9, E3 |
| 4 | **H4** Total input size or node count, not depth, triggers the error (for example a counter that accumulates across a large document). | 22 | refuted | E5, E8, E9, E6 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says Model.model_validate(json.loads(...)) yields spurious cyclic-reference detections (pydantic 2.7.2, pydantic-core 2.18.3, Python 3.12.3). _(https://github.com/pydantic/pydantic/issues/9545)_ | 4 | C | C | C | C | C | N |
| **E2** Reporter reproduces on 2.8.2 / core 2.20.1 with a roughly 3.2 MB x.json: 39 validation errors whose location paths are extremely long, repeating Tactic.details / Sequence.elements chains. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-2283201455)_ | 4 | C | N | C | C | C | N |
| **E3** Reporter states the model is a simple ADT and the data is freshly deserialized from JSON, so it cannot contain cyclic references. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-3448484999)_ | 4 | C | I | C | C | N | N |
| **E4** A commenter with similar use cases (AST dumps) reports that only the larger inputs trigger the bug. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-3449005179)_ | 2 | C | N | C | CC | N | N |
| **E5** A commenter posts a minimal repro: a single self-referencing model A with Optional[A], no unions or discriminators. They report it fails starting at nesting depth 256. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-3453366822)_ | 6 | CC | I | C | I | I | N |
| **E6** The same commenter reports a discriminated-union model (EventSequence/EventTactic) whose model_dump() hangs at depth 128 (reported on that comment's version). _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-3453366822)_ | 4 | C | N | N | I | C | N |
| **E7** A maintainer says they could not reproduce on v2.8.2 and asks whether it still occurs. The reporter replies that it does on 2.8.2. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-2263837862)_ | 1 | N | C | C | N | N | N |
| **E8** A commenter reports the depth-256 Optional[A] repro still raises 'Recursion error - cyclic reference detected [type=recursion_loop]' on pydantic 2.14.1 / pydantic-core 2.50.1. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-6241789522)_ | 6 | C | I | C | I | I | N |
| **E9** The same commenter reports the depth-128 discriminated-union model_dump() no longer hangs on 2.14.1. It fails fast with 'ValueError: Circular reference detected (depth exceeded)'. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-6241789522)_ | 6 | CC | I | I | I | C | N |
| **E10** A commenter reports the bug persists on Python 3.13.7 + pydantic 2.11.9. _(https://github.com/pydantic/pydantic/issues/9545#issuecomment-3348587909)_ | 1 | C | C | N | C | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E5 | diagnostic | 1 | 6 |
| E8 | diagnostic | 1 | 6 |
| E9 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 4 |
| E6 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E10 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E7 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E10, E2, E4, E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E9** the leader becomes: H1, H3

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: Sweep depth n (250-260, then 512, 1000) for the Optional[A] repro and record the exact threshold. Repeat in threads with different threading.stack_size values and on another OS/arch. Predicted outcome: the same sharp threshold regardless of stack size and platform. | 8.0 | H1 | H3, H2, H4 |
| **T3** PROPOSED: Run the depth-256 chain with the Optional[A] schema, then with the discriminated-union EventTactic/Event schema, then with a plain list-nesting schema, and compare thresholds. Predicted outcome: all schemas fail at a comparable depth, independent of union or discriminator use. | 8.0 | H1, H3 | H5 |
| **T4** PROPOSED: Run the depth-255 and depth-256 validations 1,000 times each in one process, varying gc and allocation pressure. Predicted outcome: results are fully deterministic (255 always passes, 256 always fails). | 8.0 | H1, H3, H5, H4 | H2 |
| **T5** PROPOSED: Read pydantic-core's recursion guard (src/recursion_guard.rs and its callers) and check for an explicit depth counter with a constant limit that produces the recursion_loop / 'depth exceeded' errors. Predicted outcome: an explicit constant depth limit exists and matches the observed thresholds. | 8.0 | H1 | H3, H2, H4 |
| **T2** PROPOSED: Validate a wide, shallow acyclic input (for example a list of 1,000,000 small models, or a tree of depth 10 with millions of nodes). Predicted outcome: validates without error. | 6.0 | H1, H3, H2 | H4 |

## Warnings

- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E9 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
