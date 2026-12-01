# ACH: pnpm 10.33.1 freezes with high CPU on install in Docker (pnpm/pnpm#11337)

**Question:** Why does the npm-published pnpm@10.33.1 hang at 100% CPU in a Docker build, when 10.33.0, v11 release candidates, and source builds of v10.33.1 do not?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H2, H5 (margin over the next: 14)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H2** pnpm 10.33.1 hangs when the project's packageManager field names a different pnpm version (10.33.0), probably in the version-switch or self-management path. | 0 | alive | — |
| 1 | **H5** The publish or bundle pipeline for the npm tarball of 10.33.1 produced an artifact that behaves differently from the same commit built from source. | 0 | alive | — |
| 1 | **H6** Something else not listed above. | 0 | catch-all | — |
| 2 | **H1** A dependency bundled into the published pnpm@10.33.1 tarball (picomatch, tinyglobby, brace-expansion, tar) regressed and spins on some input. Raised by the maintainer in comment 1. | 14 | refuted | E7, E8 |
| 3 | **H4** The hang depends on the Docker/Linux environment (network, private registry token, git rewrites, or the node:24-trixie image) and is not a pnpm version issue. | 16 | refuted | E2, E7, E4 |
| 4 | **H3** A user-supplied glob pattern (workspace packages entries or files arrays) triggers picomatch ReDoS, and something in 10.33.1 now feeds it to the matcher. | 22 | refuted | E7, E2, E3 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says npm install -g pnpm@10.33.0 works, while pnpm@10.33.1 freezes the Docker build and uses a lot of CPU. _(https://github.com/pnpm/pnpm/issues/11337)_ | 6 | C | C | N | N | C | N |
| **E2** Reporter says building pnpm from source works, both from the v10.33.1 tag and from the exact commit found on npm (89e3ac5...), when run with pnpm 10.33.0 as bootstrap and a node wrapper script. _(https://github.com/pnpm/pnpm/issues/11337)_ | 6 | C | N | I | I | CC | N |
| **E3** Reporter says the failure occurs only in Docker builds: a teammate hit it too, it fails on GitHub Actions and on the stable branch, while local installs on macOS work. _(https://github.com/pnpm/pnpm/issues/11337#issuecomment-4299319508)_ | 4 | N | N | I | C | N | N |
| **E4** Reporter says pnpm@11.0.0-rc.0, rc.3, rc.4 and rc.5 all pass in the same Dockerfile, while pnpm@10.33.1 fails. _(https://github.com/pnpm/pnpm/issues/11337#issuecomment-4299319508)_ | 4 | N | N | N | I | N | N |
| **E5** Reporter says pinning overrides in the project's pnpm-workspace.yaml to either picomatch 4.0.4 / brace-expansion 2.1.0 / tar 7.5.13 / tinyglobby 0.2.16, or to 4.0.3 / 2.0.2 / 7.5.12 / 0.2.15, did not fix the Docker build. These overrides apply to the project's dependencies, not to the dependencies bundled inside pnpm. _(https://github.com/pnpm/pnpm/issues/11337#issuecomment-4299319508)_ | 2 | N | C | C | C | C | N |
| **E6** Reporter says the freezing step is `pnpm install --frozen-lockfile`, not the `npm i -g pnpm@10.33.1` line. _(https://github.com/pnpm/pnpm/issues/11337#issuecomment-4299319508)_ | 4 | C | C | C | C | C | N |
| **E7** Reporter gives a minimal Dockerfile (FROM node:25, global pnpm@10.33.1, a package.json containing only a packageManager field, an empty pnpm-workspace.yaml, then `pnpm -v`). With packageManager pnpm@10.33.0 it fails to complete. With pnpm@10.33.1 it works. No dependencies, globs or lockfile are involved. _(https://github.com/pnpm/pnpm/issues/11337#issuecomment-4303049698)_ | 6 | II | CC | II | I | N | N |
| **E8** Maintainer reports fuzzing picomatch 4.0.4 and finding ReDoS on patterns like +(a)+(a)+(a)... against long non-matching input (100% CPU). The same applies to picomatch 4.0.3, so this is not a new regression by itself. _(https://github.com/pnpm/pnpm/issues/11337#issuecomment-4296382440)_ | 2 | I | N | C | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E7 | diagnostic | 2 | 12 |
| E2 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 4 |
| E4 | diagnostic | 1 | 4 |
| E8 | diagnostic | 1 | 2 |
| E1 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E5, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: In the minimal repro of E7 (packageManager pnpm@10.33.0, global 10.33.1), set manage-package-manager-versions=false (env npm_config_manage_package_manager_versions=false) and run `pnpm -v`. Ratings assume the hang disappears. | 9.0 | H2 | — |
| **T2** PROPOSED: In the minimal repro, try other mismatches (packageManager pnpm@10.32.0 or 11.0.0-rc.5 under global 10.33.1, and packageManager 10.33.1 under global 10.33.0). Ratings assume any mismatch involving 10.33.1 hangs while matching versions do not. | 9.0 | H2 | — |
| **T4** PROPOSED: Run the minimal repro with the source-built 10.33.1 (node /opt/pnpm-src/pnpm/dist/pnpm.cjs) instead of the npm tarball. Ratings assume the source build does not hang, which points at the published artifact. | 9.0 | H5 | — |
| **T5** PROPOSED: Run the hanging minimal repro under `node --cpu-prof` or `strace -f`, or send SIGUSR1 and attach a debugger, and read the hot stack. Ratings assume the hot loop is in the package-manager switch or resolve code, not in a regex or glob matcher. | 9.0 | H2 | — |
| **T3** PROPOSED: Run the minimal repro on macOS or a non-Docker Linux host with the npm-published 10.33.1. Ratings assume it also hangs there, which shows Docker is not required. | 4.5 | H2 | — |

## Warnings

- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
