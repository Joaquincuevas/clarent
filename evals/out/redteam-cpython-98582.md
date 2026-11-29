# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 6 accepted (0 verified, 6 unverified, 0 contradicted).
- Attacks: 7 accepted, ranked by risk = impact × plausibility.
- Highest severity: S1.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **T1** Code that did 'server.close(); await server.wait_closed()' with clients still connected (idle keep-alive, websockets, a handler that never returns) now blocks forever on the unresolved waiter. Shutdown hangs where it used to finish instantly, and no timeout or cancellation path is added. | Failure modes | A2 (unverified) | 20 (S1) | `description.md:5` | Start a server, connect a client that never sends or closes, call close() then wait_closed() with and without asyncio.wait_for, and confirm it never returns. |
| 2 | **T2** The fix relies entirely on _active_count being exact. If any transport creation path misses _attach, or a transport is lost without _detach (an exception during accept, a transport that is never closed), the count stays above zero and wait_closed() hangs, or it returns early while a connection is live. The diff shows none of that bookkeeping. | Key assumptions | A1 (unverified) | 12 (S2) | `change.diff:10` | Read _attach/_detach and each accept path in selector_events.py and proactor_events.py; fault-inject an exception in the protocol factory and check _active_count afterwards. |
| 3 | **T3** Graceful shutdown now waits on every client connection. A remote peer that opens a connection and never finishes (slowloris style) can keep the server from completing shutdown or restart indefinitely, because there is no deadline. | Abuse | A2 (unverified) | 12 (S2) | `change.diff:75` | Open a raw TCP connection to a server using wait_closed() in its shutdown path, then trigger shutdown and measure whether the process exits. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** _active_count is incremented for every live connection and decremented when it closes, so _active_count == 0 means no connection is left. (`change.diff:10`) | unverified | T2 | · | · | · | · | · | — |
| **A2** Callers invoke wait_closed() only after close() and after their clients are able to disconnect; nothing in the text bounds the wait. (`description.md:5`) | unverified | · | T1 | T3 | · | · | · | — |
| **A3** The old guard on _sockets is safely redundant: _waiters is None already implies the server is closed and drained. (`change.diff:9`) | unverified | · | · | · | · | · | · | — |
| **A4** Nobody calls wait_closed() before close() with zero active connections and expects it to wait. The new test asserts it returns immediately when idle. (`change.diff:45`) | unverified | T6 | · | · | · | · | · | — |
| **A5** Other Server implementations and event loops (uvloop, Proactor, third-party subclasses) maintain _active_count the same way as the stdlib. (`change.diff:53`) | unverified | · | · | · | · | T4 | · | — |
| **A6** Existing user code is correct under the new blocking semantics; the author only hopes so. (`description.md:9`) | unverified | · | T7 | · | · | · | T5 | — |

## Verify next

- **A2** Callers invoke wait_closed() only after close() and after their clients are able to disconnect; nothing in the text bounds the wait. (highest linked risk 20) — Grep stdlib and popular frameworks (aiohttp, uvicorn, hypercorn) for wait_closed() calls and see whether the connections are closed first.
- **A1** _active_count is incremented for every live connection and decremented when it closes, so _active_count == 0 means no connection is left. (highest linked risk 12) — Read Server._attach/_detach/_wakeup in Lib/asyncio/base_events.py and grep every caller of _attach/_detach in selector_events.py and proactor_events.py.
- **A6** Existing user code is correct under the new blocking semantics; the author only hopes so. (highest linked risk 12) — Search public repos for 'await server.wait_closed()' preceded by close() with open client connections, and run their test suites on the patched build.
- **A5** Other Server implementations and event loops (uvloop, Proactor, third-party subclasses) maintain _active_count the same way as the stdlib. (highest linked risk 9) — Inspect uvloop's Server and ProactorEventLoop's accept path for _attach/_detach calls; run test_server.py on Windows.
- **A4** Nobody calls wait_closed() before close() with zero active connections and expects it to wait. The new test asserts it returns immediately when idle. (highest linked risk 6) — Run wait_closed() on a freshly started, never-closed server and see whether it returns immediately, which conflicts with the 'after closing the server' wording.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | T1 | Failure modes | A2 | 4 | 5 | 20 | S1 |
| 2 | T2 | Key assumptions | A1 | 4 | 3 | 12 | S2 |
| 3 | T3 | Abuse | A2 | 3 | 4 | 12 | S2 |
| 4 | T5 | Reversibility | A6 | 3 | 4 | 12 | S2 |
| 5 | T7 | Failure modes | A6 | 3 | 4 | 12 | S2 |
| 6 | T4 | Dependency | A5 | 3 | 3 | 9 | S3 |
| 7 | T6 | Key assumptions | A4 | 2 | 3 | 6 | S3 |


## Class coverage

- Key assumptions: 2 attack(s): T2, T6
- Failure modes: 2 attack(s): T1, T7
- Abuse: 1 attack(s): T3
- Scale: skipped — The diff adds no loops, data structures or per-connection work. The only added cost is one future per wait_closed() call, which is negligible. The shutdown-duration concern is covered under abuse and failure-modes.
- Dependency: 1 attack(s): T4
- Reversibility: 1 attack(s): T5

## Warnings

- assumption A3 has no accepted attack.
- Top attacks rest on unverified assumptions (A1, A2): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
