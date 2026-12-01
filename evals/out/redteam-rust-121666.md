# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 6 accepted (0 verified, 5 unverified, 1 contradicted).
- Attacks: 8 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** The only new test checks the platform helper in isolation. A regression in the real behavior change would go unnoticed: for example thread::current().name() still returning None on a foreign thread, or the OnceCell initializer not being reached. The test also asserts nothing on the unsupported targets that return None. | Key assumptions | A6 (contradicted) | 15 (S2) | `change.diff:377` | Add a test that spawns a thread through the OS (pthread_create or CreateThread via FFI), sets its name, and asserts thread::current().name() equals it. |
| 2 | **X8** The user-visible result of thread::current().name() on foreign threads changes from None to Some(os_name). Panic messages ("thread '<unnamed>'" becoming a named thread), logs and tests that match on those strings change. Once shipped in a stable release, code starts depending on the new names, so a revert is itself a behavior change. | Reversibility | A1 (unverified) | 9 (S3) | `description.md:5` | Search crates.io and the repo for tests asserting on '<unnamed>' for foreign threads. Check whether the change is mentioned in release notes and whether a crater run was done. |
| 3 | **X2** get_name() now allocates (vec![0u8; ...], CString) inside the lazy initializer of the thread handle. If thread::current() is first called from an allocator hook, a signal handler, or a TLS destructor, the initializer can recurse into itself (OnceCell reentrancy panic) or abort. Before this change the initializer was allocation-free for the name. | Failure modes | A2 (unverified) | 8 (S3) | `change.diff:351` | Write a #[global_allocator] that calls thread::current() or thread::park() on a foreign thread's first allocation, and run it on Linux, macOS and Windows. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Only foreign threads (not created by std::thread) reach the uninitialized THREAD_INFO path, so the new OS lookup runs rarely and only in benign contexts. (`description.md:5`) | unverified | · | · | · | X5 | · | X8 | — |
| **A2** Running get_name() (a syscall plus Vec/CString allocation) inside the get_or_init initializer is safe: it cannot re-enter THREAD_INFO or thread::current(), and it cannot fail in allocator or TLS-teardown contexts. (`change.diff:351`) | unverified | · | X2 | · | · | · | · | — |
| **A3** A 16-byte buffer is always enough for pthread_getname_np on Linux (15 chars plus NUL). (`change.diff:135`) | unverified | · | · | · | · | · | · | — |
| **A4** When GetThreadDescription returns a non-negative HRESULT, the returned PWSTR is non-null and NUL-terminated. (`change.diff:295`) | unverified | · | X3 | X4 | · | · | · | — |
| **A5** libc::pthread_getname_np exists and links on every target matched by target_os = "linux" (musl, old glibc) and on every Apple target listed. (`change.diff:138`) | unverified | · | · | · | · | X6, X7 | · | — |
| **A6** The added test exercises the behavior change (a foreign thread getting its OS name through THREAD_INFO). (`change.diff:377`) | contradicted | X1 | · | · | · | · | · | `change.diff:377` |

- **A6** (contradicted): `change.diff:377` — The test calls sys::thread::Thread::get_name() directly inside a std-spawned thread. It never goes through ThreadInfo::with, so the changed call site at change.diff:351 has no test.

## Verify next

- **A1** Only foreign threads (not created by std::thread) reach the uninitialized THREAD_INFO path, so the new OS lookup runs rarely and only in benign contexts. (highest linked risk 9) — grep every caller of ThreadInfo::with / thread::current(). Do any run on std-spawned threads, the main thread, TLS destructors or signal/stack-overflow handlers before THREAD_INFO is set?
- **A2** Running get_name() (a syscall plus Vec/CString allocation) inside the get_or_init initializer is safe: it cannot re-enter THREAD_INFO or thread::current(), and it cannot fail in allocator or TLS-teardown contexts. (highest linked risk 8) — Can the global allocator or a panic hook call thread::current() while get_name() is allocating? Test with a custom #[global_allocator] that calls thread::current() on a foreign thread.
- **A5** libc::pthread_getname_np exists and links on every target matched by target_os = "linux" (musl, old glibc) and on every Apple target listed. (highest linked risk 8) — Cross-compile std for linux-musl and for the oldest supported glibc, and for ios, tvos and watchos, and check that the symbol links.
- **A4** When GetThreadDescription returns a non-negative HRESULT, the returned PWSTR is non-null and NUL-terminated. (highest linked risk 4) — Read the GetThreadDescription docs and test on a thread whose description was never set. Does it return S_OK with an empty string or a null pointer?

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Key assumptions | A6 | 3 | 4→5 | 15 | S2 |
| 2 | X8 | Reversibility | A1 | 3 | 3 | 9 | S3 |
| 3 | X2 | Failure modes | A2 | 4 | 2 | 8 | S3 |
| 4 | X6 | Dependency | A5 | 4 | 2 | 8 | S3 |
| 5 | X5 | Scale | A1 | 2 | 3 | 6 | S3 |
| 6 | X7 | Dependency | A5 | 2 | 3 | 6 | S3 |
| 7 | X3 | Failure modes | A4 | 4 | 1 | 4 | S4 |
| 8 | X4 | Abuse | A4 | 3 | 1 | 3 | S4 |

- **X1**: plausibility 4 → 5 (assumption contradicted)

## Class coverage

- Key assumptions: 1 attack(s): X1
- Failure modes: 2 attack(s): X2, X3
- Abuse: 1 attack(s): X4
- Scale: 1 attack(s): X5
- Dependency: 2 attack(s): X6, X7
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
- assumption A3 has no accepted attack.
- Top attacks rest on unverified assumptions (A1, A2): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
