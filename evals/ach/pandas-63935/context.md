# BUG: 3.0.0 Regression - can no longer shuffle `Series[string]` with numpy

Source: https://github.com/pandas-dev/pandas/issues/63935 (opened 2026-01-29T11:57:45Z). Everything below is copied verbatim from the thread, up to 2026-02-04T17:18:16Z (exclusive).

## Issue body

### Pandas version checks

- [x] I have checked that this issue has not already been reported.

- [x] I have confirmed this bug exists on the [latest version](https://pandas.pydata.org/docs/whatsnew/index.html) of pandas.

- [ ] I have confirmed this bug exists on the [main branch](https://pandas.pydata.org/docs/dev/getting_started/install.html#installing-the-development-version-of-pandas) of pandas.


### Reproducible Example

```python
# tested with cpython-3.14.2-linux-x86_64-gnu
import pandas as pd
import numpy as np
print(np.__version__)  # 2.4.1
print(pd.__version__)  # 2.3.3 / 3.0.0

s = pd.Series(["foo", "bar", "baz"])
rng = np.random.default_rng()
rng.permutation(s)  # OK with 2.3.3, fails with 3.0.0
```

### Issue Description

With 3.0.0 the code results in `ValueError: array is read-only`.

### Installed Versions

<details>

numpy: 2.4.1
pandas: 2.3.3 / 3.0.0

</details>

## Comment 1 — 2026-01-29T12:50:03Z — https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3817493062

@randolf-scholz Set the series dtype as object and see if that resolved it

## Comment 2 — 2026-01-29T12:53:11Z — https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3817507163

@samukweku It does, maybe it's a numpy issue then? Because [according to the docs](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html) it's supposed to make a copy, so read-only data shouldn't be a problem.

## Comment 3 — 2026-01-29T12:58:00Z — https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3817532797

Not sure @randolf-scholz .. I suspect that numpy cannot handle the new pandas string type introduced in 3.0

## Comment 4 — 2026-01-29T18:27:58Z — https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3819473783

I'm assuming the string type in your example is backed by pyarrow and not python?

```python
In [2]: import pandas as pd
   ...: import numpy as np
   ...: print(np.__version__)  # 2.4.1
   ...: print(pd.__version__)  # 2.3.3 / 3.0.0
   ...: 
   ...: s = pd.Series(["foo", "bar", "baz"], dtype=pd.StringDtype("python"))
   ...: rng = np.random.default_rng()
   ...: rng.permutation(s)
2.3.5
3.0.0.dev0+2369.gb3ac8ee413.dirty
Out[2]: array(['foo', 'baz', 'bar'], dtype=object)
```

Looks like the issue here is that the "copy" numpy requests goes though our `__array__` inferface but it's passed as `None` (so pandas decides whether a copy is needed)

```python
> /pandas/core/arrays/arrow/array.py(854)__array__()
-> if copy is False:
(Pdb) copy
(Pdb) repr(copy)
'None'
```

So I'm not exactly sure

1. If NumPy in their docs defines "copy" as an explicit deep copy or if the `None` convention is appropriate
2. If pandas should interpreting `copy=None` in a different manner for this case

## Comment 5 — 2026-02-04T09:38:07Z — https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3846359876

First, I'll write a PR for this.
there seems to be a tradeoff to resolve this. - When using pyarrow, `writeable = True` is used, unlike other types.

## Comment 6 — 2026-02-04T16:24:31Z — https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3848430973

@kjmin622 let's _first_ try to understand what is going on, before jumping on making a PR

---

Just passing a read-only array to numpy's `permutation()` works fine in general:

```python
>>> arr = np.array(['foo', 'bar', 'baz'], dtype=object)
>>> arr.flags.writeable = False
>>> rng = np.random.default_rng()
>>> rng.permutation(arr)
array(['baz', 'foo', 'bar'], dtype=object)
```

and for the case of `copy=None`, both the numpy-backed and pyarrow-backed string array gives a read-only result in `__array__`:

```python
>>> s = pd.Series(["foo", "bar", "baz"], dtype=pd.StringDtype())
>>> np.asarray(s).flags.writeable
False
>>> s = pd.Series(["foo", "bar", "baz"], dtype=pd.StringDtype("python"))
>>> np.asarray(s).flags.writeable
False
```

> So I'm not exactly sure
> 
> 1. If NumPy in their docs defines "copy" as an explicit deep copy or if the `None` convention is appropriate
> 2. If pandas should interpreting `copy=None` in a different manner for this case

The numpy docs on this topic ([here](https://numpy.org/doc/stable/user/basics.interoperability.html#the-array-method)) seem clear: `copy=None` should only copy if the `dtype` requires it, and otherwise be treated as "no copy if not needed". So in that sense, I think the pandas behaviour is currently correct.

I suppose it has more to do with our logic of marking the resulting array as read-only because of CoW (https://github.com/pandas-dev/pandas/issues/63099), and the slight differences between the numpy vs pyarrow backed string array (eg in case of pyarrow, the chunked array `to_numpy()` first creates a 2d array of which it takes a 1d view to return, and seems to matter).

## Comment 7 — 2026-02-04T16:33:22Z — https://github.com/pandas-dev/pandas/issues/63935#issuecomment-3848479268

Trying some simplified reproducers to try to understand why this is happening, it seems quite subtle changes can trigger / not trigger the issue:

```python
# mimicking what happens with numpy-backed StringArray -> does not trigger it
class MyArray1:
    def __init__(self):
        self.arr = np.array(['foo', 'bar', 'baz'], dtype=object)

    def __array__(self, dtype=None, copy=None):
        arr = self.arr.view()
        arr.flags.writeable = False
        print(arr.flags, arr.base.flags)
        return arr

>>> arr = MyArray1()
>>> rng.permutation(arr)
array(['baz', 'bar', 'foo'], dtype=object)

# mimicking what happens with pyarrow-backed StringArray -> triggers it
class MyArray2:
    def __init__(self):
        self.arr = pa.chunked_array([['foo', 'bar', 'baz']])

    def __array__(self, dtype=None, copy=None):
        arr = self.arr.to_numpy()
        arr = arr.view()
        arr.flags.writeable = False
        return arr

>>> arr = MyArray2()
>>> rng.permutation(arr)
...
ValueError: array is read-only

# mimicking the same but without pyarrow -> still triggers it
class MyArray3:
    def __array__(self, dtype=None, copy=None):
        arr2d = np.array([['foo', 'bar', 'baz']], dtype=object)
        arr = arr2d[0].view()
        arr.flags.writeable = False
        return arr

>>> arr = MyArray3()
>>> rng.permutation(arr)
...
ValueError: array is read-only

# Simplifying further -> now essentially back to first example, except we are not keeping the initial array alive on the object 
# -> for some reason still triggers it
class MyArray4:
    def __array__(self, dtype=None, copy=None):
        arr = np.array(['foo', 'bar', 'baz'], dtype=object)
        arr = arr.view()
        arr.flags.writeable = False
        print(arr.flags, arr.base, arr.base.flags)
        return arr

>>> arr = MyArray4()
>>> rng.permutation(arr)
...
ValueError: array is read-only
```

So it seems to be related to the array having a `.base` that is an actual live object or not?


Another thing to note is that there is something inside `permutation` that works differently for objects with `__array__`, because if we call `asarray` first explicitly, then it does not happen:

```python
>>> s = pd.Series(["foo", "bar", "baz"], dtype=pd.StringDtype())
>>> rng.permutation(s)
...
ValueError: array is read-only
>>> rng.permutation(np.asarray(s))
array(['foo', 'bar', 'baz'], dtype=object)
```
