# ACH: scipy.stats.multivariate_normal.cdf is ~180x slower and less precise since SciPy 1.16.0

**Question:** Why does multivariate_normal.cdf on 1000 bivariate points take ~270 ms in SciPy 1.16.0/1.16.1 versus 1.63 ms in 1.15.3, with worse numerical precision?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H4, H5 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** The old code had a dedicated bivariate (2-D) fast path that the 1.16 rewrite dropped, so 2-D inputs now go through the generic multi-dimensional integrator. Predicts the regression is largest at d=2 and much smaller at d>=3. | 0 | alive | — |
| 1 | **H2** The generic replacement integrator introduced in gh-22298 is slow in every dimension (pure Python/NumPy overhead, not compiled). Predicts 1.16.x is also much slower than 1.15.3 at d=3, 5, etc., and profiling shows time in Python-level code. | 0 | alive | — |
| 1 | **H4** The new implementation integrates each of the 1000 query points separately, with per-point Python and validation overhead, where the old code was vectorized. Predicts runtime scales linearly with the number of points and the per-call overhead for a single point is large. | 0 | alive | — |
| 1 | **H5** The loss of precision is a separate effect: the new method is a randomized QMC estimate with looser default error control, while the old method gave a (near-)deterministic or analytic result. Predicts the error against the analytic reference is larger and varies from run to run. | 0 | alive | — |
| 1 | **H7** Something else not listed here explains the regression. | 0 | catch-all | — |
| 2 | **H3** Default accuracy or sample-count parameters (abseps, releps, maxpts, QMC points) changed so the integrator draws far more samples per point. Predicts that loosening the tolerances restores the speed. | 6 | contested | E2 |
| 3 | **H6** The slowdown is specific to a build, platform or BLAS/LAPACK setup. Predicts it is not reproducible on all platforms. | 14 | refuted | E3, E6 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 | H7 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter timed model(rng.normal(size=(2, 1000)), 0, 0, 1, 1, 0) (bivariate normal cdf at 1000 points): v1.15.3 1.63 ms, v1.16.0 286 ms, v1.16.1 265 ms. _(https://github.com/scipy/scipy/issues/23469)_ | 9 | C | C | C | C | N | N | N |
| **E2** Reporter states numerical precision is also worse since 1.16.0, and iminuit unit tests that passed for years now fail. _(https://github.com/scipy/scipy/issues/23469)_ | 6 | C | C | I | N | CC | N | N |
| **E3** Reporter states the regression was tested on MacOS and Linux. _(https://github.com/scipy/scipy/issues/23469)_ | 4 | N | N | N | N | N | II | N |
| **E4** The benchmark uses a 2-D distribution with rho=0 (diagonal covariance) and 1000 query points via frozen multivariate_normal(...).cdf(xy.T). _(https://github.com/scipy/scipy/issues/23469)_ | 6 | C | C | N | C | N | N | N |
| **E5** Timings are essentially unchanged between 1.16.0 (286 ms) and 1.16.1 (265 ms), so the cause arrived with the 1.16.0 change and was not fixed by 1.16.1. _(https://github.com/scipy/scipy/issues/23469)_ | 6 | C | C | C | C | N | N | N |
| **E6** A commenter quotes from gh-22298 that the replacement code is 'obscenely slow' and probably needs cythonizing or pythranizing (see gh-17410), i.e. the slowness was known when the replacement was merged. _(https://github.com/scipy/scipy/issues/23469#issuecomment-3192682577)_ | 6 | N | CC | N | C | N | I | N |
| **E7** A commenter says the slowdown has to do with the bivariate special case in the old code and the lack of one now. _(https://github.com/scipy/scipy/issues/23469#issuecomment-3192856601)_ | 6 | CC | C | N | N | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 2 | 8 |
| E2 | diagnostic | 1 | 6 |
| E6 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E5 | supports-only | 0 | 0 |
| E7 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E4, E5, E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E2** the leader becomes: H1, H2, H3, H4, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Time cdf for 1000 points at d=3 and d=5 (rho=0) on 1.15.3 and 1.16.1. Outcome A: the 1.16.1/1.15.3 ratio is much smaller than 180x at d>=3 (the old code was also slow outside d=2). Ratings are for outcome A. | 18.0 | H1 | H2, H4 |
| **T2** Profile cdf on 1.16.1 with cProfile for the reported 2-D case. Outcome B: most time is in Python-level per-point loops or wrapper code, not in the numerical kernel. Ratings are for outcome B. | 18.0 | H2, H4 | H3 |
| **T5** With rho=0 compare cdf against the analytic product norm.cdf(x)*norm.cdf(y) on 1.15.3 and 1.16.1, repeating the call several times. Outcome E: the 1.16.1 error is larger and differs between repeated calls, while 1.15.3 is near machine precision and reproducible. Ratings are for outcome E. | 13.5 | H1, H5 | H3 |
| **T6** Inspect git log/blame for scipy/stats/_multivariate.py between 1.15.3 and 1.16.0, checking whether a bivariate branch of the mvn cdf code was removed in gh-22298. Outcome F: a dedicated 2-D path existed in 1.15.3 and has no equivalent in 1.16.0. Ratings are for outcome F. | 9.0 | H1, H2 | — |
| **T3** Time cdf on 1.16.1 with 1, 10, 100, 1000 and 10000 points. Outcome C: runtime grows linearly with the number of points, with ~0.27 ms or more per point, and little fixed overhead. Ratings are for outcome C. | 6.0 | H1, H2, H4, H3 | — |
| **T4** On 1.16.1, call cdf with looser tolerances or a smaller maxpts/abseps and compare the runtime with the default. Outcome D: runtime stays about the same, so sample count is not the driver. Ratings are for outcome D. | 6.0 | H1, H2, H4 | H3 |

## Warnings

- H3 passes the refutation threshold on a single item (E2), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E2 and its rating.
- H7 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E2 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
