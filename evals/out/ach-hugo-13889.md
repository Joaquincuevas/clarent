# ACH: Hugo #13889: partialCached recursion now rejected as circular since #13631

**Question:** Why does a recursive partialCached call in the include shortcode fail with the circular-call error in Hugo v0.148.2 when the same template using partial works?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H4 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** The circular-call check added in #13631 matches on the partial name only and ignores the cache key, so recursion with distinct keys is wrongly flagged (false positive). | 0 | alive | — |
| 1 | **H2** The repro's recursion re-enters partialCached with the same name and the same key, which is a genuine same-key cycle (it would wait on its own cache entry). The detection is correct and the template needs restructuring. | 0 | alive | — |
| 1 | **H4** The call-stack tracking carries state across the shortcode/page-render boundary (the include shortcode renders another page), so a nested but legitimate render is mistaken for a cycle. | 0 | alive | — |
| 1 | **H5** Something else (e.g. a different change between releases, or an interaction with caching or the Windows build) causes the error. | 0 | catch-all | — |
| 2 | **H3** Even with distinct keys, recursive partialCached can deadlock under real workloads (more pages, parallel rendering, entries waiting on each other across pages). The check is deliberately conservative and the repro is only safe by luck at 2 pages. | 6 | contested | E6 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says that since #13631 valid recursive partials fail with the repro; replacing partialCached with partial in layouts/_shortcodes/include.html line 3 makes it work. _(https://github.com/gohugoio/hugo/issues/13889)_ | 6 | C | N | N | C | N |
| **E2** Reporter says it happens on hugo v0.148.2 extended windows/amd64 and reproduces with the latest release. _(https://github.com/gohugoio/hugo/issues/13889)_ | 4 | N | N | N | N | N |
| **E3** bep recalls (from memory, not re-run) that partialCached with recursive partials was incredibly easy to deadlock, and that the old handling was a timeout that was unfriendly when set very high. _(https://github.com/gohugoio/hugo/issues/13889#issuecomment-3154154424)_ | 4 | N | C | C | N | N |
| **E4** bep acknowledges the new detection may have 'false negatives' (templates rejected that would otherwise run) and considers them a sign the template should be adjusted, e.g. by moving the cache out of the recursion. _(https://github.com/gohugoio/hugo/issues/13889#issuecomment-3154154424)_ | 9 | C | N | C | C | N |
| **E5** bep says that with only 2 content pages the repro is easy to reason about, but the construct becomes a deadlock trap with more content. _(https://github.com/gohugoio/hugo/issues/13889#issuecomment-3154154424)_ | 4 | N | N | C | N | N |
| **E6** Commenter reports, from reading the code (not running it), that template rendering happens without a lock on the cache, so a deadlock should only occur when the key is the same. They trace distinct keys (a, b) as completing without deadlock and ask whether bep saw a deadlock with different keys. _(https://github.com/gohugoio/hugo/issues/13889#issuecomment-3154575539)_ | 6 | C | C | I | N | N |
| **E7** A commenter links a Discourse thread titled 'Circular call stack detected for recursive partialCached since 0.146.7', suggesting an earlier report of the same kind. _(https://github.com/gohugoio/hugo/issues/13889#issuecomment-3157579924)_ | 1 | N | N | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E6 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E2 | non-diagnostic | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E7 | non-diagnostic | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E3, E4, E5, E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E6** the leader becomes: H1, H2, H3, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Read the circular-call check introduced by #13631 and see whether the cache key is part of what is compared (name only vs name + key). | 18.0 | H1 | H2, H3 |
| **T5** Call the same recursive partialCached from a normal template (not via the include shortcode / nested page render) with distinct keys on v0.148.2 and see whether the circular error still occurs. | 18.0 | H1 | H2, H4 |
| **T2** Print the key argument at each recursion level in the repro's include shortcode (or log it) to see whether it is the same or distinct per level. | 9.0 | H1, H2 | — |
| **T3** Build the repro with a Hugo release from before #13631 and distinct keys per level, with a short timeout. Then repeat with many content pages (e.g. 200) and parallel rendering to see whether it hangs. | 9.0 | H1, H3 | — |
| **T4** Change the repro so recursion goes through a plain partial that calls partialCached with distinct keys, or move the cache outside the recursion, and run on v0.148.2. | 2.0 | H1, H2, H3 | — |

## Warnings

- H3 passes the refutation threshold on a single item (E6), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E6 and its rating.
- H5 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E6 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
