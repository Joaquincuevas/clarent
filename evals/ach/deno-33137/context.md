# Regression in Deno 2.7: napi_unwrap fails for napi-rs class instances (breaks Vite 8 / rolldown build)

Source: https://github.com/denoland/deno/issues/33137 (opened 2026-04-02T10:19:33Z). Everything below is copied verbatim from the thread, up to 2026-04-08T09:59:24Z (exclusive).

## Issue body

Version: Deno 2.7.11

## Summary

`napi_unwrap` returns `napi_invalid_arg` when called on napi-rs class instances in Deno 2.7.x, breaking Vite 8 builds that use rolldown's native bindings. Works correctly in Deno 2.6.10.

## Reproduction

```bash
# Install Deno 2.7.11 (or any 2.7.x)
deno --version  # confirm 2.7.x

# Create a minimal Vite 8 project
mkdir vite-test && cd vite-test
echo '{}' > package.json
deno install npm:vite@8

# Any minimal vite.config.mjs
echo 'export default {}' > vite.config.mjs

# Any minimal index.html
echo '<html><body><script type="module" src="main.js"></script></body></html>' > index.html
echo 'console.log("hello")' > main.js

# Build — this fails
deno run -A npm:vite build
```

## Error

```
Error: Failed to unwrap exclusive reference of `BindingCallableBuiltinPlugin` type from napi value
    at makeBuiltinPluginCallable (rolldown/dist/shared/normalize-string-or-regex-CCT059Zu.mjs:28:32)
    at viteResolvePlugin (rolldown/dist/shared/constructors-D3ZqEbT5.mjs:32:9)
    at Object.applyToEnvironment (vite/dist/node/chunks/node.js:31896:11)
    at resolveEnvironmentPlugins (vite/dist/node/chunks/node.js:2552:33)
    at async resolveConfig (vite/dist/node/chunks/node.js:34335:95)
    at async createBuilder (vite/dist/node/chunks/node.js:33268:17)
    at async build (vite/dist/node/chunks/node.js:32736:18)
```

## What's happening

Vite 8 uses rolldown (a Rust bundler) via napi-rs native bindings. During build, Vite creates a `BindingCallableBuiltinPlugin` instance via napi-rs's constructor (which calls `napi_wrap` internally) — this succeeds. It then calls `getOrder()` on the instance, which requires napi-rs to call `napi_unwrap` to retrieve the `&mut self` Rust reference — this fails with `napi_invalid_arg`.

The napi-rs `unwrap_raw` code ([source](https://github.com/napi-rs/napi-rs/blob/main/crates/napi/src/bindgen_runtime/callback_info.rs)):

```rust
pub unsafe fn unwrap_raw<T>(&mut self) -> Result<*mut T> {
    let mut wrapped_val: *mut c_void = std::ptr::null_mut();
    check_status!(
        sys::napi_unwrap(self.env, self.this, &mut wrapped_val),
        "Failed to unwrap exclusive reference of `{}` type from napi value",
        T::type_name(),
    )?;
    Ok(wrapped_val.cast())
}
```

Deno's `napi_unwrap` implementation looks up a V8 private property (`napi_wrap`) on the object. The lookup appears to fail or return an unexpected value in 2.7.x.

## Versions

| | Works | Broken |
|---|---|---|
| **Deno** | 2.6.10 | 2.7.0+ (tested through 2.7.11) |
| **Vite** | 8.0.3 | |
| **rolldown** | 1.0.0-rc.12 | |
| **napi-rs** (in rolldown binary) | 3.8.3 | |
| **OS** | macOS (arm64), Linux (x86_64 in CI) | |

## Likely cause

Between Deno 2.6.10 and 2.7.0, `ext/napi/` had no code changes — only `deno_core` bumped from 0.385.0 to 0.386.0. That bump includes a [cppgc inheritance rework](https://github.com/denoland/deno_core/pull/1300) which rewrites `object_wrap.rs`. While cppgc and napi are separate code paths, they share V8 object lifecycle infrastructure, and this may have caused a regression in how `napi_wrap`'s private property is resolved.

## Impact

This breaks **any** Vite 8 production build running on Deno 2.7.x. Dev mode (`vite dev`) is unaffected since it doesn't go through rolldown's build-time `BindingCallableBuiltinPlugin` path.

## Comment 1 — 2026-04-02T13:17:58Z — https://github.com/denoland/deno/issues/33137#issuecomment-4177811159

Thanks for the detailed report! I tried to reproduce this but wasn't able to on macOS arm64 with any Deno 2.7.x version (2.7.0, 2.7.10, 2.7.11 release binaries, and current main).

Tested:
- Your exact reproduction steps (minimal vite project with `vite@8.0.3` / `rolldown@1.0.0-rc.12`)
- `create-vite` React-TS template + `vite build`
- Direct `BindingCallableBuiltinPlugin` construction + `getOrder()` calls against the native binding

All work without errors. The `napi_unwrap` on class method dispatch succeeds in every case.

Could you help narrow this down?

1. **`deno info` output** — to confirm exact platform/version details
2. **Clean cache test** — does it still fail after `rm -rf node_modules` and a fresh `deno install`? A corrupted or wrong-platform native binary in the cache could cause this exact symptom.
3. **Do you have a `deno.json`** or any other config in the project directory? The repro steps don't mention one but Deno may pick one up from a parent directory.
4. **Debug log** — the output of `DENO_LOG=debug deno run -A npm:vite build 2>&1 | grep -i napi` would help confirm the native addon is loading correctly.

## Comment 2 — 2026-04-02T13:22:01Z — https://github.com/denoland/deno/issues/33137#issuecomment-4177833335

I have a feeling that if you do `deno run -A npm:vite --help` you will see a different version than 8, but let's confirm that.

## Comment 3 — 2026-04-07T13:32:35Z — https://github.com/denoland/deno/issues/33137#issuecomment-4199334996

Hi, I am experiencing the same issue on Ubuntu 24.04.4 LTS x86_64, and I can confirm I have vite 8.0.5 installed, after some testing, it seems like this issue started happening on 2.7.6+

## Comment 4 — 2026-04-07T14:00:31Z — https://github.com/denoland/deno/issues/33137#issuecomment-4199531170

after some more testing, this issue seems to happen on 2.7.0 too, but hidden behind an uncaught `TypeError: Cannot convert undefined or null to object` error, this issue will appear if the uncaught error was handled by a `unhandledrejection` handler, I can't test on 2.6.10 or lower because `node:utils` was missing `parseEnv` export

## Comment 5 — 2026-04-07T15:13:48Z — https://github.com/denoland/deno/issues/33137#issuecomment-4200072259

Can you provide a reproduction code? I'm happy to fix it, but I can't reproduce it.

## Comment 6 — 2026-04-08T07:47:15Z — https://github.com/denoland/deno/issues/33137#issuecomment-4204643195

thanks for the reply, I can't reproduce it with the reproduction code from the first comment too, but it does happen when I'm trying to build my project, so it might take me a while to figure out a reproduction code that can reliably make this happen

## Comment 7 — 2026-04-08T07:52:08Z — https://github.com/denoland/deno/issues/33137#issuecomment-4204667704

@NotArandomGUY is your project public?

## Comment 8 — 2026-04-08T07:55:28Z — https://github.com/denoland/deno/issues/33137#issuecomment-4204685840

unfortunately it's private
