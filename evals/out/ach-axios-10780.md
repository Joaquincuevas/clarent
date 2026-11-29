# ACH: TLSSocket MaxListenersExceededWarning under concurrent keep-alive requests since axios v1.15.1 (PR #10576)

**Question:** Why does axios 1.15.1, but not 1.15.0, make Node emit 'MaxListenersExceededWarning: 11 error listeners added to [TLSSocket]' when many concurrent HTTPS requests share a keep-alive agent?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H4, H5 (margin over the next: 2)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **CA** Something else not listed above. | 0 | catch-all | — |
| 1 | **H1** Close-lag race (the reporter's hypothesis): the per-request 'error' listener added in the http adapter's req.on('socket') handler (#10576) is only removed on req 'close'. The agent hands the freed socket to the next queued request before the previous request's 'close' fires, so listeners pile up transiently above 10 and then drain. | 0 | alive | — |
| 1 | **H4** Node-version-specific timing: agent socket reuse and 'close' ordering on Node 24.x makes the overlap much larger than on other LTS lines, so the #10576 listener only trips the limit there. | 0 | alive | — |
| 1 | **H5** Delayed request close due to response handling: axios consumes or settles the response (stream piping, decompression, promise resolution) in a way that delays req 'close' well past the point where the socket is released to the pool. Many listeners therefore coexist on one socket. | 0 | alive | — |
| 2 | **H2** True leak: on some path (for example a reused socket, an aborted request, or a request whose 'close' never fires) the listener added by #10576 is never removed, so the count only grows for the lifetime of a pooled socket. | 2 | alive | E6 |
| 3 | **H3** Different source: the 11 'error' listeners on the TLSSocket come from something other than the #10576 handler (another change shipped in 1.15.1, application code, or Node/agent internals). The #10576 commit is only coincidentally in the same release. | 18 | refuted | E2, E3, E4 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | CA |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Production service logs 'MaxListenersExceededWarning: Possible EventEmitter memory leak detected. 11 error listeners added to [TLSSocket]. MaxListeners is 10.' under bursts of concurrent HTTPS requests on a pooled keep-alive agent. _(https://github.com/axios/axios/issues/10780 (issue body, 'Bug description'))_ | 4 | C | C | C | N | C | N |
| **E2** Reporter states the warning appears after upgrading from v1.13.6 to v1.15.1; versions 1.13.6 through 1.15.0 are reported as not warning. _(https://github.com/axios/axios/issues/10780 (issue body, 'Environment'))_ | 6 | C | C | I | N | C | N |
| **E3** Reporter's gh api compare output shows commit 8b68491 (#10576) is 'ahead' of v1.15.0 and 'behind' v1.15.1, so it is absent from 1.15.0 and present in 1.15.1. This does not show that it is the only change between those tags. _(https://github.com/axios/axios/issues/10780 (issue body, 'Verification'))_ | 6 | C | C | I | N | C | N |
| **E4** Reporter's repro (https.Agent keepAlive:true, maxSockets:1, 15 concurrent client.get calls to one host) is reported to warn on axios 1.15.1 and not on 1.15.0. The thread gives no listener-count trace or independent confirmation. _(https://github.com/axios/axios/issues/10780 (issue body, 'Steps to reproduce'))_ | 6 | C | C | I | N | C | N |
| **E5** Reporter observed the warning on Node v24.x only and writes 'likely reproducible on any current LTS' without having tested other Node versions. _(https://github.com/axios/axios/issues/10780 (issue body, 'Environment'))_ | 1 | N | N | N | C | N | N |
| **E6** Reporter says raising maxSockets to the real concurrency peak limits how many pending requests race onto one socket, which mitigates the warning but does not fix the underlying race. No run is cited. _(https://github.com/axios/axios/issues/10780 (issue body, 'Workaround for affected users'))_ | 2 | C | I | N | N | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E2 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 6 |
| E4 | diagnostic | 1 | 6 |
| E6 | diagnostic | 1 | 2 |
| E1 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E6** the leader becomes: H1, H2, H4, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T4** PROPOSED: Run the unchanged repro with axios 1.15.1 on Node 20 and Node 22 as well as Node 24. Outcome of interest: the warning also appears on the older Node versions. | 9.0 | H1, H5, H2 | H4 |
| **T1** PROPOSED: In the repro on 1.15.1, after Promise.all resolves and a setImmediate tick, read socket.listenerCount('error') on the pooled socket. Outcome of interest: the count returns to its pre-request baseline. | 18.0 | H1, H5 | H2 |
| **T3** PROPOSED: Timestamp each request's response 'end', its req 'close', and the next request's 'socket' event on the same socket. Outcome of interest: req 'close' fires for every request but consistently after the next request's 'socket' event, with the gap growing under slower response consumers. | 13.5 | H1, H5 | H2 |
| **T2** PROPOSED: Wrap socket.on/removeListener in the repro to track listeners named handleRequestSocketError separately from other 'error' listeners. Outcome of interest: the peak count of that specific handler on one socket exceeds 10. | 4.5 | H1, H5, H2 | — |
| **T5** PROPOSED: Run the repro on 1.15.1 with only the #10576 socket-error hunk in the http adapter reverted (or patched to a no-op). Outcome of interest: the warning disappears. | 4.5 | H1, H5, H2 | — |

## Warnings

- CA (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E6 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
