# ACH: Sphinx 8.1.0 latexpdf: 'Extra }, or forgotten \endgroup' at \begin{sphinxadmonition}{note}{Note:} in Agda CI

**Question:** Why does the Agda user-manual latexpdf build fail with Sphinx 8.1.0 (error inside \sbox at the first note admonition) in CI, when the same workflow passes with Sphinx 8.0.2 and the build also passes on the maintainer's machines?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H5 (margin over the next: 2)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H5** Stale or cached LaTeX build output or auxiliary files in the CI build directory, not the Sphinx version itself, cause the error. | 0 | alive | — |
| 1 | **H6** Something else not covered above. | 0 | catch-all | — |
| 2 | **H1** A LaTeX package that 8.1.0 now loads or uses for admonition icons (e.g. fontawesome5) is missing from the CI's hand-picked minimal TeX Live package list. | 2 | alive | E9 |
| 3 | **H4** The CI's TeX Live or LaTeX kernel/package versions differ from the versions on which the build passes, and 8.1.0's code only breaks with those versions. | 12 | refuted | E3, E5 |
| 4 | **H3** Agda's custom LaTeX preamble (keystroke, pifont, stmaryrd, mathtools, bbm, unicode-symbols-sphinx.tex.txt) interacts with the new 8.1.0 code, for example through a redefinition or catcode change that breaks inside \sbox. | 15 | refuted | E4, E5 |
| 5 | **H2** A bug in the new 8.1.0 admonition-title icon code (\sbox\z@{\@nameuse{sphinx#1TtlIcon}} with \ifdim\wd\z@>\z@) leaves a group unbalanced when the icon macro expands to something unexpected in this environment. | 24 | refuted | E4, E6, E5 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** The CI log shows '! Extra }, or forgotten \endgroup.' in \sbox (\setbox#1\hbox{\color@setgroup #2\color@endgroup}) at l.103 \begin{sphinxadmonition}{note}{Note:}, followed by an emergency stop with no PDF. _(https://github.com/sphinx-doc/sphinx/issues/13007)_ | 9 | N | C | N | N | N | N |
| **E2** The same Agda CI workflow succeeds with sphinx-8.0.2 and fails with sphinx-8.1.0 (per the linked runs). _(https://github.com/sphinx-doc/sphinx/issues/13007)_ | 6 | C | CC | C | N | N | N |
| **E3** Comparing the 'TeXLive details' printed by the CI for the 8.0.2 and 8.1.0 builds, the reporter-of-comment (jfbu) found nothing changed in the LaTeX support used. _(https://github.com/sphinx-doc/sphinx/issues/13007#issuecomment-2407757472)_ | 6 | C | C | C | I | N | N |
| **E4** jfbu cloned agda at commit d0d880f, added sphinxcontrib_jquery and ran 'make clean latexpdf' with Sphinx 8.1.0 locally (LaTeX2e 2024-06-01 patch 2, L3 2024-08-30): Agda.pdf (311 pages) built fine. _(https://github.com/sphinx-doc/sphinx/issues/13007#issuecomment-2407778123)_ | 9 | C | I | I | N | N | N |
| **E5** After updating to a fully up-to-date TeX Live 2024 (L3 2024-09-10), jfbu again builds Agda.pdf with no problems. _(https://github.com/sphinx-doc/sphinx/issues/13007#issuecomment-2407821866)_ | 6 | C | I | I | I | N | N |
| **E6** The Agda CI installs a minimal hand-picked list of LaTeX packages rather than large collections such as texlive-fonts-extra; andreasabel also cannot reproduce locally and suspects a more complete local installation. _(https://github.com/sphinx-doc/sphinx/issues/13007#issuecomment-2407823931)_ | 9 | CC | I | N | N | N | N |
| **E7** Agda's extra preamble loads amsmath, bbm, mathtools, stmaryrd, pifont and keystroke, and inputs unicode-symbols-sphinx.tex.txt. _(https://github.com/sphinx-doc/sphinx/issues/13007#issuecomment-2407823931)_ | 6 | N | N | C | N | N | N |
| **E8** The LaTeX error trace points into \sbox. A commenter links the 8.1.0 code '\sbox\z@{\@nameuse{sphinx#1TtlIcon}} \ifdim\wd\z@>\z@' (PR 12704) as a possible clue. jfbu replies that \sbox and \@nameuse are used legitimately and \color@setgroup/\color@endgroup come from \sbox's own expansion. _(https://github.com/sphinx-doc/sphinx/issues/13007#issuecomment-2407854670)_ | 4 | C | C | N | N | N | N |
| **E9** jfbu recalls that no LaTeX dependencies were added at 8.1.0 and that the admonition code was last touched at 7.4.0 (recalled from memory, not rechecked), though 8.1.0 does contain a few LaTeX-related changes. _(https://github.com/sphinx-doc/sphinx/issues/13007#issuecomment-2407840247)_ | 2 | I | C | N | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E4 | diagnostic | 1 | 9 |
| E6 | diagnostic | 1 | 9 |
| E3 | diagnostic | 1 | 6 |
| E5 | diagnostic | 1 | 6 |
| E9 | diagnostic | 1 | 2 |
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E7 | supports-only | 0 | 0 |
| E8 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E7, E8. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E9** the leader becomes: H1, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: add fontawesome5 (and its TeX Live package dependencies) to the CI package list and rerun the 8.1.0 build. Expected result is a pass if the cause is a missing package. | 6.0 | H1 | H5 |
| **T3** PROPOSED: in CI, install a full TeX Live (texlive-full or equivalent) with the current versions and rerun the 8.1.0 build. Expected result is a pass if the cause is a missing package or an old TeX version. | 6.0 | H1 | H5 |
| **T5** PROPOSED: wipe the CI build directory and any caches (build/latex, auxiliary files) and rerun the 8.1.0 build. Expected result is a pass if stale output is the cause. | 6.0 | H5 | H1 |
| **T4** PROPOSED: in CI, disable the admonition icons via sphinxsetup (e.g. empty icon settings, in line with the 8.1.0 icon feature) and rerun. Expected result is a pass if the failure is in the icon \sbox code path. | 4.0 | H1 | H5 |
| **T6** PROPOSED: publish the failing CI's Agda.tex and Agda.log (or rerun with LaTeX tracing enabled around the sphinxadmonition title code) to see what sphinxnoteTtlIcon expands to at l.103. Expected result is that a missing-package error or an unbalanced group inside the icon macro becomes visible. | 2.0 | H1 | — |

## Warnings

- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E9 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
