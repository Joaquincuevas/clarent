# ACH: pandas 3.0.0: rng.permutation(Series[string]) raises 'ValueError: array is read-only'

**Question:** Why does numpy's Generator.permutation raise 'array is read-only' for a pandas 3.0.0 string Series, when it works with pandas 2.3.3 and with an object-dtype Series?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 27)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** numpy bug or quirk: for inputs that are not ndarrays, permutation() converts via __array__ and shuffles in place, assuming the result is a private writable copy. It mishandles a read-only array whose .base is not a live object, so pandas is only the trigger. | 0 | alive | — |
| 1 | **H6** Something else (for example an interaction of numpy 2.4.1 with the Python 3.14 build, or another code path in pandas 3.0). | 0 | catch-all | — |
| 2 | **H2** pandas-specific, pyarrow-specific: the pyarrow-backed string array's __array__ returns a read-only 1D view of a 2D array made by ChunkedArray.to_numpy(), and that layout alone causes the failure. The numpy-backed python string array does not. | 27 | refuted | E7, E8 |
| 3 | **H4** numpy cannot handle the new pandas 3.0 string dtype (StringDtype / str inference) itself, independent of the read-only flag. | 45 | refuted | E7, E8, E3 |
| 3 | **H5** pandas interprets copy=None in __array__ incorrectly for this case. numpy's permutation implicitly needs a copy, and pandas should copy when asked by permutation (copy=None -> copy). | 45 | refuted | E7, E3, E5, E8 |
| 4 | **H3** pandas CoW marks the array returned from __array__ as read-only (GH 63099). Any read-only result handed to numpy permutation fails, so pandas should return a writable array or a copy. | 54 | refuted | E5, E3, E6, E7, E8 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** With numpy 2.4.1 and Python 3.14.2, rng.permutation(pd.Series(['foo','bar','baz'])) works on pandas 2.3.3 and raises ValueError: array is read-only on 3.0.0. _(https://github.com/pandas-dev/pandas/issues/63935)_ | 9 | C | C | C | C | C | C |
| **E2** Setting the Series dtype to object makes the error go away. _(https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3817507163)_ | 4 | C | C | C | C | C | N |
| **E3** On a 3.0.0.dev0 build with numpy 2.3.5, a Series with dtype=pd.StringDtype('python') permutes without error and returns an object array. The reporter's default string dtype was presumably pyarrow-backed. _(https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3819473783)_ | 9 | C | CC | I | I | I | N |
| **E4** In a debugger on arrow/array.py __array__, the copy argument received from numpy is None. _(https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3819473783)_ | 6 | N | N | N | N | C | N |
| **E5** A plain read-only object ndarray (flags.writeable=False) passes through rng.permutation without error. _(https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3848430973)_ | 9 | C | C | II | N | I | N |
| **E6** np.asarray(s).flags.writeable is False for both the default (pyarrow-backed) StringDtype and StringDtype('python'). Per E3, only the former fails. _(https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3848430973)_ | 9 | C | C | I | N | N | N |
| **E7** Pure-numpy mock classes with __array__ returning a read-only view. MyArray1 keeps the base array alive on the object and does not fail. MyArray3 (view of row of a temporary 2D object array), MyArray4 (view of a temporary 1D object array) and the pyarrow-based MyArray2 all raise 'array is read-only'. MyArray3 and MyArray4 involve neither pandas nor pyarrow nor a string dtype. _(https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3848479268)_ | 9 | CC | II | I | II | II | N |
| **E8** rng.permutation(s) fails for a StringDtype() Series, but rng.permutation(np.asarray(s)) succeeds, so permutation treats objects with __array__ differently from ndarrays. _(https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3848479268)_ | 9 | CC | I | I | II | I | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E5 | diagnostic | 2 | 18 |
| E7 | diagnostic | 2 | 18 |
| E8 | diagnostic | 2 | 18 |
| E3 | diagnostic | 1 | 9 |
| E6 | diagnostic | 1 | 9 |
| E1 | non-diagnostic | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E4. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Test: with pandas not imported, run rng.permutation on MyArray4 (read-only view of a temporary array) on numpy 2.4.1 and on 2.3.x. Predicted: fails on 2.4.1, which implicates numpy alone. | 12.0 | H1 | H2, H4, H5, H3 |
| **T2** Test: on the released pandas 3.0.0 and numpy 2.4.1 (not the dev build used in comment 4), run rng.permutation on a Series with dtype=pd.StringDtype('python'). Predicted: succeeds under the pyarrow-layout and live-base explanations, fails under H3/H4/H5. | 12.0 | H1, H2 | H4, H5, H3 |
| **T3** Test: monkeypatch the pyarrow string __array__ to return a read-only view whose .base is a live array held on the object (like MyArray1). Predicted: the error disappears although the array stays read-only. | 12.0 | H1, H2 | H4, H5, H3 |
| **T5** Test: read numpy's Generator.permutation implementation and trace it with rng.shuffle and rng.choice(replace=False) on MyArray4, to see where the non-ndarray input path skips the copy or the writeability check. Predicted: the failing call is an in-place shuffle on the converted array. | 12.0 | H1 | H2, H4, H5, H3 |
| **T4** Test: monkeypatch __array__ to return a writable copy when copy=None. Predicted: the error disappears under every hypothesis that depends on the returned array, so this test does not discriminate and only confirms a workaround. | 3.0 | H1, H2, H5, H3 | H4 |

## Warnings

- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
