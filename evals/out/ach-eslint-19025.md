# ACH: ESLint 9.12.0 is 20-30% slower than 9.11.1 on a large project (eslint/eslint#19025)

**Question:** Why does linting a ~7M LOC, >30K-file project take 20-30% longer with ESLint 9.12.0 than with 9.11.1, when the time returns to normal with the unstable_config_lookup_from_file flag?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 2)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H6** Something else not listed above. | 0 | catch-all | — |
| 2 | **H1** The config lookup change in 9.12.0 (PR #18742, suspected by a participant) adds per-file overhead in the default lookup mode. This is most visible with many deeply nested files. | 4 | alive | E5 |
| 3 | **H2** A plugin (for example eslint-plugin-import or eslint-plugin-react) interacts badly with a 9.12.0 change, such as cwd, settings or caching behaviour, and slows rule execution in general. | 6 | contested | E2 |
| 4 | **H5** Environment or dependency drift between the compared runs (transitive dependencies, runner image, cache state) explains the slowdown. | 10 | refuted | E4, E7 |
| 5 | **H4** The difference is measurement noise or CI runner variance in the pipeline metrics, not a real regression. | 12 | refuted | E1, E4 |
| 6 | **H3** A core Linter or rule-runner regression in 9.12.0, unrelated to config lookup, slows rule execution. | 14 | refuted | E2, E4, E3 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says upgrading from 9.11.1 to 9.12.0 caused a 20-30% slowdown, about 5-6 minutes on a ~7M LOC project (Node 20.17.0, yarn 1.22.22, Ubuntu 22.04). _(https://github.com/eslint/eslint/issues/19025)_ | 6 | C | C | C | I | N | C |
| **E2** Reporter's preliminary rule-timing analysis found no specific rule responsible. All rules are on average slower. _(https://github.com/eslint/eslint/issues/19025)_ | 6 | N | I | I | N | C | C |
| **E3** A participant reports that on their own repository `npx eslint --flag unstable_config_lookup_from_file .` is relatively faster than the default on 9.12.0 (image only, no numbers in the text). _(https://github.com/eslint/eslint/issues/19025#issuecomment-2419898891)_ | 2 | C | N | I | N | N | C |
| **E4** Reporter says that at first glance, and then confirmed after continued monitoring, linting time with `unstable_config_lookup_from_file` is back to the 9.11.1 level. _(https://github.com/eslint/eslint/issues/19025#issuecomment-2422706135)_ | 6 | CC | N | I | I | I | C |
| **E5** A maintainer states that the unstable flag approach does more file system lookups than the stable approach, so they cannot explain why it would be faster. This is reasoning, not a measurement. _(https://github.com/eslint/eslint/issues/19025#issuecomment-2422740463)_ | 4 | I | N | N | N | N | C |
| **E6** Reporter says the project has >30K files with large nesting depth, and they could not reproduce the problem with simple setups. They guess a large number of deeply nested files is needed. _(https://github.com/eslint/eslint/issues/19025#issuecomment-2422872805)_ | 4 | C | N | N | N | N | C |
| **E7** Reporter says the same eslint-plugin-import version is specified in the lock file for both cases. _(https://github.com/eslint/eslint/issues/19025#issuecomment-2422872805)_ | 4 | N | N | N | N | I | N |
| **E8** The graphs come from collected GitHub job performance metrics from an internal pipeline monitoring system, not from a controlled benchmark. _(https://github.com/eslint/eslint/issues/19025#issuecomment-2429689826)_ | 2 | N | N | N | C | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E1 | diagnostic | 1 | 6 |
| E2 | diagnostic | 1 | 6 |
| E4 | diagnostic | 1 | 6 |
| E5 | diagnostic | 1 | 4 |
| E7 | diagnostic | 1 | 4 |
| E3 | diagnostic | 1 | 2 |
| E6 | supports-only | 0 | 0 |
| E8 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E6, E8. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E2** the leader becomes: H2
- Without **E4** the leader becomes: H1, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P2** Run 9.12.0 with an explicit config (`eslint -c eslint.config.js .`), which skips the config file lookup, and compare to default 9.12.0 and 9.11.1. Outcome predicted if lookup is the cause: the explicit-config run is as fast as 9.11.1. | 18.0 | H1 | H2 |
| **P1** Run 9.11.1 and 9.12.0 alternately at least 5 times each on the same machine and commit, with and without the flag, and compare the distributions. Outcome predicted if the slowdown is real and tied to config lookup: 9.12.0 default is consistently slower, and the flag removes the gap. | 13.5 | H1 | H2 |
| **P3** Profile 9.12.0 with `node --cpu-prof` and compare inclusive time in config-lookup and file-path code against rule execution and plugin code. Outcome predicted if lookup is the cause: extra time sits in lookup and stat calls, and rule time is unchanged. | 13.5 | H1 | H2 |
| **P5** Install ESLint at the commit that merged PR #18742 and at its parent, with the same lockfile and machine, and time both. Outcome predicted if that PR is the cause: the regression appears exactly at that commit. | 13.5 | H1 | H2 |
| **P4** Run with `TIMING=1` on both versions and compare per-rule times, then repeat with the plugin set reduced (for example without eslint-plugin-import). Outcome predicted if a plugin is the cause: the gap shrinks or disappears when that plugin is removed. | 9.0 | H2 | H1 |
| **P6** Synthesize a repo with >30K files nested 10+ directories deep and time 9.11.1 against 9.12.0, with and without the flag. Outcome predicted if lookup depth is the cause: the gap grows with nesting depth and file count, and is absent on a shallow repo. | 4.0 | H1 | — |

## Warnings

- H2 passes the refutation threshold on a single item (E2), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E2 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E2, E4 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
