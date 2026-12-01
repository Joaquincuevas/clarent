# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 7 accepted (0 verified, 5 unverified, 2 contradicted).
- Attacks: 8 accepted, ranked by risk = impact × plausibility.
- Highest severity: S1.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** The spawner no longer decrements the idle count when it notifies. A burst of N spawns with one idle worker sees idle > 0 every time, so none of them spawns a thread. All N tasks queue behind a single worker even though num_threads is below thread_cap. Latency for blocking tasks rises and the pool under-provisions, which the old exact counter prevented. | Key assumptions | A1 (contradicted) | 20 (S1) | `change.diff:138` | Test: new runtime, one idle blocking worker, spawn 8 tasks that each sleep 100ms from one thread, and assert num_blocking_threads grows towards 8. |
| 2 | **X2** Lost task on the keep-alive timeout. A worker still counted idle times out with the counter at 0 and exits with WaitResult::Timeout, without re-checking the shards. A concurrent spawn_task has pushed to a shard but not yet called notify_one, having seen idle > 0. If that was the last worker, the task sits in the queue with no thread and no spawn, and its JoinHandle hangs until a later spawn happens to create a thread. | Failure modes | A4 (unverified) | 15 (S2) | `change.diff:583` | Stress test with keep_alive near 0 and a single worker, repeated spawn_blocking with awaits, looking for hangs. Add a loom model with more than one shard. |
| 3 | **X8** The change removes the exact idle accounting and the underflow assert ('num_idle_threads underflowed on thread exit'), and changes what the blocking-pool metrics mean. There is no flag or tunable (shard count is const), and the change was already merged. A rollback means a revert of the whole queue and thread-management rewrite, and any user relying on the new behavior (queue order, metric values) is affected. Without the assert, accounting drift is silent, so a problem may only surface in production metrics. | Reversibility | A1 (contradicted) | 15 (S2) | `change.diff:344` | Compare num_idle_blocking_threads and blocking_queue_depth metrics before and after on a workload; confirm a clean revert of this PR passes the old tests. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** num_idle_threads() is an accurate count of workers that can still take a new task, so 'idle > 0' means a notify will be consumed by a free worker. (`change.diff:138`) | contradicted | X1 | · | · | · | · | X8 | `change.diff:222`; `change.diff:291` |
| **A2** The implementation adapts the number of shards to concurrency, as the description claims. (`description.md:7`) | contradicted | · | · | · | X6 | · | · | `change.diff:395`; `change.diff:502` |
| **A3** A task pushed after the lock-free shutdown check will still be run or cancelled by someone, since workers may already have drained and exited. (`change.diff:123`) | unverified | · | X3 | · | · | · | · | — |
| **A4** A worker that times out and exits cannot strand a task, because the spawner only notifies when idle > 0 and a worker is waiting. (`change.diff:583`) | unverified | · | X2 | · | · | · | · | — |
| **A5** The notification counter stays small and meaningful, because each notify corresponds to a worker wakeup. (`change.diff:470`) | unverified | · | · | X4 | · | · | · | — |
| **A6** The benchmark (spawn-only, 100 batches of 16 tasks) represents real blocking-pool workloads, so the improvement generalizes and the 1-thread regression is harmless. (`description.md:9`) | unverified | · | · | · | X5 | · | · | — |
| **A7** thread_rng_n is safe to call from any thread that calls spawn_blocking, including threads outside a runtime or in TLS teardown. (`change.diff:490`) | unverified | · | · | · | · | X7 | · | — |

- **A1** (contradicted): `change.diff:222` — The spawner-side dec_num_idle_threads() when notifying is removed. `change.diff:291` — The idle count is now decremented only by the worker after it wakes and receives a task, so several back-to-back spawns all see idle > 0 and only call notify_one, with no new thread spawned.
- **A2** (contradicted): `change.diff:395` — NUM_SHARDS is a compile-time constant 16 for non-loom builds. `change.diff:502` — push always uses NUM_SHARDS; nothing adapts to thread count.

## Verify next

- **A4** A worker that times out and exits cannot strand a task, because the spawner only notifies when idle > 0 and a worker is waiting. (highest linked risk 15) — Stress test with a tiny keep_alive and a single worker: push task and notify just as the worker times out, then check the task runs.
- **A3** A task pushed after the lock-free shutdown check will still be run or cancelled by someone, since workers may already have drained and exited. (highest linked risk 12) — Loom or stress test: call spawn_blocking(mandatory) concurrently with BlockingPool::shutdown while idle > 0 or at thread_cap, then assert every task ran or was cancelled.
- **A6** The benchmark (spawn-only, 100 batches of 16 tasks) represents real blocking-pool workloads, so the improvement generalizes and the 1-thread regression is harmless. (highest linked risk 12) — Benchmark with workers that actually execute and finish tasks (fs, mixed durations), idle-heavy pools, and single-threaded spawners; compare p99 latency and CPU use.
- **A5** The notification counter stays small and meaningful, because each notify corresponds to a worker wakeup. (highest linked risk 9) — Run the pool at thread_cap with all workers busy in a loop of spawn_blocking and read condvar_mutex after N spawns; BUSY workers pop via pop() without touching the counter.
- **A7** thread_rng_n is safe to call from any thread that calls spawn_blocking, including threads outside a runtime or in TLS teardown. (highest linked risk 6) — Call spawn_blocking from a TLS destructor and from a non-runtime thread, and check whether CONTEXT.with panics.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A1 | 4 | 4→5 | 20 | S1 |
| 2 | X2 | Failure modes | A4 | 5 | 3 | 15 | S2 |
| 3 | X8 | Reversibility | A1 | 3 | 3→5 | 15 | S2 |
| 4 | X3 | Failure modes | A3 | 4 | 3 | 12 | S2 |
| 5 | X5 | Scale | A6 | 3 | 4 | 12 | S2 |
| 6 | X6 | Scale | A2 | 2 | 5 | 10 | S3 |
| 7 | X4 | Abuse | A5 | 3 | 3 | 9 | S3 |
| 8 | X7 | Dependency | A7 | 3 | 2 | 6 | S3 |

- **X1**: plausibility 4 → 5 (assumption contradicted)
- **X8**: plausibility 3 → 5 (assumption contradicted)

## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 2 attack(s): X2, X3
- Abuse: 1 attack(s): X4
- Scale: 2 attack(s): X5, X6
- Dependency: 1 attack(s): X7
- Reversibility: 1 attack(s): X8

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- attacks[6]: no id, numbered X7; give each attack an id so it can be referred to
- attacks[7]: no id, numbered X8; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A4): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
