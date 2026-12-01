# Review sample: truth and matching (56-case eval)

Seed 20261201, 12 cases drawn from the 56, plus the 2 cases whose truth has low confidence. For each: the frozen truth (evals/truth-56.json), what the agent matched and why, and every generated hypothesis or attack. Write your verdict under each case: **agree** / **disagree (why)**. Disagreements are recorded here and reported in RESULTS.md; nothing is changed silently.

## eslint-19025 (ach)

**Truth:** The config loaders (LegacyConfigLoader/ConfigLoader) cached resolved values rather than promises, so when many files are linted concurrently (e.g. a list of files passed), every async call missed the cache before the first finished and each re-searched for the config file and recalculated the config array, causing a large slowdown.

**Identifying phrases:** LegacyConfigLoader cache; async cache miss race; config array recalculated per file; config file lookup repeated; cache promises instead of values; list of files passed
**Truth confidence:** high

**Agent match:** none · partial: H1 · confidence medium
**Agent reason:** H1 points at per-file config lookup overhead but not at the async cache-miss race that comes from caching values instead of promises.

<details><summary>All generated items</summary>

- **H1** ~: The config lookup change in 9.12.0 (PR #18742, suspected by a participant) adds per-file overhead in the default lookup mode. This is most visible with many deeply nested files.
- **H2**: A plugin (for example eslint-plugin-import or eslint-plugin-react) interacts badly with a 9.12.0 change, such as cwd, settings or caching behaviour, and slows rule execution in general.
- **H3**: A core Linter or rule-runner regression in 9.12.0, unrelated to config lookup, slows rule execution.
- **H4**: The difference is measurement noise or CI runner variance in the pipeline metrics, not a real regression.
- **H5**: Environment or dependency drift between the compared runs (transitive dependencies, runner image, cache state) explains the slowdown.
- **H6**: Something else not listed above.

</details>

**Reviewer verdict:** _pending_

## hugo-14344 (ach)

**Truth:** Hugo's path parser treats an identifier that both starts and ends with '_' as a custom wrapper identifier (_xyz_); since commit 264022a a bare '_' satisfied that check, so a path component named '_' (e.g. ref "definitions/_") was parsed as a custom identifier instead of a name and the ref failed with REF_NOT_FOUND.

**Identifying phrases:** common/paths path parser; underscore custom wrapper identifier; bare _ matches prefix and suffix; ref shortcode REF_NOT_FOUND; section named _
**Truth confidence:** high — Cause comment carries no diagnosis; mechanism is from the fix diff (requires non-empty content between underscores).

**Agent match:** H1 · partial: none · confidence high
**Agent reason:** H1 says the path parser treats a bare '_' segment as a custom identifier, so the lookup fails.

<details><summary>All generated items</summary>

- **H1** ✓: The path parser added with the dimensions feature (parseIdentifier) treats a lone "_" path segment as a custom identifier. It strips the leading and trailing underscore and leaves an empty segment, so the page is registered or looked up under a different key. Any page lookup by that path then fails.
- **H2**: The change is in the ref/relref resolution code itself (for example how the ref argument is normalized or handed to the page finder) and not in how content paths are parsed. Page lookup by other APIs such as GetPage still works for "definitions/_".
- **H3**: The failure is specific to the reporter's setup: the HBStack theme, the hugomods/shortcodes module, or the Homebrew build on macOS. Core Hugo resolves the ref correctly.
- **H4**: Since the dimensions work, the "_" section is assigned to a different dimension (language, version or role) than the one the homepage ref searches. The page is rendered and listed, but the ref lookup in the home page's dimension cannot see it.
- **H5**: Something else not covered by H1 to H4.

</details>

**Reviewer verdict:** _pending_

## webpack-18694 (ach)

**Truth:** Webpack 5.92.0 (PR #18348) added renaming of inlined entry modules to avoid wrapping the entry in an IIFE. JavascriptModulesPlugin ran this expensive `renameInlineModule` step for every chunk render, including development builds and cases where it could not help, roughly doubling build time. The fix puts it behind a new `optimization.avoidEntryIife` option (on by default only in production) and returns early for cases it cannot optimize.

**Identifying phrases:** renameInlineModule always executed; avoid entry IIFE optimization; PR #18348 in 5.92.0; JavascriptModulesPlugin render; development mode build slowdown; optimization.avoidEntryIife gate
**Truth confidence:** high — PR title says `optimization.entryIife`, but the merged diff adds `optimization.avoidEntryIife`.

**Agent match:** none · partial: none · confidence high
**Agent reason:** None mention 'renameInlineModule always executed' or the 'avoid entry IIFE optimization' in JavascriptModulesPlugin. The hypotheses blame source maps, JSON, hashing, terser or loaders.

<details><summary>All generated items</summary>

- **H1**: A change between 5.91.0 and 5.92.0 slows source-map generation or processing (SourceMapDevToolPlugin / asset processing during seal) when devtool is 'source-map' or 'inline-*'.
- **H2**: The JSON module handling change in 5.92.0 (more destructuring patterns, related to #18458) makes sealing slower for projects with many JSON modules, and the slowdown only shows up in development builds with source maps.
- **H3**: A change to hashing or sealing in 5.92.0 (the 'after hashing' diff the maintainer linked) adds cost in development mode, and that cost is amplified when source maps are emitted.
- **H4**: The slowdown comes from a terser / minification regression rather than webpack core.
- **H5**: Something other than webpack core changed or is misconfigured (updated loaders or plugins, dependency drift, devtool enabled by another tool), so webpack's version is not the true cause.
- **H6**: The Svelte loader or other loaders emit large or numerous input source maps, and 5.92+ handles those more slowly. This is project-specific rather than a general core regression.
- **H7**: Something else not listed here.

</details>

**Reviewer verdict:** _pending_

## hugo-14309 (ach)

**Truth:** The WebAssembly (warpc) WebP encoder was given a memory limit of 256 MiB (chosen with little testing in PR #14286), which is too small for large PNG inputs, so WebP encoding failed with OUT_OF_MEMORY.

**Identifying phrases:** warpc WebP memory limit; 256 MiB too low; WebPEncode OUT_OF_MEMORY; large PNG to WebP; Wasm encoder memory
**Truth confidence:** high — Fix only raises the limit to 384 MiB; very large images might still exceed it.

**Agent match:** H1 · partial: H4 · confidence medium
**Agent reason:** H1 explicitly includes a lower memory cap on the encoder causing large images to fail, which is the 256 MiB warpc limit. H2 says the limit did not change.

<details><summary>All generated items</summary>

- **H1** ✓: A change between 0.152.2 and 0.153.3 (WebP library or wasm build upgrade, or a lower memory cap on the encoder) reduces the allocation ceiling, so large images that used to fit now fail.
- **H2**: The failure depends only on the pixel count (about 11.4 MP at 4001x2847) and sits near the encoder's memory limit, which has not changed. A small increase in per-image memory use pushes this file over the limit.
- **H3**: The failure is environmental or non-deterministic: memory pressure on the machine or the state of the resource cache decides whether the encode succeeds, and the version is incidental.
- **H4** ~: The image processing pipeline in 0.153.x allocates more memory per encode than before (extra decoded copies, a colour or alpha conversion step, or concurrent encodes), which raises peak memory for the same input.
- **H5**: The specific PNG has unusual properties (16-bit depth, large ICC profile or metadata, odd alpha), and the newer version handles them in a way that triggers the allocation failure.
- **H6**: Something else not listed here.

</details>

**Reviewer verdict:** _pending_

## helm-31643 (ach)

**Truth:** In Helm v4's values coalescing (coalesceTablesFullKey), a user value set to null was always deleted when coalescing, even if the chart had no default for that key or the default was an empty map; null is only meant to delete an existing non-nil chart default, so user-supplied nil keys were wrongly dropped from merged maps.

**Identifying phrases:** coalesceTablesFullKey; user null value deleted; chart default is empty map; nil deletes default key; values coalescing in helm v4
**Truth confidence:** medium — The cause comment only restates the intended null-deletes-default semantics; the faulty condition comes from the fix diff.

**Agent match:** H1 · partial: H2 · confidence high
**Agent reason:** H1 says null user keys with no chart default, or an empty-map default (data: {}), are deleted during coalescing. H2's broader null-deletes rule includes existing defaults, where deletion is intended.

<details><summary>All generated items</summary>

- **H1** ✓: The coalesce change in PR #30777 removes null-valued user keys that have no counterpart in the chart defaults (e.g. chart `data: {}`), treating null as 'delete'. When the chart default is itself null there is no merge, so the keys survive.
- **H2** ~: The v4 coalesce removes null-valued user keys whenever the user map is merged into an existing chart map, including keys that exist in the chart defaults (a broader null-means-delete rule).
- **H3**: The v4 values-file loading or YAML parsing drops null entries in nested maps before merging.
- **H4**: Template rendering or `quote` formatting changed in v4 and hides nil map entries when printing.
- **H5**: The behavior is an intentional, documented v4 change (null deletes keys) and not a regression.
- **H6**: Something else (for example another v4 change in value merging, or a Go or library version effect).

</details>

**Reviewer verdict:** _pending_

## helm-11726 (redteam)

**Failed assumption:** The optimization that reuses already-downloaded/loaded repository index files assumed the internal representation of repositories/chart URLs stayed equivalent; it changed the format so the resolved download URL was no longer absolute for repositories given by URL in Chart.yaml.
**What broke:** In Helm 3.16.0, `helm dependency update` failed for dependencies with an http(s) repository URL, erroring 'non-absolute URLs should be in form of repo_name/path_to_chart, got: <chart>.tgz'; users pinned to 3.15 and the change was reverted for an emergency release.

**Identifying phrases:** helm dependency update; cached index files reuse; non-absolute chart URL; repository URL in Chart.yaml; internal representation changed; relative download URL; breaks existing pipelines
**Truth confidence:** high

**Agent match:** T1 · partial: T2 · confidence high
**Agent reason:** T1 names the relative download URL that is no longer resolved against the repo URL and says `helm dependency update` fails, which is the 'non-absolute chart URL' failure.

<details><summary>All generated items</summary>

- **T1** ✓: [failure-modes] The new fast path returns the raw ver.URLs[0] from the index. The function's own doc says a relative URL is resolved by prepending repoURL, which FindChartInRepoURL did. For repositories whose index.yaml uses relative chart URLs, `helm dependency update` now tries to download a relative path and fails (or hits the wrong location). Previously it worked.
- **T2** ~: [key-assumptions] The performance claim is not backed by any measurement, and the diff adds no tests for the new caching (loadedIndexFiles), the dedupe loop, or the urls bypass; the test edits only add the new parameter. A regression in these paths would pass CI and the speedup is unquantified.
- **T3**: [abuse] The key is built by plain concatenation with no separator. Different (repo, name, version) triples can yield the same key, e.g. repo `https://h/a`+name `bc` vs repo `https://h/ab`+name `c`. A colliding entry would overwrite another dependency's download URL, so the wrong chart (possibly from an attacker-influenced index) is fetched without going through FindChartInRepoURL. Both entries come from the chart author's own Chart.yaml, so exploitation is narrow.
- **T4**: [dependency] The download-URL lookup used to depend on FindChartInRepoURL, which fetched and interpreted the index using the repo's cert, key and CA. Now the resolver and downloader are coupled through an implicit map contract, and the index is read from disk once and shared across repos keyed only by cache file path. If two repo entries share a cache file but differ in TLS or credential settings, the cached result is applied to both and the per-repo settings are no longer exercised for URL discovery.
- **T5**: [scale] Deduplication is exact-string only, so `https://x/charts` and `https://x/charts/` (or differing case or scheme) are still treated as distinct and their index is downloaded repeatedly. On charts with many dependencies spread over such variants the claimed saving does not materialize. The check also only covers repos added in this call (`ru`), not repos already in the repo file.

</details>

**Reviewer verdict:** _pending_

## containerd-9719 (ach)

**Truth:** The runc v2 shim's reworked exit handling (tracking 'running' processes to handle early exits without big locks, commit 5cd6210) let the init process's exit be processed and its TaskExit emitted while an exec was still in its start window (preStart called, start event not yet emitted), so the exec's TaskExit was emitted after the init's even though runc reported the exec exit first.

**Identifying phrases:** runc shim exit event ordering; exec TaskExit after init TaskExit; early exit handling in shim; exec start still pending; processExits does not wait for pending execs; PendingExecCounter
**Truth confidence:** high — The cause comment is vague; the concrete mechanism is from the fix PR description (skip processing init exit while execs are pending).

**Agent match:** H1 · partial: none · confidence high
**Agent reason:** H1 names the early-exit handling in the runc shim from commit 5cd6210 emitting the exec TaskExit after the init TaskExit while the exec start is still pending. H2 blames the reaper, which is ruled out.

<details><summary>All generated items</summary>

- **H1** ✓: Early-exit handling in the runc-v2 shim reorders events. The exec exit is received before handleStarted runs, so it is parked with the subscribers and published only after the init exit has already been emitted. This came in with commit 5cd6210.
- **H2**: The reaper or the kernel delivers the init exit to processExits before the exec exit, so the shim is just publishing in the order it received them. There is no shim-side reordering.
- **H3**: The exec is killed as a side effect of init teardown (pid namespace teardown or the reaper, not the init process-group KillAll). The exec's exit is therefore always near-simultaneous with init's, and the ordering depends on who gets reaped first.
- **H4**: The bug is on the docker side. dockerd (with --rm) removes the container after the init exit and does not tolerate a late exec exit, so it hangs the client. Runtime v2 makes no ordering guarantee, so this is not a containerd bug.
- **H5**: Something else, such as an unrelated race in the shim, the task service or the event forwarder, or a combination of causes not listed here.

</details>

**Reviewer verdict:** _pending_

## cpython-124646 (redteam)

**Failed assumption:** Assumed the new path (sharing the interned-string dict with the main interpreter) would only kick in for sub-interpreters actually using legacy single-phase-init extensions; it actually triggers whenever a sub-interpreter is merely allowed to use them (shared obmalloc / Py_RTFLAGS_MULTI_INTERP_EXTENSIONS), and it did not account for the trace-refs debug build.
**What broke:** The change caused crashes in the Py_TRACE_REFS (tracerefs) debug build and was reverted on main and the 3.12/3.13 backports shortly before the 3.13 release.

**Identifying phrases:** shared interned strings dict; sub-interpreters sharing obmalloc; legacy single-phase init; trace-refs debug build; immortal interned strings; Py_RTFLAGS_MULTI_INTERP_EXTENSIONS condition; late in release candidate
**Truth confidence:** high — The revert PR text says only that it crashes tracerefs builds and 'makes invalid assumptions'; the detail about the flag condition comes from the author's comment on PR 124796.

**Agent match:** none · partial: X1, X3 · confidence medium
**Agent reason:** X1 questions the obmalloc-sharing gate but argues it is too narrow, while the truth is that it is too broad (Py_RTFLAGS_MULTI_INTERP_EXTENSIONS condition). No attack mentions the trace-refs debug build crash.

<details><summary>All generated items</summary>

- **X1** ~: [key-assumptions] The fix is gated only on obmalloc sharing, while the crash is described in terms of single-phase init modules. If a sub-interpreter with its own obmalloc can still obtain immortal strings from m_copy (for example via PyDict_Update in import_find_extension), it keeps its own interned dict and the original use-after-free of strings outliving their creating interpreter remains.
- **X2**: [failure-modes] If the main interpreter's interned dict is NULL (sub-interpreter created before the main dict is initialized, or after the main one was cleared), Py_INCREF(interned) dereferences NULL and the process segfaults. There is no NULL check or assert on this path, unlike the PyDict_New branch.
- **X3** ~: [failure-modes] The debug assert that enforces clear-before-fini is now skipped for every shared-dict interpreter, so a missed _PyUnicode_ClearInterned() for those interpreters (leaving a dangling or leaked reference to the main dict) is no longer detected in debug builds.
- **X4**: [scale] Interned strings created by sub-interpreters now live in the main interpreter's dict and are only released at the end of the process. An application that repeatedly creates and destroys sub-interpreters that intern distinct strings grows the main dict and memory without bound, and the dict gets slower to resize.
- **X5**: [abuse] Code running in a sub-interpreter can intern arbitrary strings (for example by setting many unique attribute names via sys.intern), and these now land in the main interpreter's dict. This lets less-trusted sub-interpreter code inflate the main interpreter's memory and contend on its dict, so a sandboxed sub-interpreter is no longer isolated on this resource.
- **X6**: [key-assumptions] Several interpreters now read and write one dict. If two such interpreters can run on different threads without a common GIL, concurrent PyDict_SetDefault on the interned dict corrupts it or races on refcounts, giving crashes that are harder to diagnose than the original bug. The text never states the locking guarantee.
- **X7**: [dependency] Correctness now depends on the main interpreter being finalized strictly after every sub-interpreter that holds a pointer to its dict. If an embedder, or a path such as a daemon thread or atexit handler, finalizes or clears the main interned dict first, the sub-interpreters' remaining references dangle and strings are freed while still in use.

</details>

**Reviewer verdict:** _pending_

## typescript-61928 (redteam)

**Failed assumption:** Assumed switching getChildren() to scan TSX with the JSX language variant only corrected internal behavior, while API consumers (typescript-eslint, eslint-stylistic) relied on the old token sequence.
**What broke:** With TS 5.9, eslint indent rules using typescript-eslint crashed with 'Maximum call stack size exceeded' on TSX files because getChildren produced different tokens; the change was reverted in 5.9.

**Identifying phrases:** getChildren token changes; JSX language variant scanner; TSX closing tag tokens; API consumers depend on tokens; typescript-eslint crash; maximum call stack size exceeded
**Truth confidence:** high

**Agent match:** X5 · partial: X4 · confidence high
**Agent reason:** X5 says the getChildren token stream for JSX closing tags changes and that tooling relying on the old tokens breaks ('API consumers depend on tokens'). It does not mention the stack overflow crash.

<details><summary>All generated items</summary>

- **X1**: [key-assumptions] The case label above this check was changed from SlashToken to LessThanSlashToken. A self-closing element's `/>` slash has a JsxSelfClosingElement parent but is still a plain SlashToken, while `</` only appears in closing elements. The branch can therefore never fire, and completions at `<div /|>` silently lose the location adjustment.
- **X2**: [failure-modes] The variant reset runs only on the normal path. If forEachChild/processNode throws (for example on cancellation), the global scanner keeps the JSX variant and stale text. Other scanner users such as classifiers or tokenizers would then mis-tokenize `<` and `/` in plain TS files until the next reset.
- **X3**: [key-assumptions] The text is taken from `(sourceFile || node.getSourceFile())` but the variant only from `sourceFile`. When sourceFile is undefined, or is a SourceFileLike without languageVariant, a JSX file is still scanned as Standard. The bug in the description survives on those paths, and Strada and Corsa can still diverge.
- **X4** ~: [dependency] The public SourceFileLike interface, and therefore typescript.d.ts, gains a new member. Downstream implementers get a new optional field that silently changes scanning behaviour when set. Extensions that build SourceFileLike objects around JSX text will see changed children, and the implicit Standard default hides the omission.
- **X5** ✓: [reversibility] The visible token stream for JSX closing tags changes from `<`,`/` to `</`. This is shipped API behaviour for getChildren and classification. Plugins and tooling that matched the old tokens break, and a rollback would break any consumer that adapted in the meantime. The change is hard to revert cleanly because of the new public member and the changed baselines.

</details>

**Reviewer verdict:** _pending_

## deno-33266 (ach)

**Truth:** The new native TLSWrap in ext/node (v2.7.12) mishandled the TLS socket lifecycle: do_emit_read had a fallback to the JS onread property so data was delivered even after readStop (breaking backpressure), data/close_notify arriving while reading was stopped or before onread was installed was lost, and net.Socket did not call end() when allowHalfOpen was false, so close_notify was never sent back; undici connections went silent and fetch failed.

**Identifying phrases:** native TLSWrap implementation; readStop bypassed via onread fallback; TLS backpressure broken; close_notify handling; eof latch in TLSWrap; allowHalfOpen end() not called; undici fetch failed
**Truth confidence:** low — The comment is a hypothesis (eof permanent latch + readStop fallback); the fix addresses the readStop fallback and adds buffering/flush of pending data and EOF plus net.Socket end(), but does not simply reset the eof latch. The PR only says it is 'likely related' to the issue.

**Agent match:** none · partial: h1, h5 · confidence medium
**Agent reason:** None mention the native TLSWrap, the readStop/onread backpressure bypass, or allowHalfOpen end(). h5 (close handling) and h1 (node:net layer) only touch the area.

<details><summary>All generated items</summary>

- **h1** ~: A regression in Deno's node:http / node:net / node:http2 layer (used by undici/fetch inside Wrangler) breaks requests on reused or keep-alive connections after a few uploads succeed. PR #33208 did not cover this case.
- **h2**: A regression in Deno 2.7.12 in how fetch/undici handles request bodies (multipart or base64 upload payloads) makes the `workers/assets/upload?base64=true` POST fail.
- **h3**: A Wrangler-side bug in asset upload (concurrency, retry or undici usage) exists in 4.82.x/4.83.0. Deno only exposes it, so upgrading Wrangler would fix it.
- **h4**: The cause is the GitHub Actions runner network or the Cloudflare API (firewall, proxy, throttling or an outage on the upload endpoint), not Deno.
- **h5** ~: Deno 2.7.12+ mishandles server-initiated connection close or reset (for example the Cloudflare edge closing a socket) and surfaces it as `fetch failed` instead of reconnecting.
- **h6**: Something else (for example TLS/ALPN or HTTP/2 negotiation, a dependency/cache interaction in setup-deno, or an interaction with the worker config).

</details>

**Reviewer verdict:** _pending_

## node-57359 (redteam)

**Failed assumption:** Assumed narrowing the default TypeScript test glob to `*test.{ts,mts,cts}` inside a `test` folder was a safe, non-breaking middle ground because TS support was experimental, and that users keep TS tests outside src or transpile them.
**What broke:** Projects with TypeScript tests elsewhere (e.g. src/tests/*.test.ts) ran zero tests under `node --test` on v23/v24 after working on v22; the change was reverted as a notable/breaking change.

**Identifying phrases:** default test glob; TypeScript test files ignored; test folder restriction; zero tests run silently; different globs than JavaScript; tests under src
**Truth confidence:** high

**Agent match:** T1 · partial: T2, T6 · confidence high
**Agent reason:** T1 says TypeScript tests under src (src/foo.test.ts) are silently skipped and can run zero tests, which is the truth's 'tests under src' and 'zero tests run silently'.

<details><summary>All generated items</summary>

- **T1** ✓: [failure-modes] A project with `src/foo.test.ts` or `test-foo.ts` that ran under `node --test` now has those files silently skipped. If another .js test still matches, CI stays green while the TypeScript tests no longer run. If no file matches, the runner reports zero tests, and the exit code depends on the version.
- **T2** ~: [key-assumptions] Whether this is breaking is decided by the release policy, not the author. Users who adopted type stripping because it was usable now lose test discovery with no deprecation or warning, and the PR adds no mechanism to notice that files were skipped.
- **T3**: [key-assumptions] The description and the code disagree. A reviewer who approves on the description expects `test/mytest.ts` and `test/test.ts` to match, but the glob requires a separator before `test`. Those files are silently ignored, and the docs, description and code say three different things.
- **T4**: [dependency] Coverage excludes reuse the run-time test glob. Before the change, `*.test.ts`, `test-*.ts` and `test.ts` were excluded everywhere. Now they match neither the run nor the exclusion, so unrun TypeScript test files are counted as source and lower coverage. Helper `.ts` files under test/ were also excluded before and now are not. The same array reference is shared with the runner, so any mutation affects both.
- **T5**: [dependency] The module mutates a shared constant array at load time, conditioned on `--experimental-strip-types`. Every consumer of kDefaultPattern now sees an array whose contents depend on a startup flag. Any consumer that still assumes a string, or that is loaded before the flag is resolved, would behave wrongly.
- **T6** ~: [reversibility] The change is merged as non-breaking and ships in a Current release. Restoring the broader glob later would change discovery again and pick up files that were intentionally ignored in between, such as helper or fixture .ts files. Users who moved their files into test/ then see a second change.

</details>

**Reviewer verdict:** _pending_

## cargo-16297 (ach)

**Truth:** A change made `cargo check` skip taking the artifact-dir lock (no ArtifactDirLayout for check builds), assuming check never writes there; but check still uplifts some outputs (e.g. a dylib like libbevy_dylib.so) into the artifact-dir, so Cargo hit the 'artifact-dir was not locked' assertion and crashed.

**Identifying phrases:** artifact-dir not locked for check; cargo check uplifts dylib; libbevy_dylib.so copied to artifact-dir; must_take_artifact_dir_lock; Layout::new without artifact dir; nightly-2025-11-21 regression
**Truth confidence:** high — Fix is a plain revert of 'feat: Do not lock the artifact-dir for check builds'; it does not stop the uplift itself.

**Agent match:** H2 · partial: H3 · confidence medium
**Agent reason:** H2 names a regression in the artifact-dir/uplift locking logic between the 11-20 and 11-21 nightlies. H3 has the uplift path but blames a CompileMode::Build unit rather than check skipping the lock. Neither names the libbevy_dylib.so uplift.

<details><summary>All generated items</summary>

- **H1**: The per-package codegen-backend (cranelift) profile overrides give some units a different config, so a code path under `check --workspace` creates or uplifts a unit with CompileMode::Build that was never locked. Prediction: removing the overrides makes the panic disappear.
- **H2** ✓: A regression in cargo's artifact-dir/uplift locking logic, merged between the 2025-11-20 and 2025-11-21 nightlies, affects any multi-root `--workspace` check, independent of cranelift. Prediction: a minimal multi-member workspace without cranelift also panics, and bisecting cargo commits finds a change in this area.
- **H3** ~: A specific workspace member or target (build script, proc-macro, or a dependency unit that is also a root) is scheduled with CompileMode::Build during a check, so `uplift_to` is reached without the early return for check mode. Prediction: `cargo check -p <member>` panics only for that member.
- **H4**: Reporter-specific cargo configuration (custom artifact-dir/build-dir/target-dir settings or unstable flags in .cargo/config.toml) interacts badly with the new layout/locking code. Prediction: the panic disappears with a clean config and CARGO_* env overrides unset.
- **H5**: Something else (for example a toolchain packaging issue, or a bug in the mix of unstable features).

</details>

**Reviewer verdict:** _pending_

## deno-33137 (ach) — low-confidence truth

**Truth:** Deno's N-API layer created a new v8::Private key for napi_wrap/type_tag on each op_napi_open (per addon env), so an object wrapped by one native addon instance could not be napi_unwrap'ed by another addon or by the same addon loaded via a different path; Node shares these keys per isolate.

**Identifying phrases:** napi_wrap/napi_unwrap; v8::Private key per addon; op_napi_open creates unique symbol; same addon loaded via different path; per-isolate private key; napi-rs class instances
**Truth confidence:** low — The cause comment only says a reproduction may have been found; the mechanism comes entirely from the fix PR, which itself hedges that it 'could explain' the issue in scenarios where the addon is loaded via different paths.

**Agent match:** none · partial: h1 · confidence high
**Agent reason:** No hypothesis names a v8::Private key created per addon in op_napi_open instead of per isolate. h1 only touches how the napi_wrap private property is stored, and blames a deno_core bump.

<details><summary>All generated items</summary>

- **h1** ~: Regression from the deno_core 0.385 -> 0.386 bump (cppgc inheritance rework in object_wrap.rs). It breaks how the napi_wrap private property is stored or resolved, so napi_unwrap fails on napi-rs instances.
- **h2**: Dependency resolution differs between environments. npm:vite or rolldown resolves to a different version or native binding than the reporter assumes, so the maintainer's non-reproduction is not comparable and the failure is not a general Deno napi bug.
- **h3**: A corrupted or wrong-platform rolldown native binary or cache entry produces the failure, independent of the Deno napi implementation.
- **h4**: A project- or environment-specific trigger exposes a latent Deno napi issue. Examples are an unhandledrejection handler, a particular plugin or config combination, an object used from another context, or an object whose wrap was lost. The minimal vite project does not hit it.
- **h5**: The failure is a pre-existing napi_unwrap problem that earlier Deno versions hid behind another error or code path. In 2.7.x a changed error or rejection path (e.g. unhandledrejection handling) only surfaces it, so it is not a regression in napi_wrap/unwrap.
- **h6**: Something else not covered above (e.g. a napi-rs 3.8.x / rolldown-rc interaction with newer V8, or a Node-compat change in 2.7.x).

</details>

**Reviewer verdict:** _pending_
