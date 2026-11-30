# [pyflakes] Avoid false positives in `@no_type_check` contexts (F821, F722)

Source: https://github.com/astral-sh/ruff/pull/14615 (merged 2024-11-26, author ntBre). Text copied verbatim from the pull request description for evaluation.

<!--
Thank you for contributing to Ruff! To help us out with reviewing, please consider the following:

- Does this pull request include a summary of the change? (See below.)
- Does this pull request include a descriptive title?
- Does this pull request include references to any relevant issues?
-->

## Summary

These changes avoid the false positives reported in #13824, where both F821 (undefined name) and F722 (syntax error in forward annotation) were triggered in function signatures decorated with [typing.no_type_check](https://docs.python.org/3/library/typing.html#typing.no_type_check). In line with the discussion on the issue, the code now skips visiting type definitions when in a context where this decorator was found. While the initial report only covered the function decorator, the docs indicate that classes can also be decorated, so this context is also checked when visiting class definitions, and the new tests reflect that.

## Test Plan

<!-- How was it tested? -->
These changes were tested by including the code snippets triggering the issue as new snapshot tests. As mentioned above, these snapshots are also augmented with `class` variants. I also added invalid annotations to the function and method bodies to make sure the `no_type_check` context applied to the bodies too.
