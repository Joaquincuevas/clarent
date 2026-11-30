# Deno 2.7.12 regression breaks Wrangler asset uploads in GitHub Actions

Source: https://github.com/denoland/deno/issues/33266 (opened 2026-04-13T20:22:59Z). Everything below is copied verbatim from the thread, up to 2026-04-26T09:07:18Z (exclusive).

## Issue body

## Summary

A Deno 2.7.12 regression appears to break Wrangler asset uploads in GitHub Actions. The deploy gets as far as Cloudflare API access and then fails during the static asset upload phase with repeated `TypeError: fetch failed` errors.

Related Cloudflare report:
- https://github.com/cloudflare/workers-sdk/issues/13443

## Exact versions from the failing run

- **Deno:** 2.7.12
- **Wrangler:** 4.82.1

The Cloudflare log shared in the linked issue was captured with Wrangler 4.82.1. I also confirmed in that issue thread that Deno 2.7.11 works, while 2.7.12 is the failing version.

## How I ran it

In GitHub Actions, I used `denoland/setup-deno@v2`, pinned Deno to `v2.7.12`, and ran:

```sh
deno run -A npm:wrangler deploy --env canary
```

## Observed behavior

The deploy gets as far as Cloudflare API access and then fails while uploading assets:

- `GET /workers/services/...` succeeds
- `GET /workers/scripts/.../deployments` succeeds
- asset upload session creation succeeds
- the POST to `.../workers/assets/upload?base64=true` fails repeatedly with `TypeError: fetch failed`

Relevant log excerpt from Wrangler:

```text
🌀 Starting asset upload...
🌀 Found 20 new or modified static assets to upload. Proceeding with upload...
Asset upload failed. Retrying...
TypeError: fetch failed
✘ [ERROR] fetch failed
```

## Expected behavior

Wrangler should upload the generated assets and complete the deploy.

## Notes

- DNS resolution for `api.cloudflare.com` succeeds in the runner.
- `curl -I https://api.cloudflare.com` also succeeds, so this does not look like a basic network or DNS outage.
- The failure is specific to the asset upload path.

If helpful, I can provide the full Wrangler log and the exact GitHub Actions workflow used for the reproduction.

## Simplified repro details

Here is the smallest version I could reduce it to while still keeping the relevant deploy path. The YAML below is a simplified version of what I have in my repo.

### `wrangler.jsonc`

```jsonc
{
  "$schema": "./node_modules/wrangler/config-schema.json",
  "assets": {
    "binding": "ASSETS",
    "directory": "./build/client",
    "html_handling": "drop-trailing-slash"
  },
  "base_dir": "./build",
  "compatibility_date": "2026-04-13",
  "compatibility_flags": [
    "enable_request_signal",
    "nodejs_als",
    "nodejs_compat",
    "pedantic_wpt",
    "request_signal_passthrough"
  ],
  "find_additional_modules": true,
  "main": "./build/worker.js",
  "minify": false,
  "no_bundle": true,
  "preserve_file_names": true,
  "rules": [
    {
      "globs": ["assets/**/*.js"],
      "type": "ESModule"
    }
  ],
  "workers_dev": true
}
```

### GitHub Actions snippet

```yaml
- uses: actions/checkout@v6

- name: Setup Deno
  uses: denoland/setup-deno@v2
  with:
    deno-version: v2.7.12
    cache: true

- name: Install Dependencies
  run: deno install

- name: Build Canary
  run: deno task build:worker:canary

- name: Deploy Canary
  env:
    CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}
    SENTRY_AUTH_TOKEN: ${{ secrets.SENTRY_AUTH_TOKEN }}
    SENTRY_DSN: ${{ vars.SENTRY_DSN }}
    SENTRY_RELEASE: ${{ github.sha }}
    VITE_SENTRY_DSN: ${{ vars.VITE_SENTRY_DSN }}
  run: deno run -A npm:wrangler deploy --env canary
```

## Comment 1 — 2026-04-17T17:36:36Z — https://github.com/denoland/deno/issues/33266#issuecomment-4270060422

@motss we believe this is now fixed with https://github.com/denoland/deno/pull/33208 landed. Could you update to canary (`deno upgrade canary`) and let us know if the problem persists?

