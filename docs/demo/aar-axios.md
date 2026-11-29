# After Action Review: axios 1.15.1: keep-alive socket listener leak (reconstructed from public sources by Clarent, not axios's own review)

`axios-10576` · release

_An AAR is not a critique and does not grade success or failure (TC 25-20)._

## 1. What was supposed to happen

| id | expectation | verdict | observed |
|---|---|---|---|
| X1 | Socket error listeners are removed after each keep-alive request (listener count stays constant) (listeners_after_5000_requests <= 2) | **missed** | 5001 (+4999) |
| X2 | A socket-only error rejects the request instead of escaping the promise chain (no observable criterion) | **unassessed** | — |

## 2. What happened

**Intervals:** to detect 25.94 h; detected to mitigated 22.39 h; to resolve 48.75 h

- 2026-04-08 20:03 — The PR's listener test drives a mocked EventEmitter socket, not a real https.Agent under concurrency (`https://github.com/axios/axios/pull/10576/files`)
- 2026-04-08 20:03 — PR #10576 merged: per-request socket error listener, removed on request close (`https://github.com/axios/axios/pull/10576`)
- 2026-04-19 17:06 — incident axios-10780 started (`axios-10780`)
- 2026-04-19 17:06 — v1.15.1 released with the change (`https://github.com/axios/axios/releases/tag/v1.15.1`)
- 2026-04-20 19:02 — incident axios-10780 detected (`axios-10780`)
- 2026-04-20 19:02 — Issue #10780 opened with a reproduction and a root-cause hypothesis (`https://github.com/axios/axios/issues/10780`)
- 2026-04-21 08:53 — Second report: V8 out-of-memory after ~3,000-15,000 sequential requests (`https://github.com/axios/axios/issues/10780#issuecomment-4287191436`)
- 2026-04-21 17:17 — 5001 socket error listeners after 5000 sequential POSTs through a keep-alive agent on 1.15.1 (`https://github.com/axios/axios/issues/10780#issuecomment-4290477736`)
- 2026-04-21 17:17 — Maintainer measures 5001 listeners after 5000 sequential POSTs before the fix, 2 after (`https://github.com/axios/axios/issues/10780#issuecomment-4290477736`)
- 2026-04-21 17:25 — incident axios-10780 mitigated (`axios-10780`)
- 2026-04-21 17:25 — PR #10788 merged (fix) (`https://github.com/axios/axios/pull/10788`)
- 2026-04-21 17:51 — incident axios-10780 resolved (`axios-10780`)
- 2026-04-21 17:51 — v1.15.2 released (`https://github.com/axios/axios/releases/tag/v1.15.2`)
- 2026-04-22 12:58 — Fixed release 22.8 hours after the report, with three users confirming the fix (`https://github.com/axios/axios/issues/10780#issuecomment-4296393559`)
- 2026-04-23 22:47 — One request following 11 redirects still exceeds the listener limit on 1.15.2 (`https://github.com/axios/axios/issues/10780#issuecomment-4308809869`)
- 2026-04-23 22:47 — Same warning still reported for one request that follows 11 or more redirects (`https://github.com/axios/axios/issues/10780#issuecomment-4308809869`)
- 2026-04-24 13:47 — PR #10800 opened for the redirect case (`https://github.com/axios/axios/pull/10800`)

## 3. Why it differed

- **D1** (X1): Listeners accumulated on reused keep-alive sockets instead of staying constant. — cause (plan): Cleanup was tied to the request's close event, which can arrive after the agent has handed the socket to the next request; the test could not see this because it used a mocked socket without an agent. · `https://github.com/axios/axios/issues/10780`, `https://github.com/axios/axios/pull/10576/files`
- **D2** (unplanned): A second path (redirect chains) adds a close listener per hop on the same outer request. — cause (plan): follow-redirects reuses one outer request across hops, and each hop fires a socket event. · `https://github.com/axios/axios/issues/10780#issuecomment-4308809869`
- **D3** (unplanned): Report to fixed release in under a day. — cause (execution): The report already contained a minimal reproduction, the suspected commit and a version range, so no time went to reproducing it. · `https://github.com/axios/axios/issues/10780`

## 4. Sustain and improve

| id | kind | action | owner | due | verification |
|---|---|---|---|---|---|
| I1 | improve | Track the socket's current request and clear the listener on ownership change | axios maintainers | 2026-04-21 | 15 concurrent HTTPS requests, maxSockets 1: 2 listeners, no warning (issue comment 4290477736) |
| I2 | improve | Test listener counts against a real keep-alive agent under concurrency, not a mocked socket | suggested by this reconstruction; no owner at axios | 2026-05-31 | a test that fails on 1.15.1 and passes on 1.15.2 |
| I3 | improve | Remove the per-hop listener for redirect chains | axios maintainers | 2026-05-01 | 11 redirects without MaxListenersExceededWarning (PR #10800) — merged 2026-04-24; the redirect reporter had not confirmed in the thread when it was read (2026-11-28) |
| S1 | sustain | A reproduction in the issue body and a same-day patch release | axios maintainers | 2026-12-31 | time from report to fixed release under 24 h on the next regression |

## Open problems

- warning: X2 has no observable criterion (metric): nothing to compare it with.
