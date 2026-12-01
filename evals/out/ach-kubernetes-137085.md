# ACH: kube-proxy iptables mode: 5-6x slower sync with the iptables-nft backend (kubernetes/kubernetes#137085)

**Question:** Why is kube-proxy iptables-mode rule sync (and iptables-save/restore) several times slower when the node uses the iptables-nft backend than when it uses iptables-legacy?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H3 (margin over the next: 4)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H3** Both userspace translation and the kernel nf_tables path contribute materially, with neither dominating. | 0 | alive | — |
| 1 | **H7** Something else not listed above. | 0 | catch-all | — |
| 2 | **H1** Userspace cost of the iptables-nft compatibility layer (translating xtables rules to nftables objects, netlink batching, and parsing dumps in iptables-nft-save/restore) is the main source of the slowdown. | 4 | alive | E4 |
| 2 | **H2** Kernel-side cost of nf_tables when handling iptables-compat rulesets (netlink dump, transaction commit, ruleset generation handling) is the main source of the slowdown, independent of userspace translation. | 4 | alive | E6 |
| 3 | **H6** Differences in hardware, instance type or workload between the compared nodes explain the slowdown. | 18 | contested | E3 |
| 4 | **H5** Something specific to the Bottlerocket aws-k8s-1.34 build (packaging, kernel config, other OS changes shipped with the variant) explains the slowdown rather than the iptables-nft backend in general. | 22 | refuted | E3, E5 |
| 5 | **H4** A kernel version change (6.1 to 6.12, or other kernels) explains the slowdown rather than the backend switch itself. | 32 | refuted | E3, E2, E5 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 | H7 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** On the same EKS cluster, same kube-proxy version (v1.34.3-eksbuild.2) and same workload (877 services, 2057 endpoints), rule sync latency was 32-52ms on aws-k8s-1.32 (iptables 1.8.11 legacy), 24-34ms on aws-k8s-1.33 (legacy) and 172-248ms on aws-k8s-1.34 (iptables 1.8.11 nf_tables). iptables-save took 21ms on 1.32 and 61ms on 1.34. Instance types are not stated. _(https://github.com/kubernetes/kubernetes/issues/137085)_ | 6 | C | C | C | N | C | N | N |
| **E2** Kernels reported: aws-k8s-1.34 is 6.12.63 (slow, nf_tables), aws-k8s-1.33 is 6.12.63 (fast, legacy), aws-k8s-1.32 is 6.1.159 (fast, legacy). The 1.33 and 1.34 nodes run the same kernel version but differ in latency and backend. _(https://github.com/kubernetes/kubernetes/issues/137085)_ | 6 | C | C | C | II | C | N | N |
| **E3** On a single GCP host (AMD EPYC 9B14, 60 CPUs, kernel 6.17.0-1012-gcp, iptables v1.8.10) with 300000 simple rules: legacy restore 0.474s real, legacy save 0.791s; nft restore 2.830s, nft save 5.121s. Same machine, same kernel and same iptables version for both backends. _(https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4305788932)_ | 9 | C | C | C | II | II | II | N |
| **E4** In the same benchmark, system time dominates the nft runs (restore: sys 2.115s of 2.830s real; save: sys 4.623s of 5.121s) but user time is also higher than legacy (restore 0.695s vs 0.321s; save 0.485s vs 0.108s). Legacy save was also sys-heavy (0.683s of 0.791s). _(https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4305788932)_ | 4 | I | C | C | N | N | N | N |
| **E5** A different reporter, on Ubuntu with iptables 1.8.10-3ubuntu2 and kernel 6.8.0-1040-gke, describes the same performance penalty as a clear regression (no numbers given). Together with E3 (kernel 6.17) and the issue (6.12), the slowdown is reported on several kernels, distributions and clouds. _(https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4304899563)_ | 2 | C | C | C | I | II | N | N |
| **E6** A maintainer states that the kube-proxy nftables backend (native nft, not the iptables-compat layer) solves the problem and was tested more exhaustively (gist linked, contents not shown in the thread). The maintainer also says the size of the iptables-nft vs legacy gap was unexpected. _(https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4306044470)_ | 4 | C | I | C | N | N | N | N |
| **E7** nft-save printed 'Warning: iptables-legacy tables present, use iptables-legacy-save to see them' during the benchmark, so legacy and nft tables coexisted on the host while the nft backend was measured. _(https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4305788932)_ | 2 | N | N | N | N | N | N | C |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 2 | 18 |
| E2 | diagnostic | 2 | 12 |
| E4 | diagnostic | 1 | 4 |
| E5 | diagnostic | 2 | 4 |
| E6 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E7 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E3** the leader becomes: H3, H6
- Without **E4** the leader becomes: H1, H3
- Without **E6** the leader becomes: H2, H3

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Translate the 300k-rule file with iptables-restore-translate and load it with native 'nft -f' on the same host as E3. Outcome tested: the native load is about as slow as iptables-nft-restore (about 2.8s real, about 2s sys). | 18.0 | H3, H2 | H1 |
| **T2** Run perf record -g (or perf trace) on iptables-nft-restore and iptables-nft-save with the 300k-rule file. Outcome tested: most sys time is inside kernel nf_tables commit/dump functions rather than in syscall volume driven by userspace. | 13.5 | H3, H2 | H1 |
| **T4** Run the E3 benchmark with the same iptables-nft binary on the same instance type under a 6.1 kernel and a 6.12 kernel. Outcome tested: the nft-vs-legacy ratio is about the same on both kernels. | 13.5 | H3, H1, H2 | H6 |
| **T5** Run the E3 benchmark, or compare kube-proxy sync latency, on a Bottlerocket aws-k8s-1.34 node and on a stock Ubuntu or Debian host of the same instance type, using the same iptables version. Outcome tested: the nft-vs-legacy ratio is similar on both, so the slowdown is not specific to the Bottlerocket build. | 9.0 | H3, H1, H2 | H6 |
| **T3** Run strace -f -c on iptables-nft-save and iptables-nft-restore versus the legacy tools. Outcome tested: nft issues far more netlink sendmsg/recvmsg round trips or small batches than legacy, and userspace time scales with that count. | 4.0 | H3, H1 | — |

## Warnings

- H6 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- H7 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E3, E4, E6 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
