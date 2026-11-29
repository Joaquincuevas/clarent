# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (0 verified, 4 unverified, 1 contradicted).
- Attacks: 6 accepted, ranked by risk = impact × plausibility.
- Highest severity: S1.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** The validation claim rests on mock transports and EventEmitter sockets. If Node's http client already attaches its own socket 'error' listener and routes the error to req on real sockets, the fix is redundant there and the tests would still pass. If it behaves differently from the mock, the tests pass while the real leak or hang persists. The merged change is therefore not demonstrated against the real condition behind the issue. | Key assumptions | A3 (contradicted) | 20 (S1) | `description.md:14` | Reproduce issue #10558 with a real server that resets the socket mid-request on a keep-alive Agent, before and after the patch, on the supported Node versions. |
| 2 | **X5** The adapter now depends on the 'socket' event, req.destroyed and destroy(err) semantics. With the follow-redirects wrapper used when maxRedirects is not 0, or with a custom transport, the wrapper may not expose 'destroyed' or the same destroy behaviour. The handler would then throw inside a socket event callback or fail to reject. The tests only cover maxRedirects: 0. | Dependency | A4 (unverified) | 9 (S3) | `change.diff:18` | Run the socket-error scenario with the default maxRedirects (follow-redirects) and with a transport lacking 'destroyed'. |
| 3 | **X6** Socket errors that previously left the request hanging or erroring outside the promise chain now reject. Callers with retry logic can re-send a POST whose body was partly written (the test itself uses POST with EPIPE), duplicating side effects. There is no flag to opt out, and reverting after release restores the hanging behaviour. | Reversibility | A5 (unverified) | 9 (S3) | `description.md:24` | Review downstream retry code (e.g. axios-retry) for non-idempotent methods, and test a POST that receives EPIPE after the body is partly written. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** The 'close' event is always emitted on the request, so the per-request socket error listener is always removed and never accumulates on a reused keep-alive socket. (`change.diff:23`) | unverified | · | · | · | X4 | · | · | — |
| **A2** After the first socket error the listener is removed, and something else (Node's own http client or agent listener) still handles any later 'error' on the same socket before 'close'. Otherwise a second error is an unhandled 'error' event. (`change.diff:17`) | unverified | · | X2 | · | · | · | · | — |
| **A3** The tests exercise real Node http sockets and request objects, so they prove the leak is fixed and the rejection works in production. (`description.md:31`) | contradicted | X1 | · | · | · | · | · | `change.diff:45`; `change.diff:49` |
| **A4** The request object returned by the transport always has a 'destroyed' property and a destroy(err) method that emits 'error' and 'close'. This is true for the mocks, but unproven for follow-redirects wrappers or custom transports. (`change.diff:18`) | unverified | · | · | · | · | X5 | · | — |
| **A5** Rejecting on socket errors is safe for callers, including non-idempotent requests that were already partly written, and does not produce duplicate rejections alongside the existing timeout and abort paths. (`description.md:24`) | unverified | · | X3 | · | · | · | X6 | — |

- **A3** (contradicted): `change.diff:45` — The socket under test is a plain EventEmitter, not a net.Socket. `change.diff:49` — The request is a hand-written MockRequest returned by a fake transport, so no real Node http request or agent is exercised.

## Verify next

- **A4** The request object returned by the transport always has a 'destroyed' property and a destroy(err) method that emits 'error' and 'close'. This is true for the mocks, but unproven for follow-redirects wrappers or custom transports. (highest linked risk 9) — Run the new socket path with maxRedirects > 0 (follow-redirects wrapper) and with a custom transport lacking 'destroyed', and check that the error still rejects.
- **A5** Rejecting on socket errors is safe for callers, including non-idempotent requests that were already partly written, and does not produce duplicate rejections alongside the existing timeout and abort paths. (highest linked risk 9) — Grep lib/adapters/http.js for other req.on('error') / abort / timeout handlers and test a socket error arriving after a timeout or abort to confirm a single settle.
- **A2** After the first socket error the listener is removed, and something else (Node's own http client or agent listener) still handles any later 'error' on the same socket before 'close'. Otherwise a second error is an unhandled 'error' event. (highest linked risk 8) — Using a real socket, emit two errors back to back (e.g. socket.emit('error', e1); socket.emit('error', e2)) after the 'socket' event and see whether the process throws an uncaught exception.
- **A1** The 'close' event is always emitted on the request, so the per-request socket error listener is always removed and never accumulates on a reused keep-alive socket. (highest linked risk 6) — With a real http.Agent({keepAlive:true}) and real server, run 1000 requests, including aborted, timed-out and unconsumed-response ones, then print socket.listenerCount('error') on the reused socket.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A3 | 4 | 3→5 | 20 | S1 |
| 2 | X5 | Dependency | A4 | 3 | 3 | 9 | S3 |
| 3 | X6 | Reversibility | A5 | 3 | 3 | 9 | S3 |
| 4 | X2 | Failure modes | A2 | 4 | 2 | 8 | S3 |
| 5 | X4 | Scale | A1 | 3 | 2 | 6 | S3 |
| 6 | X3 | Failure modes | A5 | 2 | 3 | 6 | S3 |

- **X1**: plausibility 3 → 5 (assumption contradicted)

## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 2 attack(s): X2, X3
- Abuse: skipped — The change adds no new attacker-controlled input or privilege. The error object comes from Node's own socket, not from user data, and the diff exposes no new surface to craft.
- Scale: 1 attack(s): X4
- Dependency: 1 attack(s): X5
- Reversibility: 1 attack(s): X6

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A4, A5): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
