# ACH: numpy #30162: flaky TestQR.test_stacked_inputs on macOS arm64 (RuntimeWarning: invalid value encountered in matmul)

**Question:** Why does numpy/linalg/tests/test_linalg.py::TestQR::test_stacked_inputs[float32-outer_size2-size1] intermittently raise 'RuntimeWarning: invalid value encountered in matmul' on macOS arm64?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H4 (margin over the next: 8)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** A race or thread-safety bug in the Accelerate/LAPACK threaded path (sgeqrf/sorgqr or sgemm) intermittently produces NaN/garbage, which the later matmul turns into an invalid-value warning. | 0 | alive | — |
| 1 | **H2** Uninitialized or stale memory in numpy's own qr/matmul path (e.g. a work or output buffer in 'complete' mode or the stacked loop that is not fully zeroed) occasionally holds NaN/Inf bit patterns that reach matmul. | 0 | alive | — |
| 1 | **H4** A stale FP status flag or warnings state leaks from earlier work in the same worker or thread, such as another test or a previous LAPACK call. The flag is then attributed to this matmul, so the failure depends on test order or scheduling. | 0 | alive | — |
| 1 | **H6** Something else not covered by H1-H5. | 0 | catch-all | — |
| 2 | **H3** Results are numerically correct, but Accelerate kernels (SME/AMX or vectorised sgemm) spuriously set the floating-point 'invalid' status flag, which numpy reports as a RuntimeWarning. This is a variant of the SME FPE problem already worked around. | 8 | refuted | E5, E6 |
| 3 | **H5** A deterministic numerical problem in Accelerate sgemm for this particular shape or layout (batched (4,4)x(4,3), float32, non-contiguous stacked views), triggered only under some alignment or allocation conditions. | 22 | refuted | E2, E3 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** A CI run on macOS (Python 3.11.9, pytest -n 2 with xdist, numpy/linalg, 459 items) failed one test: TestQR.test_stacked_inputs[float32-outer_size2-size1], with outer_size=(2,3,4), size=(4,3), dtype float32. The failure is a RuntimeWarning from matmul inside check_qr_stacked. All other tests in the run passed. _(https://github.com/numpy/numpy/issues/30162#issuecomment-3496241119)_ | 9 | C | C | CC | C | C | N |
| **E2** The test builds its inputs from np.random.default_rng(123), so the input data is identical on every run, yet the failure is intermittent. _(https://github.com/numpy/numpy/issues/30162#issuecomment-3496241119)_ | 9 | CC | C | C | C | II | N |
| **E3** The reporter reproduced it locally only about twice: once in ~5 attempts, then not at all in dozens of attempts, then a second time. They believe, though are not certain, that both hits were on Python 3.11 and none on 3.14. _(https://github.com/numpy/numpy/issues/30162#issuecomment-3496214608)_ | 4 | C | C | N | N | I | N |
| **E4** The reproduction script runs `spin test -j2 -- numpy/linalg --timeout=30` after a clean build, so tests run in parallel with 2 workers. The CI failure also used -n 2. _(https://github.com/numpy/numpy/issues/30162#issuecomment-3496214608)_ | 6 | C | N | N | N | N | N |
| **E5** The reporter's local machine is an M2 Mac on macOS 15.7.1, and they reproduced the failure there. _(https://github.com/numpy/numpy/issues/30162#issuecomment-3507585399)_ | 6 | C | C | I | C | C | N |
| **E6** A maintainer states that code already exists to ignore FPEs when Accelerate uses SME, but that this failure 'seems to be something else'. This is a maintainer's judgement, not a test result. _(https://github.com/numpy/numpy/issues/30162#issuecomment-3507573201)_ | 2 | N | N | I | N | N | N |
| **E7** After gh-29820 was resolved, the reporter retried on the latest main and could still reproduce the error. The issue body says gh-29820 was a possibly related issue, and that mattip independently saw the failure. _(https://github.com/numpy/numpy/issues/30162#issuecomment-3540791468)_ | 4 | C | C | C | C | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E2 | diagnostic | 2 | 18 |
| E5 | diagnostic | 1 | 6 |
| E3 | diagnostic | 1 | 4 |
| E6 | diagnostic | 1 | 2 |
| E1 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E7 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E4, E7. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T3** PROPOSED: On a failing iteration, run with warnings as errors and capture q and r from linalg.qr. Check np.isfinite on both, and compare matmul(q, r) with a float64 reference. Outcome assumed: all values are finite and correct even though the warning fired. | 18.0 | H4 | H1, H2 |
| **T4** PROPOSED: Run the failing-test loop with PYTHONMALLOC=debug (which fills fresh and freed memory with a pattern) to expose uninitialized reads. Outcome assumed: the failure rate rises sharply or becomes deterministic. | 12.0 | H2 | H4 |
| **T1** PROPOSED: Run only the failing test in a loop (thousands of iterations) in a single process with no xdist and no other tests. Outcome assumed: failures still occur at a similar rate. | 9.0 | H1, H2 | H4 |
| **T2** PROPOSED: Loop the failing test with Accelerate threading limited (VECLIB_MAXIMUM_THREADS=1). Outcome assumed: failures disappear. | 9.0 | H1 | H2 |
| **T5** PROPOSED: Build numpy against OpenBLAS instead of Accelerate (spin build with the blas option set to openblas) on the same machine and run the same loop. Outcome assumed: no failures in an equal number of iterations. | 9.0 | H1 | H2, H4 |
| **T6** PROPOSED: In the failing-test loop, call np.seterr(all='raise') and clear the FP status with a throwaway finite operation immediately before qr. Outcome assumed: failures disappear, because the flag came from earlier work. | 3.0 | H4 | H1, H2 |

## Warnings

- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
