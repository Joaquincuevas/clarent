# BUG: can create IntervalDtype[float32] but not IntervalArray[float32]

Source: https://github.com/pandas-dev/pandas/issues/45412 (opened 2022-01-17T05:29:12Z). Everything below is copied verbatim from the thread, up to 2023-01-18T10:17:06Z (exclusive).

## Issue body

```
dtype = pd.core.dtypes.common.pandas_dtype("interval[float32, right]")

ii = pd.interval_range(1, 10)

>>> ii.astype(dtype).dtype
interval[float64, right]
```

Best guess is it is because we are going through Index constructor.

## Comment 1 — 2022-01-17T12:47:58Z — https://github.com/pandas-dev/pandas/issues/45412#issuecomment-1014483273

This is a regression from 1.2.5

first bad commit: [839c1bd682591341a1be1018b0fac97facff73d0] ENH: make "closed" part of IntervalDtype (#38394)

## Comment 2 — 2022-01-17T12:55:15Z — https://github.com/pandas-dev/pandas/issues/45412#issuecomment-1014495271

This previously raised `TypeError: data type 'interval[float32, right]' not understood`, but since closed was made part of the dtype the bisect may not be appropriate.

before that commit `interval[float32]` didn't raise and create a float32 dtype, so may need to go back further.

## Comment 3 — 2022-01-17T17:02:17Z — https://github.com/pandas-dev/pandas/issues/45412#issuecomment-1014739294

I doubt this ever worked since it always went through pd.Index.  Starting in 2.0 it should Just Work.  We could get it working in 1.5 by dispatching to NumericIndex instead of pd.Index in relevant cases.

## Comment 4 — 2023-01-16T19:05:55Z — https://github.com/pandas-dev/pandas/issues/45412#issuecomment-1384449968

@topper-123 did one of your recent IntervalArray PRs handle this?

## Comment 5 — 2023-01-17T08:43:37Z — https://github.com/pandas-dev/pandas/issues/45412#issuecomment-1385032202

I can take a look at it tonight.
