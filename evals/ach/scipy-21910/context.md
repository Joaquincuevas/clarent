# BUG: interpolate.griddata: NaNs inside convex hull (despite no NaNs or duplicates in data)

Source: https://github.com/scipy/scipy/issues/21910 (opened 2024-11-18T16:29:59Z). Everything below is copied verbatim from the thread, up to 2024-12-19T03:50:14Z (exclusive).

## Issue body

### Describe your issue.

Hi, thanks for taking the time to look at this bug report. 

# Short summary

`scipy.interpolate.griddata` is returning NaNs with `method = 'linear'` and `method = 'cubic'`. By construction, the data points used in the interpolation correspond to the convex hull of the data. Also, there are no duplicate data points.

Potentially related to issue #12945. 

# Detailed description

I am trying to correct for uneven illumination in a series of microscopy images. The region of interest in these images is always in the center, such that the border of the images only contains background illumination. This allows me to extract the pixel intensities on the border of the image:

![Figure_1](https://github.com/user-attachments/assets/5fdebde5-9371-404e-9731-ae636475b85a)

I then compute smooth estimates of the pixel intensities for the left/right/top/bottom borders. 

![Figure_4](https://github.com/user-attachments/assets/fd1765ad-dd35-4c80-b636-bfe00305fb24)

I can then interpolate between the fitted border pixel intensities using `scipy.interpolate.griddata`. However, the result contains a number of NaNs (run code below with `fill_nans=False`). 

![Figure_5](https://github.com/user-attachments/assets/e021eeee-d597-4468-b50b-55275c1178c7)

I can fill in these NaNs by simply running the interpolation again (run code below with `fill_nans=True`) , however as the images are large, this is a slow process that I would like to avoid. 

![Figure_3](https://github.com/user-attachments/assets/ba5dbea0-3929-4c26-99a0-c735279c6234)

**Any insight why the output of the first interpolation contains NaN would be appreciated.** 

[Test image](https://drive.google.com/file/d/1ykZP1voNEMKdC79A3_JMjs1DbByJK8wK/view?usp=drive_link)

### Reproducing Code Example

```python
import numpy as np
import matplotlib.pyplot as plt

from skimage.io import imread
from scipy.optimize import curve_fit
from scipy.interpolate import griddata


def correct_uneven_illumination(image, border_width=50, show=False, fill_nans=True):

    # Extract border pixel intensities
    border_pixel_intensities = dict(
        Left   = image[:, :border_width].mean(axis=1),
        Right  = image[:, -border_width:].mean(axis=1),
        Top    = image[:border_width, :].mean(axis=0),
        Bottom = image[-border_width:, :].mean(axis=0)
    )

    if show:
        image_with_border = image.copy()
        image_max = image.max()
        image_with_border[:,  border_width] = 2 * image_max
        image_with_border[:, -border_width] = 2 * image_max
        image_with_border[ border_width, :] = 2 * image_max
        image_with_border[-border_width, :] = 2 * image_max
        fig, ax = plt.subplots()
        ax.imshow(np.log1p(image_with_border), cmap="gray")

    # Get a smooth estimate of the variation in illumination along the borders of the image.
    def linear(x, a, b):
        return a * x + b

    def exponential(x, a, b, c):
        return a * np.exp(-b * x) + c

    fitted_border_pixel_intensities = dict()
    for side, intensities in border_pixel_intensities.items():
        x = np.arange(len(intensities))
        try: # exponential fit; curve fitting fails sometimes for unknown reasons
            (a2, b2, c2), _ = curve_fit(exponential, x, intensities)
            fitted_border_pixel_intensities[side] = exponential(x, a2, b2, c2)
        except: # fall back to linear fit
            (a1, b1), _ = curve_fit(linear, x, intensities)
            fitted_border_pixel_intensities[side] = linear(x, a1, b1)

    if show:
        fig, axes = plt.subplots(2, 2, sharey=True)
        axes = axes.ravel()
        for side, ax in zip(border_pixel_intensities.keys(), axes):
            ax.plot(border_pixel_intensities[side])
            ax.plot(fitted_border_pixel_intensities[side], ls="--")
            ax.set_title(side)
            ax.set_xlabel("Row/Column Index")
            ax.set_ylabel("Pixel intensity")
        fig.tight_layout()

    # Interpolate across the ima

[... cut by evals/fetch.py ...]

## Comment 1 — 2024-11-19T23:25:26Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2486963044

Do the same problems occur if you pass just the right and left smoothed boundaries, or just the top and bottom ones?  My guess is either the triangularization is having problems, or perhaps the sides are sloped enough that "is this point in this triangle" is vulnerable to roundoff errors.

The plots look like the smoothed boundaries are lines; does passing `griddata` just the corner points produce an acceptable background estimate?

If you're willing to accept linear interpolation, would something like the following work?
```python
n_rows, n_cols = img.shape
i_index, j_index = np.mgrid[0:n_rows, 0:n_cols]
horiz_est = smoothed_left[i_index] * j_index / n_cols + smoothed_right[i_index] * (1 - j_index / n_cols)
vert_est = smoothed_top[j_index] * i_index / n_rows + smoothed_bottom[j_index] * (1 - i_index / n_rows)

background_est = 0.5 * (horiz_est + vert_est)
# or
dist_from_i_bound = np.minimum(i_index, n_rows - 1 - i_index)
dist_from_j_bound = np.minimum(j_index, n_cols - 1 - j_index)

background_est = np.where(dist_from_i_bound < dist_from_j_bound, vert_est, horiz_est)
# or
horiz_weight = dist_from_i_bound / np.maximum(dist_from_i_bound + dist_from_j_bound, 1)
background_est = horiz_est * horiz_weight + vert_est * (1 - horiz_weight)
```

I'm not sure `griddata` is really designed to fill a grid from a dense boundary.  I seem to recall Fourier methods for the Laplace equation being able to do something similar analytically, but I don't know if there's code to implement that.

## Comment 2 — 2024-11-20T11:30:08Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2488333503

> however as the images are large

Depending on how large is large, this might be related to https://github.com/scipy/scipy/issues/13037
In short, `griddata` relies on `qhull` which might be sensitive to int32 overflows.

Note that this is pure handwaving. Would be useful to check if the problem persists if you make your images smaller.

It could also be useful to step back and double-check we're not chasing an XY problem. Given the OP, _correct for uneven illumination in a series of microscopy images_, does, say, scikit-image or OpenCV have tools for it?

## Comment 3 — 2024-11-20T11:58:48Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2488397161

Hi @DWesl , thanks for taking the time to respond, and even going as far as writing custom code for my particular problem. It is much appreciated, and I will try out your solution momentarily.  

However, while I do have a problem in need of a solution, my primary concern with this bug report is, well,  reporting the bug. 

> I'm not sure griddata is really designed to fill a grid from a dense boundary.

Filling in a dense boundary seems like the most well-defined task for `griddata`. Surely, if `griddata` can't fill in missing values between evenly spaced data points (i.e. grid data), then this is concerning and a bug worth fixing? 

---

To address some of the specific points:

> Do the same problems occur if you pass just the right and left smoothed boundaries, or just the top and bottom ones?

They do not. In both of these cases, there are no NaNs in the output of `griddata`. 

> The plots look like the smoothed boundaries are lines; 

In many cases, an exponential yields a significantly better fit to the data. The given example image has a particular egregious uneven illumination, and hence the illumination difference appears more linear on boundaries closer to the light source. 

> does passing griddata just the corner points produce an acceptable background estimate?

I have implemented 3 variants of the approach above: 

1. Only use the (fitted) top and bottom borders as the basis of the interpolation
2. Only use the left and right borders.
3. Only use the corners. 

Unfortunately, the differences to using the full frame are significant (at least significant enough for my application). 

![differences_to_using_full_frame](https://github.com/user-attachments/assets/4d6cb30c-a4a4-445d-a2e3-08d9c19fd956)

Code:

```python
import warnings
import numpy as np
import matplotlib.pyplot as plt

from skimage.io import imread
from scipy.optimize import curve_fit
from scipy.interpolate import griddata


def correct_uneven_illumination(image, border_width=50, interpolate_between="frame", show=False, fill_nans=True):

    # Extract border pixel intensities
    border_pixel_intensities = dict(
        left   = image[:, :border_width].mean(axis=1),
        right  = image[:, -border_width:].mean(axis=1),
        top    = image[:border_width, :].mean(axis=0),
        bottom = image[-border_width:, :].mean(axis=0)
    )

    if show:
        image_with_border = image.copy()
        image_max = image.max()
        image_with_border[:,  border_width] = 2 * image_max
        image_with_border[:, -border_width] = 2 * image_max
        image_with_border[ border_width, :] = 2 * image_max
        image_with_border[-border_width, :] = 2 * image_max
        fig, ax = plt.subplots()
        ax.imshow(np.log1p(image_with_border), cmap="gray")

    # Get a smooth estimate of the variation in illumination along the borders of the image.
    def linear(x, a, b):
        return a * x + b

    def exponential(x, a, b, c):
        return a * np.exp(-b * x) + c

    fitted_border_pixel_intensities = dict()
    for side, intensities in border_pixel_intensities.items():
        total_pixels = len(intensities)
        x = np.arange(total_pixels)
        try: # exponential fit; curve fitting fails sometimes for unknown reasons
            if np.sum(intensities[:total_pixels//2]) > np.sum(intensities[total_pixels//2:]):
                (a, b, c), _ = curve_fit(exponential, x, intensities)
                fitted_border_pixel_intensities[side] = exponential(x, a, b, c)
            else: # intensities are not decaying but increasing; invert order for fitting
                (a, b, c), _ = curve_fit(exponential, x, intensities[::-1])
                fitted_border_pixel_intensities[side] = exponential(x, a, b, c)[::-1]
        except: # fall back to linear fit
            warnings.warn(f"Failed to fit an exponential to {side} border. Falling back to a linear fit.")
            (a, b), _ = curve_fit(linear, x, intensities)
            fitted_border_pixel_intensities

[... cut by evals/fetch.py ...]

## Comment 4 — 2024-11-20T12:04:01Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2488407699

@ev-br 

> Depending on how large is large, this might be related to https://github.com/scipy/scipy/issues/13037
> In short, griddata relies on qhull which might be sensitive to int32 overflows.
> Note that this is pure handwaving. Would be useful to check if the problem persists if you make your images smaller.

The test image above is 1250 x 1500 pixels < 2^21 pixels, so presumably several orders of magnitude too small for this issue to be related to issue #13037.

## Comment 5 — 2024-11-20T12:43:48Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2488489012

> It could also be useful to step back and double-check we're not chasing an XY problem. Given the OP, correct for uneven illumination in a series of microscopy images, does, say, scikit-image or OpenCV have tools for it?

There are established methods to correct for uneven illumination, and some of them are implemented in scikit image and OpenCV. However, while these methods probably result in more visually pleasing images, they introduce artifacts into the data themselves. In my case, the images are really scientific measurements, and hence these artifacts are not  acceptable.
Instead I use the approach outlined above, leveraging the fact that my images have a border that can be assumed to only contain background. This assumption obviously does not hold for images in general, for which the methods in scikit-image and OpenCV have been developed.

## Comment 6 — 2024-11-20T13:35:23Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2488606015

A better MRE:

![Figure_1](https://github.com/user-attachments/assets/d674cff6-a3e2-4047-bb23-0b1f13ac7ad8)

```python
import numpy as np
import matplotlib.pyplot as plt

from scipy.interpolate import griddata

width = 1500
height = 1000

frame = np.zeros((width, height), dtype=bool)
frame[ 0,  :] = True # top
frame[-1,  :] = True # bottom
frame[ :,  0] = True # left
frame[ :, -1] = True # right

frame_pixels = np.transpose(np.where(frame))

np.random.seed(42)
frame_pixel_values = np.random.rand(len(frame_pixels))

interpolated_frame = griddata(
    points = frame_pixels,
    values = frame_pixel_values,
    xi = np.transpose(np.where(np.ones_like(frame))),
    method="linear",
).reshape(frame.shape)

plt.imshow(interpolated_frame)
plt.show()
```

## Comment 7 — 2024-11-20T13:51:49Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2488641564

To me, the new MRE highlights an additional issue: given the random initialization of the border around the image, why are there smooth regions in the middle of the interpolated image?

## Comment 8 — 2024-11-20T14:28:16Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2488732663

The smallest image with a 1.5 x 1 aspect ratio that returns NaNs is 481 x 321 pixels. 
There are two NaNs, and both are on the right image border, i.e. locations that were defined in the original data used for interpolation. 

This result is seed independent, i.e. the underlying data does not seem to matter. 

![scipy_interpolate_griddata_bug](https://github.com/user-attachments/assets/ab7c7471-b3d1-48f7-aec3-056c1967bfa9)

```python
import numpy as np
import matplotlib.pyplot as plt

from scipy.interpolate import griddata

scale_by = 321
width  = int(1.5 * scale_by)
height = int(1.0 * scale_by)

frame = np.zeros((width, height), dtype=bool)
frame[ 0,  :] = True # top
frame[-1,  :] = True # bottom
frame[ :,  0] = True # left
frame[ :, -1] = True # right

frame_pixels = np.transpose(np.where(frame))

np.random.seed(42)
frame_pixel_values = np.random.rand(len(frame_pixels))

interpolated_frame = griddata(
    points = frame_pixels,
    values = frame_pixel_values,
    xi = np.transpose(np.where(np.ones_like(frame, dtype=float))),
    method="linear",
).reshape(frame.shape)

print(f"Image dimensions: {width} x {height}")
# Image dimensions: 481 x 321
print(f"Total NaNs: {np.sum(np.isnan(interpolated_frame))}")
# Total NaNs: 2

fig, axes = plt.subplots(1, 2, figsize=(10, 7))
axes[0].imshow(interpolated_frame, interpolation="nearest")
axes[0].set_title("Interpolation result")
axes[1].imshow(np.isnan(interpolated_frame), interpolation="nearest", cmap="gray")
axes[1].set_title("NaN locations")
fig.tight_layout()
fig.savefig("/home/paul/tmp/scipy_interpolate_griddata_bug.png", dpi=300)
plt.show()
```

## Comment 9 — 2024-11-21T22:52:04Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2492517975

> > I'm not sure griddata is really designed to fill a grid from a dense boundary.
> 
> Filling in a dense boundary seems like the most well-defined task for `griddata`. Surely, if `griddata` can't fill in missing values between evenly spaced data points (i.e. grid data), then this is concerning and a bug worth fixing?

Filling from a dense boundary is a task many people want to do, yes.  Is it the task `griddata` implements?

The documentation for the "linear" and "cubic" options both mention triangularization.  Passing just the left and right boundaries produces an estimate resulting from a triangularization of the data (with two points repeated many times, I don't know whether that counts as valid).  Passing just the top and bottom boundaries produces a different estimate, resulting from a different triangularization of the data (with a different two points repeated many times).  This ambiguity suggests that filling in the interior of a grid given the boundary is not so well-defined as you imply (and as filling in a grid with one spacing from a grid with coarser spacing is), at least with the implementation provided by `griddata`.

The example given in the documentation has a function defined at a scattering of points distributed mostly randomly through the domain.  Will this result in values of the function near the corners?  No, but the triangularization is much more well-defined through the middle of the domain than for the example here.  This also suggests `griddata` doesn't take advantage of the structure of the data the way a purpose-built solution would

> > The plots look like the smoothed boundaries are lines;
> 
> In many cases, an exponential yields a significantly better fit to the data. The given example image has a particularly egregious uneven illumination, and hence the illumination difference appears more linear on boundaries closer to the light source.

Would passing, say, a dozen points on each boundary approximate the exponential well enough to produce an acceptable result?

<!-- (NB: acceptable, not identical.  Methods for filling a domain given a boundary make tradeoffs of smoothness vs exactness in different ways) -->

> To me, the new MRE highlights an additional issue: given the random initialization of the border around the image, why are there smooth regions in the middle of the interpolated image?

The smooth areas are the transition regions from the thin diagonal triangles by the corners to the thin horizontal triangles in the middle of the rectangle.  This region is a single triangle, and interpolates smoothly between the three points at its corners (the midpoint of the top or bottom and the points half the width from the top or bottom on each side)

Given the complaint about excessive smoothness, I'm not sure what results you're expecting, since your complaint is counter to the behavior of the two methods I can think of to fill a domain from a boundary.

Since you mentioned this was a well-defined problem earlier, could you lay out that definition here?  I thought I knew the definition to which you were referring, but evidently I was wrong.

## Comment 10 — 2024-11-22T04:04:59Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2492833994

Perhaps a simpler example:
```python
import numpy as np
from scipy.interpolate import griddata
import matplotlib.pyplot as plt
coords = np.block([[np.arange(300), np.zeros(450)], [np.zeros(300), np.arange(1, 451)]])
values = np.random.rand(750)
grid = griddata(coords.T, values, tuple(np.mgrid[:300, :300]))
plt.imshow(grid)
plt.pause(1)
```

<img src="https://github.com/user-attachments/assets/b050966e-6ac4-4da9-b383-97cdf2ed2cb7" width="500" />
<!--
![griddata-diagonal-nans](https://github.com/user-attachments/assets/b050966e-6ac4-4da9-b383-97cdf2ed2cb7)
-->

Seven nans, four near the top on the diagonal starting from around x=150, another three near the top on the diagonal from around x=275.

Perhaps there should be a statement in the docs that there shouldn't be areas with more than 150 regularly-spaced grid points on two sides and nothing in the interior (or, for that matter, on (or near) the other two sides)?  It might be an interaction between the grid spacing of the border points and the grid spacing of the requested grid; changing the spacing of the requested grid to 0.9 rather than one gets rid of most of the nans, though there's still some along the top border and near the bottom point.

I don't know that the interpolation was designed for these obtuse triangles; the documentation suggests acute triangles were the main design focus, so perhaps someone who knows the code could check it for assumptions?

```pycon
>>> coords = np.block([[0, np.arange(200, 300), np.zeros(300 - 200)], [0, np.zeros(300-200), np.arange(200, 300)]])
>>> values = np.random.rand(coords.shape[1])
>>> grid = griddata(coords.T, values, tuple(np.mgrid[:300, :300]))
>>> plt.cla(); plt.imshow(grid); plt.pause(1)
```
<img src="https://github.com/user-attachments/assets/ca21fb08-b2af-4bad-91a3-44d923512fe6" width="500" />
<!--![griddata-diagonal-nans-skip-short-rows](https://github.com/user-attachments/assets/ca21fb08-b2af-4bad-91a3-44d923512fe6)-->

There's actually more NaNs if we skip the bits it knows how to do, which is weird.  Not entirely sure why it isn't symmetric around `i == j` either.

Adding another point to that example at (300, 300) removes all NaNs, (350, 350) moves the NaNs to the edges, and (400, 400) allows a pattern on NaNs similar to the original.

The (300, 300) example indicates the interpolation code works fine if the triangles are only a little obtuse, it's when the biggest angle gets over around 100&deg;-120&deg; that it has problems.

`values = np.zeros_like(coords[0]); values[0] = 1` allows the NaNs to show up nicely, if you don't want to look at the structure of the triangularization.

## Comment 11 — 2024-11-23T04:59:26Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2495314743

```pycon
>>> coords = np.block([[0, np.arange(0, 400), 50-np.arange(0, 400)], [0, np.zeros(400), np.arange(0, 400)]])
>>> values = np.random.rand(coords.shape[1])
>>> grid = griddata(coords.T, values, tuple(np.mgrid[:400, :400]))
>>> plt.cla(); plt.imshow(grid); plt.pause(1)
<matplotlib.image.AxesImage object at 0x6fffedbb3370>
>>> plt.savefig("griddata-diagonal-nans-obtuse-borders.png", bbox_inches="tight")
```
<img src="https://github.com/user-attachments/assets/9c955e2e-6b4e-4927-976a-bfe039bf05b2" width="500" />
<!-- ![griddata-diagonal-nans-obtuse-borders](https://github.com/user-attachments/assets/9c955e2e-6b4e-4927-976a-bfe039bf05b2) -->

Apparently it's not a problem with specifically 90&deg; angles, 135&deg; produces the same kind of NaNs.

## Comment 12 — 2024-11-23T14:47:15Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2495502566

```pydoc
>>> coords = np.block([[0, np.arange(0, 400), 0.5*np.arange(0, 400)], [0, np.zeros(400), np.arange(0, 400)]])
>>> values = np.random.rand(coords.shape[1])
>>> grid = griddata(coords.T, values, tuple(np.mgrid[:400, :400]))
>>> plt.cla(); plt.imshow(grid); plt.pause(1)
```
<!-- ![griddata-diagonal-nans-less-obtuse-borders](https://github.com/user-attachments/assets/42bba010-5951-4d1e-a74b-b7d4715f2536) -->
<img src="https://github.com/user-attachments/assets/42bba010-5951-4d1e-a74b-b7d4715f2536" width="500" />

There are interior NaNs even for less-obtuse triangles.

This looks like a likely place for NaNs to happen, in `LinearNDInterpolator._do_evaluate`:
https://github.com/scipy/scipy/blob/20ece111a2d4a61c05d0f8034b7bae3612d55a8a/scipy/interpolate/_interpnd.pyx#L346-L355

That points to here:
https://github.com/scipy/scipy/blob/20ece111a2d4a61c05d0f8034b7bae3612d55a8a/scipy/spatial/_qhull.pyx#L1470
which (together with the fallback implementations immediately before it in the file) seem to have covered the obvious points of failure.

<!--
My suggestion for the given problem is different.  Given the approach to approximating the background already stated (separate regressions on each side, then interpolation from the regression predictions), my first inclination is to avoid the artifacts resulting from the discontinuities at the corners by fitting the whole frame at once, and using that model for the background of the whole image.  The example shows gentle nonlinearity, so they would want at least quadratic terms in the model, and possibly cubic.

Using quadratic or cubic models in this way might introduce additional extrema in the interior of the image, possibly outside the range of the input data.  It is possible to group the polynomial terms into two groups per degree each with Laplacian zero, so all extrema are on the boundary of the domain where the data are (the groups are `x**2 - y**2` and `x * y` for the quadratic terms, `x**3 - 3 * x * y**2` and `y**3 - 3 * y * x**2` for the cubic terms, and `x**4 + y**4 - 6 * x**2 * y**2` and `x**3 * y - x * y**3` for the quartic terms), and feed those to `curve_fit`.

If they are confident the averaging over the width of the border is enough smoothing (or they stick with separate regressions for each side), I would look into a nearest-neighbor approach first: given the structure, it would be simple to find the distance to the nearest border from any point in the interior of the image and select points within, say, twice that distance to average for a background value at that interior point.  It would likely be best to enforce a minimum number of points in the averaging group to avoid noise near the border.

If they don't like the discontinuities of nearest-neighbor methods, I would look for a package solving the Laplace equation with the given boundary conditions to interpolate from the boundary to the interior of the domain.  (It should be possible to layer exponential interpolation between discrete sine transforms of opposing sides over bilinear interpolation between the four corners for a spectral solution if they want to roll their own, but I haven't managed it.)
-->

## Comment 13 — 2024-12-01T23:26:35Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2510300983

Definitely looking like a problem somewhere in QHull:
<!--
```pycon
>>> import numpy as np
>>> points = np.block([[np.zeros(1), np.arange(200, 300), np.zeros(100)], [np.zeros(1), np.zeros(100), np.arange(200, 300)]]).T
>>> import scipy.spatial
>>> triangulation = scipy.spatial.Delaunay(points)
>>> test_points = np.array([[i, j] for i in range(300) for j in range(300) if 200 <= i + j and i + j < 300])
>>> triangle_number = triangulation.find_simplex(test_points)
>>> np.count_nonzero(triangle_number == -1)
50
>>> test_points[triangle_number == -1, :].sum(1)
array([201, 214, 233, 235, 297, 284, 295, 295, 295, 201, 273, 273, 295, 295, 295, 201, 295, 295, 201,
       295, 201, 295, 295, 295, 201, 295, 295, 201, 295, 201, 201, 295, 201, 295, 201, 201, 295, 295,
       201, 201, 295, 201, 295, 201, 295, 295, 295, 295, 222, 222])
```
-->
```pycon
>>> import numpy as np, scipy.spatial
>>> points = np.block([[np.arange(200, 300), np.zeros(100)], [np.zeros(100), np.arange(200, 300)]]).T
>>> triangulation = scipy.spatial.Delaunay(points)
>>> test_points = np.array([[i, j] for i in range(300) for j in range(300) if 200 <= i + j and i + j < 300])
>>> triangle_number = triangulation.find_simplex(test_points)
>>> np.count_nonzero(triangle_number == -1)
13
>>> test_points[triangle_number == -1, :].sum(1)
array([234, 235, 252, 253, 273, 273, 244, 244, 244, 244, 244, 244, 244])
```

I am not at all familiar with QHull, so I will leave that debugging for someone who does.  I will note that adding an initial point at (0, 0) in `points` (and leaving `test_points` untouched) results in 50 points with triangle not found, which is an oddly large change for a single-point addition to the input that isn't near the queried points, nor the existing problem points.  I would suggest floating-point problems in QHull's fancy parabaloid thing, but I'm not sure how that behavior would change.


As a workaround for the original problem, using the attached [triangle_interpolation.py](https://github.com/user-attachments/files/17970541/triangle_interpolation.txt) to reproduce the problematic corner values as `griddata` models them:
```python
import triangle_interpolation
image_correction = np.where(
    np.isnan(image_correction),
    triangle_interpolation.fill_background_corners_sharp(left, right, top, bottom),
    image_correction
)
# or
has_nans = np.isnan(image_correction)
image_correction[has_nans] = triangle_interpolation.fill_background_corners_sharp(left, right, top, bottom)[has_nans]
```

This might be faster than another round of `interpolate.griddata`.

<!-- The logic looks easy to Cythonize, and might already be compatible with pythran -->


> There are established methods to correct for uneven illumination, and some of them are implemented in scikit image and OpenCV. However, while these methods probably result in more visually pleasing images, they introduce artifacts into the data themselves. In my case, the images are really scientific measurements, and hence these artifacts are not acceptable.

> Filling in a dense boundary seems like the most well-defined task for `griddata`. 

I'm now really *really* curious about what definition OP has in mind and what artifacts they're trying to avoid, given the requirements implied by the various responses.

<!--
> Surely, if `griddata` can't fill in missing values between evenly spaced data points (i.e. grid data), then this is concerning and a bug worth fixing?

`griddata` is mostly designed to put data onto a grid.
-->

## Comment 14 — 2024-12-03T11:29:41Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2514290817

Sorry for not being responsive currently. My wife is on a business trip, which leaves me with a temperamental toddler outside of work hours and very little time.

> I'm now really really curious about what definition OP has in mind and what artifacts they're trying to avoid

The artefacts present in other background correction methods are not particularly interesting. None of the methods I have come across attempt to correct for uneven illumination from a single light source; most compute some sort of local background estimate which invariably results in a "patchy" background estimate, which does not model my issue particularly well. As an example, see the results for a rolling ball correction below:

```python
import numpy as np
import matplotlib.pyplot as plt

from skimage.io import imread
from skimage.restoration import rolling_ball

image = imread("/home/paul/src/coronal_hemisphere_annotation_tool/test_images/uneven_illumination.tif")
minimum_dimension = np.min(image.shape)
correction = rolling_ball(image, radius=minimum_dimension/8)
corrected = image - correction

fig, axes = plt.subplots(1, 3, sharex=True, sharey=True)
axes[0].imshow(image, cmap="gray")
axes[1].imshow(correction, cmap="gray")
axes[2].imshow(corrected, cmap="gray")

axes[0].set_title("Original image")
axes[1].set_title("Background")
axes[2].set_title("Background subtracted")

for ax in axes:
    ax.axis("off")

fig.tight_layout()
fig.savefig("rolling_ball.png")
plt.show()
```

![rolling_ball](https://github.com/user-attachments/assets/6bd8eac9-4da9-42dc-b310-0fc26e94a77d)

Zoom in:

![rolling_ball_detail](https://github.com/user-attachments/assets/b8ba1433-e4d1-44e4-b632-76e1d28327d8)

## Comment 15 — 2024-12-03T12:06:59Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2514379024

There clearly is something going on with qhull. Whether it's a bug or a need for some qhull options, like "QJ", is not immediately clear. Maybe try constructing a Delaunay object explicitly and pass it to LinearNDInterpolator in place of calling it through griddata.

That said, I am going to suggest (again!) to step back and think if triangulation based methods are the one for the job. Is there something in ndimage (esp map_coordinates) that can do the interpolation instead? Mapping the map_coordinates API to a more script interpolate like form can be done along the lines of https://docs.scipy.org/doc/scipy/tutorial/interpolate/ND_regular_grid.html#uniformly-spaced-data

(And indeed, real life takes precedence, it always does)

## Comment 16 — 2024-12-04T03:48:28Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2516110402

> > I'm now really really curious about what definition OP has in mind and what artifacts they're trying to avoid
> 
> The artefacts present in other background correction methods are not particularly interesting. None of the methods I have come across attempt to correct for uneven illumination from a single light source; most compute some sort of local background estimate which invariably results in a "patchy" background estimate, which does not model my issue particularly well. As an example, see the results for a rolling ball correction below:
> 

If it's patchiness that's the concern, is there some reason you're not trying regression?  A bilinear regression (`background = a00 + a10 * x + a01 * y + a11 * x * y`) seems to do fairly well when fitted to the mean of the boundary; a biquadratic regression (`background = a00 + a10 * x + a20 * x**2 + a01 * y + a11 * x * y + a21 * x**2 * y + a02 * y**2 + a12 * x * y**2 + a22 * x**2 * y**2`) does *very* poorly with just the boundary-mean values, though it does fine with the full fifty points of the border.  I tried a bicubic regression, but it turned out weird both ways, and I get nervous about higher degree polynomials, especially with the potential for introducing new extrema in the interior of the domain.  (EDIT: apparently biquadratic regression is only weird with the one-pixel boundary-mean values if I'm not careful with the corners.  Making the corners the average of 50x50 squares instead of a 50x1 line fixed that).

I should probably mention my metric here is prediction of background values not included in the 50-pixel border, since the sample seems irregularly-shaped enough to leave nice big patches here and there (plot image - background, `vmin=-frame.max(); vmax=frame.max(); cmap="RdBu"`).  I did notice some horizontal striping in the sample, but I decided to ignore that (probably the way to deal with it would be an adaptive band-block filter: 2d FFT, look for a sharp peak somewhere in the high-frequency section, then cut that peak down closer to neighboring values before transforming back).

I then tried grouping the terms of constant degree so the result would have Laplacian zero, so all extrema would be on the boundary, where the data constraint is: `background = a00 + a10 * x + a11 * y + a20 * (x**2-y**2) + a21 * x * y + a30 * (x**3 - 3 * x * y**2) + a31 * (y**3 - 3 * y * x**2) + a40 * (x**4 + y**4 - 6 * x**2 * y**2) + a41 * (x**3 * y - x * y**3)`.  This produced a solution largely indistinguishable from the bilinear regression.

I tried purpose-building some solutions based on the Laplace equation or a simple model of what specularly-reflected illumination from a point source might look like, but those turned out much worse than the regressions.  I briefly looked at `skimage.restoration.inpaint_biharmonic` (fed the one-pixel boundary-mean data), but it took longer than I felt like waiting, so I went back to tinkering with my own stuff.

I don't know how well this generalizes to your other images, but fitting a bilinear regression to the averaged boundary has the advantage of being fairly simple, computationally cheap, and amenable to confidence intervals if you want an estimate of how sure the regression is of the prediction of the background in the interior.  I also like that there's no chance of discontinuities at the corners.

The numerics might be a bit cleaner if you do
```python
i, j = np.mgrid[:height, :width]
x = (j - width / 2) / (width / 2)
y = (i - height / 2) / (height / 2)
is_edge = (i == 0) | (j == 0) | (i == height - 1) | (j == width - 1)
x_frame = x[is_edge]
y_frame = y[is_edge]
```
and use those `x_frame` and `y_frame` values to fit the regression and the `x` and `y` values to get the background.  (`numpy.polynomial` has functions to fit 1D polynomials, but does not seem to have the ability to fit 2D polynomials, at least not Chebyshev or Legendre polynomials.  It does have the ability to evaluate 2D-polynomials, so maybe `curve_fit` can do the heavy 

[... cut by evals/fetch.py ...]

## Comment 17 — 2024-12-07T19:29:38Z — https://github.com/scipy/scipy/issues/21910#issuecomment-2525286881

I tried adding a bi-quartic regression, as well as a quintic regression grouped to have zero laplacian, using [fit-uneven-illumination.py.txt](https://github.com/user-attachments/files/18049273/fit-uneven-illumination.py.txt) and [poly2d.py.txt](https://github.com/user-attachments/files/18049274/poly2d.py.txt) with the triangular interpolation code from earlier.  It did not go well:

![image-minus-background](https://github.com/user-attachments/assets/e299da35-1b23-411f-ba48-bb90f3cf27a7)

The first number in the titles indicates how many regressions happened, one for all borders at once, or one for each border individually for four in total.  The last number in the title indicates whether the regression was fit to every point in the border, or just the mean across the width of the border (except where two borders intersect where the mean is over the whole intersection).
Ideally we want most of the background to be white, except for the sample, which should be blue.  I think the high-order polynomials ran into roundoff error, and will look into re-scaling the coordinates to avoid that.
