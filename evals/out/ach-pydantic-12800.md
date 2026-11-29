# ACH: Exponential serialization slowdown in pydantic>=2.11 after assigning a str to an enum field in a field_validator

**Question:** Why does model serialization go from 0.044 s to 183 s for deeply nested, discriminated-union payloads once a field_validator assigns a plain string to an enum-typed field, when coercing it to the enum avoids the slowdown?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H3, H6 (margin over the next: 14)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Assigning a raw str to an enum-typed attribute (no validate_assignment) leaves a value of the wrong type. The serializer treats it as an unexpected value and takes a slow fallback path at each nesting level, so the cost compounds. | 0 | alive | — |
| 1 | **H2** A model with @model_serializer(mode='wrap') elsewhere in the hierarchy changes how nested models are serialized (e.g. forces inference or fallback). Combined with the type mismatch, this causes repeated re-serialization. | 0 | alive | — |
| 1 | **H3** A regression in union / tagged-union serialization in 2.11+: when a member's field has an unexpected type, the serializer retries other union members (up to 17) at every level, giving multiplicative cost across 8 levels of nesting. | 0 | alive | — |
| 1 | **H6** The cost is building and emitting serialization warnings (PydanticSerializationUnexpectedValue messages) for the mismatched value at every union attempt, not the serialization itself. | 0 | alive | — |
| 1 | **H7** Something else, e.g. an interaction between StrEnum handling, __future__ annotations or forward-reference schema building, or the FastAPI response path. | 0 | catch-all | — |
| 2 | **H4** The field_validator itself (e.g. info.data access or the validation logic) is slow, and the slowdown is in validation or construction rather than serialization. | 14 | refuted | E2, E4 |
| 3 | **H5** The size and shape of the schema and payload (5-level inheritance, depth 8, 17-member unions, 17k JSON lines) is intrinsically slow, independent of the str/enum mismatch. | 20 | refuted | E2, E1, E4 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 | H7 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** The reporter says adding an ordinary field_validator that assigns a str to an enum field raised serialization time of a 17k-line entity from 0.044 s to 183.207 s. _(https://github.com/pydantic/pydantic/issues/12800)_ | 6 | CC | C | C | C | I | C | N |
| **E2** The reporter says that coercing the value with FooType(context_settings['foo']) in the same validator brings the time back to 0.041 s. _(https://github.com/pydantic/pydantic/issues/12800)_ | 6 | CC | C | C | II | II | C | N |
| **E3** The reporter states that the slowdown happens only if some other model overrides @model_serializer(mode='wrap'). This is a claim in the issue text, and the reporter calls it strange. _(https://github.com/pydantic/pydantic/issues/12800)_ | 6 | C | CC | C | N | N | N | N |
| **E4** The issue title attributes the regression to pydantic>=2.11.0b1. The visible body does not show the version-by-version timings. _(https://github.com/pydantic/pydantic/issues/12800)_ | 2 | N | N | CC | I | I | N | N |
| **E5** The reporter describes the setup as 5-level model inheritance, nesting up to 8 levels, a discriminated union of 17 entities, and a payload of 17k JSON lines. _(https://github.com/pydantic/pydantic/issues/12800)_ | 6 | C | C | CC | N | C | C | N |
| **E6** The reporter states that the MRE, run as pasted with pydantic==2.12.5, takes 5 s as its 'base' serialization time, and that many variables affect it. _(https://github.com/pydantic/pydantic/issues/12800)_ | 2 | N | N | C | N | C | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E2 | diagnostic | 2 | 12 |
| E1 | diagnostic | 1 | 6 |
| E4 | diagnostic | 1 | 2 |
| E3 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E3, E5, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P2** Keep the str assignment but remove the @model_serializer(mode='wrap') from the other model in the MRE and time dump. Expected outcome to rate: the slowdown disappears. | 18.0 | H2, H3 | H1 |
| **P3** Time model_dump / TypeAdapter.dump_python with warnings=False versus warnings=True on the slow case. Expected outcome to rate: time drops sharply with warnings=False. | 9.0 | H6 | — |
| **P1** Run the MRE with the str assignment on pydantic 2.10.x and on 2.11.0b1 / 2.12.5. Expected outcome to rate: fast on 2.10.x and slow on 2.11+. | 4.5 | H1, H2, H3, H6 | — |
| **P4** Vary nesting depth from 1 to 8 with the 17-member discriminated union and the str assignment, and plot time against depth. Expected outcome to rate: time grows exponentially with depth, while the enum-coerced variant stays flat. | 4.5 | H1, H2, H3, H6 | — |

## Warnings

- H7 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
