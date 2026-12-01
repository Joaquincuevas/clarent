# ACH: scipy.interpolate.griddata returns NaNs inside the convex hull for a dense rectangular-frame point set

**Question:** Why do griddata(method='linear'/'cubic') and the underlying Delaunay triangulation return NaN / no simplex for query points that lie inside the convex hull of a dense, duplicate-free, NaN-free frame of points?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H4 (margin over the next: 18)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Point location (find_simplex / barycentric test) misses query points in near-degenerate sliver or very obtuse triangles because of roundoff and the eps tolerance. The triangulation is valid but lookup returns -1. | 0 | alive | — |
| 1 | **H4** Qhull returns an incomplete or invalid Delaunay triangulation for nearly collinear dense boundary points (gaps or missing facets in the hull coverage). Default options lack joggle or precision handling such as QJ. | 0 | alive | — |
| 1 | **H6** Something else not listed above. | 0 | catch-all | — |
| 2 | **H5** The bug is specific to LinearNDInterpolator/CloughTocher evaluation code (_do_evaluate, query points exactly on shared edges or vertices of the regular grid) and not to scipy.spatial.Delaunay itself. | 18 | contested | E8 |
| 3 | **H2** Size-related failure: int32 overflow in Qhull for large inputs (scipy issue 13037) makes the triangulation or lookup fail. | 64 | refuted | E4, E8, E5, E6, E3 |
| 4 | **H3** The input is at fault: the user's data contain NaNs or duplicate points, or the curve fitting introduced bad values. | 78 | refuted | E4, E8, E5, E6, E7, E2, E1 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter states griddata with linear and cubic returns NaNs; the data points are the frame of the image, with no NaNs or duplicate points. A second interpolation pass fills the NaNs. _(https://github.com/scipy/scipy/issues/21910)_ | 4 | C | N | I | C | C | N |
| **E2** Passing only left+right borders, or only top+bottom borders, gives no NaNs. All four borders together give NaNs. _(https://github.com/scipy/scipy/issues/21910#issuecomment-2488397161)_ | 6 | C | N | I | C | N | N |
| **E3** The test image is 1250 x 1500 pixels (< 2^21), which the reporter argues is too small for the int32 overflow of issue 13037. _(https://github.com/scipy/scipy/issues/21910#issuecomment-2488407699)_ | 4 | N | I | N | N | N | N |
| **E4** A frame of 481 x 321 pixels with random border values gives 2 NaNs, both on the right border at locations that were input points. The result is seed independent. _(https://github.com/scipy/scipy/issues/21910#issuecomment-2488732663)_ | 9 | C | II | II | C | C | N |
| **E5** A 300x300 query grid with an L-shaped border of 750 points gives 7 NaNs along diagonals. Changing the query grid spacing to 0.9 removes most of them, though some remain near the top border and near the bottom point. _(https://github.com/scipy/scipy/issues/21910#issuecomment-2492833994)_ | 6 | C | II | II | N | CC | N |
| **E6** Adding a single point at (300,300) to the L-shaped example removes all NaNs. A point at (350,350) moves the NaNs to the edges. A point at (400,400) gives a pattern similar to the original. Triangle shape (obtuse angle) appears to matter. _(https://github.com/scipy/scipy/issues/21910#issuecomment-2492833994)_ | 6 | C | II | II | C | N | N |
| **E7** NaNs also appear with a 135-degree border and with less obtuse triangles (border at slope 0.5), so a 90-degree corner is not required. _(https://github.com/scipy/scipy/issues/21910#issuecomment-2495502566)_ | 4 | C | N | II | C | C | N |
| **E8** With scipy.spatial.Delaunay alone (no interpolator), find_simplex returns -1 for 13 query points inside the hull for the points (200..300,0) and (0,200..300). Adding an initial point (0,0) raises this to 50, even though that point is not near the failing ones. _(https://github.com/scipy/scipy/issues/21910#issuecomment-2510300983)_ | 9 | C | II | II | C | II | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E4 | diagnostic | 2 | 18 |
| E8 | diagnostic | 2 | 18 |
| E5 | diagnostic | 2 | 12 |
| E6 | diagnostic | 2 | 12 |
| E7 | diagnostic | 2 | 8 |
| E2 | diagnostic | 1 | 6 |
| E1 | diagnostic | 1 | 4 |
| E3 | diagnostic | 1 | 4 |

## Sensitivity (what if this evidence is wrong?)

- Without **E8** the leader becomes: H1, H4, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T2** PROPOSED: for the points where find_simplex returns -1, compute barycentric coordinates against every simplex in Delaunay.simplices (brute force, exact or extended precision). Prediction rated: some simplex contains the point, so the triangulation is complete and only the lookup fails. | 18.0 | H1 | H4, H5 |
| **T3** PROPOSED: compare the summed simplex areas of Delaunay(points) with the convex hull area (ConvexHull.volume) for the failing examples. Prediction rated: a significant area deficit (gaps in coverage). | 18.0 | H4 | H1, H5 |
| **T4** PROPOSED: evaluate the same Delaunay/LinearNDInterpolator on query points shifted by a non-lattice offset (e.g. +0.5 and +0.37 in both axes) and count NaNs among points not on the border lattice. Prediction rated: NaNs vanish or drop sharply, which points to lattice-aligned edge/vertex hits. | 9.0 | H1, H5 | H4 |
| **T1** PROPOSED: build Delaunay with default options and with Qhull option 'QJ' (joggle) on the 300x300 L-shaped example and count find_simplex == -1. Rating is what each hypothesis predicts if NaNs disappear with QJ. | 13.5 | H1, H4 | H5 |
| **T5** PROPOSED: run the 481x321 frame example after rescaling coordinates (e.g. divide by 1000 or normalize to [0,1]) and after a tiny rigid rotation, then compare the NaN set. Prediction rated: the NaN set changes with scaling or rotation (roundoff-dependent). | 2.0 | H1, H4, H5 | — |

## Warnings

- H5 passes the refutation threshold on a single item (E8), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E8 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E8 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
