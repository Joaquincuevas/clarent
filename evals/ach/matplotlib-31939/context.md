# [Bug]: Regression in 3.11.0 with LinearSegmentedColormap

Source: https://github.com/matplotlib/matplotlib/issues/31939 (opened 2026-06-23T09:50:49Z). Everything below is copied verbatim from the thread, up to 2026-06-23T14:07:43Z (exclusive).

## Issue body

### Bug summary

Minimal test case using `LinearSegmentedColormap` extracted from https://github.com/pyani-plus/pyani-plus/blob/v1.0.1/pyani_plus/plot_run.py which worked on macOS and Linux with eg `matplotlib==3.10.8` but breaks on `matplotlib-3.11.0` with:

`ValueError: the values passed in the (value, color) pairs must increase monotonically from 0 to 1.`

The release notes API changes do not mention this, https://matplotlib.org/stable/api/prev_api_changes/api_changes_3.11.0.html

### Code for reproduction

```Python
from matplotlib import colormaps, __version__
from matplotlib.colors import LinearSegmentedColormap

print(f"matplotlib {__version__}")

GREY = (0.7, 0.7, 0.7)
DULL_BLUE = (0.137, 0.412, 0.737)
WHITE = (1.0, 1.0, 1.0)
DULL_RED = (0.659, 0.216, 0.231)

colormaps.register(
    LinearSegmentedColormap.from_list(
        "spbnd_BuRd",  # species boundary - blue to red
        (
            (0.00, GREY),  # 0% grey
            (0.80, GREY),  # 80% grey (not meaningful)
            (0.80, DULL_BLUE),  # 80% blue
            (0.95, WHITE),  # 95% white (species boundary)
            (1.00, DULL_RED),  # 100% red
        ),
    )
)

print("Done")
```

### Actual outcome

It now fails:

```
❯ pip install matplotlib==3.11.0
Collecting matplotlib==3.11.0
...
Successfully installed matplotlib-3.11.0

❯ python test.py
matplotlib 3.11.0
Traceback (most recent call last):
  File "/Users/peterjc/miniforge3/envs/pyani-plus_py312/lib/python3.12/site-packages/matplotlib/colors.py", line 1218, in from_list
    r, g, b, a = to_rgba_array(colors).T
                 ^^^^^^^^^^^^^^^^^^^^^
  File "/Users/peterjc/miniforge3/envs/pyani-plus_py312/lib/python3.12/site-packages/matplotlib/colors.py", line 532, in to_rgba_array
    rgba = np.array([to_rgba(cc) for cc in c])
                     ^^^^^^^^^^^
  File "/Users/peterjc/miniforge3/envs/pyani-plus_py312/lib/python3.12/site-packages/matplotlib/colors.py", line 345, in to_rgba
    rgba = _to_rgba_no_colorcycle(c, alpha)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/peterjc/miniforge3/envs/pyani-plus_py312/lib/python3.12/site-packages/matplotlib/colors.py", line 364, in _to_rgba_no_colorcycle
    if alpha is not None and not 0 <= alpha <= 1:
                                 ^^^^^^^^^^^^^^^
TypeError: '<=' not supported between instances of 'int' and 'tuple'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/private/tmp/test.py", line 12, in <module>
    LinearSegmentedColormap.from_list(
  File "/Users/peterjc/miniforge3/envs/pyani-plus_py312/lib/python3.12/site-packages/matplotlib/colors.py", line 1229, in from_list
    raise ValueError(
ValueError: the values passed in the (value, color) pairs must increase monotonically from 0 to 1.
```

### Expected outcome

This used to work, eg

```
❯ pip install matplotlib==3.10.8
Collecting matplotlib==3.10.8
...
Successfully installed matplotlib-3.10.8

❯ python test.py
matplotlib 3.10.8
Done
```

### Additional information

_No response_

### Operating system

_No response_

### Matplotlib Version

3.11.0

### Matplotlib Backend

macosx (or Linux tested via CI)

### Python version

3.12.10 (and Python 3.11 and 3.13 via CI)

### Jupyter version

_No response_

### Installation

pip

## Comment 1 — 2026-06-23T09:56:36Z — https://github.com/matplotlib/matplotlib/issues/31939#issuecomment-4777984716

The change appears to have been made in d9b802073e83ad244e7fd3df71de1cbf4e5562c6 on #29052 adding stricter validation, but was missed when documenting the API changes?

## Comment 2 — 2026-06-23T11:13:19Z — https://github.com/matplotlib/matplotlib/issues/31939#issuecomment-4778582089

Thanks for the report.  I think it's definitely worth re-thinking whether this needs to be strictly monotonic - that does not appear to have been the main aim of the PR that introduced the restriction.  Perhaps we can check for diffs `< 0` rather than `<= 0`.

## Comment 3 — 2026-06-23T13:34:31Z — https://github.com/matplotlib/matplotlib/issues/31939#issuecomment-4779770625

My inclination is that colormaps ought to be continuous, so the 3.11 behavior – requiring that the values are strictly increasing – makes sense.  For a jump discontinuity as above, there's no "right" answer for the color corresponding to the value 0.8: matplotlib 3.10.x picks `GREY`, but `DULL_BLUE` is equally valid.  Furthermore, because of the discretization of the color map, values slightly larger than 0.8 (e.g., 0.8001) still return `GREY` for this colormap even though the user presumably wants `DULL_BLUE`.  Finally, due to floating-point precision limits, a value can sometimes end up on the "wrong" side of the jump discontinuity, potentially even changing color when put through an (ideally) identity transform.

@peterjc: For what it's worth, your specific colormap, being a flat color below a certain value, could potentially be instead replaced with a `DULL_BLUE`->`WHITE`->`DULL_RED` colormap with a `GREY` low out-of-range color (with corresponding changes to the limits or normalization).

## Comment 4 — 2026-06-23T13:59:46Z — https://github.com/matplotlib/matplotlib/issues/31939#issuecomment-4780023086

I suspect there is a simple visually equivalent way to define this colormap (which as I recall was inherited from an earlier iteration of the software), and could make time to test any explicit suggestion.

Note we also define `ORANGE = (0.934, 0.422, 0)` and use that for bad values (NA):

```python
        figure = sns.clustermap(
            matrix.fillna(na_fill),
            mask=matrix.isna(),
            cmap=colormaps[color_scheme].with_extremes(bad=ORANGE),
            vmin=0,
            vmax=5 if name == "tANI" else 1,
            figsize=(figsize, figsize),
            linewidths=0.25,
        )
```

Would your low out-of-range color idea use something like:

```python
           cmap=colormaps[color_scheme].with_extremes(bad=ORANGE, under=GREY),
           vmin=0.8
```
