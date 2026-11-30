# Use jsx language variant for jsx file scanning in getChildren

Source: https://github.com/microsoft/TypeScript/pull/61928 (merged 2025-06-25, author gabritto). Text copied verbatim from the pull request description for evaluation.

In Corsa, we create a new scanner from a source file when we need to use one in services code. This makes sure the scanner is created with the right language variant that it obtains from the file. In Strada services, for `createChildren()` we reuse the same global scanner with `scanner.setText()`. This means that we scan JSX/TSX files with the standard language variant instead of the JSX language variant. This in turn causes some tests (e.g. `tsxCompletionOnClosingTagWithoutJSX1`) to fail in Corsa, because, for instance, `</div>` is scanned as `<`, `/`>, `div`, `>` (standard language variant) instead of `</`, `div`, `>` (JSX language variant).

This PR fixes this in Strada so that we use the right language variant when obtaining children. The necessary adjustments in completions code can then be ported to Corsa to fix this difference.
