# Performance regression on high-QPS short-handler workloads since 1.51.0

Source: https://github.com/tokio-rs/tokio/issues/8065 (opened 2026-04-18T00:26:47Z). Everything below is copied verbatim from the thread, up to 2026-04-20T16:39:09Z (exclusive).

## Issue body

## Summary

Since Tokio `1.51.0` ([#7431](https://github.com/tokio-rs/tokio/pull/7431), "runtime: steal tasks from the LIFO slot"), `schedule_local` on the multi-thread scheduler unconditionally calls `notify_parked_local()` whenever a parked worker exists, even when the task was just placed into the current worker's own empty LIFO slot. In `1.50.0` that case was a silent fast path: the worker kept the task and did not wake another worker.

On a high-QPS lookup service (microsecond handlers, no request-path I/O) this costs about +8.5% aggregate CPU going from `1.50.x` to `1.52.1` on an otherwise identical binary. `Builder::disable_lifo_slot()` does not appear to recover performance.  Currently, we suspect this is because #7431 removed the `should_notify` short-circuit from *both* arms of `schedule_local`.

## Environment

x86_64 Linux + Docker. Multi-thread runtime, 4 workers, `--cfg tokio_unstable` for `RuntimeMetrics`. Comparison is between two builds of the same service binary, one on `tokio = 1.50.x` (healthy), one on `tokio = 1.52.1` (regressed). New build call `.disable_lifo_slot()` on the `Builder` (we tried without it as well, same regression - this was an attempt to alleviate the problem). Tokio runtime metrics refreshed in-process every 5s, scraped every 30s via prometheus. All numbers below are per-worker, same datacenter, steady-state.

## Root cause: `schedule_local`

`schedule_local` in `tokio/src/runtime/scheduler/multi_thread/worker.rs`: compare [1.50.0 L1301–L1325](https://github.com/tokio-rs/tokio/blob/tokio-1.50.0/tokio/src/runtime/scheduler/multi_thread/worker.rs#L1301-L1325) against [1.51.0 L1301–L1319](https://github.com/tokio-rs/tokio/blob/tokio-1.51.0/tokio/src/runtime/scheduler/multi_thread/worker.rs#L1301-L1319). The `should_notify` local is gone; the "empty LIFO slot - stay quiet" fast path is removed in both arms, and the final guard collapses from `should_notify && core.park.is_some()` to just `core.park.is_some()` (~always true on a busy runtime). The PR's stated goal (making the LIFO slot stealable via the new `AtomicNotified` cell) is fine on its own; the regression is suspected to be a side-effect of how the surrounding control flow was refactored.

## Why `disable_lifo_slot()` doesn't help

On a 1.51+ build with `disable_lifo_slot()`, `schedule_local` takes the `!core.lifo_enabled` branch and hits the same unconditional `notify_parked_local()` call. Our regressed build has it active and still shows the fingerprint below.

| Configuration                  | `schedule_local` notify behavior      |
| ------------------------------ | ------------------------------------- |
| 1.50 default                   | **suppress** when LIFO slot was empty |
| 1.51+ default                  | always notify (stealable-LIFO path)   |
| 1.52.1 + `disable_lifo_slot()` | always notify (`!lifo_enabled` arm)   |

## Evidence: `RuntimeMetrics` fingerprint

Per-worker averages, 1.52.1 vs 1.50.x:

| Metric                                  | 1.52.1  | 1.50.x | Ratio     | Role                                   |
| --------------------------------------- | ------- | ------ | --------- | -------------------------------------- |
| `worker_park_count` rate                | 1430 /s | 547 /s | **2.6×**  | primary fingerprint                    |
| `worker_noop_count / worker_park_count` | 0.47    | 0.12   | **4.0×**  | ~1/2 of unparks find no work, re-park    |
| `worker_steal_count` rate               | 312 /s  | 17 /s  | **18×**   | awoken workers go hunting              |
| `worker_total_busy_duration` rate       | 0.047   | 0.034  | **1.38×** | direct CPU overhead                    |
| `worker_local_schedule_count` rate      | 1087 /s | 1041/s | 1.04×     | **control**, workload equivalent      |
| `worker_overflow_count` rate            | 0       | 0      |,         | rules out overflow (PR #8029) as cause |

Other workload controls (`num_alive_tasks`, `io_driver_ready_count`) match within ±12% between cohorts. Per-inst

[... cut by evals/fetch.py ...]

## Comment 1 — 2026-04-18T02:23:03Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4272440063

I was able to generate a repro on my CPU (LLM assisted).
```sh
inxi -C
CPU:
  Info: 16-core model: AMD Ryzen 9 9950X3D bits: 64 type: MT MCP cache:
    L2: 16 MiB
  Speed (MHz): avg: 4292 min/max: N/A cores: 1: 4292 2: 4292 3: 4292
    4: 4292 5: 4292 6: 4292 7: 4292 8: 4292 9: 4292 10: 4292 11: 4292 12: 4292
    13: 4292 14: 4292 15: 4292 16: 4292 17: 4292 18: 4292 19: 4292 20: 4292
    21: 4292 22: 4292 23: 4292 24: 4292 25: 4292 26: 4292 27: 4292 28: 4292
    29: 4292 30: 4292 31: 4292 32: 4292
```

```md
=== tokio 1.50.0 ===
[1.50.0] workers=4 trials=5 measure=10s
    trial      park/s      noop/s     steal/s     local/s    remote/s  noop/park
        1      1265.5       629.4         0.0      1272.0         0.1      0.497
        2      1270.4       632.3         0.0      1276.0         0.1      0.498
        3      1273.0       633.8         0.0      1278.3         0.1      0.498
        4      1269.3       631.2         0.0      1276.1         0.1      0.497
        5      1270.8       632.2         0.0      1277.0         0.1      0.497
     mean      1269.8       631.8         0.0      1275.9         0.1      0.498
     sdev         2.7         1.6         0.0         2.4         0.0      0.000
    tasks_total = 33173

=== tokio 1.51.0 ===
[1.51.0] workers=4 trials=5 measure=10s
    trial      park/s      noop/s     steal/s     local/s    remote/s  noop/park
        1      1880.0      1249.5         2.2      1256.5         0.1      0.665
        2      1882.5      1250.6         2.7      1258.2         0.1      0.664
        3      1876.9      1245.9         4.0      1253.6         0.1      0.664
        4      1884.1      1251.4         3.2      1258.8         0.1      0.664
        5      1884.8      1252.6         2.4      1259.4         0.1      0.665
     mean      1881.6      1250.0         2.9      1257.3         0.1      0.664
     sdev         3.3         2.5         0.7         2.3         0.0      0.000
    tasks_total = 32691

=== tokio 1.52.1 ===
[1.52.1] workers=4 trials=5 measure=10s
    trial      park/s      noop/s     steal/s     local/s    remote/s  noop/park
        1      1880.2      1248.9         3.4      1255.6         0.1      0.664
        2      1876.0      1245.5         3.8      1253.2         0.1      0.664
        3      1874.0      1245.0         3.1      1251.6         0.1      0.664
        4      1878.8      1247.3         3.7      1255.2         0.1      0.664
        5      1877.4      1247.0         3.4      1253.7         0.1      0.664
     mean      1877.3      1246.7         3.5      1253.9         0.1      0.664
     sdev         2.4         1.6         0.3         1.6         0.0      0.000
    tasks_total = 32607

```

```rust
//! Reproducer for Tokio PR #7431's `schedule_local` notify regression.
//!
//! Workload: a single producer task that spawns short CPU-bound tasks on the
//! current runtime at a steady rate. All spawns originate from inside the
//! runtime, so they hit `schedule_local` on the producer's worker.
//!
//! Observable: per-worker `RuntimeMetrics` counters over a measurement window.
//! The #7431 fingerprint is `park_count` and `noop_count` ~ 2-3x higher on
//! 1.51.0+ than on 1.50.0 at roughly-fixed `local_schedule_count`.

use std::env;
use std::hint::black_box;
use std::sync::Arc;
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{Duration, Instant};

use tokio::runtime::{Builder, RuntimeMetrics};

const WORKERS: usize = 4;
const TRIALS: usize = 5;
const WARMUP: Duration = Duration::from_secs(2);
const MEASURE: Duration = Duration::from_secs(10);
const SPAWN_PERIOD: Duration = Duration::from_micros(500); // ~2000 tasks/s
const TASK_WORK_ITERS: u64 = 3_000;

fn spin(iters: u64) -> u64 {
    let mut s: u64 = 0x9E37_79B9_7F4A_7C15;
    for i in 0..iters {
        s = s.wrapping_mul(1_103_515_245).wrapping_add(i);
    }
    s
}

async fn run_producer(duration: Duration, counter: Arc<AtomicU64>) {
    // Pace spawns with `tokio::time::sleep` rathe

[... cut by evals/fetch.py ...]

## Comment 2 — 2026-04-18T03:06:28Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4272514893

Thanks for the report, I think you're right that we are now notifying too eagerly. I'll take a look at fixing that.

## Comment 3 — 2026-04-18T03:31:10Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4272562127

I apologize for the earlier very verbose comment. I was able to trim it down to the below minimal repro.
Notice that Voluntary context switches doubles with 1.51

```rust
use std::hint::black_box;
use std::time::{Duration, Instant};

#[tokio::main(flavor = "multi_thread", worker_threads = 4)]
async fn main() {
    tokio::spawn(async {
        let deadline = Instant::now() + Duration::from_secs(10);
        while Instant::now() < deadline {
            tokio::spawn(async {
                let mut s: u64 = 0x9E37_79B9_7F4A_7C15;
                for i in 0..3_000u64 {
                    s = s.wrapping_mul(1_103_515_245).wrapping_add(i);
                }
                black_box(s);
            });
            tokio::time::sleep(Duration::from_micros(500)).await;
        }
    })
    .await
    .unwrap();
}
```

Running it with `time -v`
###  Tokio 1.50
```
        Command being timed: "./target/release/minimal"
        User time (seconds): 0.03
        System time (seconds): 0.04
        Percent of CPU this job got: 0%
        Elapsed (wall clock) time (h:mm:ss or m:ss): 0:10.00
        Average shared text size (kbytes): 0
        Average unshared data size (kbytes): 0
        Average stack size (kbytes): 0
        Average total size (kbytes): 0
        Maximum resident set size (kbytes): 2304
        Average resident set size (kbytes): 0
        Major (requiring I/O) page faults: 7
        Minor (reclaiming a frame) page faults: 161
        Voluntary context switches: 6465
        Involuntary context switches: 0
        Swaps: 0
        File system inputs: 1392
        File system outputs: 0
        Socket messages sent: 0
        Socket messages received: 0
        Signals delivered: 0
        Page size (bytes): 4096
        Exit status: 0
```

### Tokio 1.51 (Also reproducible on 1.52.1)
```
        Command being timed: "./target/release/minimal"
        User time (seconds): 0.04
        System time (seconds): 0.20
        Percent of CPU this job got: 2%
        Elapsed (wall clock) time (h:mm:ss or m:ss): 0:10.00
        Average shared text size (kbytes): 0
        Average unshared data size (kbytes): 0
        Average stack size (kbytes): 0
        Average total size (kbytes): 0
        Maximum resident set size (kbytes): 2816
        Average resident set size (kbytes): 0
        Major (requiring I/O) page faults: 12
        Minor (reclaiming a frame) page faults: 220
        Voluntary context switches: 12682
        Involuntary context switches: 0
        Swaps: 0
        File system inputs: 1400
        File system outputs: 0
        Socket messages sent: 0
        Socket messages received: 0
        Signals delivered: 0
        Page size (bytes): 4096
        Exit status: 0
```

## Comment 4 — 2026-04-18T17:49:34Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274252581

Okay, some unfortunate news. I tried out the simplest solution to this issue, just putting back the `should_notify` logic from before and skipping the `notify_local` call if we are pushing a task to an empty LIFO slot, in https://github.com/tokio-rs/tokio/pull/8069. Unfortunately, while that change returns us to a pre-1.51.0 number of voluntary context switches in the repro program from https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4272562127, I don't think it's correct, as we are no longer preventing a LIFO slot deadlock if there isn't another task rapidly waking itself up, as I described in https://github.com/tokio-rs/tokio/pull/8069#issuecomment-4274213472 and verified in https://github.com/tokio-rs/tokio/pull/8069#issuecomment-4274244723. I think there may be a solution to reducing the number of wakeups while still preventing the deadlock if we checked whether there were _any_ unparked workers before deciding to notify if we have pushed to an empty LIFO slot, but I'll have to think about that some more. 

@Darksonn, any thoughts?

## Comment 5 — 2026-04-18T18:07:46Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274283436

I _may_ have found a solution that prevents deadlocks while reducing spurious notifications, but will have to do some more testing to verify that it actually helps...

## Comment 6 — 2026-04-18T18:31:10Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274324025

> I _may_ have found a solution that prevents deadlocks while reducing spurious notifications, but will have to do some more testing to verify that it actually helps...

Hm, or maybe not that much. I tried a change to have `schedule_local` only notify in the LIFO slot case if *all* other workers are parked (which is sufficient to prevent deadlocks, but which I had hoped would result in fewer notifications), like this: 

```diff
diff --git a/tokio/src/runtime/scheduler/multi_thread/idle.rs b/tokio/src/runtime/scheduler/multi_thread/idle.rs
index 834bc2b6..77cfb157 100644
--- a/tokio/src/runtime/scheduler/multi_thread/idle.rs
+++ b/tokio/src/runtime/scheduler/multi_thread/idle.rs
@@ -150,6 +150,12 @@ impl Idle {
         lock.idle.sleepers.contains(&worker_id)
     }

+    /// Returns `true` if all other workers are currently parked.
+    pub(super) fn all_parked(&self) -> bool {
+        let state = State(self.state.fetch_add(0, SeqCst));
+        state.num_unparked() <= 1
+    }
+
     fn notify_should_wakeup(&self) -> bool {
         let state = State(self.state.fetch_add(0, SeqCst));
         state.num_searching() == 0 && state.num_unparked() < self.num_workers
diff --git a/tokio/src/runtime/scheduler/multi_thread/worker.rs b/tokio/src/runtime/scheduler/multi_thread/worker.rs
index ab3b38c3..29a4a234 100644
--- a/tokio/src/runtime/scheduler/multi_thread/worker.rs
+++ b/tokio/src/runtime/scheduler/multi_thread/worker.rs
@@ -1349,9 +1349,10 @@ impl Handle {
         // task must always be pushed to the back of the queue, enabling other
         // tasks to be executed. If **not** a yield, then there is more
         // flexibility and the task may go to the front of the queue.
-        if is_yield || !core.lifo_enabled {
+        let should_notify = if is_yield || !core.lifo_enabled {
             core.run_queue
                 .push_back_or_overflow(task, self, &mut core.stats);
+            true
         } else {
             // Push to the LIFO slot
             if let Some(prev) = core.run_queue.push_lifo(task) {
@@ -1359,13 +1360,16 @@ impl Handle {
                 // to be pushed to the back of the run queue.
                 core.run_queue
                     .push_back_or_overflow(prev, self, &mut core.stats);
+                true
+            } else {
+                self.shared.idle.all_parked()
             }
         };

         // Only notify if not currently parked. If `park` is `None`, then the
         // scheduling is from a resource driver. As notifications often come in
         // batches, the notification is delayed until the park is complete.
-        if core.park.is_some() {
+        if should_notify && core.park.is_some() {
             self.notify_parked_local();
         }
     }
```
This change _does_ still prevent the deadlock in the `rt_threaded::lifo_stealable` test, but unfortunately, the performance delta is not all that much better. Running the test from https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4272440063, I see this:

```console
eliza@hekate ~/Code/tokio-8065 $ inxi -C
CPU:
  Info: 24-core model: AMD Ryzen Threadripper 9960X s bits: 64 type: MT MCP cache: L2: 24 MiB
  Speed (MHz): avg: 2476 min/max: 400/5487 cores: 1: 2476 2: 2476 3: 2476 4: 2476 5: 2476
    6: 2476 7: 2476 8: 2476 9: 2476 10: 2476 11: 2476 12: 2476 13: 2476 14: 2476 15: 2476 16: 2476
    17: 2476 18: 2476 19: 2476 20: 2476 21: 2476 22: 2476 23: 2476 24: 2476 25: 2476 26: 2476
    27: 2476 28: 2476 29: 2476 30: 2476 31: 2476 32: 2476 33: 2476 34: 2476 35: 2476 36: 2476
    37: 2476 38: 2476 39: 2476 40: 2476 41: 2476 42: 2476 43: 2476 44: 2476 45: 2476 46: 2476
    47: 2476 48: 2476

eliza@hekate ~/Code/tokio-8065 $ cargo run --release --bin repro-measure -- 1.50.0
    Finished `release` profile [optimized] target(s) in 0.01s
     Running `target/release/repro-measure 1.50.0`
[1.50.0] workers=4 trials=5 measure=10s
    trial      park/s      noop/s     steal/s     local/s    remote/s  noop/park
        

[... cut by evals/fetch.py ...]

## Comment 7 — 2026-04-18T18:33:07Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274327399

It would be interesting to see if there's a performance improvement from these changes outside of a contrived benchmark, though.

## Comment 8 — 2026-04-18T20:40:49Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274527457

Yes I agree the repro was built as pathological exercise against the changed code. We're happy to try out a patched version from your branch (on Monday - business hours). The deadlock definitely makes this much less arguable, I will try to dig a bit more later today to get a better understanding of the code.

## Comment 9 — 2026-04-18T21:27:40Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274594209

I may have figured out a solution that both prevents the deadlock *and* avoids notifying every time we push a task to the LIFO slot, although it's kinda sketchy. Essentially, the idea is to track globally whether _any_ workers might have a task in their LIFO slot, and have pushing to the LIFO slot only notify another worker if the flag has just been set. If that flag is set, have parking workers do `park_timeout` rather than a normal `park` indefinitely, and when they wake up, check if there are any LIFO slots with tasks in them, unpark if so, and clear the flag if not. This way, we have a safety net against the scenario where a worker with a task in its LIFO slot is blocked indefinitely while every other worker has parked, but we don't notify a parked worker on _every_ push to a LIFO slot. If we're idle and no tasks have been pushed to LIFO slots since the last time we checked and cleared the bit, we allow workers to park indefinitely again, so the process still gives up the CPU when truly idle.

The results for this change (04353af3ea4e3820e204b9511cfd8c4822d74582) put no-op wakeups pretty close to where they were in 1.50.0:

```console
eliza@hekate ~/Code/tokio-8065 $ cargo build --release --bin repro-min && nix run nixpkgs#time -- -v target/release/repro-min
   Compiling tokio v1.52.1 (/home/eliza/Code/tokio/tokio)
   Compiling tokio-8065 v0.1.0 (/home/eliza/Code/tokio-8065)
    Finished `release` profile [optimized] target(s) in 2.93s
        Command being timed: "target/release/repro-min"
        User time (seconds): 0.01
        System time (seconds): 0.00
        Percent of CPU this job got: 0%
        Elapsed (wall clock) time (h:mm:ss or m:ss): 0:10.00
        Average shared text size (kbytes): 0
        Average unshared data size (kbytes): 0
        Average stack size (kbytes): 0
        Average total size (kbytes): 0
        Maximum resident set size (kbytes): 2008
        Average resident set size (kbytes): 0
        Major (requiring I/O) page faults: 0
        Minor (reclaiming a frame) page faults: 155
        Voluntary context switches: 6533
        Involuntary context switches: 4
        Swaps: 0
        File system inputs: 0
        File system outputs: 0
        Socket messages sent: 0
        Socket messages received: 0
        Signals delivered: 0
        Page size (bytes): 4096
        Exit status: 0

eliza@hekate ~/Code/tokio-8065 $ cargo run --release --bin repro-measure
   Compiling tokio-8065 v0.1.0 (/home/eliza/Code/tokio-8065)
    Finished `release` profile [optimized] target(s) in 0.32s
     Running `target/release/repro-measure`
[unlabeled] workers=4 trials=5 measure=10s
    trial      park/s      noop/s     steal/s     local/s    remote/s  noop/park
        1      1292.2       648.2         0.0      1287.9         0.1      0.502
        2      1288.0       645.6         0.0      1284.7         0.1      0.501
        3      1286.1       645.0         0.0      1282.0         0.1      0.502
        4      1284.3       643.3         0.0      1281.7         0.1      0.501
        5      1281.1       641.2         0.0      1279.6         0.1      0.501
     mean      1286.3       644.7         0.0      1283.2         0.1      0.501
     sdev         4.2         2.6         0.0         3.2         0.0      0.000
    tasks_total = 33370

eliza@hekate ~/Code/tokio-8065 $
```

But, this is pretty complex, so I think it will take some more testing before I'm confident that it's actually a good idea...and the branch will need some more tidying up to get it through CI. The idea seems promising though.

## Comment 10 — 2026-04-18T21:29:44Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274597244

(for those of you following along at home, here's my latest bad idea:

```patch
diff --git a/tokio/src/runtime/scheduler/multi_thread/idle.rs b/tokio/src/runtime/scheduler/multi_thread/idle.rs
index 834bc2b6..0000a541 100644
--- a/tokio/src/runtime/scheduler/multi_thread/idle.rs
+++ b/tokio/src/runtime/scheduler/multi_thread/idle.rs
@@ -23,8 +23,14 @@ pub(super) struct Synced {
     sleepers: Vec<usize>,
 }

-const UNPARK_SHIFT: usize = 16;
-const UNPARK_MASK: usize = !SEARCH_MASK;
+pub(super) struct TransitionToParked {
+    pub(super) is_last_searcher: bool,
+    pub(super) any_lifo: bool,
+}
+
+const UNPARK_SHIFT: usize = (usize::BITS as usize / 2) - 2;
+const ANY_LIFO: usize = 1 << (usize::BITS - 1);
+const UNPARK_MASK: usize = !(SEARCH_MASK | ANY_LIFO);
 const SEARCH_MASK: usize = (1 << UNPARK_SHIFT) - 1;

 #[derive(Copy, Clone)]
@@ -32,6 +38,10 @@ struct State(usize);

 impl Idle {
     pub(super) fn new(num_workers: usize) -> (Idle, Synced) {
+        assert!(
+            num_workers <= UNPARK_MASK,
+            "{num_workers} is too many workers (max is {UNPARK_MASK})"
+        );
         let init = State::new(num_workers);

         let idle = Idle {
@@ -88,7 +98,7 @@ impl Idle {
         shared: &Shared,
         worker: usize,
         is_searching: bool,
-    ) -> bool {
+    ) -> TransitionToParked {
         // Acquire the lock
         let mut lock = shared.synced.lock();

@@ -144,6 +154,19 @@ impl Idle {
         false
     }

+    pub(super) fn put_lifo(&self) -> bool {
+        State(self.state.fetch_or(ANY_LIFO, SeqCst)).any_lifo()
+    }
+
+    pub(super) fn clear_lifo(&self) {
+        self.state.fetch_and(!ANY_LIFO, SeqCst);
+    }
+
+    pub(super) fn should_attempt_lifo_steal(&self) -> bool {
+        let state = State(self.state.fetch_add(0, SeqCst));
+        state.any_lifo()
+    }
+
     /// Returns `true` if `worker_id` is contained in the sleep set.
     pub(super) fn is_parked(&self, shared: &Shared, worker_id: usize) -> bool {
         let lock = shared.synced.lock();
@@ -186,7 +209,7 @@ impl State {
     /// Track a sleeping worker
     ///
     /// Returns `true` if this is the final searching worker.
-    fn dec_num_unparked(cell: &AtomicUsize, is_searching: bool) -> bool {
+    fn dec_num_unparked(cell: &AtomicUsize, is_searching: bool) -> TransitionToParked {
         let mut dec = 1 << UNPARK_SHIFT;

         if is_searching {
@@ -194,7 +217,11 @@ impl State {
         }

         let prev = State(cell.fetch_sub(dec, SeqCst));
-        is_searching && prev.num_searching() == 1
+        let is_last_searcher = is_searching && prev.num_searching() == 1;
+        TransitionToParked {
+            is_last_searcher,
+            any_lifo: prev.any_lifo(),
+        }
     }

     /// Number of workers currently searching
@@ -206,6 +233,10 @@ impl State {
     fn num_unparked(self) -> usize {
         (self.0 & UNPARK_MASK) >> UNPARK_SHIFT
     }
+
+    fn any_lifo(self) -> bool {
+        self.0 & ANY_LIFO == ANY_LIFO
+    }
 }

 impl From<usize> for State {
@@ -238,3 +269,11 @@ fn test_state() {
     assert_eq!(10, state.num_unparked());
     assert_eq!(0, state.num_searching());
 }
+
+#[test]
+fn masks() {
+    println!("UNPARK_SHIFT = {UNPARK_SHIFT}");
+    println!("UNPARK_MASK  = {UNPARK_MASK:064b}");
+    println!("SEARCH_MASK  = {SEARCH_MASK:064b}");
+    println!("ANY_LIFO     = {ANY_LIFO:064b}");
+}
diff --git a/tokio/src/runtime/scheduler/multi_thread/queue.rs b/tokio/src/runtime/scheduler/multi_thread/queue.rs
index 7836183a..7964e2ee 100644
--- a/tokio/src/runtime/scheduler/multi_thread/queue.rs
+++ b/tokio/src/runtime/scheduler/multi_thread/queue.rs
@@ -440,6 +440,10 @@ impl<T> Steal<T> {
         self.len() == 0
     }

+    pub(crate) fn has_lifo(&self) -> bool {
+        self.0.lifo.is_some()
+    }
+
     /// Steals half the tasks from self and place them into `dst`.
     pub(crate) fn steal_into(
         &self,
diff --git a/tokio/src/runtime/scheduler/multi_thread/worker.rs b

[... cut by evals/fetch.py ...]

## Comment 11 — 2026-04-19T00:10:22Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4274824152

Unfortunately, I suspected and reproduced an interleaving that is undesirable with loom (based on my admittedly limited understanding of the code) with the patch above in https://github.com/tokio-rs/tokio/pull/8071

## Comment 12 — 2026-04-20T14:00:25Z — https://github.com/tokio-rs/tokio/issues/8065#issuecomment-4281417799

👋 Howdy, we've been investigating this same issue since last week and are happy to help verify any ideas against our test suite, which is currently showing a ~30% reduction in throughput following the LIFO stealing commit. We can also confirm the first set of changes in #8069 (naively reverting the notify change) does get us back to prior performance (correctness issues notwithstanding).

If you want to try to run our tests you may be able to get it to work off this PR, but it's a bit finnicky: https://github.com/DataDog/saluki/pull/1417
