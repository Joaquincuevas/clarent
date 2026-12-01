# ACH: matplotlib #30575: LassoSelector.update() raises AttributeError 'FigureCanvasBase' has no attribute 'restore_region' after PR #29855

**Question:** Why does LassoSelector.clear()/update() in MNE-Python's test_plot_raw_selection fail with AttributeError on FigureCanvasBase.restore_region on matplotlib nightly, and where does the fix belong?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 6)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** PR #29855 swaps the figure's canvas to a plain FigureCanvasBase when the window is closed. A blitting widget (useblit=True) keeps using the swapped canvas, which has no restore_region. This is the known issue #30503, and the fix belongs in matplotlib. | 0 | alive | — |
| 2 | **H2** The MNE test sends a fake key press to a figure that was already closed or destroyed (close_key pressed, then more events processed). The failure comes from the test sequence, not from normal use. | 6 | refuted | E7, E5 |
| 3 | **H6** Something else (for example a different change in the same PR range, backend-specific behaviour, or test ordering/state leakage). | 9 | catch-all | E6 |
| 4 | **H4** A bug in widgets.py itself: clear() calls update() without checking that the canvas supports blitting or that a background exists. This is independent of the canvas swap, and a guard in the widget would fix it. | 15 | refuted | E6, E1 |
| 4 | **H5** MNESelectionFigure/MNEFigure (Figure subclasses) override or interact with canvas handling, so the swap in #29855 behaves differently for them than for plain Figures. | 15 | refuted | E6, E7, E5 |
| 5 | **H3** The LassoSelector was created while the figure already had a bare FigureCanvasBase (for example headless or non-interactive test setup), so it cached a canvas without blit support from the start. The swap on close is not involved. | 17 | refuted | E6, E1, E5 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** The reporter says git bisect points to matplotlib PR #29855 as the first bad change, seen on nightly wheels in MNE-Python CI. _(https://github.com/matplotlib/matplotlib/issues/30575)_ | 6 | C | N | I | I | N | N |
| **E2** The traceback runs fake keypress -> callbacks.process -> widgets.py on_key_press -> clear -> update -> self.canvas.restore_region(self.background), raising AttributeError: 'FigureCanvasBase' object has no attribute 'restore_region'. _(https://github.com/matplotlib/matplotlib/issues/30575)_ | 9 | C | C | C | C | C | N |
| **E3** In the post-mortem PDB session, type(self) is matplotlib.widgets.LassoSelector and self.canvas is a bare matplotlib.backend_bases.FigureCanvasBase. The fig in the test frame is an MNESelectionFigure. _(https://github.com/matplotlib/matplotlib/issues/30575)_ | 9 | C | C | C | N | N | N |
| **E4** MNESelectionFigure subclasses MNEFigure, which subclasses matplotlib.figure.Figure. The reporter links the class definitions but shows no canvas-related overrides. _(https://github.com/matplotlib/matplotlib/issues/30575)_ | 2 | N | N | N | N | C | N |
| **E5** The reporter states the MNE test/keypress-simulation code has not changed in years as far as they know, and that it may also break other users. _(https://github.com/matplotlib/matplotlib/issues/30575)_ | 2 | C | I | I | C | I | N |
| **E6** A maintainer says the What's New entry for the canvas swap already warns that swapping does not play well with blitting of matplotlib widgets, and that this is tracked in #30503. _(https://github.com/matplotlib/matplotlib/issues/30575#issuecomment-3304690109)_ | 9 | CC | N | I | I | I | I |
| **E7** The maintainer identifies the first failing line as test_raw.py#L418 (the close_key press on sel_fig). From a quick look, they judge the MNE code valid and say the fix must be on the matplotlib side. _(https://github.com/matplotlib/matplotlib/issues/30575#issuecomment-3304690109)_ | 4 | C | I | N | C | I | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E6 | diagnostic | 1 | 9 |
| E1 | diagnostic | 1 | 6 |
| E7 | diagnostic | 1 | 4 |
| E5 | diagnostic | 1 | 2 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E2, E3, E4. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** Test: in the failing MNE test, print type(selector.canvas) right after the LassoSelector is created and again just before the close_key press. Result considered: it is a real backend canvas at creation and FigureCanvasBase only after the close/swap. | 18.0 | H1, H2 | H3 |
| **T3** Test: write a minimal script with a plain matplotlib.figure.Figure under pyplot using an interactive or Agg backend. Create LassoSelector(useblit=True), close the window or call plt.close, then fire a key_press_event that triggers clear(). Result considered: the same AttributeError appears without any MNE code. | 18.0 | H1, H2, H4 | H5, H3 |
| **T4** Test: in the MWE from T3, fire the same key press while the figure is still open (before any close). Result considered: no error, so the failure requires the post-close state. | 18.0 | H1, H2 | H4, H3 |
| **T2** Test: construct the LassoSelector with useblit=False in the MNE selection figure (the maintainer's workaround) and rerun test_plot_raw_selection on the nightly wheel. Result considered: the test passes. | 13.5 | H1, H4, H5, H3 | H2 |
| **T5** Test: run the MNE test on matplotlib at the commit just before the merge of PR #29855 and at the merge commit, with an unchanged MNE checkout, and compare. Result considered: it passes before and fails after. | 12.0 | H1, H2, H5 | H4, H3 |

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
