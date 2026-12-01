# ACH: tokio 1.51+ multi-thread scheduler: more parked-worker wakeups and CPU on short-handler workloads

**Question:** Why do park count, no-op wakeups and context switches rise on tokio 1.51.0+ compared with 1.50.x for workloads that spawn many microsecond tasks from inside the runtime?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 20)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** After #7431, schedule_local calls notify_parked_local() on every push, including a push into an empty LIFO slot (and in the !lifo_enabled arm). This causes spurious wakeups that find no work and re-park. | 4 | alive | E8 |
| 2 | **H6** Something else not listed here. | 9 | catch-all | E7 |
| 3 | **H4** The effect is only a microbenchmark artifact (timer-paced spawner with spin tasks) and does not translate into measurable cost in real services. | 24 | refuted | E1, E10 |
| 4 | **H2** The stealable-LIFO machinery itself (AtomicNotified cell, steal-from-LIFO path) adds the cost, independent of how often notify is called. Workers steal and contend on tasks that used to stay local. | 39 | refuted | E7, E9, E10, E2 |
| 5 | **H5** A different change between 1.50.0 and 1.51/1.52 (not the #7431 notify logic, e.g. overflow handling, timer or driver changes) is responsible. | 52 | refuted | E7, E9, E10, E3 |
| 6 | **H3** The reporter's regression comes from service-specific factors (workload mix, build or config, the metrics setup, Docker environment) rather than from a tokio change. | 61 | refuted | E5, E6, E10, E7, E4 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter's production cohorts, 1.52.1 vs 1.50.x, per worker: park rate 1430/s vs 547/s (2.6x), noop/park 0.47 vs 0.12, steal rate 312/s vs 17/s, busy duration 1.38x, with local_schedule_count nearly equal (1.04x). Reported as about +8.5% aggregate CPU. _(https://github.com/tokio-rs/tokio/issues/8065)_ | 6 | C | C | N | II | C | N |
| **E2** Reporter says the regression is the same with and without Builder::disable_lifo_slot() on 1.52.x. By their code reading, the !lifo_enabled arm also notifies unconditionally. _(https://github.com/tokio-rs/tokio/issues/8065)_ | 6 | C | I | N | N | C | N |
| **E3** worker_overflow_count rate is 0 on both 1.52.1 and 1.50.x, which the reporter takes to rule out overflow (PR #8029). _(https://github.com/tokio-rs/tokio/issues/8065)_ | 4 | N | N | N | N | I | N |
| **E4** Other workload controls (num_alive_tasks, io_driver_ready_count) match within +/-12% between the two cohorts. _(https://github.com/tokio-rs/tokio/issues/8065)_ | 4 | N | N | I | N | N | N |
| **E5** Standalone repro (4 workers, 5 trials of 10s): park/s 1269.8 (1.50.0) vs 1881.6 (1.51.0) vs 1877.3 (1.52.1); noop/park 0.498 vs 0.664 vs 0.664; steal/s 0.0 vs 2.9 vs 3.5; local/s about equal. _(https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4272440063)_ | 9 | C | C | II | C | C | N |
| **E6** Minimal repro run under `time -v`: voluntary context switches 6465 on 1.50 vs 12682 on 1.51 (also reproducible on 1.52.1). System time 0.04s vs 0.20s. _(https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4272562127)_ | 9 | C | C | II | C | C | N |
| **E7** PR #8069 (restoring the should_notify skip when pushing to an empty LIFO slot) returns the minimal repro to pre-1.51.0 voluntary context switch counts. However, it reintroduces a LIFO-slot deadlock when no other task keeps waking. _(https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274252581)_ | 9 | CC | II | I | N | II | I |
| **E8** A variant that notifies only if all other workers are parked (prevents the deadlock in rt_threaded::lifo_stealable) shows, per the commenter, a performance delta that is not all that much better. The numbers are cut off in the provided text. _(https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274324025)_ | 4 | I | N | N | N | N | N |
| **E9** A patch with a global ANY_LIFO flag plus park_timeout fallback (commit 04353af) on tokio 1.52.1 gives park/s 1286.3, noop/park 0.501, steal/s 0.0 and 6533 voluntary context switches. These are close to the 1.50.0 numbers. _(https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274594209)_ | 9 | C | I | N | N | II | N |
| **E10** A DataDog team reports about a 30% throughput reduction in their test suite following the LIFO-stealing commit. They confirm that the naive notify revert in #8069 restores prior performance. _(https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4281417799)_ | 6 | C | I | II | II | II | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E5 | diagnostic | 2 | 18 |
| E6 | diagnostic | 2 | 18 |
| E7 | diagnostic | 2 | 18 |
| E9 | diagnostic | 2 | 18 |
| E1 | diagnostic | 2 | 12 |
| E10 | diagnostic | 2 | 12 |
| E2 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 4 |
| E4 | diagnostic | 1 | 4 |
| E8 | diagnostic | 1 | 4 |

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P1** Run the minimal repro on 1.52.1 with Builder::disable_lifo_slot() and compare voluntary context switches with the default build and with 1.50. This checks whether the extra wakeups persist without the LIFO slot. | 6.0 | H1, H5 | H2 |
| **P2** Instrument notify_parked_local() calls and count how many resulting wakeups find no work, per schedule_local call, on 1.50.0 vs 1.52.1. Expect 1.52.1 to notify on nearly every push and 1.50.0 to almost never when the LIFO slot was empty. | 6.0 | H1 | H5 |
| **P3** Bisect tokio between 1.50.0 and 1.51.0 using the minimal repro (voluntary context switches) to locate the first commit that doubles them. Check whether it is the #7431 merge. | 6.0 | H1, H2 | H5 |
| **P4** Deploy the reporter's service on 1.52.1 plus a patch that skips notify on an empty-LIFO push (#8069 or the ANY_LIFO branch). Compare worker_park_count, noop/park, steal rate and CPU against the 1.50.x cohort. Expect steal rate to fall from about 312/s toward about 17/s if the notify path is the cause. | 6.0 | H1 | H4, H2, H5, H3 |
| **P5** Keep the 1.52.1 notify behaviour but disable only the LIFO-slot stealing path (for example, stop reading the AtomicNotified cell in the steal path). Measure steal/s and noop/park on the repro. | 6.0 | H2 | H1 |

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
