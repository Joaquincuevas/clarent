# ACH: Vite 6: ssrLoadModule with a virtual file (resolveId/load plugin) fails with 'cannot find entry point module'

**Question:** Why does server.ssrLoadModule('my-virtual-file.js') (or an absolute path resolved by a plugin's resolveId to a virtual id) succeed in Vite 5 but fail with 'cannot find entry point module' in Vite 6?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H2, H3, H4 (margin over the next: 10)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H2** In Vite 6 the entry id is passed through resolveId twice (first the original id, then a second pass on an already normalized/rewritten id such as '/entries'), and the second call produces an id the plugin does not handle, so the module is not found. This is a regression in the resolve/fetchModule path. | 0 | alive | — |
| 1 | **H3** In Vite 6 the module runner/fetchModule no longer falls back to calling load() directly on an unresolved id that no resolveId hook returned. Vite 5 let load() match a raw id, Vite 6 requires a resolved id registered in the module graph. | 0 | alive | — |
| 1 | **H4** The 'virtual:' prefix convention / null-byte handling added in Vite 6 changes how ids without that prefix are treated, so ids that are not prefixed (virtual or optionally virtual) are treated as file paths and not found. | 0 | alive | — |
| 1 | **H6** Something else not covered by the hypotheses above. | 0 | catch-all | — |
| 2 | **H1** Vite 6 intentionally changed ssrLoadModule so the entry id is resolved like an import specifier; the repro passes an already-resolved id ('my-virtual-file.js') instead of the user-facing id ('my-virtual-file'), so Vite 5 working was accidental and the repro is a user error. | 10 | refuted | E4, E5 |
| 3 | **H5** The failure is an environment artifact of the StackBlitz repro (WebContainer, filesystem or builtins differences), not a Vite 6 behavior change. | 48 | refuted | E1, E2, E3, E4 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Issue author reports the repro (resolveId maps 'my-virtual-file' to 'my-virtual-file.js'; load serves 'my-virtual-file.js'; ssrLoadModule('my-virtual-file.js')) works in Vite 5 and is broken in Vite 6. _(https://github.com/vitejs/vite/issues/18223)_ | 6 | C | C | C | C | II | N |
| **E2** A commenter reduced the repro to a load-only plugin (no resolveId). Vite 5 StackBlitz output: { default: 'Hello, world!' }. Vite 6 StackBlitz output: "Error: [vite] cannot find entry point module 'my-virtual-file.js'". _(https://github.com/vitejs/vite/issues/18223#issuecomment-2381077528)_ | 6 | C | N | CC | C | II | N |
| **E3** A commenter reports that `import 'my-virtual-file.js'` (the resolved id used as an import specifier) fails in both Vite 5 and Vite 6, while `import 'my-virtual-file'` works when resolveId is provided. _(https://github.com/vitejs/vite/issues/18223#issuecomment-2390654019)_ | 6 | CC | N | C | N | II | N |
| **E4** A commenter reports a scenario resembling the real use case: ssrLoadModule('/abs-path-to/entries') with resolveId mapping to '/abs-path-to/entries.jsx' and load serving that id. On Vite 5 resolveId is called once with the absolute path and the module loads. On Vite 6 resolveId is called with the absolute path and then again with '/entries', followed by 'cannot find entry point module /entries' from fetchModule. _(https://github.com/vitejs/vite/issues/18223#issuecomment-2395359283)_ | 6 | I | CC | N | N | II | N |
| **E5** The issue author says the real use case (Waku) has an entries file that may be real or virtual; when the user does not provide one, a fake one is generated, and they want ts/js/tsx extensions to work. _(https://github.com/vitejs/vite/issues/18223#issuecomment-2395169835)_ | 4 | I | C | C | C | N | N |
| **E6** The issue author suspects the logic broke after the 'virtual:' prefix was introduced and says they are unsure of best practice for an entry that may be virtual or real. _(https://github.com/vitejs/vite/issues/18223#issuecomment-2408337461)_ | 2 | N | N | N | C | N | N |
| **E7** A maintainer commenter suggests a plugin pattern to provide an 'optionally virtual' entry (a StackBlitz example), implying a workaround exists within plugin code. _(https://github.com/vitejs/vite/issues/18223#issuecomment-2396312829)_ | 1 | C | N | C | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E1 | diagnostic | 2 | 12 |
| E2 | diagnostic | 2 | 12 |
| E3 | diagnostic | 2 | 12 |
| E4 | diagnostic | 2 | 12 |
| E5 | diagnostic | 1 | 4 |
| E6 | supports-only | 0 | 0 |
| E7 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E6, E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Log every resolveId call (id, importer, options) in Vite 6 for ssrLoadModule('/abs/entries') and check whether the second call ('/entries') originates inside fetchModule/ssrLoadModule path normalization (e.g. root-relative rewrite). Prediction: if H2, the second call is present and the id was rewritten by Vite; otherwise only one call. | 13.5 | H2 | H3 |
| **T3** Make the plugin return the virtual id from resolveId with a 'virtual:' prefix (or null-byte prefix) for the entry, and call ssrLoadModule with the user-facing id. Prediction: if H4 holds, this works on Vite 6; if H1 holds it also works, but H2/H3 should still be reproducible with an absolute-path id. | 6.0 | H4 | — |
| **T5** With the load-only repro on Vite 6, add a resolveId hook that returns the id unchanged for 'my-virtual-file.js' and call ssrLoadModule again. Prediction: if H3 holds, this makes it work; if H1 holds, behavior is by design but this also works; if H2 holds, it works unless the second resolve pass rewrites the id. | 6.0 | H2, H3 | — |

## Warnings

- T1: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- T2: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- T3: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- T4: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- T5: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
