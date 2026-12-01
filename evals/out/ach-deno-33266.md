# ACH: Deno 2.7.12 regression breaks Wrangler asset uploads in GitHub Actions (denoland/deno#33266)

**Question:** Why does `deno run -A npm:wrangler deploy` fail with `TypeError: fetch failed` during the asset upload POST on GitHub Actions with Deno 2.7.12 and 2.7.13, while 2.7.11 works?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): h1, h2, h5 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **h1** A regression in Deno's node:http / node:net / node:http2 layer (used by undici/fetch inside Wrangler) breaks requests on reused or keep-alive connections after a few uploads succeed. PR #33208 did not cover this case. | 0 | alive | — |
| 1 | **h2** A regression in Deno 2.7.12 in how fetch/undici handles request bodies (multipart or base64 upload payloads) makes the `workers/assets/upload?base64=true` POST fail. | 0 | alive | — |
| 1 | **h5** Deno 2.7.12+ mishandles server-initiated connection close or reset (for example the Cloudflare edge closing a socket) and surfaces it as `fetch failed` instead of reconnecting. | 0 | alive | — |
| 1 | **h6** Something else (for example TLS/ALPN or HTTP/2 negotiation, a dependency/cache interaction in setup-deno, or an interaction with the worker config). | 0 | catch-all | — |
| 2 | **h3** A Wrangler-side bug in asset upload (concurrency, retry or undici usage) exists in 4.82.x/4.83.0. Deno only exposes it, so upgrading Wrangler would fix it. | 6 | contested | e2 |
| 3 | **h4** The cause is the GitHub Actions runner network or the Cloudflare API (firewall, proxy, throttling or an outage on the upload endpoint), not Deno. | 31 | refuted | e2, e6, e1, e3 |

## Matrix

| Evidence | weight | h1 | h2 | h3 | h4 | h5 | h6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **e1** Reporter states that GET /workers/services, GET .../deployments and asset upload session creation succeed, and only the POST to .../workers/assets/upload?base64=true fails repeatedly with `TypeError: fetch failed`. _(https://github.com/denoland/deno/issues/33266)_ | 6 | C | C | C | I | C | N |
| **e2** Reporter says that in the linked Cloudflare issue thread they confirmed Deno 2.7.11 works and 2.7.12 fails (Wrangler 4.82.1 in the shared log). The comparison itself is not shown in this thread. _(https://github.com/denoland/deno/issues/33266)_ | 6 | CC | CC | I | II | CC | N |
| **e3** Reporter says DNS resolution for api.cloudflare.com succeeds in the runner and `curl -I https://api.cloudflare.com` succeeds. _(https://github.com/denoland/deno/issues/33266)_ | 4 | N | N | N | I | N | N |
| **e4** With canary build f43b025e (after the maintainer said PR #33208 should fix it) and Wrangler 4.83.0, the upload still fails: 'Uploaded 3 of 8', 'Uploaded 5 of 8', then 5 retries each failing with `TypeError: fetch failed`. _(https://github.com/denoland/deno/issues/33266#issuecomment-4273542959)_ | 9 | N | N | N | N | N | N |
| **e5** In that log the first batches of assets upload successfully (3 of 8, then 5 of 8) before every later attempt fails. That is partial success within a single run, not an immediate failure. _(https://github.com/denoland/deno/issues/33266#issuecomment-4273542959)_ | 9 | C | N | C | N | C | N |
| **e6** With stable Deno 2.7.13 and Wrangler 4.83.0 the same pattern recurs (3 of 8, 5 of 8, then 5 failed retries). The log notes a newer Wrangler (4.84.1) exists, but the reporter does not say they tried it. _(https://github.com/denoland/deno/issues/33266#issuecomment-4300821615)_ | 9 | C | C | C | I | C | N |
| **e7** A maintainer says they have trouble isolating the issue but keep fixing things around node:net, node:http and node:http2, and asks the reporter to retry with 2.7.13. This is the maintainer's activity and suspicion, not a confirmed cause. _(https://github.com/denoland/deno/issues/33266#issuecomment-4298245199)_ | 2 | C | N | N | N | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| e2 | diagnostic | 2 | 12 |
| e6 | diagnostic | 1 | 9 |
| e1 | diagnostic | 1 | 6 |
| e3 | diagnostic | 1 | 4 |
| e4 | non-diagnostic | 0 | 0 |
| e5 | supports-only | 0 | 0 |
| e7 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: e4, e5, e7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **e2** the leader becomes: h1, h2, h3, h5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **p4** PROPOSED: on Deno 2.7.12 versus 2.7.11, send the same multipart/base64 batches (about 8 files, a few hundred KiB) to a local echo HTTP server. Rated for the outcome 'fails on 2.7.12 even against the local server, passes on 2.7.11'. | 18.0 | h1, h2 | h5, h3 |
| **p5** PROPOSED: bisect Deno between 2.7.11 and 2.7.12 (canary builds or commits) while running the upload. Rated for the outcome 'first bad commit touches node:http/node:net/node:http2 connection handling'. | 18.0 | h1, h5 | h2, h3 |
| **p3** PROPOSED: on Deno 2.7.12 with NODE_DEBUG=net,http (or --log-level debug), print `error.cause` of the failing fetch. Rated for the outcome 'cause is a socket reset/closed-connection error (ECONNRESET or UND_ERR_SOCKET) on a reused connection'. | 13.5 | h1, h5 | h2 |
| **p1** PROPOSED: run the identical workflow step on the same runner using Node (`npx wrangler deploy --env canary`). Rated for the outcome 'succeeds under Node'. | 13.5 | h1, h2, h5 | h3 |
| **p2** PROPOSED: run Deno 2.7.13 with Wrangler upgraded to 4.84.1 or later. Rated for the outcome 'still fails'. | 13.5 | h1, h2, h5 | h3 |

## Warnings

- h3 passes the refutation threshold on a single item (e2), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check e2 and its rating.
- h6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing e2 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