## Comment 2 — 2026-04-18T11:31:04Z — https://github.com/denoland/deno/issues/33266#issuecomment-4273542959

@bartlomieju just tried the `canary` in Github Actions and the PR does not solve the issue in wrangler.

```sh
Run denoland/setup-deno@v2
  with:
    deno-version: canary
    cache: true
    deno-binary-name: deno
  env:
    CLOUDFLARE_API_TOKEN: ***
    DEPLOYMENT_BUILD: true
    SENTRY_AUTH_TOKEN: ***
    SENTRY_DSN: ***
    SENTRY_RELEASE: 0ac5c0defcdd2236b340192db29341a6be499322
    VITE_SENTRY_DSN: ***
Going to install canary version f43b025e2764a28ac3a2977a7395cb213fcb20b2.
Downloading Deno from https://dl.deno.land/canary/f43b025e2764a28ac3a2977a7395cb213fcb20b2/deno-x86_64-unknown-linux-gnu.zip.
/usr/bin/unzip -o -q /home/runner/work/_temp/2a12b4bd-ac9b-4aed-9ee1-8b4b668122d5
Cached Deno to /opt/hostedtoolcache/deno/0.0.0-f43b025e2764a28ac3a2977a7395cb213fcb20b2/x64.
Installation complete.
```

```sh
⛅️ wrangler 4.83.0
───────────────────
Attaching additional modules:
┌─────────────────────────────────────┬──────┬────────────┐
│ Name                                │ Type │ Size       │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/chunk-BFXCU3MI-ClrmCJSj.js   │ esm  │ 110.99 KiB │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/server-DjEoid7E.js           │ esm  │ 297.25 KiB │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/rolldown-runtime-DAsSEuyZ.js │ esm  │ 0.88 KiB   │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/sentry-BUkUYBgh.js           │ esm  │ 122.37 KiB │
├─────────────────────────────────────┼──────┼────────────┤
│ client/errors/index.html            │ text │ 24.08 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/index.html                   │ text │ 16.22 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/hono-rpc/index.html          │ text │ 17.45 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/about/index.html             │ text │ 21.99 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/holy-grail/index.html        │ text │ 20.90 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ Total (9 modules)                   │      │ 632.14 KiB │
└─────────────────────────────────────┴──────┴────────────┘
🌀 Building list of assets...
✨ Read 70 files from the assets directory /home/runner/work/test-hono-react-router-vite/test-hono-react-router-vite/build/client
🌀 Starting asset upload...
🌀 Found 8 new or modified static assets to upload. Proceeding with upload...
+ /hono-rpc.data
+ /hono-rpc/index.html
+ /errors/index.html
+ /assets/manifest-9aad90c5.js
+ /holy-grail/index.html
+ /assets/entry.client-C8B8Fxbl.js
+ /index.html
+ /about/index.html
Uploaded 3 of 8 assets
Uploaded 5 of 8 assets
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
✘ [ERROR] fetch failed
Cloudflare collects anonymous telemetry about your usage of Wrangler. Learn more at https://github.com/cloudflare/workers-sdk/tree/main/packages/wrangler/telemetry.md
▲ [WARNING] A fetch request failed, likely due to a connectivity issue.
  
  Common causes:
    - No internet connection or network connectivity problems
    - Firewall or VPN blocking the request
    - Network proxy configuration issues
  
  Please check your network connection and try again.
✘ [ERROR] fetch failed
If you think this is a bug then please create an issue at https://github.com/cloudflare/workers-sdk/issues/new/choose
This error originated either by throwing inside of an async function without a catch block, or by rejecting a promise which was not handled with .catch(). The promise rejected with the reason:
TypeError: fetch failed
    at Object.processResponse (file:///home/runner/work/test-hono-react-router-vite/test-hono-react-rout

[... cut by evals/fetch.py ...]

## Comment 3 — 2026-04-22T16:58:16Z — https://github.com/denoland/deno/issues/33266#issuecomment-4298245199

@motss I have trouble isolating this issue but I keep fixing stuff around `node:net`, `node:http` and `node:http2`. Can you try again with v2.7.13?

## Comment 4 — 2026-04-23T00:25:32Z — https://github.com/denoland/deno/issues/33266#issuecomment-4300821615

@bartlomieju same issue with 2.7.13.

```sh
Going to install stable version 2.7.13.
Downloading Deno from https://github.com/denoland/deno/releases/download/v2.7.13/deno-x86_64-unknown-linux-gnu.zip.
/usr/bin/unzip -o -q /home/runner/work/_temp/ef2f9f7d-1827-4cf1-8993-76cba2757c9c
Cached Deno to /opt/hostedtoolcache/deno/2.7.13/x64.
Installation complete.
Cache hit for: deno-cache-Linux-X64-deploy-a5ae3a41d7b71c5100db27ed61a12500189be588cce9ad1f16ad49762490dc61
Received 5769496 of 14158104 (40.8%), 5.5 MBs/sec
Received 14158104 of 14158104 (100.0%), 11.1 MBs/sec
Cache Size: ~14 MB (14158104 B)
/usr/bin/tar -xf /home/runner/work/_temp/bac9af51-8c48-4da5-a64f-71d38e59c149/cache.tzst -P -C /home/runner/work/test-hono-react-router-vite/test-hono-react-router-vite --use-compress-program unzstd
Cache restored successfully
Cache key used: "deno-cache-Linux-X64-deploy-a5ae3a41d7b71c5100db27ed61a12500189be588cce9ad1f16ad49762490dc61".
```

```sh
🚀 Deploying Canary (attempt 1/3)...
 ⛅️ wrangler 4.83.0
