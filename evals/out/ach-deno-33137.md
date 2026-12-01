# ACH: napi_unwrap returns napi_invalid_arg for napi-rs class instances in Deno 2.7.x (Vite 8 / rolldown build)

**Question:** Why does napi_unwrap fail with napi_invalid_arg on a BindingCallableBuiltinPlugin instance during `vite build` on Deno 2.7.x, when the same call works on 2.6.10 and the maintainer could not reproduce it on macOS arm64?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): h4, h5 (margin over the next: 15)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **h4** A project- or environment-specific trigger exposes a latent Deno napi issue. Examples are an unhandledrejection handler, a particular plugin or config combination, an object used from another context, or an object whose wrap was lost. The minimal vite project does not hit it. | 0 | alive | — |
| 1 | **h5** The failure is a pre-existing napi_unwrap problem that earlier Deno versions hid behind another error or code path. In 2.7.x a changed error or rejection path (e.g. unhandledrejection handling) only surfaces it, so it is not a regression in napi_wrap/unwrap. | 0 | alive | — |
| 1 | **h6** Something else not covered above (e.g. a napi-rs 3.8.x / rolldown-rc interaction with newer V8, or a Node-compat change in 2.7.x). | 0 | catch-all | — |
| 2 | **h1** Regression from the deno_core 0.385 -> 0.386 bump (cppgc inheritance rework in object_wrap.rs). It breaks how the napi_wrap private property is stored or resolved, so napi_unwrap fails on napi-rs instances. | 15 | refuted | e4, e7 |
| 3 | **h2** Dependency resolution differs between environments. npm:vite or rolldown resolves to a different version or native binding than the reporter assumes, so the maintainer's non-reproduction is not comparable and the failure is not a general Deno napi bug. | 16 | refuted | e2, e6, e5 |
| 3 | **h3** A corrupted or wrong-platform rolldown native binary or cache entry produces the failure, independent of the Deno napi implementation. | 16 | refuted | e1, e7, e5 |

## Matrix

| Evidence | weight | h1 | h2 | h3 | h4 | h5 | h6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **e1** Reporter states the Vite 8 build fails on Deno 2.7.0 through 2.7.11 (macOS arm64 and Linux x86_64 CI) and works on Deno 2.6.10. _(https://github.com/denoland/deno/issues/33137)_ | 6 | C | N | I | N | N | N |
| **e2** Error text: 'Failed to unwrap exclusive reference of `BindingCallableBuiltinPlugin` type from napi value', thrown from makeBuiltinPluginCallable in rolldown. The reporter attributes it to napi_unwrap returning napi_invalid_arg inside napi-rs unwrap_raw, after construction (napi_wrap) succeeded. _(https://github.com/denoland/deno/issues/33137)_ | 6 | C | I | C | C | C | N |
| **e3** Reporter says ext/napi/ had no code changes between 2.6.10 and 2.7.0. The only relevant change they list is deno_core 0.385.0 -> 0.386.0, which includes a cppgc inheritance rework rewriting object_wrap.rs. _(https://github.com/denoland/deno/issues/33137)_ | 4 | C | N | N | N | N | C |
| **e4** A maintainer could not reproduce on macOS arm64 with Deno 2.7.0, 2.7.10, 2.7.11 and current main, using the exact repro steps (vite 8.0.3 / rolldown 1.0.0-rc.12), a create-vite React-TS build, and direct BindingCallableBuiltinPlugin construction plus getOrder(). All succeeded. _(https://github.com/denoland/deno/issues/33137#issuecomment-4177811159)_ | 9 | I | C | C | C | C | N |
| **e5** A second user reports the same issue on Ubuntu 24.04.4 x86_64 with vite 8.0.5, and says it started on 2.7.6+. _(https://github.com/denoland/deno/issues/33137#issuecomment-4199334996)_ | 4 | N | I | I | C | N | N |
| **e6** The same user later reports the issue also happens on 2.7.0, but is hidden behind an uncaught `TypeError: Cannot convert undefined or null to object`. The napi error appears if that error is handled by an `unhandledrejection` handler. They could not test 2.6.10 or lower because `node:utils` lacked the `parseEnv` export. _(https://github.com/denoland/deno/issues/33137#issuecomment-4199531170)_ | 6 | C | I | N | C | CC | N |
| **e7** The same user says they cannot reproduce with the issue's repro code either. The failure occurs when building their own project, which is private, so a reliable repro will take time. _(https://github.com/denoland/deno/issues/33137#issuecomment-4204643195)_ | 6 | I | C | I | CC | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| e4 | diagnostic | 1 | 9 |
| e1 | diagnostic | 1 | 6 |
| e2 | diagnostic | 1 | 6 |
| e6 | diagnostic | 1 | 6 |
| e7 | diagnostic | 1 | 6 |
| e5 | diagnostic | 1 | 4 |
| e3 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: e3. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **t3** PROPOSED: Run the failing project on Deno 2.6.10 with the parseEnv gap shimmed and the same unhandledrejection handler installed. Outcome: no napi_unwrap error appears on 2.6.10, and the build completes or fails for an unrelated reason. | 9.0 | h4 | h5 |
| **t4** PROPOSED: Bisect Deno builds across 2.7.0..2.7.11 and the deno_core 0.385 -> 0.386 bump (the cppgc rework PR) using the failing project. Outcome: the napi_unwrap failure first appears at the deno_core bump or the cppgc rework commit. | 6.0 | h4 | h5 |
| **t1** PROPOSED: In the failing project, delete node_modules and the Deno npm cache, reinstall with `deno install`, and re-run the build. Outcome predicted by a project-specific or Deno-side cause: it still fails with the same napi_unwrap error. | 3.0 | h4, h5 | — |
| **t2** PROPOSED: Run the failing project's build under DENO_LOG=debug (grep napi), and print `deno info`, `deno run -A npm:vite --version`, and the resolved rolldown binding package, version and path. Outcome: Vite 8.x and a platform-matching binding of the same version as the maintainer's repro are loaded without errors. | 3.0 | h4 | — |
| **t5** PROPOSED: Bisect the failing project itself, removing the unhandledrejection handler, plugins and config until the failure disappears, then build a minimal repro from the remaining trigger. Outcome: the failure depends on a specific project feature and disappears when it is removed, while a plain vite project stays green. | 3.0 | h4, h5 | — |

## Warnings

- h6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
