# ACH: containerd #9719: TaskExit for an exec process is emitted after TaskExit for the init process

**Question:** Why does containerd's shim publish the exec process's TaskExit event after the init process's TaskExit, which makes dockerd drop the event and `docker exec` hang?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 4)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Early-exit handling in the runc-v2 shim reorders events. The exec exit is received before handleStarted runs, so it is parked with the subscribers and published only after the init exit has already been emitted. This came in with commit 5cd6210. | 0 | alive | — |
| 1 | **H5** Something else, such as an unrelated race in the shim, the task service or the event forwarder, or a combination of causes not listed here. | 0 | catch-all | — |
| 2 | **H3** The exec is killed as a side effect of init teardown (pid namespace teardown or the reaper, not the init process-group KillAll). The exec's exit is therefore always near-simultaneous with init's, and the ordering depends on who gets reaped first. | 4 | alive | E4 |
| 3 | **H4** The bug is on the docker side. dockerd (with --rm) removes the container after the init exit and does not tolerate a late exec exit, so it hangs the client. Runtime v2 makes no ordering guarantee, so this is not a containerd bug. | 9 | contested | E3 |
| 4 | **H2** The reaper or the kernel delivers the init exit to processExits before the exec exit, so the shim is just publishing in the order it received them. There is no shim-side reordering. | 27 | refuted | E5, E3, E6 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** The event stream shows /tasks/exit for init (pid 39954) at 08:36:37.151223 and /tasks/exit for the exec (pid 40004, status 137) at 08:36:37.151675. The exec exit is published after the init exit, although exec-started came earlier. The exited_at timestamps are 16µs apart. _(https://github.com/containerd/containerd/issues/9719)_ | 9 | C | C | C | N | N |
| **E2** dockerd logs 'failed to process event ... could not find container ... No such container' and 'exit event ... no such container' for the exec exit event (pid 40004, status 137). The container was already gone when the exec exit arrived. _(https://github.com/containerd/containerd/issues/9719)_ | 9 | C | C | N | C | N |
| **E3** A bisect by the commenter identified commit 5cd6210 as the cause. Before it, big locks around exec made things very slow whenever several execs started at once. _(https://github.com/containerd/containerd/issues/9719#issuecomment-1926882264)_ | 9 | CC | I | N | I | N |
| **E4** From reading the code, ip.KillAll in handleProcessExit kills only the init process group and leaves exec process trees untouched. The commenter argues that if it did kill the execs, init's TaskExit would always precede theirs, because handleProcessExit blocks the processExits goroutine. _(https://github.com/containerd/containerd/issues/9719#issuecomment-1928552186)_ | 4 | N | C | I | N | N |
| **E5** The commenter reports that processExits consistently receives the exec's exit before the init process's exit. _(https://github.com/containerd/containerd/issues/9719#issuecomment-1929404262)_ | 6 | CC | II | N | N | N |
| **E6** From reading the code, when the exec exit arrives before handleStarted has run, the exec is not in s.running. The exit is registered with the subscribers as an early exit and processed only when handleStarted is called, by which time the init exit has already been emitted. _(https://github.com/containerd/containerd/issues/9719#issuecomment-1929404262)_ | 6 | CC | I | N | N | N |
| **E7** A maintainer replicated the hang, using a lower sleep value d. The failure needs the exec to start at about the time init exits. _(https://github.com/containerd/containerd/issues/9719#issuecomment-1919050763)_ | 6 | C | C | C | C | N |
| **E8** The exec's exit event carries exit_status 137 (SIGKILL), but nobody in the thread has identified what kills the exec. The commenters call this a mystery. _(https://github.com/containerd/containerd/issues/9719#issuecomment-1929404262)_ | 4 | N | N | C | N | N |
| **E9** The reporter says runtime/v2/README.md makes no guarantees about the order of TaskExit for init versus execs. A maintainer says preserving causality would still be valuable to downstream users. _(https://github.com/containerd/containerd/issues/9719)_ | 2 | N | N | N | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E5 | diagnostic | 2 | 12 |
| E3 | diagnostic | 1 | 9 |
| E6 | diagnostic | 1 | 6 |
| E4 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E7 | supports-only | 0 | 0 |
| E8 | supports-only | 0 | 0 |
| E9 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E7, E8, E9. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E3** the leader becomes: H1, H4
- Without **E4** the leader becomes: H1, H3

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P2** Run the repro loop with a shim patched to hold back the init exit while the container has pending exec starts or early exits. Run it also against the pre-5cd6210 shim. | 13.5 | H1 | H3, H4 |
| **P1** Add timestamped logging in the shim's processExits, handleStarted and event-publish paths for the exec and init. Compare the order in which exits are received, when handleStarted runs, and when each event is published. | 9.0 | H1 | — |
| **P4** Keep the unpatched shim and the reordering, but patch dockerd's exit handler to tolerate or ignore exec exit events for already-removed containers. Then check whether `docker exec` still hangs. | 9.0 | H4 | — |
| **P5** Use an exec that exits naturally and quickly (for example `true`, with a long-lived init) and a variable delay before init exit. Record whether the exec exit is ever published after the init exit with no SIGKILL involved (exit_status 0). | 8.0 | H1 | H3 |
| **P3** Trace signal delivery with bpftrace or the audit subsystem (kill/tgkill/SIGKILL on the exec pid) during the repro, to identify what kills the exec and when relative to the init exit. | 6.0 | H3 | — |

## Warnings

- H4 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- H5 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E3, E4 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
