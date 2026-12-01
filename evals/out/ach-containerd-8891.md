# ACH: containerd >= 1.7.2: hcsshim::PrepareLayer failed (0x57) in nerdctl Windows CI

**Question:** Why does `hcsshim::PrepareLayer` fail with 'The parameter is incorrect (0x57)' for process-isolated containers in nerdctl's Windows CI (cirrus, windows-2019-core-for-containers) with containerd >= 1.7.2, when the same tests pass on a Windows Server 2022 machine with containerd 1.7.3?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H2 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H2** The failure depends on the Windows version: containerd >= 1.7.2 (hcsshim layer handling) behaves differently on Windows Server 2019 (ltsc2019) than on 2022, so it only fails on the ltsc2019 CI image. | 0 | alive | — |
| 1 | **H5** Something else (e.g. an interaction of the hcsshim version bundled in 1.7.2+, the test ordering or a combination of the above). | 0 | catch-all | — |
| 2 | **H4** The failure is specific to the CI environment (VM image state, leftover snapshots or containerd root, disk or configuration) and not to the containerd version or Windows version alone. | 6 | contested | E2 |
| 3 | **H1** A generic regression introduced in containerd 1.7.2 by PR #8616 (as suggested in the issue body) breaks Windows snapshot layer preparation. | 9 | contested | E3 |
| 3 | **H3** nerdctl's run_mount.go passes inconsistent paths to Mount() and the unmounter (m.Source vs. a subfolder of tempDir). This latent bug is exposed by a containerd change and leaves the layer in a bad state, so PrepareLayer fails. | 9 | contested | E3 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** nerdctl CI (Windows) fails with 'failed to prepare layer ...\snapshots\16 / \17: hcsshim::PrepareLayer failed in Win32: The parameter is incorrect. (0x57)' in TestInspectProcessContainerContainsLabel and TestListProcessContainer; the Hyper-V test is skipped. _(https://github.com/containerd/containerd/issues/8891)_ | 9 | C | C | C | C | N |
| **E2** The reporter states that containerd versions >= 1.7.2 fail and suspects PR #8616 (a suspicion, not a bisect result). By implication, earlier versions pass. _(https://github.com/containerd/containerd/issues/8891)_ | 6 | CC | C | C | I | N |
| **E3** On a Windows Server 2022 (ltsc2022) machine with containerd v1.7.3 and nerdctl v1.5.0, TestListProcessContainer, TestListProcessContainerWideMode and TestListProcessContainerWithLabels all PASS when run in isolation. _(https://github.com/containerd/containerd/issues/8891#issuecomment-1658327801)_ | 9 | I | CC | I | C | N |
| **E4** The Cirrus CI image is 'windows-2019-core-for-containers' (Windows Server 2019 core), a different Windows version from the ltsc2022 machine where the tests passed. _(https://github.com/containerd/containerd/issues/8891#issuecomment-1658478461)_ | 9 | C | CC | C | C | N |
| **E5** The failure happens consistently in CI, not as a flake. _(https://github.com/containerd/containerd/issues/8891#issuecomment-1658478461)_ | 4 | C | C | C | C | N |
| **E6** From reading the code (not running it), a commenter notes that in nerdctl's run_mount.go (lines 181-184) the unmounter receives m.Source while Mount() receives a subfolder of tempDir, though tempDir should be used in both. Not yet tested. _(https://github.com/containerd/containerd/issues/8891#issuecomment-1658713746)_ | 4 | N | N | C | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 1 | 9 |
| E2 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E4, E5, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E2** the leader becomes: H2, H4
- Without **E3** the leader becomes: H1, H2, H3

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: On a fresh, independent ltsc2019 host (not the Cirrus VM), run the same nerdctl tests with containerd v1.7.3. Prediction: they fail with 0x57 if the cause is the Windows version or containerd/nerdctl code; they pass if the cause is specific to the CI VM. | 18.0 | H2, H1, H3 | H4 |
| **T2** PROPOSED: On ltsc2019, run the same tests with containerd 1.7.1 vs 1.7.2 vs 1.7.3, and with 1.7.3 built with PR #8616 reverted. Prediction: only builds containing #8616 fail, and the revert makes the tests pass. | 13.5 | H2, H1 | H4 |
| **T3** PROPOSED: On ltsc2019 with containerd 1.7.3, run a plain process-isolated `nerdctl run` with no bind mounts or volumes (not touching run_mount.go). Prediction: it still fails with 0x57 if the cause is containerd or the OS; it passes only if the nerdctl mount/unmount path is the trigger. | 13.5 | H2, H4, H1 | H3 |
| **T5** PROPOSED: Re-run the CI job on a freshly provisioned VM from the same image with an empty C:\ProgramData\containerd\root before the first test. Prediction: it still fails if the cause is containerd/Windows version/nerdctl code; it passes if stale state or the environment is to blame. | 9.0 | H2, H1, H3 | H4 |
| **T4** PROPOSED: Enable containerd debug logging on the failing CI run and capture the arguments passed to hcsshim PrepareLayer (layer path and parent layer paths) for snapshot 16/17, checking whether those directories exist and are valid. Prediction: a bad or missing path points to the nerdctl mount/temp-dir handling. | 3.0 | H3 | — |

## Warnings

- H4 passes the refutation threshold on a single item (E2), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E2 and its rating.
- H1 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- H3 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- H5 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E2, E3 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
