# ACH: Hugo 0.153.3: PNG to WebP fails with OUT_OF_MEMORY, works on 0.152.2

**Question:** Why does Hugo 0.153.3 fail with 'WebPEncode failed: 1 (OUT_OF_MEMORY)' on a roughly 10 MB PNG that converted fine on 0.152.2?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H3, H4 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H3** The failure is environmental or non-deterministic: memory pressure on the machine or the state of the resource cache decides whether the encode succeeds, and the version is incidental. | 0 | alive | — |
| 1 | **H4** The image processing pipeline in 0.153.x allocates more memory per encode than before (extra decoded copies, a colour or alpha conversion step, or concurrent encodes), which raises peak memory for the same input. | 0 | alive | — |
| 1 | **H6** Something else not listed here. | 0 | catch-all | — |
| 2 | **H1** A change between 0.152.2 and 0.153.3 (WebP library or wasm build upgrade, or a lower memory cap on the encoder) reduces the allocation ceiling, so large images that used to fit now fail. | 6 | contested | E4 |
| 3 | **H2** The failure depends only on the pixel count (about 11.4 MP at 4001x2847) and sits near the encoder's memory limit, which has not changed. A small increase in per-image memory use pushes this file over the limit. | 12 | refuted | E2, E4 |
| 4 | **H5** The specific PNG has unusual properties (16-bit depth, large ICC profile or metadata, odd alpha), and the newer version handles them in a way that triggers the allocation failure. | 14 | refuted | E2, E4, E5 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** On hugo v0.153.3+extended+withdeploy darwin/arm64 (Homebrew), converting the attached PNG of about 10 MB to WebP fails with 'WebPEncode failed: 1 (OUT_OF_MEMORY: Out of memory allocating objects)'. _(https://github.com/gohugoio/hugo/issues/14309)_ | 9 | C | C | N | C | C | N |
| **E2** The reporter states the same conversion does not fail on 0.152.2 from the GitHub release, and that it reproduces with the latest release. _(https://github.com/gohugoio/hugo/issues/14309)_ | 6 | CC | I | N | CC | I | N |
| **E3** The embedded image tag in the issue body shows 4001 x 2847 pixels (about 11.4 megapixels). _(https://github.com/gohugoio/hugo/issues/14309)_ | 4 | C | C | N | C | N | N |
| **E4** A commenter who built a toggle for the feature reports that, after switching between 0.152.2, dev and other builds, it 'started to just work' with the same source files, even with the public folder deleted. They have not reproduced it since. _(https://github.com/gohugoio/hugo/issues/14309#issuecomment-3699272603)_ | 6 | I | I | CC | N | I | C |
| **E5** A second user reports having had a similar WebP out-of-memory problem a few weeks earlier and switched back to PNG because they need the full resolution. _(https://github.com/gohugoio/hugo/issues/14309#issuecomment-3699245684)_ | 2 | C | C | N | C | I | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E2 | diagnostic | 1 | 6 |
| E4 | diagnostic | 1 | 6 |
| E5 | diagnostic | 1 | 2 |
| E1 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E3. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E4** the leader becomes: H1, H3, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T3** Bisect the commits between v0.152.2 and v0.153.3 using the same file. Outcome tested: the first bad commit touches the WebP dependency, wasm module or memory settings. | 8.0 | H4, H1 | H3 |
| **T1** On 0.153.3, run the conversion 5 times with an empty resources/_gen cache (hugo --gc, fresh clone) and the same file. Outcome tested: it fails on every run. | 6.0 | H4, H1 | H3 |
| **T5** Measure peak memory (/usr/bin/time -l hugo) on 0.152.2 and 0.153.3 with a smaller image that succeeds on both. Outcome tested: peak memory is clearly higher on 0.153.3. | 4.0 | H4, H1 | — |
| **T2** On 0.153.3, downscale the same PNG to about 2000x1423 (a quarter of the pixels) and convert it. Outcome tested: it succeeds. | 2.0 | H4, H1 | — |
| **T4** Re-encode the same pixels as a plain 8-bit sRGB PNG with metadata and ICC profile stripped, at the same 4001x2847 size. Outcome tested: it still fails on 0.153.3. | 2.0 | H4, H1 | — |

## Warnings

- H1 passes the refutation threshold on a single item (E4), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E4 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E4 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
