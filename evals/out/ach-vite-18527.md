# ACH: Vite 6.0.0-beta.7: intermittent 'spawn EBADF' when opening the browser after dependency re-optimization (vitejs/vite#18527)

**Question:** Why does every child_process exec/spawn call from the Vite dev server process fail with EBADF on macOS after chokidar v4 was adopted, in a large codebase that re-optimizes dependencies?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H3 (margin over the next: 12)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** chokidar v4 uses fs.watch on macOS instead of fsevents, creating ~17k concurrent watchers. This exhausts an OS or process-level resource other than the shell's soft fd limit, and that leaves the process unable to set up spawn stdio. | 0 | alive | — |
| 1 | **H3** A Node/libuv bug on macOS corrupts child-process spawning once fs.watch is in use, independent of the watcher count. | 0 | alive | — |
| 1 | **H6** Something else, for example an interaction between another dependency and the watchers, or a macOS kernel limit. | 0 | catch-all | — |
| 2 | **H5** A bug specific to the Node 20.17 runtime causes the failure, and newer Node versions are not affected. | 12 | contested | E7 |
| 3 | **H2** The per-process file descriptor soft limit (ulimit -n, 256 by default) is exhausted by the fs.watch handles, so spawn cannot allocate pipes and fails with EBADF. | 21 | refuted | E6, E9 |
| 4 | **H4** A Vite-specific bug (openBrowser code or the optimizer re-run) closes or corrupts file descriptors or child-process state in the Vite process. Chokidar is incidental. | 30 | refuted | E1, E8, E2, E4 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** The reporter instrumented exec: exec('ps cax') throws synchronously, its callback is never called, and the openBrowser spawn fallback throws EBADF too. _(https://github.com/vitejs/vite/issues/18527)_ | 9 | C | C | C | I | C | N |
| **E2** The reporter's git bisect, noted as unreliable because the bug is intermittent, points to the commit 'feat!: update to chokidar v4' (192d555). _(https://github.com/vitejs/vite/issues/18527)_ | 6 | C | C | C | I | N | N |
| **E3** The failure only appears on a large codebase. It is more likely with more optimizeDeps.include entries and only when yarn.lock changed and forced re-optimization. _(https://github.com/vitejs/vite/issues/18527)_ | 4 | C | C | N | C | N | N |
| **E4** server.watch.usePolling: true avoided the failure in a 6-attempt test (3 with it, 3 without). _(https://github.com/vitejs/vite/issues/18527#issuecomment-2448943951)_ | 6 | CC | C | C | I | N | N |
| **E5** A commenter states that chokidar v4 dropped fsevents on macOS and uses Node's fs.watch, while usePolling makes it use fs.watchFile. _(https://github.com/vitejs/vite/issues/18527#issuecomment-2448963633)_ | 4 | C | C | C | N | N | N |
| **E6** After raising ulimit -n from 256 to 65536 (checked in the shell), the issue persisted. _(https://github.com/vitejs/vite/issues/18527#issuecomment-2449844527)_ | 6 | C | II | C | N | N | C |
| **E7** Switching to Node v22 (the crash output shows v22.11.0) still produced spawn EBADF. _(https://github.com/vitejs/vite/issues/18527#issuecomment-2449844527)_ | 6 | N | N | C | N | II | N |
| **E8** An async spawn retried 10s after the first crash also failed with EBADF (errno -9), so the failure is persistent process state rather than a transient one. _(https://github.com/vitejs/vite/issues/18527#issuecomment-2449844527)_ | 9 | C | C | C | I | N | N |
| **E9** Wrapping fs.watch in createFsWatchInstance showed about 16723 concurrent watchers at crash time, rising slowly to 17268 and then stable. They were app TypeScript files and nothing in node_modules. _(https://github.com/vitejs/vite/issues/18527#issuecomment-2449844527)_ | 9 | CC | I | N | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E6 | diagnostic | 2 | 12 |
| E7 | diagnostic | 2 | 12 |
| E1 | diagnostic | 1 | 9 |
| E8 | diagnostic | 1 | 9 |
| E9 | diagnostic | 1 | 9 |
| E2 | diagnostic | 1 | 6 |
| E4 | diagnostic | 1 | 6 |
| E3 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E3, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E7** the leader becomes: H1, H3, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P2** PROPOSED: In the same standalone script, open only ~100 fs.watch handles, then spawn. Rated for the outcome 'spawn fails with EBADF even with few watchers'. | 18.0 | H3 | H1 |
| **P3** PROPOSED: In the real project, cut the watcher count well below 5k with server.watch.ignored on the large directories and re-run with a changed lockfile several times. Rated for the outcome 'crash disappears'. | 9.0 | H1 | H3 |
| **P1** PROPOSED: In a standalone Node script with no Vite and ulimit -n 65536, open ~17k fs.watch handles on a file tree, then call spawn('true'). Rated for the outcome 'spawn fails with EBADF'. | 4.5 | H1, H3 | — |
| **P4** PROPOSED: At crash time run lsof -p <vite pid> | wc -l and sysctl kern.maxfiles kern.maxfilesperproc, and check launchctl limit maxfiles. Rated for the outcome 'open fd count is far below all limits'. | 4.5 | H1, H3 | — |
| **P5** PROPOSED: Add a probe spawn('true') right after watcher setup but before the optimizer re-run, and another after the re-run, to find the phase where spawn starts failing. Rated for the outcome 'spawn already fails before re-optimization'. | 3.0 | H1, H3 | — |

## Warnings

- H5 passes the refutation threshold on a single item (E7), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E7 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E7 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
