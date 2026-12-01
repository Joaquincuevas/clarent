# ACH: Hugo REF_NOT_FOUND for ref "definitions/_" since v0.153.0 (issue #14344)

**Question:** Why does the ref/relref shortcode fail to resolve the section path "definitions/_" in Hugo 0.153.0 and later, when it resolved in 0.152.x?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H4 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** The path parser added with the dimensions feature (parseIdentifier) treats a lone "_" path segment as a custom identifier. It strips the leading and trailing underscore and leaves an empty segment, so the page is registered or looked up under a different key. Any page lookup by that path then fails. | 0 | alive | — |
| 1 | **H4** Since the dimensions work, the "_" section is assigned to a different dimension (language, version or role) than the one the homepage ref searches. The page is rendered and listed, but the ref lookup in the home page's dimension cannot see it. | 0 | alive | — |
| 2 | **H2** The change is in the ref/relref resolution code itself (for example how the ref argument is normalized or handed to the page finder) and not in how content paths are parsed. Page lookup by other APIs such as GetPage still works for "definitions/_". | 6 | contested | E7 |
| 2 | **H5** Something else not covered by H1 to H4. | 6 | catch-all | E7 |
| 3 | **H3** The failure is specific to the reporter's setup: the HBStack theme, the hugomods/shortcodes module, or the Homebrew build on macOS. Core Hugo resolves the ref correctly. | 40 | refuted | E6, E4, E5, E7, E3 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says `{{< ref "definitions/_" >}}` in content/_index.md gives `REF_NOT_FOUND ... page not found`. They also say `hugo list all` shows definitions/_ as kind=section with the correct permalink /definitions/_/, and that the section is not draft, disabled or headless. _(https://github.com/gohugoio/hugo/issues/14344)_ | 6 | C | C | C | C | N |
| **E2** Reporter says other refs such as `definitions/a` work, and that the problem appears only when the last path segment is `_`. _(https://github.com/gohugoio/hugo/issues/14344)_ | 6 | C | C | N | C | N |
| **E3** Reporter says the literal URL /definitions/_/ works, and that the failure occurs both in Markdown `{{< ref >}}` and inside shortcodes that call ref internally. _(https://github.com/gohugoio/hugo/issues/14344)_ | 4 | C | C | I | C | N |
| **E4** A commenter says the failure began in v0.153.0, not v0.154.1. _(https://github.com/gohugoio/hugo/issues/14344#issuecomment-3708212778)_ | 6 | C | C | I | C | N |
| **E5** The reporter confirms the ref fails in 0.153.x and works in 0.152.2. They say they use `_` as the catch-all section for non-alphabetic entries in a dictionary-style site. _(https://github.com/gohugoio/hugo/issues/14344#issuecomment-3708306281)_ | 6 | C | C | I | C | N |
| **E6** A commenter reproduces the failure with a minimal hugolib integration test (only hugo.toml, a home.html layout, content/_index.md with `{{% ref "definitions/_" %}}`, and content/definitions/_/_index.md). The test fails on v0.153.0 and later, with no theme or module involved. _(https://github.com/gohugoio/hugo/issues/14344#issuecomment-3733030810)_ | 9 | C | C | II | C | N |
| **E7** A commenter attributes the regression to the dimensions-feature commit 264022a7 and says `parseIdentifier` interprets a single underscore in a path as a custom identifier, stripping the leading and trailing underscore and leaving nothing. _(https://github.com/gohugoio/hugo/issues/14344#issuecomment-3908883641)_ | 6 | CC | I | I | N | I |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E6 | diagnostic | 2 | 18 |
| E4 | diagnostic | 1 | 6 |
| E5 | diagnostic | 1 | 6 |
| E7 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E7** the leader becomes: H1, H2, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P3** PROPOSED: Patch parseIdentifier so a bare "_" is not treated as an identifier, then re-run the comment-3 integration test. Ratings assume the outcome that the test now passes. | 18.0 | H1 | H4, H2 |
| **P5** PROPOSED: In a multi-language or multi-dimension version of the test, print the language, version and role of the `_` section and of the home page, and check whether `ref` with an explicit dimension finds it. Ratings assume the outcome that both pages are in the same dimension and the ref still fails. | 6.0 | H1, H2 | H4 |
| **P2** PROPOSED: In the same test, add sections `definitions/_a_/`, `definitions/_a/`, `definitions/a_/` and `definitions/a_b/`, and ref each. Ratings assume the outcome that names with leading and trailing underscores (such as `_a_`) fail while `a_b` resolves. | 4.5 | H1 | — |
| **P1** PROPOSED: In the minimal integration test from comment 3, add a template that calls `site.GetPage "/definitions/_"` and prints the result. Ratings assume the outcome that it returns nil, meaning lookup fails outside the ref shortcode too. | 13.5 | H1, H4 | H2 |

## Warnings

- H2 passes the refutation threshold on a single item (E7), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E7 and its rating.
- Fragile conclusion: removing E7 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
