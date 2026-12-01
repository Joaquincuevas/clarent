# Red team: Red team

**Target (pr):** `description.md`, `change.diff`

## Summary

- Assumptions: 5 accepted (0 verified, 5 unverified, 0 contradicted).
- Attacks: 5 accepted, ranked by risk = impact × plausibility.
- Highest severity: S2.
- Risk is a prioritization score, **not a probability**.

## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **T1** The new fast path returns the raw ver.URLs[0] from the index. The function's own doc says a relative URL is resolved by prepending repoURL, which FindChartInRepoURL did. For repositories whose index.yaml uses relative chart URLs, `helm dependency update` now tries to download a relative path and fails (or hits the wrong location). Previously it worked. | Failure modes | A1 (unverified) | 16 (S2) | `change.diff:237` | Serve a repo with index.yaml `urls: [foo-1.0.0.tgz]` and run `helm dependency update` on this branch vs main. Add a test with a relative URL to TestFindChartURL. |
| 2 | **T2** The performance claim is not backed by any measurement, and the diff adds no tests for the new caching (loadedIndexFiles), the dedupe loop, or the urls bypass; the test edits only add the new parameter. A regression in these paths would pass CI and the speedup is unquantified. | Key assumptions | A2 (unverified) | 12 (S2) | `description.md:6` | Run the benchmark from A2 and look for tests that cover shared-repo dedupe and the cached-URL path. |
| 3 | **T4** The download-URL lookup used to depend on FindChartInRepoURL, which fetched and interpreted the index using the repo's cert, key and CA. Now the resolver and downloader are coupled through an implicit map contract, and the index is read from disk once and shared across repos keyed only by cache file path. If two repo entries share a cache file but differ in TLS or credential settings, the cached result is applied to both and the per-repo settings are no longer exercised for URL discovery. | Dependency | A3 (unverified) | 6 (S3) | `change.diff:233` | Inspect how CacheIndexFile names are derived from repoNames and whether differing credentials for the same URL are possible. Test with two entries of the same URL and different CA files. |

## Assumption matrix

| Assumption | Status | Key assumptions | Failure modes | Abuse | Scale | Dependency | Reversibility | Evidence |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| **A1** Every URL stored in ver.URLs[0] from the cached index is directly usable as the download URL (absolute), with no need for the relative-URL resolution that FindChartInRepoURL performed. (`change.diff:100`) | unverified | · | T1 | · | · | · | · | — |
| **A2** Skipping the index download and load yields a meaningful performance gain, and nothing else depended on the skipped work. (`description.md:6`) | unverified | T2 | · | · | · | · | · | — |
| **A3** Repositories that map to the same cached index file are interchangeable, so a single in-memory load is valid for all of them. (`change.diff:57`) | unverified | · | · | · | · | T4 | · | — |
| **A4** Exact string equality of repository URLs is a sufficient test for 'same repository'. (`change.diff:209`) | unverified | · | · | · | T5 | · | · | — |
| **A5** The lookup key repository+name+version is unambiguous and the version the resolver stores is the same string findChartURL later receives. (`change.diff:235`) | unverified | · | · | T3 | · | · | · | — |

## Verify next

- **A1** Every URL stored in ver.URLs[0] from the cached index is directly usable as the download URL (absolute), with no need for the relative-URL resolution that FindChartInRepoURL performed. (highest linked risk 16) — Read repo.FindChartInRepoURL / ChartRepository URL handling and run `helm dependency update` against a repo whose index.yaml has relative urls (e.g. `charts/foo-1.0.0.tgz`).
- **A2** Skipping the index download and load yields a meaningful performance gain, and nothing else depended on the skipped work. (highest linked risk 12) — Benchmark `helm dependency update` on a chart with many dependencies sharing one repository, before and after.
- **A3** Repositories that map to the same cached index file are interchangeable, so a single in-memory load is valid for all of them. (highest linked risk 6) — Check helmpath.CacheIndexFile(repoName) and how repoNames are derived, to see whether different repo URLs or credentials can map to one cache file.
- **A4** Exact string equality of repository URLs is a sufficient test for 'same repository'. (highest linked risk 6) — Run `helm dependency update` with deps using `https://x/charts` and `https://x/charts/` and count index downloads. Also check whether two entries with equal URLs but different credentials or CA settings can exist.
- **A5** The lookup key repository+name+version is unambiguous and the version the resolver stores is the same string findChartURL later receives. (highest linked risk 3) — Confirm that dep.Version in the lock equals ver.Version, which the resolver sets via v.Original(). Construct two dependencies whose concatenations collide.

## All accepted attacks

| # | ID | Class | Assumption | Impact | Plausibility | Risk | Sev. |
|--:|---|---|---|--:|--:|--:|---|
| 1 | T1 | Failure modes | A1 | 4 | 4 | 16 | S2 |
| 2 | T2 | Key assumptions | A2 | 3 | 4 | 12 | S2 |
| 3 | T4 | Dependency | A3 | 3 | 2 | 6 | S3 |
| 4 | T5 | Scale | A4 | 2 | 3 | 6 | S3 |
| 5 | T3 | Abuse | A5 | 3 | 1 | 3 | S4 |


## Class coverage

- Key assumptions: 1 attack(s): T2
- Failure modes: 1 attack(s): T1
- Abuse: 1 attack(s): T3
- Scale: 1 attack(s): T5
- Dependency: 1 attack(s): T4
- Reversibility: skipped — The change only modifies in-process control flow and internal or unexported function signatures. It writes no new persisted state and does not change the lock file format, so a plain git revert restores the previous behavior.

## Warnings

- Top attacks rest on unverified assumptions (A1, A2, A3): verify them first (see 'Verify next').

---
_Generated by Clarent · red team (UFMCS Red Team Handbook techniques; the six attack classes, rating scales and severity bands are Clarent's parametrization)._
