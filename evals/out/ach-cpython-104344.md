# ACH: asyncio.Server.wait_closed() hangs in 3.12.0a7 after the handler returns without closing the writer

**Question:** Why does `await server.wait_closed()` never return on CPython 3.12.0a7 when one client was accepted and its handler returned without closing the writer, although the same code returns on 3.6 through 3.11?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H4, H5 (margin over the next: 1)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H4** The hang is specific to Unix-domain servers (start_unix_server) and does not occur for TCP servers. | 0 | alive | — |
| 1 | **H5** Transient defect or packaging quirk of the 3.12.0a7 alpha build (Fedora 37 package) that is not present in later 3.12 builds. | 0 | alive | — |
| 1 | **H6** Something else not listed above. | 0 | catch-all | — |
| 2 | **H1** Intentional 3.12 behavior change: Server.wait_closed() now waits until all accepted connections are closed, so the unclosed writer keeps it pending. | 1 | alive | E8 |
| 3 | **H3** Regression in Server connection accounting (e.g. _attach/_detach or waiter wake-up): wait_closed() fails to wake even when no connection is left open. | 6 | contested | E6 |
| 4 | **H2** Pure user-code bug: leaking the StreamWriter hangs wait_closed() on any Python version, and the older versions only appeared to work. | 38 | refuted | E1, E4, E7 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** On Python 3.11.3 the reproducer prints 'finished waiting on server to close', so wait_closed() returns. _(https://github.com/python/cpython/issues/104344)_ | 9 | C | II | C | N | N | N |
| **E2** On Python 3.12.0a7 the same reproducer prints output up to 'issued close()' and then hangs; the final print never appears. _(https://github.com/python/cpython/issues/104344)_ | 9 | C | C | C | C | C | N |
| **E3** After ^C the traceback shows the task suspended at base_events.py line 384 in wait_closed(), on `await waiter`. _(https://github.com/python/cpython/issues/104344)_ | 6 | C | N | C | N | N | N |
| **E4** The reporter says the code works on 3.6, 3.7, 3.8, 3.9, 3.10 and 3.11 but fails on the 3.12 alpha package (Fedora 37, Linux 6.2.12). _(https://github.com/python/cpython/issues/104344)_ | 6 | C | II | C | N | N | N |
| **E5** In the reproducer, the _incoming handler sets an event and returns without closing or otherwise using the writer. _(https://github.com/python/cpython/issues/104344)_ | 6 | C | C | N | N | N | N |
| **E6** A commenter reports that closing the writer in _incoming fixes the problem for them. _(https://github.com/python/cpython/issues/104344#issuecomment-1541897759)_ | 6 | C | C | I | N | N | N |
| **E7** The reporter states that on 3.6 through 3.11 one can accept a single peer, stop the server, and keep communicating with that peer without closing the writer. _(https://github.com/python/cpython/issues/104344#issuecomment-1542271038)_ | 4 | C | II | N | N | N | N |
| **E8** A commenter notes the docs do not say Server.wait_closed() waits for all writers; the reporter's modified reproducer (holding the writer, then writing after wait_closed) is posted without a reported result. _(https://github.com/python/cpython/issues/104344#issuecomment-1542330366)_ | 1 | I | N | C | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E1 | diagnostic | 2 | 18 |
| E4 | diagnostic | 2 | 12 |
| E7 | diagnostic | 2 | 8 |
| E6 | diagnostic | 1 | 6 |
| E8 | diagnostic | 1 | 1 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E2, E3, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E6** the leader becomes: H3, H4, H5
- Without **E8** the leader becomes: H1, H4, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P2** PROPOSED: On 3.12.0a7, run the same handler (writer left open) with asyncio.start_server on TCP localhost instead of a Unix socket. Outcome rated: it also hangs. | 6.0 | H5, H1, H3 | H4 |
| **P3** PROPOSED: Run the unchanged reproducer on a newer 3.12 build (later alpha, beta or release) and on 3.11. Outcome rated: still hangs on the newer 3.12 build. | 6.0 | H4, H1, H3 | H5 |
| **P5** PROPOSED: Diff Server.wait_closed/_attach/_detach in Lib/asyncio/base_events.py between 3.11 and 3.12a7 (git log -L or bisect). Outcome rated: wait_closed() now also depends on the count of active connections reaching zero. | 6.0 | H1, H3 | H4 |
| **P1** PROPOSED: On 3.12.0a7, add `writer.close()` in _incoming and rerun the reproducer. Outcome rated: wait_closed() returns. | 6.0 | H1 | H3 |
| **P4** PROPOSED: On 3.12.0a7, start the server, never connect a client, call close() then await wait_closed(). Outcome rated: returns immediately. | 6.0 | H1 | H3 |

## Warnings

- H3 passes the refutation threshold on a single item (E6), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E6 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E6, E8 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