───────────────────
Attaching additional modules:
┌─────────────────────────────────────┬──────┬────────────┐
│ Name                                │ Type │ Size       │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/chunk-BFXCU3MI-ClrmCJSj.js   │ esm  │ 110.99 KiB │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/rolldown-runtime-DAsSEuyZ.js │ esm  │ 0.88 KiB   │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/sentry-BUkUYBgh.js           │ esm  │ 122.37 KiB │
├─────────────────────────────────────┼──────┼────────────┤
│ assets/server-eLnxMSLL.js           │ esm  │ 298.16 KiB │
├─────────────────────────────────────┼──────┼────────────┤
│ client/errors/index.html            │ text │ 25.25 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/index.html                   │ text │ 17.39 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/hono-rpc/index.html          │ text │ 18.72 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/about/index.html             │ text │ 23.16 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ client/holy-grail/index.html        │ text │ 22.07 KiB  │
├─────────────────────────────────────┼──────┼────────────┤
│ Total (9 modules)                   │      │ 639.00 KiB │
└─────────────────────────────────────┴──────┴────────────┘
🌀 Building list of assets...
✨ Read 76 files from the assets directory /home/runner/work/test-hono-react-router-vite/test-hono-react-router-vite/build/client
🌀 Starting asset upload...
🌀 Found 8 new or modified static assets to upload. Proceeding with upload...
+ /hono-rpc.data
+ /hono-rpc/index.html
+ /errors/index.html
+ /assets/manifest-402b7e44.js
+ /holy-grail/index.html
+ /assets/entry.client-D3355Xid.js
+ /index.html
+ /about/index.html
Uploaded 3 of 8 assets
Uploaded 5 of 8 assets
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
Asset upload failed. Retrying...
 TypeError: fetch failed
✘ [ERROR] fetch failed
Cloudflare collects anonymous telemetry about your usage of Wrangler. Learn more at https://github.com/cloudflare/workers-sdk/tree/main/packages/wrangler/telemetry.md
▲ [WARNING] A fetch request failed, likely due to a connectivity issue.
  
  Common causes:
    - No internet connection or network connectivity problems
    - Firewall or VPN blocking the request
    - Network proxy configuration issues
  
  Please check your network connection and try again.
✘ [ERROR] fetch failed
If you think this is a bug then please create an issue at https://github.com/cloudflare/workers-sdk/issues/new/choose
Note that there is a newer version of Wrangler available (4.84.1). Consider checking whether upgrading resolves this error.
This error originated either 

[... cut by evals/fetch.py ...]
