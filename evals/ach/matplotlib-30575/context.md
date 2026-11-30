# [Bug]: Regression in widget behavior

Source: https://github.com/matplotlib/matplotlib/issues/30575 (opened 2025-09-17T14:22:19Z). Everything below is copied verbatim from the thread, up to 2025-09-20T23:58:56Z (exclusive).

## Issue body

As of https://github.com/matplotlib/matplotlib/pull/29855 (according to `git bisect`) on nightly wheels in MNE-Python we [now see](https://github.com/mne-tools/mne-python/actions/runs/17794760025/job/50579948170?pr=13423#step:19:6189):
```
_____________________ test_plot_raw_selection[matplotlib] ______________________
mne/viz/tests/test_raw.py:418: in test_plot_raw_selection
    fig._fake_keypress(sel_fig.mne.close_key, fig=sel_fig)
mne/viz/_mpl_figure.py:2249: in _fake_keypress
    _fake_keypress(fig, key)
mne/viz/utils.py:813: in _fake_keypress
    fig.canvas.callbacks.process(
/opt/hostedtoolcache/Python/3.13.7/x64/lib/python3.13/site-packages/matplotlib/cbook.py:365: in process
    func(*args, **kwargs)
/opt/hostedtoolcache/Python/3.13.7/x64/lib/python3.13/site-packages/matplotlib/widgets.py:2338: in on_key_press
    self.clear()
/opt/hostedtoolcache/Python/3.13.7/x64/lib/python3.13/site-packages/matplotlib/widgets.py:2383: in clear
    self.update()
/opt/hostedtoolcache/Python/3.13.7/x64/lib/python3.13/site-packages/matplotlib/widgets.py:2240: in update
    self.canvas.restore_region(self.background)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AttributeError: 'FigureCanvasBase' object has no attribute 'restore_region'
```
Locally I can see:
```
../matplotlib/lib/matplotlib/widgets.py:2221: in update
    self.canvas.restore_region(self.background)
E   AttributeError: 'FigureCanvasBase' object has no attribute 'restore_region'
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> entering PDB >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> PDB post_mortem (IO-capturing turned off) >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
> /home/larsoner/python/matplotlib/lib/matplotlib/widgets.py(2221)update()
-> self.canvas.restore_region(self.background)
(Pdb) p type(self)
<class 'matplotlib.widgets.LassoSelector'>
(Pdb) p self.canvas
<matplotlib.backend_bases.FigureCanvasBase object at 0x7f47ede5ca50>
(Pdb) u
(Pdb) u
(Pdb) u
(Pdb) u
> /home/larsoner/python/mne-python/mne/viz/utils.py(813)_fake_keypress()
-> fig.canvas.callbacks.process(
(Pdb) p fig
<MNESelectionFigure size 300x700 with 3 Axes>
```
[`MNESelectionFigure`](https://github.com/mne-tools/mne-python/blob/662fb510097e38667a342e41fa525330154c5f74/mne/viz/_mpl_figure.py#L275) subclasses [`MNEFigure`](https://github.com/mne-tools/mne-python/blob/662fb510097e38667a342e41fa525330154c5f74/mne/viz/_mpl_figure.py#L85) which subclasses `matplotlib.figure.Figure`.

I'm hoping this is enough to see the problem and know the solution. But if not, let me know and I'll take the time to whittle this down to a MWE! There might also be some way we are misusing/simulating keypresses in tests or something, but we haven't changed that code in years AFAIK so if this breaks things for us I wouldn't be surprised if it breaks things for others, too.

## Comment 1 — 2025-09-17T22:03:20Z — https://github.com/matplotlib/matplotlib/issues/30575#issuecomment-3304690109

This is what we describe in the What's New entry:

> Additionally, the swapping of the canvas currently does not play well with
> blitting of matplotlib widgets; in such cases either deactivate blitting or do not
> continue to use the figure (e.g. saving it after closing the window).

and tracked in #30503.

The first failing tests fails on this line: https://github.com/mne-tools/mne-python/blob/662fb510097e38667a342e41fa525330154c5f74/mne/viz/tests/test_raw.py#L418
From a quick look, I think you code is valid and a proper fix must be on our side. As a workaround, you could set `useblit=False` on the widgets in your test - I assume they do not really depend on active blitting.
