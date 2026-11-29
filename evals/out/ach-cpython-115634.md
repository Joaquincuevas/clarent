# ACH: ProcessPoolExecutor hangs when max_tasks_per_child>1 and a worker restart is needed

**Question:** Why does ProcessPoolExecutor(1, max_tasks_per_child=2) hang on the third queued task instead of running it on a replacement worker, on Python 3.11/3.12 Linux?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H3 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H3** The manager thread deadlocks or loses a wakeup when handling the exiting worker's sentinel, so it stops processing the queue whether or not a replacement was started. | 0 | alive | — |
| 1 | **H6** Something else, not covered by H1-H5. | 0 | catch-all | — |
| 2 | **H1** After a worker exits at its task limit, the executor manager thread does not start a replacement (process-count or idle-worker accounting skips the respawn), so pending work items are never served. | 6 | refuted | E2 |
| 2 | **H2** A replacement worker is spawned, but it hangs or dies silently during spawn bootstrap (for example while re-importing the main module). The manager does not notice, so queued items are never consumed. | 6 | refuted | E2 |
| 3 | **H4** The hang is specific to the reporter's environment (WSL2, Ubuntu packaging, or a pre-release build) and is not a general CPython bug. | 21 | refuted | E7, E10, E11 |
| 4 | **H5** The hang is user error: the script lacks an `if __name__ == '__main__'` guard, which the spawn start method requires. | 36 | refuted | E8, E9 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter's script (1 worker, max_tasks_per_child=2, 10 submitted tasks) hangs on fresh Python 3.11 and 3.12 on Linux, including GitHub CI. Ctrl-C shows the main thread in Future.result() and then in shutdown() joining the manager thread. _(https://github.com/python/cpython/issues/115634)_ | 6 | C | C | C | N | N | N |
| **E2** Reporter says max_tasks_per_child=1 never hangs and uses a new process per task. Reporter also says there is no hang when max_tasks_per_child is high enough that no restart occurs, and that larger pools only help if no restart is required. _(https://github.com/python/cpython/issues/115634)_ | 6 | I | I | N | N | N | N |
| **E3** Reporter says interleaving submissions with result checks, and adding timeouts to result(), does not help. _(https://github.com/python/cpython/issues/115634)_ | 2 | N | N | C | N | N | N |
| **E4** On WSL2 with 3.12/3.11/main, the same script printed a traceback through popen_spawn_posix (spawn start method) ending in a RuntimeError about starting a process before bootstrapping finished, followed by BrokenProcessPool. It did not hang. _(https://github.com/python/cpython/issues/115634#issuecomment-1951425366)_ | 9 | N | C | N | N | CC | N |
| **E5** Reporter's output on a self-built 3.11.8 with `python -c` printed the same pid twice (139562) and then hung. This is consistent with the first worker running exactly 2 tasks and then nothing running. _(https://github.com/python/cpython/issues/115634#issuecomment-1951448221)_ | 9 | C | C | C | N | N | N |
| **E6** Reporter's colleague gets BrokenProcessPool, not a hang, on bare-metal Linux 3.11.7/3.11.8/3.12.2 and the Docker python 3.12.2 image. Another commenter could not reproduce the hang on WSL2 Ubuntu 20.04. _(https://github.com/python/cpython/issues/115634#issuecomment-1951448221)_ | 4 | N | N | N | N | C | N |
| **E7** In Docker (python:3.11.8, 3.12.2, 3.13.0a4), running broken.py as a script gives BrokenProcessPool. Running the same code via `python3 -c` prints '4' twice and then hangs until timeout kills it. Python 3.10 fails with a TypeError because the keyword argument does not exist there. _(https://github.com/python/cpython/issues/115634#issuecomment-1951465315)_ | 9 | C | C | C | I | C | N |
| **E8** With an `if __name__ == '__main__'` guard, hanging occurs for both script and inlined forms. A minimal variant using `exe.submit(print, i)` for 10 tasks also reproduces, and a second commenter confirmed it. _(https://github.com/python/cpython/issues/115634#issuecomment-1951472102)_ | 9 | C | C | C | N | II | N |
| **E9** Confirmation that with the `__name__` guard both the script and inline forms hang. _(https://github.com/python/cpython/issues/115634#issuecomment-1951473368)_ | 9 | C | C | C | N | II | N |
| **E10** The original WSL2 Ubuntu Python was 3.11.0rc1 (pre-release). The hang was still reproduced on release builds (3.11.8, 3.12.2) and on the 3.11.7/3.12.1 deadsnakes builds. _(https://github.com/python/cpython/issues/115634#issuecomment-1951448221)_ | 6 | N | N | N | I | N | N |
| **E11** Docker (via podman emulation) python:3.11.8 running the unguarded script gave BrokenProcessPool, so the unguarded-script failure mode occurs outside WSL2. _(https://github.com/python/cpython/issues/115634#issuecomment-1951452458)_ | 6 | N | N | N | I | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E8 | diagnostic | 2 | 18 |
| E9 | diagnostic | 2 | 18 |
| E7 | diagnostic | 1 | 9 |
| E10 | diagnostic | 1 | 6 |
| E11 | diagnostic | 1 | 6 |
| E2 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E3, E4, E5, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E2** the leader becomes: H1, H2, H3

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: Run the guarded repro with multiprocessing.log_to_stderr(logging.DEBUG), and when it hangs run `ps --ppid <main pid>`. Outcome rated: no live pool worker child exists after the first worker exits. | 18.0 | H1 | H2 |
| **T5** PROPOSED: At the hang, dump thread stacks with py-spy or faulthandler.dump_traceback_later. Outcome rated: the manager thread is idle in connection.wait with items still pending, not blocked on a lock. | 13.5 | H1, H2 | H3 |
| **T3** PROPOSED: Run the guarded repro with an explicit mp_context=multiprocessing.get_context('forkserver'). Outcome rated: it still hangs, so the problem is not specific to the spawn bootstrap path. | 9.0 | H3, H1 | H2 |
| **T4** PROPOSED: Run the guarded repro on native bare-metal Linux and on macOS (spawn default), outside WSL2 and Docker. Outcome rated: it still hangs. | 9.0 | H3, H1, H2 | H4, H5 |
| **T2** PROPOSED: Run the guarded repro with 2 and 3 submitted tasks (max_tasks_per_child=2, 1 worker). Outcome rated: 2 tasks complete, 3 tasks hang on the third result, so the first restart is the failure point. | 6.0 | H3, H1, H2 | H5 |

## Warnings

- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E2 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
