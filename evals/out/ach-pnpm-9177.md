# ACH: pnpm 10.5: global install ignores global-bin-dir set with plain `pnpm config set` (ERR_PNPM_NO_GLOBAL_BIN_DIR)

**Question:** Why does `pnpm install --global` fail with ERR_PNPM_NO_GLOBAL_BIN_DIR in pnpm 10.5.x when global-bin-dir was set via `pnpm config set` (without -g) while the working directory is /, even though it works in the home directory and worked in 10.4.1?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H4 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H4** The cause is not pnpm's own source diff between 10.4.1 and 10.5.0 but dependency or build drift (e.g. a transitive config/rc-parsing dependency resolved at a newer version), which would explain why a locally compiled 10.4.1 also fails. | 0 | alive | — |
| 1 | **H6** Something else not covered by H1-H5. | 0 | catch-all | — |
| 2 | **H1** A 10.5 change in config/.npmrc loading means a project-level .npmrc located in the filesystem root (cwd=/) is no longer read when resolving global-bin-dir. | 6 | contested | E7 |
| 2 | **H2** A 10.5 change means `pnpm install --global` only reads user/global config and no longer merges the cwd .npmrc, so the value written by `pnpm config set` (without -g) lands in a file that is not consulted. It only appears to work in $HOME because cwd .npmrc and ~/.npmrc are the same file there. | 6 | contested | E7 |
| 3 | **H5** The cause is the environment (node:latest image drift, Node version, PATH or filesystem layout in the container) rather than anything in pnpm. | 15 | refuted | E6, E1 |
| 4 | **H3** The commit b352d2a (the `cliParams.length === 0` check in main.ts, related to `link`) changed how `install --global` resolves the global bin dir. | 38 | refuted | E5, E6, E2, E7, E3, E4 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter: on node:latest (Debian 12, Node 23.8.0), pnpm 10.5.0 fails with ERR_PNPM_NO_GLOBAL_BIN_DIR after `pnpm config set global-bin-dir /usr/local/bin`; pnpm 10.4.1 completes the same steps successfully. _(https://github.com/pnpm/pnpm/issues/9177)_ | 6 | C | C | C | C | I | N |
| **E2** Maintainer reports that `pnpm -g config set global-bin-dir /usr/local/bin` (global flag) works. _(https://github.com/pnpm/pnpm/issues/9177#issuecomment-2684747739)_ | 6 | C | CC | I | N | N | N |
| **E3** A commenter removed line 100 of main.ts from commit b352d2a and the error was still not explained; they conclude this is probably not the cause. _(https://github.com/pnpm/pnpm/issues/9177#issuecomment-2684924046)_ | 4 | N | N | I | N | N | N |
| **E4** Maintainer states that the b352d2a change is only related to the `link` command and `install` should not be affected. _(https://github.com/pnpm/pnpm/issues/9177#issuecomment-2684952011)_ | 4 | N | N | I | N | N | N |
| **E5** On node:alpine with pnpm 10.5.1, running `cd && ... pnpm config set global-bin-dir /usr/local/bin && pnpm install --global gulp-cli` succeeds and /usr/local/bin/gulp exists. _(https://github.com/pnpm/pnpm/issues/9177#issuecomment-2685267335)_ | 9 | C | C | I | N | N | N |
| **E6** On node:alpine the same command chain fails with 10.5 when run in / (no `cd`) and works with `cd` (in /root); pnpm 10.4 works both with and without `cd`. _(https://github.com/pnpm/pnpm/issues/9177#issuecomment-2685337597)_ | 9 | CC | CC | I | N | I | N |
| **E7** A commenter reports that even a locally compiled v10.4.1 produces the same error (details of cwd and build not given). _(https://github.com/pnpm/pnpm/issues/9177#issuecomment-2685763021)_ | 6 | I | I | I | CC | C | C |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E5 | diagnostic | 1 | 9 |
| E6 | diagnostic | 1 | 9 |
| E1 | diagnostic | 1 | 6 |
| E2 | diagnostic | 1 | 6 |
| E7 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 4 |
| E4 | diagnostic | 1 | 4 |

## Sensitivity (what if this evidence is wrong?)

- Without **E7** the leader becomes: H1, H2, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: In a fresh container with 10.5.1, run `mkdir /tmp/x && cd /tmp/x && pnpm config set global-bin-dir /usr/local/bin && pnpm install -g gulp-cli`. Ratings assume the outcome 'fails' (cwd is neither / nor $HOME). H1 predicts it works, since only the filesystem root is special; H2 predicts it fails. | 18.0 | H2 | H1 |
| **T4** PROPOSED: Build v10.4.1 and v10.5.0 from source with `pnpm install --frozen-lockfile` and git-bisect the commits between them, running the failing sequence in / each time. Ratings assume the outcome 'bisect lands on a single source commit and the frozen-lockfile 10.4.1 build works in /'. | 18.0 | H1, H2 | H4 |
| **T2** PROPOSED: In / with 10.5.1, run `pnpm config set global-bin-dir /usr/local/bin`, then `cat /.npmrc` and `pnpm config get global-bin-dir`, then `pnpm install -g gulp-cli`. Ratings assume the outcome 'file contains the value, config get returns it, install still fails' (the value is written but not consulted by install -g). | 9.0 | H1, H2 | — |

## Warnings

- H1 passes the refutation threshold on a single item (E7), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E7 and its rating.
- H2 passes the refutation threshold on a single item (E7), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E7 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E7 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
