# std: avoid tearing `dbg!` prints

Source: https://github.com/rust-lang/rust/pull/149869 (merged 2026-01-25, author joboet). Text copied verbatim from the pull request description for evaluation.

Fixes https://github.com/rust-lang/rust/issues/136703.

This is an alternative to rust-lang/rust#149859. Instead of formatting everything into a string, this PR makes multi-expression `dbg!` expand into multiple nested matches, with the final match containing a single `eprint!`. By using macro recursion and relying on hygiene, this allows naming every bound value in that `eprint!`.

CC @orlp

r? libs
