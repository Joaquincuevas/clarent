# ACH: ruff TC004 fires on a lazily-imported typing shim module (issue 16045)

**Question:** Why does ruff 0.9.5 report TC004 (import used for more than type hinting) on `from typing import Any, Literal, Never, Self` inside the `if TYPE_CHECKING:` block of a module whose `else:` branch defines a lazy module `__getattr__`?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H3, H4, H6 (margin over the next: 18)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** A regression in ruff 0.9.5 (possibly via #15719) changed how TC004 decides an import has a runtime use, so these imports are flagged now but were not in earlier releases. | 0 | alive | — |
| 1 | **H2** TC004 counts the names listed in `__all__` as runtime uses of the type-checking-only bindings, so re-exporting them triggers the rule. | 0 | alive | — |
| 1 | **H3** The function-local `import typing` and `getattr(typing, name)` inside the `else:` branch's `__getattr__` are conflated with the `from typing import ...` bindings, so TC004 sees a runtime use. | 0 | alive | — |
| 1 | **H4** The behaviour exists only under `--preview` (a preview-only change to TC004), so it does not appear in stable mode. | 0 | alive | — |
| 1 | **H6** The locally defined `TYPE_CHECKING = False` (instead of importing it from `typing`) makes ruff mis-model the `if TYPE_CHECKING:` / `else:` branches, so imports in the first branch are treated as runtime-used. | 0 | alive | — |
| 1 | **H7** Something else not covered by the other hypotheses. | 0 | catch-all | — |
| 2 | **H5** The `typing-modules = ["async_utils._typings"]` setting is what causes TC004 to fire on this file. | 18 | contested | E3 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 | H7 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** The reporter's ruff run on the module reported TC004 for `typing.Any`, `typing.Literal`, `typing.Never` and `typing.Self` with the message 'Import is used for more than type hinting'. The config had `preview = true`, `select` including "TC", and `typing-modules = ["async_utils._typings"]`. _(https://github.com/astral-sh/ruff/issues/16045)_ | 9 | C | C | C | C | C | C | N |
| **E2** In the reported module, `Any`, `Literal`, `Never` and `Self` are imported only under `if TYPE_CHECKING:`. In the `else:` branch, a module `__getattr__` does `import typing` and `return getattr(typing, name)` for those names given as string literals. The names also appear as strings in `__all__`, and there is no direct runtime reference to the bare names. _(https://github.com/astral-sh/ruff/issues/16045)_ | 9 | N | C | C | N | N | N | N |
| **E3** A commenter reproduced the TC004 diagnostics on ruff 0.9.5 with only `--select TC004 --preview --no-cache --isolated` on the same code. No `typing-modules` setting and no other rules were involved, but the file still defined `TYPE_CHECKING = False` locally. _(https://github.com/astral-sh/ruff/issues/16045#issuecomment-2646027825)_ | 9 | C | C | C | C | II | C | N |
| **E4** The same commenter said they had trouble reproducing locally until they noticed their global ruff install was 0.9.3, and then reproduced it with `uvx ruff@0.9.5`. No explicit clean run on 0.9.3 or 0.9.4 is shown. _(https://github.com/astral-sh/ruff/issues/16045#issuecomment-2646027825)_ | 2 | C | N | N | N | N | N | N |
| **E5** A maintainer suggested the rule could be switched off for modules in `typing-modules`, but was unsure users would expect that. They pointed to `# ruff: noqa: TC004` and `per-file-ignores` as suppressions, and did not dispute that the rule fires on this input. _(https://github.com/astral-sh/ruff/issues/16045#issuecomment-2646204679)_ | 2 | N | N | N | N | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 2 | 18 |
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | non-diagnostic | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E4, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E3** the leader becomes: H1, H2, H3, H4, H5, H6

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T3** Run the repro on 0.9.5 with `"Any", "Literal", "Never", "Self"` removed from `__all__` (everything else unchanged). Rated outcome: TC004 stops firing. | 13.5 | H2 | H3, H6 |
| **T4** Run the repro on 0.9.5 with the `__getattr__` body replaced by `raise AttributeError(name)`, removing `import typing` and `getattr(typing, name)`. Rated outcome: TC004 stops firing. | 13.5 | H3 | H2, H6 |
| **T5** Run the repro on 0.9.5 with `TYPE_CHECKING = False` replaced by `from typing import TYPE_CHECKING`. Rated outcome: TC004 stops firing. | 9.0 | H6 | H2, H3 |
| **T1** Run the exact repro from comment 1 with `uvx ruff@0.9.3`, `ruff@0.9.4` and `ruff@0.9.5`. Rated outcome: TC004 does not fire on 0.9.3 or 0.9.4 and first fires on 0.9.5. | 9.0 | H1 | — |
| **T2** Run the repro on 0.9.5 without `--preview`. Rated outcome: TC004 does not fire. | 9.0 | H4 | — |

## Warnings

- H5 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- H7 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E3 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
