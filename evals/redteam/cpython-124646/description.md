# gh-116510: Fix crash due to shared immortal interned strings.

Source: https://github.com/python/cpython/pull/124646 (merged 2024-09-27, author nascheme). Text copied verbatim from the pull request description for evaluation.

Fix a crash caused by immortal interned strings being shared between
sub-interpreters that use basic single-phase init.  In that case, the string
can be used by an interpreter that outlives the interpreter that created and
interned it.  For interpreters that share obmalloc state, also share the
interned dict with the main interpreter.

<!-- gh-issue-number: gh-116510 -->
* Issue: gh-116510
<!-- /gh-issue-number -->
