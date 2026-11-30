# TYP: [2.4.0rc1 regression] `np.generic` no longer `Hashable`

Source: https://github.com/numpy/numpy/issues/30445 (opened 2025-12-16T16:38:55Z). Everything below is copied verbatim from the thread, up to 2025-12-17T13:57:23Z (exclusive).

## Issue body

### Describe the issue:

The code below passes without error when using numpy 2.3.5, but gives the error message below on 2.4.0rc1.

cc @alexfikl


### Reproduce the code example:

```python
from typing import Hashable

import numpy as np


def f(x: np.generic) -> Hashable:
    return x
```

### Error message:

```shell
/home/andreas/tmp/tnumpy.py:7:12 - error: Type "generic[Any]" is not assignable to return type "Hashable"
    "generic[Any]" is incompatible with protocol "Hashable"
      "__hash__" is an incompatible type
      "__hash__" is not defined as a ClassVar in protocol
        Type "None" is not assignable to type "() -> int" (reportReturnType)
1 error, 0 warnings, 0 notes
```

### Python and NumPy Versions:

Python 3.14.2


### Type-checker version and settings:

```
basedpyright 1.36.1
based on pyright 1.1.407
```
no settings applied

### Additional typing packages.

_No response_

## Comment 1 — 2025-12-16T16:41:16Z — https://github.com/numpy/numpy/issues/30445#issuecomment-3661444094

I'm not sure I see the problem; it matches the runtime behavior

```pycon
>>> import numpy as np
>>> type(np.generic.__hash__)
<class 'NoneType'>
```

## Comment 2 — 2025-12-16T16:50:35Z — https://github.com/numpy/numpy/issues/30445#issuecomment-3661485033

> I'm not sure I see the problem; it matches the runtime behavior

Perhaps this is more of question then. We used `np.inexact[Any]` to catch all the floating pointy things, where e.g. `np.float64.__hash__` is defined. Is there no type that would work for that anymore? With this, it seems like the only way to go is to list all the subtypes.

## Comment 3 — 2025-12-16T21:54:41Z — https://github.com/numpy/numpy/issues/30445#issuecomment-3662580705

> We used `np.inexact[Any]` to catch all the floating pointy things, where e.g. `np.float64.__hash__` is defined.

Could you show an example of that to help me understand a bit better?

## Comment 4 — 2025-12-17T13:48:58Z — https://github.com/numpy/numpy/issues/30445#issuecomment-3665440367

> Could you show an example of that to help me understand a bit better?

The use case we had was in a symbolic package, where `np.inexact[Any]` was part of allowable "expression node"-like things: https://github.com/inducer/pymbolic/blob/main/pymbolic/typing.py#L157

These are expected to be hashable, as they are sometimes used for caching and such. The same issue should apply to `np.integer` (where e.g. `np.intXX.__hash__` is defined). Ideally, there would be some base type that includes `Hashable` (maybe in `optype`? :grin:).

For my curiosity, `__hash__` seems to have been added to (the type annotations of) `np.generic` in https://github.com/numpy/numpy/pull/24630 and removed in https://github.com/numpy/numpy/pull/29964.
