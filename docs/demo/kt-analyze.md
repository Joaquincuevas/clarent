# KT problem specification: `failed` in runs.csv

642 rows, 48 with `failed` (7.5%). Fisher exact test per value, Holm correction, alpha 0.05, at least 5 rows per side.

**Specification.** Fails 48/54 on `run` ∈ {#9352, #9358} ∧ `sha` ∈ {b8570390, fd90f701}; 0/588 elsewhere.

| | IS | IS NOT (could be, but is not) |
|---|---|---|
| WHAT | `failed` in 48 of 642 rows | the other 594 rows passed |
| WHERE | no distinction | not specific to: job, os, python, variant |
| WHEN | first failure 2026-05-23T13:29:41Z<br>last failure 2026-05-23T14:04:09Z<br>`run=#9352` (24/27); `run=#9358` (24/27); `sha=b8570390` (24/27); `sha=fd90f701` (24/27) | last pass before it 2026-05-23T12:39:22Z |
| MAGNITUDE | 48 failures (7.5%)<br>first half 48/321, second half 0/321 | 0/588 (0.0%) outside the specification |

## Distinctions (IS side only)

| dimension | value | IS fails | IS NOT fails | relative risk | p | Holm p | first seen |
|---|---|--:|--:|--:|--:|--:|---|
| run | #9352 | 24/27 (88.9%) | 24/615 (3.9%) | 22.78 | <0.0001 | <0.0001 | 2026-05-23T13:29:41Z |
| run | #9358 | 24/27 (88.9%) | 24/615 (3.9%) | 22.78 | <0.0001 | <0.0001 | 2026-05-23T14:04:09Z |
| sha | b8570390 | 24/27 (88.9%) | 24/615 (3.9%) | 22.78 | <0.0001 | <0.0001 | 2026-05-23T14:04:09Z |
| sha | fd90f701 | 24/27 (88.9%) | 24/615 (3.9%) | 22.78 | <0.0001 | <0.0001 | 2026-05-23T13:29:41Z |

> A distinction is true of the IS side and not of the IS NOT side. It is a clue, not a cause: a value can travel with the real cause (confounding).

## Changes

Changes between the last pass (2026-05-23T12:39:22Z) and the first failure (2026-05-23T13:29:41Z): 6 of 30 given.

- `1d878d31` 2026-05-23T13:12:45Z: Merge branch 'main' into dependabot/github_actions/hynek/build-and-inspect-python-package-2.18.0 (https://github.com/pytest-dev/pytest/commit/1d878d31cd434fc26fdea28f0a60920cf9866910)
- `28c17004` 2026-05-23T13:14:59Z: docs: document doctest fixture parametrization limit (#14487) (https://github.com/pytest-dev/pytest/commit/28c1700408767f87e4cf3f10c02afb1ab21f9123)
- `b6c4d919` 2026-05-23T13:15:39Z: docs: clarify stdlib monkeypatch guidance (#14486) (https://github.com/pytest-dev/pytest/commit/b6c4d919f53cc2100da6eb6b74e3d700008f7c54)
- `0a4f8891` 2026-05-23T13:16:12Z: docs: clarify hookimpl specname limitation (#14485) (https://github.com/pytest-dev/pytest/commit/0a4f8891de22ae9bbf7f89252f64ba50080bbedb)
- `62ca6426` 2026-05-23T13:24:47Z: Fix autouse fixtures running in @unittest.skip classes (#14210) (https://github.com/pytest-dev/pytest/commit/62ca642621c0888b044ac5f663c78e86de063887)
- `fd90f701` 2026-05-23T13:29:38Z: fix missing type annotations on `makepyfile` and `maketxtfile` methods (#14080) (https://github.com/pytest-dev/pytest/commit/fd90f701b3356998fc0562a1fae3c52afcf8e0dc)

## Warnings

- Distinctions on 'run' and 'sha' cover almost the same rows (overlap 1.0): the data cannot tell them apart. Find rows where they differ before choosing.

## Checklist: does a candidate cause explain the whole specification?

- [ ] It explains why the IS rows fail (`run` ∈ {#9352, #9358} ∧ `sha` ∈ {b8570390, fd90f701}).
- [ ] It explains why the IS NOT rows do not fail, although they could.
- [ ] It explains the timing: no failure before 2026-05-23T13:29:41Z.
- [ ] It explains the magnitude: 48 of 642, not all of them.
- [ ] It is a change in or around a distinction, or you can say why it needs none.

Verify the cause that explains the most with the fewest assumptions (revert, reproduce) before calling it the cause. `clarent kt to-ach` turns this specification into ACH evidence.
