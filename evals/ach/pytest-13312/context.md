# [regression][8.2.2] `KeyError` sometimes crashes test collection on PyPy while reordering fixtures

Source: https://github.com/pytest-dev/pytest/issues/13312 (opened 2025-03-19T19:21:20Z). Everything below is copied verbatim from the thread, up to 2025-04-11T09:50:01Z (exclusive).

## Issue body

So @bdraco was adding new tests in https://github.com/aio-libs/multidict/pull/1072. And it worked at first. But they had readability problems, and I added a few refactoring commits on top. And that's when things went south.

The first version of the tests made use of `@pytest.mark.parametrize` which I later converted into a parametrized fixture. That specific fixture depends on `request: pytest.FixtureRequest`, but doesn't depend on anything else we have declared in `conftest.py`.

The params set uses a trick that @The-Compiler has shown in his EuroPython 2023 workshop — wrapping them in dataclasses featuring `__str__()` interface. Not sure if that's relevant, though.


So the traceback I'm talking about is only happening on PyPy and looks like this:
```console
Run python -Im pytest tests -v --cov-report xml --junitxml=.test-results/pytest/test.xml --no-c-extensions
============================= test session starts ==============================
platform linux -- Python 3.9.19[pypy-7.3.16-final], pytest-8.3.5, pluggy-1.5.0 -- /opt/hostedtoolcache/PyPy/3.9.19/x64/bin/python
codspeed: 3.2.0 (disabled, mode: walltime, timer_resolution: 1.0ns)
cachedir: .pytest_cache
rootdir: /home/runner/work/multidict/multidict
configfile: pytest.ini
plugins: cov-6.0.0, codspeed-3.2.0
collecting ... collected 1161 items
INTERNALERROR> Traceback (most recent call last):
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/_pytest/main.py", line 283, in wrap_session
INTERNALERROR>     session.exitstatus = doit(config, session) or 0
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/_pytest/main.py", line 336, in _main
INTERNALERROR>     config.hook.pytest_collection(session=session)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/pluggy/_hooks.py", line 513, in __call__
INTERNALERROR>     return self._hookexec(self.name, self._hookimpls.copy(), kwargs, firstresult)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/pluggy/_manager.py", line 120, in _hookexec
INTERNALERROR>     return self._inner_hookexec(hook_name, methods, kwargs, firstresult)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/pluggy/_callers.py", line 139, in _multicall
INTERNALERROR>     raise exception.with_traceback(exception.__traceback__)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/pluggy/_callers.py", line 122, in _multicall
INTERNALERROR>     teardown.throw(exception)  # type: ignore[union-attr]
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/_pytest/logging.py", line 790, in pytest_collection
INTERNALERROR>     return (yield)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/pluggy/_callers.py", line 122, in _multicall
INTERNALERROR>     teardown.throw(exception)  # type: ignore[union-attr]
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/_pytest/warnings.py", line 121, in pytest_collection
INTERNALERROR>     return (yield)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/pluggy/_callers.py", line 122, in _multicall
INTERNALERROR>     teardown.throw(exception)  # type: ignore[union-attr]
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/_pytest/config/__init__.py", line 1417, in pytest_collection
INTERNALERROR>     return (yield)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/pluggy/_callers.py", line 103, in _multicall
INTERNALERROR>     res = hook_impl.function(*args)
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/_pytest/main.py", line 347, in pytest_collection
INTERNALERROR>     session.perform_collect()
INTERNALERROR>   File "/opt/hostedtoolcache/PyPy/3.9.19/x64/lib/pypy3.9/site-packages/_pytest

[... cut by evals/fetch.py ...]

## Comment 1 — 2025-03-20T07:40:43Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2739472101

i believe we may need to report this to pypy as well

## Comment 2 — 2025-04-01T07:21:33Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2768422828

CC @mattip, @cfbolz

## Comment 3 — 2025-04-01T09:25:45Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2768742810

Oh, I forgot to notify PyPy 🤦‍♂️. Thanks for tagging them!

## Comment 4 — 2025-04-10T09:56:35Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792207199

i suspect the key differerenve is somewhere in https://github.com/pypy/pypy/blob/branches/release-pypy3.10-v7.x/pypy/module/_collections/app_odict.py

## Comment 5 — 2025-04-10T10:04:22Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792227618

Unfortunately, debugging RPython is above my pay grade. It would be interesting to find out when duplicate keys get introduced, but at least at a first glance, nothing stands out. Most of the code is calling into `dict` superclass, and `move_to_end()` is literally `del` + set again.

## Comment 6 — 2025-04-10T10:08:27Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792238692

it may be possible the exact behavior is dependent on the dictionary strategy in pypy
i wonder if there is a potential minimal testcase we can invent -

## Comment 7 — 2025-04-10T11:32:48Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792443143

The above was the minimum I could come up with. At some point, deselecting one more test was making it work. So I gave up for the time being...

I thought that maybe it's PyPy's GC mechanism that influences this again. But I also don't know how to troubleshooting that.

## Comment 8 — 2025-04-10T11:38:02Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792455135

My guess would be that the key to reproducing it would be figuring out how did it manage to end up with a duplicate key.

## Comment 9 — 2025-04-10T11:56:14Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792497662

a fine hack to validate would be if using a dict plus `d[item]  =d.pop(item)`would solve it better

## Comment 10 — 2025-04-10T12:06:10Z — https://github.com/pytest-dev/pytest/issues/13312#issuecomment-2792521400

> My guess would be that the key to reproducing it would be figuring out how did it manage to end up with a duplicate key.

Yep, that's exactly what I can't wrap my head around. And staring at the PyPy source code has given me exactly zero clarity 🤷‍♂️
