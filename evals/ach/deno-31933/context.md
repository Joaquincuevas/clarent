# Breaking regression in deno x

Source: https://github.com/denoland/deno/issues/31933 (opened 2026-01-23T04:35:09Z). Everything below is copied verbatim from the thread, up to 2026-01-24T01:43:50Z (exclusive).

## Issue body

Version: Deno 2.6.6

Before v2.6.6, prisma generate using dotenv worked fine. However, upon updating, this script fails:

```
deno x -r -y --node-modules-dir=auto npm:prisma generate --no-hints
error: Uncaught (in promise) ReferenceError: require is not defined
const fs = require('fs')
           ^
    at file:///path/to/node_modules/.deno/dotenv@17.2.3/node_modules/dotenv/lib/main.js:1:12
    at loadESMFromCJS (node:module:791:21)
    at Module._compile (node:module:737:12)
    at loadMaybeCjs (node:module:784:10)
    at Object.Module._extensions..js (node:module:769:12)
    at Module.load (node:module:677:32)
    at Module._load (node:module:535:12)
    at Module.require (node:module:696:19)
    at Object.require [as nativeRequire] (node:module:830:16)
    at nativeImportOrRequire (file:///home/myuser/.cache/deno/deno_x_cache/npm-prisma/node_modules/.deno/jiti@2.6.1/node_modules/jiti/dist/jiti.cjs:1:151450)

    info: Deno supports CommonJS modules in .cjs files, or when the closest
          package.json has a "type": "commonjs" option.
    hint: Rewrite this module to ESM,
          or change the file extension to .cjs,
          or add package.json next to the file with "type": "commonjs" option,
          or pass --unstable-detect-cjs flag to detect CommonJS when loading.
    docs: https://docs.deno.com/go/commonjs
```
Adding --unstable-detect-cjs *does not change the behavior.*

## Comment 1 — 2026-01-23T05:05:41Z — https://github.com/denoland/deno/issues/31933#issuecomment-3788257698

I've isolated the issue to this commit via testing canary builds:
https://github.com/denoland/deno/commit/b0d0578d62df3481d39b2e05244443b8852ff0e5
All commits on the mainline before this commit do not have this issue.

## Comment 2 — 2026-01-23T18:40:01Z — https://github.com/denoland/deno/issues/31933#issuecomment-3791735520

Can you share the project or config (package.json + deno.json) that you're encountering this with?

I attempted to reproduce the issue based on the command you gave, but couldn't

## Comment 3 — 2026-01-23T20:27:58Z — https://github.com/denoland/deno/issues/31933#issuecomment-3792259132

> Can you share the project or config (package.json + deno.json) that you're encountering this with?
> 
> I attempted to reproduce the issue based on the command you gave, but couldn't

I've reproduced the issue using [this proof of concept](https://github.com/OIRNOIR/Deno-Regression-Example). I've included GitHub actions to test the behavior on both 2.6.5 (last working stable version) and latest. I hope this helps!

The reason for using `"db:generate": "deno x npm:prisma generate --no-hints"` in my regular workflow is that I have a git submodule which also needs to be checked in its own repository (since the submodule is public but the monorepo is private), but prisma needs `nodeModulesDir: auto` which needs to be set at the root package.json (deno gives a warning if it's set for any submodule), but this causes checks in the sub repo to fail because it doesn't have the flag, so it needs to be run as `deno x --node-modules-dir=auto npm:prisma generate --no-hints`, meaning just `prisma generate --no-hints` won't work.

## Comment 4 — 2026-01-23T20:29:47Z — https://github.com/denoland/deno/issues/31933#issuecomment-3792266526

My hacky workaround to avoid the broken `deno x` behavior as of `2.6.6` has been to add a task to my `deno.json` which will use `sed` to add `"nodeModulesDir": "auto"` to itself, and run that when generating prisma is required.

## Comment 5 — 2026-01-24T01:23:08Z — https://github.com/denoland/deno/issues/31933#issuecomment-3793328337

I'd try and open a pull request myself, but I'm currently at a loss as to what exactly in the commit I mentioned is the actual cause of the issue here, and I also lack necessary Rust experience.

## Comment 6 — 2026-01-24T01:42:55Z — https://github.com/denoland/deno/issues/31933#issuecomment-3793378573

I've added a check that includes the `--unstable-detect-cjs` flag to demonstrate that the fix recommended by the logs has zero effect.
