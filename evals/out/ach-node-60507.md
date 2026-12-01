# ACH: readline async iterator throws ERR_USE_AFTER_CLOSE on inputs with more than 1025 lines since v24.2.0

**Question:** Why does `for await (const _ of readline.createInterface({ input }))` throw ERR_USE_AFTER_CLOSE on the last line when the input has more than 1025 lines, on Node v24.2.0 and later but not on v24.1.0 or v22?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** After PR #58283 the interface is marked closed when the input ends, while lines beyond the high-water mark are still queued in the async iterator. The iterator then drains the queue against a closed interface. | 0 | alive | — |
| 1 | **H2** PR #58283 made Interface.resume() throw ERR_USE_AFTER_CLOSE on a closed interface. The async iterator's next() still calls resume() unconditionally once the queue drains below the low-water mark, so the guard fires on the last item. | 0 | alive | — |
| 2 | **H5** The pause/resume backpressure logic of events.on (which backs the async iterator) misbehaves at its high-water mark of 1024 queued events, independently of readline's close handling. | 6 | contested | E6 |
| 2 | **H6** Something else, such as a Readable stream, process.nextTick or close-ordering change, not covered by H1 to H5. | 6 | catch-all | E6 |
| 3 | **H3** The failure comes from the input shape, not a readline change: a single large chunk from Readable.from is split into lines in one synchronous burst. Chunked input would not trigger it. | 12 | refuted | E3, E6 |
| 4 | **H4** The failure shares a root cause with #59431 (terminal handling or line-splitting in the terminal path), and the non-terminal case is a side effect of it. | 34 | refuted | E1, E4, E2, E6, E5 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** A minimal script with no terminal (Readable.from of one chunk with 1e4 'Line\n' lines, createInterface, for await) is reported to reproduce the problem. The benchmark variant throws ERR_USE_AFTER_CLOSE at Interface.resume. _(https://github.com/nodejs/node/issues/60507)_ | 9 | C | C | C | I | C | N |
| **E2** Any line count above 1025 (highWaterMark + 1) reproduces the error, according to the reporter. _(https://github.com/nodejs/node/issues/60507)_ | 6 | C | C | N | I | CC | N |
| **E3** v24.1.0 and v22 latest are fine. v24.2.0 is the first affected version, and v24 latest, v25 and main are affected. _(https://github.com/nodejs/node/issues/60507)_ | 6 | C | C | I | N | N | N |
| **E4** The stack trace shows the throw at Interface.resume (interface:579), called from Object.next in node:events (events:1074). _(https://github.com/nodejs/node/issues/60507)_ | 9 | C | CC | N | I | C | N |
| **E5** The reporter says #59431 may share a cause but involves a terminal, while this issue does not. The error differs between the two. _(https://github.com/nodejs/node/issues/60507)_ | 4 | N | N | N | I | N | N |
| **E6** A bisect points to commit 462c4b0c2459110326f8e20c908a8e1c62e69825, from PR #58283. _(https://github.com/nodejs/node/issues/60507#issuecomment-3477873801)_ | 6 | C | C | I | I | I | I |
| **E7** Iteration yields all lines except the last one, then throws on the last. _(https://github.com/nodejs/node/issues/60507#issuecomment-3477899945)_ | 6 | CC | C | N | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E1 | diagnostic | 1 | 9 |
| E4 | diagnostic | 1 | 9 |
| E2 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 6 |
| E6 | diagnostic | 1 | 6 |
| E5 | diagnostic | 1 | 4 |
| E7 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E6** the leader becomes: H1, H2, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T4** PROPOSED: locally patch Interface.resume to return early when closed, then run the repro. Outcome rated here: no error, but the last line is silently dropped, so the lost line points to close happening before the queue drained. | 13.5 | H1, H2 | H5 |
| **T3** PROPOSED: log rl.closed and the 'close' event timestamp against each iteration of the repro. Outcome rated here: 'close' fires and rl.closed is true while more than 1 line is still unconsumed. | 9.0 | H1, H2 | — |
| **T2** PROPOSED: drive events.on(emitter, 'x') over a plain EventEmitter that emits 2000 events and then a close signal, on v24.10, with no readline involved. Outcome rated here: it completes without error, so events.on is not at fault. | 13.5 | H1, H2 | H5 |
| **T5** PROPOSED: run the #59431 reproduction on a build with PR #58283 reverted and see whether it also changes. Outcome rated here: #59431 is unchanged, so the two issues have different causes. | 2.0 | H1, H2 | — |

## Warnings

- H5 passes the refutation threshold on a single item (E6), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E6 and its rating.
- Fragile conclusion: removing E6 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
