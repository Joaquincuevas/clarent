# ACH: np.linalg.norm returns nan/different value on ubuntu-24.04-arm after NumPy 2.4.2

**Question:** Why does np.linalg.norm on a stored complex array return nan or a wrong value only on aarch64 Linux (neoversev2, SVE) with NumPy 2.4.2 wheels, but not with 2.4.1 or on other platforms?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 4)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** A bug in the bundled OpenBLAS (0.3.31.dev, commit 5ffbf38b) multithreaded kernel for ARM64 neoversev2/SVE, introduced by the OpenBLAS bump between 2.4.1 and 2.4.2, produces wrong results when more than one thread is used. | 0 | alive | — |
| 2 | **H4** Two different OpenBLAS builds are loaded in one process (numpy's 0.3.31.dev and scipy's 0.3.30), and their interaction (shared thread pool/symbols) corrupts results. | 4 | alive | E7 |
| 3 | **H3** A strided/misaligned access issue: norm on complex data computes real/imag parts as stride-2 vector operations, with the imag view only itemsize-aligned, and the OpenBLAS ARM64 kernel mishandles that stride/alignment. | 6 | contested | E3 |
| 3 | **H6** Something else (e.g. NumPy-level change in 2.4.2, runner/CPU-specific issue, uv/Python build difference). | 6 | catch-all | E3 |
| 4 | **H2** The recently changed ARM64 SNRM2/DNRM2 kernel (accumulation in double precision) in OpenBLAS 0.3.31.dev is wrong (e.g. overflow/nan) for some inputs, independent of threading. | 16 | refuted | E3, E5 |
| 5 | **H5** The test input itself (test_array.npy) contains nan/inf/denormal or otherwise non-normalized values, and the change in 2.4.2 only exposes different handling of them. | 22 | refuted | E3, E1, E7 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter says the code passes on ubuntu-24.04, macos-15, macos-15-intel, windows-2025 and fails on ubuntu-24.04-arm with norm = nan, and other cases give significantly different numeric values; downgrading to 2.4.1 fixes it. _(https://github.com/numpy/numpy/issues/30816)_ | 6 | C | C | C | C | I | N |
| **E2** NumPy was installed from PyPI via uv pip (wheel), and the failing CI run is on a GitHub-hosted arm runner. _(https://github.com/numpy/numpy/issues/30816#issuecomment-3884165975)_ | 4 | C | C | C | N | N | N |
| **E3** Running with OPENBLAS_NUM_THREADS=1 fixed the failure in the reporter's tests. _(https://github.com/numpy/numpy/issues/30816#issuecomment-3884468795)_ | 6 | CC | II | I | C | II | I |
| **E4** np.show_runtime() reports numpy 2.4.2 on aarch64, architecture neoversev2 with SVE found, numpy's libscipy_openblas64 version 0.3.31.dev, and a separate scipy libscipy_openblas version 0.3.30, both pthreads. _(https://github.com/numpy/numpy/issues/30816#issuecomment-3884468795)_ | 9 | C | C | C | C | N | N |
| **E5** A maintainer (OpenBLAS) reports nothing obvious in 0.3.31 that would not break other architectures, and notes the ARM64 SNRM2 change to double accumulation a month ago would affect single-threaded operation too. _(https://github.com/numpy/numpy/issues/30816#issuecomment-3884802075)_ | 4 | C | I | N | N | N | N |
| **E6** A maintainer states that the norm path should use double vector multiplication with stride 2 (real*imag views), and the imag view is only itemsize-aligned. _(https://github.com/numpy/numpy/issues/30816#issuecomment-3885003096)_ | 2 | C | N | C | N | N | N |
| **E7** NumPy 2.4.2 PyPI wheels use scipy-openblas64=0.3.31.22.1, built from OpenBLAS commit 5ffbf38b; a maintainer suspects the OpenBLAS bump may have been made to fix another issue. _(https://github.com/numpy/numpy/issues/30816#issuecomment-3885321032)_ | 4 | C | C | C | I | I | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 2 | 12 |
| E1 | diagnostic | 1 | 6 |
| E5 | diagnostic | 1 | 4 |
| E7 | diagnostic | 1 | 4 |
| E2 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E2, E4, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E3** the leader becomes: H1, H3
- Without **E7** the leader becomes: H1, H4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **P1** Run np.linalg.norm on the test array under OPENBLAS_NUM_THREADS=1, 2, 4 and OPENBLAS_CORETYPE=ARMV8 (or NEOVERSEN1) to see whether the failure depends on thread count or on the SVE/neoversev2 kernel. | 6.0 | H1, H4 | H3 |
| **P3** In a clean virtualenv with only numpy 2.4.2 (no scipy installed) on an ubuntu-24.04-arm runner, run the reproducer. | 6.0 | H1, H3 | H4 |
| **P2** Check the test array with np.isfinite(a).all(), a.dtype, a.flags, and a.max()/min() on the failing runner, then run norm on a copy (np.ascontiguousarray of real and imag parts separately). | 2.0 | H3 | — |
| **P4** Call the BLAS primitives directly on the failing runner (scipy.linalg.blas.dnrm2, ddot, and norm of a.real.copy() and a.imag.copy() vs strided views) with the test data and compare to a float64 pure-NumPy reference such as np.sqrt(np.sum(a.real**2 + a.imag**2)). | 2.0 | H1, H4, H3 | — |
| **P5** Install numpy 2.4.1 and 2.4.2 side by side on the arm runner, and run 2.4.2 with the OpenBLAS library from 2.4.1 swapped in (or vice versa) to isolate NumPy code changes from the bundled OpenBLAS. | 2.0 | H1, H4, H3 | — |

## Warnings

- P1: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- P2: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- P3: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- P4: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- P5: no 'status' and no 'ref', so it is treated as a proposed test (set "status": "observed" and a ref if it was observed)
- H3 passes the refutation threshold on a single item (E3), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E3 and its rating.
- Fragile conclusion: removing E3, E7 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
