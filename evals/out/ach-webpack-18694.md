# ACH: Build takes twice as long with webpack >=5.92.0 compared to 5.91.0 (devtool source-map, development mode)

**Question:** Why does a development-mode build with devtool 'source-map' take much longer on webpack >=5.92.0 than on 5.91.0, with most of the time spent in sealing after hashing?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H3, H6 (margin over the next: 4)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H3** A change to hashing or sealing in 5.92.0 (the 'after hashing' diff the maintainer linked) adds cost in development mode, and that cost is amplified when source maps are emitted. | 0 | alive | — |
| 1 | **H6** The Svelte loader or other loaders emit large or numerous input source maps, and 5.92+ handles those more slowly. This is project-specific rather than a general core regression. | 0 | alive | — |
| 1 | **H7** Something else not listed here. | 0 | catch-all | — |
| 2 | **H1** A change between 5.91.0 and 5.92.0 slows source-map generation or processing (SourceMapDevToolPlugin / asset processing during seal) when devtool is 'source-map' or 'inline-*'. | 4 | alive | E6 |
| 3 | **H2** The JSON module handling change in 5.92.0 (more destructuring patterns, related to #18458) makes sealing slower for projects with many JSON modules, and the slowdown only shows up in development builds with source maps. | 12 | refuted | E3, E4 |
| 4 | **H5** Something other than webpack core changed or is misconfigured (updated loaders or plugins, dependency drift, devtool enabled by another tool), so webpack's version is not the true cause. | 30 | refuted | E4, E7, E1 |
| 5 | **H4** The slowdown comes from a terser / minification regression rather than webpack core. | 54 | refuted | E2, E3, E4, E7, E1 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 | H7 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says the build takes about 55 s on 5.92.0 and later (tested up to 5.93.0) versus 24 s on 5.91.0 and earlier with no other changes. The progress bar sits at 'sealing (89%) after hashing' for a long time. _(https://github.com/webpack/webpack/issues/18694)_ | 6 | C | N | C | I | I | N | N |
| **E2** Reporter says production builds are fine and only development mode is slow. _(https://github.com/webpack/webpack/issues/18694#issuecomment-2297532621)_ | 6 | C | N | C | II | N | N | N |
| **E3** Reporter narrowed the slowdown to devtool: 'source-map'. Without it, 5.92.0 is very comparable to 5.91.0. _(https://github.com/webpack/webpack/issues/18694#issuecomment-2308655862)_ | 6 | CC | I | C | II | N | C | N |
| **E4** Reporter says that changing only the webpack version triggers the difference. 'eval' devtool stays fast, but other options such as inline are slow. _(https://github.com/webpack/webpack/issues/18694#issuecomment-2308998638)_ | 6 | C | I | C | II | II | C | N |
| **E5** A maintainer says the public benchmarks show no regression and are slightly faster since June. _(https://github.com/webpack/webpack/issues/18694#issuecomment-2296367323)_ | 2 | N | N | N | N | C | C | N |
| **E6** A maintainer states there are no devtool or source-map changes in the 5.91.0...5.92.0 compare (only TypeScript types for 'eval'), and points to JSON-related changes and the 'after hashing' diff. _(https://github.com/webpack/webpack/issues/18694#issuecomment-2312742737)_ | 4 | I | C | C | N | C | C | N |
| **E7** Reporter's minimal repro with devtool 'source-map' compiles in 637 ms on 5.94.0 versus 390 ms on 5.91.0. With devtool 'eval' it is 367 ms versus 340 ms. _(https://github.com/webpack/webpack/issues/18694#issuecomment-2314192640)_ | 6 | C | N | C | II | II | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E2 | diagnostic | 2 | 12 |
| E3 | diagnostic | 2 | 12 |
| E4 | diagnostic | 2 | 12 |
| E7 | diagnostic | 2 | 12 |
| E1 | diagnostic | 1 | 6 |
| E6 | diagnostic | 1 | 4 |
| E5 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E6** the leader becomes: H1, H3, H6

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T2** Run the repro on 5.91.0 and 5.94.0 with node --cpu-prof (or ProfilingPlugin) and compare the hot functions during sealing. The prediction under H1 or H3 is that time concentrates in source-map or hash code on the newer version only. | 13.5 | H3, H1 | H6 |
| **T6** Build the real project on 5.92+ with the Svelte loader's source-map output disabled, or with plain JS only. If the slowdown disappears, the loader's source maps are implicated rather than core. | 9.0 | H6 | H3, H1 |
| **T5** Build the real project with mode 'production' plus devtool 'source-map', and development mode with devtool false, on 5.91.0 and 5.92.0. This separates the mode from the devtool. H1 predicts production plus source-map is also slow, while H3 and H4 predict it may not be. | 9.0 | H6, H1 | H3 |
| **T4** Run the real project on 5.92+ with source-map but with the JSON modules and the ./languages lazy JSON context excluded or stubbed. If time returns to the 5.91.0 level, JSON handling is implicated. | 6.0 | — | H1 |
| **T3** Compare devtool variants on both versions: 'source-map', 'inline-source-map', 'cheap-source-map', 'hidden-source-map' and false. The prediction is that every variant that emits a full source map is slower on 5.92+, and false is not. | 3.0 | H3, H6, H1 | — |

## Warnings

- H7 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E6 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
