# ACH: Prettier markdown: blank line inserted between a list item and its nested list when a blank line separates top-level items (prettier/prettier#8004)

**Question:** Why does Prettier's markdown formatter add a blank line between a list item's text and its nested sub-list when a blank line is placed after that sub-list, before the next top-level item?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Parser-side flag: the markdown parser (remark) marks the list item as spread/loose because of the blank (or whitespace-only) line that follows its content. The printer trusts that flag and separates all of the item's children with blank lines. Predicts that the mdast for item 1 differs in spread/loose depending on the blank-line content. | 0 | alive | — |
| 1 | **H2** Printer-side heuristic: the printer decides looseness itself, from the item's source end position (e.g. whether the character at the end offset is a newline) or from spread/loose, instead of from the item's actual children. A trailing blank line therefore makes the item 'loose', and the separator before its nested list becomes a blank line. Predicts that the looseness code in printer-markdown reads original text or end offsets, and that the fix lives in the printer. | 0 | alive | — |
| 1 | **H5** Something else: a cause not covered by H1-H4 (e.g. an interaction with sibling-list detection, a version-specific regression, or the markdown AST position bookkeeping). | 0 | catch-all | — |
| 2 | **H3** Indentation handling: list-item content offsets and tab-width are handled with hard-coded or mismatched assumptions (e.g. width 2, marker-column alignment). A whitespace-only line is therefore read as inside or outside the item depending on its width, and the item's extent and looseness change. Predicts that the result varies with the number of spaces on the blank line and with --tab-width / input indentation. | 6 | contested | E1 |
| 3 | **H4** Intended normalization: Prettier treats a list with blank lines between items as loose and prints a blank line after each loose item's paragraph, by design and consistent with CommonMark list semantics. The output is not a defect. Predicts that the result does not depend on invisible whitespace and that blank lines never leak up from nested lists. | 42 | refuted | E4, E6, E8, E7 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** The issue author reports that for a top-level item with a nested list followed by a blank line and another top-level item, the output gets an extra blank line between 'Top level item 1' and its nested items. The input has no blank line there. _(https://github.com/prettier/prettier/issues/8004)_ | 6 | C | C | I | C | N |
| **E2** A commenter reports that the bug happens to all such top-level items except the last one in the list. _(https://github.com/prettier/prettier/issues/8004#issuecomment-624581252)_ | 6 | C | C | N | C | N |
| **E3** The same commenter reports that with two blank lines between top-level lists, the second list is printed with '*' instead of '-', and with more than two blank lines every other list gets '*'. _(https://github.com/prettier/prettier/issues/8004#issuecomment-624581252)_ | 2 | N | N | N | N | N |
| **E4** A commenter reports that in the playground from an earlier comment, behavior changes depending on whether the blank line after '- Nested Item 2' contains trailing whitespace. _(https://github.com/prettier/prettier/issues/8004#issuecomment-660713410)_ | 6 | C | C | C | II | N |
| **E5** A commenter reports that the build from PR #8140 formats their playground example without the spurious newline ('I think?'). _(https://github.com/prettier/prettier/issues/8004#issuecomment-645183377)_ | 2 | C | C | N | N | N |
| **E6** A commenter reports that the #8140 build only avoids the extra newline when trailing whitespace is left on the otherwise empty line. With the whitespace stripped (as many editors do on save) the extra newline reappears. _(https://github.com/prettier/prettier/issues/8004#issuecomment-665576153)_ | 6 | C | C | C | II | N |
| **E7** A commenter reports that for a 3-level nested list (4-space indent) where a blank line sits only between the last two innermost items, the output also has blank lines between 'A' and its child 'B' and between 'B' and its child 'C'. The blank before the last item is kept. _(https://github.com/prettier/prettier/issues/8004#issuecomment-797139878)_ | 6 | C | C | N | I | N |
| **E8** A commenter reports that for the same nested example, the number of spaces on the blank line changes the output. 3 or 4 spaces removes the blank after 'A', 7 spaces removes another, and 8 spaces collapses the blank line entirely. With 2-space input the trigger values are 3, 5 and 6. The commenter notes that the thresholds track the position of the '-' at each nesting level. The comment is truncated in the provided text. _(https://github.com/prettier/prettier/issues/8004#issuecomment-797139878)_ | 6 | C | C | CC | II | N |
| **E9** The same commenter reports that comparing ASTs with and without the two-space whitespace on the blank line, the main differences are the boolean 'spread' and 'loose' values (plus an extra 'loose: true' on a final object). They state that the markdown printer only handles 'loose'. _(https://github.com/prettier/prettier/issues/8004#issuecomment-797139878)_ | 6 | CC | N | C | N | N |
| **E10** The same commenter states that printer-markdown.js (around lines 782-817 at commit 1ce6b8d) makes assumptions with a hard-coded tab width of 2, which they suspect causes the odd indentation behavior. This is their reading of the source, not a run. _(https://github.com/prettier/prettier/issues/8004#issuecomment-797139878)_ | 2 | N | N | C | N | N |
| **E11** A commenter states that after experimenting in a playground they concluded the behavior is 'consistent'. The playground content is not readable in the thread, so the reasoning is unknown. _(https://github.com/prettier/prettier/issues/8004#issuecomment-772162256)_ | 2 | N | N | N | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E4 | diagnostic | 2 | 12 |
| E6 | diagnostic | 2 | 12 |
| E8 | diagnostic | 2 | 12 |
| E1 | diagnostic | 1 | 6 |
| E7 | diagnostic | 1 | 6 |
| E10 | supports-only | 0 | 0 |
| E11 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E3 | non-diagnostic | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E9 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E10, E11, E2, E3, E5, E9. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E1** the leader becomes: H1, H2, H3

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P1** Proposed test: dump the mdast (remark-parse as bundled with the affected Prettier version) for the issue's input, and for the same input with whitespace on the blank line. Check whether item 1's spread/loose differs even though item 1's own children (paragraph + nested list) have no blank line between them. Rated for the outcome 'parser flags differ and track the trailing blank line'. | 9.0 | H1 | H2 |
| **P3** Proposed test: read the list-item looseness and separator logic in src/language-markdown/printer-markdown.js (the region linked in the thread, and the current equivalent). Check whether looseness is computed from options.originalText at node.position.end.offset or only from node.spread/node.loose. Rated for the outcome 'printer derives looseness from source text / end position'. | 9.0 | H2 | H1 |
| **P5** Proposed test: bisect Prettier history (including the commit of PR #8140) with the issue's input, once with and once without whitespace on the blank line, and inspect which files the behavior-changing commit touches. Rated for the outcome 'the behavior-changing commit modifies printer-markdown.js rather than the parser dependency or its version'. | 4.0 | H2 | H1 |
| **P4** Proposed test: run the issue's input and the 4-space nested example with --tab-width 2, 4 and --use-tabs, using whitespace-free blank lines. Compare where the extra blank lines appear. Rated for the outcome 'placement of the spurious blank lines changes with tab width / useTabs'. | 4.0 | H3 | H1, H2 |
| **P2** Proposed test: format the issue's input with the blank line holding 0, 1, 2, 3, 4, 6, 8 spaces and with a tab, using the current Prettier release. Record for each whether the spurious blank line appears. Rated for the outcome 'results change at thresholds tied to the marker column / indentation width, not just empty vs. non-empty'. | 3.0 | H1, H2, H3 | — |

## Warnings

- H3 passes the refutation threshold on a single item (E1), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E1 and its rating.
- H5 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E1 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
