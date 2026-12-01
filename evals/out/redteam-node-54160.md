# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 6 accepted (0 verified, 6 unverified, 0 contradicted).
- Attacks: 6 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X1** fs.open, openSync and promises.open now reject any path ending in a separator, even with flags 'r'. On POSIX, opening a directory read-only (for example fs.openSync('/data/dir/', 'r') to fsync a directory or use it as a dirfd) succeeded before and now throws ERR_FS_EISDIR. Existing programs and libraries break on upgrade with no way to opt out. | Failure modes | A1 (unverified) | 16 (S2) | `change.diff:34` | Run fs.openSync('/tmp/', 'r') on the old and new builds. Grep ecosystem code for directory fsync patterns that use a trailing slash. |
| 2 | **X2** The check runs before any syscall, so the error code is EISDIR for every trailing-slash path. That includes nonexistent paths and paths that are files, where Linux reports ENOENT or ENOTDIR. Callers that branch on err.code (ENOENT for 'create if missing') now get a different error, and the claimed Linux parity is not what the OS gives. The tests only use existing regular files plus a suffix. | Failure modes | A5 (unverified) | 12 (S2) | `description.md:5` | On Linux, compare the error codes for readFileSync('nope/'), writeFileSync('nope/', 'x') and readFileSync('existingfile/') on the old and new builds. |
| 3 | **X3** The tests expect truncate and appendFile to fail with a trailing slash, but the diff never touches their validation. If they route through paths that were not patched (or only some of them do), the tests fail or inconsistencies stay hidden. Other path-taking APIs such as stat, unlink, rename, readdir and mkdir are deliberately not covered either, so 'consistent across platforms' only holds for a subset. | Key assumptions | A2 (unverified) | 9 (S3) | `change.diff:346` | Read how truncate and appendFile obtain their fd or path. Run test/sequential/test-fs-path-dir.js on both OS families. List fs functions that still accept 'file/' on Windows. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** A trailing slash or backslash always means the caller expects a file, so failing every open with it is correct, including opening an existing directory read-only. (`change.diff:34`) | unverified | · | X1 | · | · | · | · | — |
| **A2** Every entry point the tests expect to fail (appendFile, truncate, promises variants) reaches one of the patched validators, although the diff does not modify those functions. (`change.diff:346`) | unverified | X3 | · | · | · | · | · | — |
| **A3** ERR_FS_EISDIR is already imported in lib/internal/fs/utils.js and its constructor accepts this object (code, message, path, syscall, errno). (`change.diff:158`) | unverified | · | · | · | · | X4 | · | — |
| **A4** Checking only the last character is enough to make Windows and Linux consistent. Equivalent directory spellings such as 'dir/.' or 'dir\.' are not handled. (`change.diff:153`) | unverified | · | · | X5 | · | · | · | — |
| **A5** Throwing EISDIR for any trailing separator yields the same error as the OS on Linux, including for nonexistent paths and for writes that create files. (`description.md:5`) | unverified | · | X2 | · | · | · | · | — |
| **A6** Public behavior changes in fs.open, readFile, writeFile and copyFile need no documentation or release note. (`description.md:21`) | unverified | · | · | · | · | · | X6 | — |

## Verify next

- **A1** A trailing slash or backslash always means the caller expects a file, so failing every open with it is correct, including opening an existing directory read-only. (highest linked risk 16) — On Linux, run fs.openSync('/tmp/', 'r') before and after the patch. Grep callers that open directories by path (for example to fsync a directory).
- **A5** Throwing EISDIR for any trailing separator yields the same error as the OS on Linux, including for nonexistent paths and for writes that create files. (highest linked risk 12) — On Linux, compare fs.readFileSync('/tmp/nonexistent/') (the OS typically returns ENOENT) with the patched result. Do the same for writeFileSync('/tmp/newfile/', 'x') and for a directory that exists.
- **A2** Every entry point the tests expect to fail (appendFile, truncate, promises variants) reaches one of the patched validators, although the diff does not modify those functions. (highest linked risk 9) — Read lib/fs.js and lib/internal/fs/promises.js for truncate and appendFile and confirm they route through fs.open or fs.writeFile (patched call sites). Run the new test on Linux and Windows.
- **A3** ERR_FS_EISDIR is already imported in lib/internal/fs/utils.js and its constructor accepts this object (code, message, path, syscall, errno). (highest linked risk 9) — grep -n ERR_FS_EISDIR lib/internal/fs/utils.js lib/internal/errors.js and read the definition. Trigger it with fs.readFileSync('file/') and inspect err.errno, err.message and err.code.
- **A6** Public behavior changes in fs.open, readFile, writeFile and copyFile need no documentation or release note. (highest linked risk 9) — Check whether doc/api/fs.md and doc/api/errors.md were changed in the PR. Check the semver label and the notable-change label.
- **A4** Checking only the last character is enough to make Windows and Linux consistent. Equivalent directory spellings such as 'dir/.' or 'dir\.' are not handled. (highest linked risk 8) — On Linux and Windows run fs.readFileSync on 'dir/.', 'file/.' and 'file//', and compare the error codes with those for 'file/'.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | X1 | Failure modes | A1 | 4 | 4 | 16 | S2 |
| 2 | X2 | Failure modes | A5 | 3 | 4 | 12 | S2 |
| 3 | X3 | Key assumptions | A2 | 3 | 3 | 9 | S3 |
| 4 | X4 | Dependency | A3 | 3 | 3 | 9 | S3 |
| 5 | X6 | Reversibility | A6 | 3 | 3 | 9 | S3 |
| 6 | X5 | Abuse | A4 | 2 | 4 | 8 | S3 |


## Class coverage

- Key assumptions: 1 attack(s): X3
- Failure modes: 2 attack(s): X1, X2
- Abuse: 1 attack(s): X5
- Scale: skipped — The added work is one character comparison per call on an already-validated string, so it is O(1) and has no meaningful volume or load dimension.
- Dependency: 1 attack(s): X4
- Reversibility: 1 attack(s): X6

## Warnings

- attacks[0]: no id, numbered X1; give each attack an id so it can be referred to
- attacks[1]: no id, numbered X2; give each attack an id so it can be referred to
- attacks[2]: no id, numbered X3; give each attack an id so it can be referred to
- attacks[3]: no id, numbered X4; give each attack an id so it can be referred to
- attacks[4]: no id, numbered X5; give each attack an id so it can be referred to
- attacks[5]: no id, numbered X6; give each attack an id so it can be referred to
- Top attacks rest on unverified assumptions (A1, A2, A5): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
