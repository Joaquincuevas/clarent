# `LogCaptureHandler` can be garbage collected when `caplog` fixture is in use

Source: https://github.com/pytest-dev/pytest/issues/9236 (opened 2021-10-25T07:43:48Z). Everything below is copied verbatim from the thread, up to 2021-11-09T21:46:49Z (exclusive).

## Issue body

- [x] a detailed description of the bug or problem you are having

In our tests we have had issues with the `caplog` fixture not correctly saving every log into `caplog.messages` and `caplog.records`. From what I can tell, the underlying issue is that in some circumstances the `LogCaptureHandler`s that `caplog` relies on can get garbage collected.

There seem to be a lot of issues in this area (#5160, #8977,  #7335 etc.), but I'm not sure if any of them are the specific case that I have experienced.

- [x] minimal example if possible

Some debugging has got me to the stage where I have a MWE that reproduces the problem:

`test.py`:

```python
import gc
import logging
import sys

import pytest

logging.basicConfig()
logger = logging.getLogger()


# No idea why this test must be an xfail, but we do not hit the error if this is an empty pass
@pytest.mark.xfail
def test_other_test():
    assert False


def test_a_test_with_caplog(caplog):
    print(logging.root.handlers)
    gc.collect()
    print(logging.root.handlers)
    logger.error("TEST")
    assert caplog.messages[0] == "TEST", caplog.messages
```

`conftest.py`:

```python
# It is unclear if this makes a difference (as the number of objects is so small we would be
# unlikely to hit a GC anyway)
# import gc
# gc.disable()

import pytest


# Despite this being a noop, it is required to hit the issue
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    outcome = yield
    outcome.get_result()
```

If you run `pytest test.py`, then it fails with the following:

```bash
❯ pytest test.py
======================================================== test session starts ========================================================
platform darwin -- Python 3.8.3, pytest-6.2.5, py-1.10.0, pluggy-1.0.0
rootdir: /Users/james/code/pytest_example
collected 2 items                                                                                                                   

test.py xF                                                                                                                    [100%]

============================================================= FAILURES ==============================================================
______________________________________________________ test_a_test_with_caplog ______________________________________________________

caplog = <_pytest.logging.LogCaptureFixture object at 0x1024ebc10>

    def test_a_test_with_caplog(caplog):
        print(logging.root.handlers)
        gc.collect()
        print(logging.root.handlers)
        logger.error("TEST")
>       assert caplog.messages[0] == "TEST", caplog.messages
E       IndexError: list index out of range

test.py:22: IndexError
------------------------------------------------------- Captured stdout call --------------------------------------------------------
[<_LiveLoggingNullHandler (NOTSET)>, <_FileHandler /dev/null (NOTSET)>, <LogCaptureHandler (NOTSET)>, <LogCaptureHandler (NOTSET)>]
[<_LiveLoggingNullHandler (NOTSET)>, <_FileHandler /dev/null (NOTSET)>]
====================================================== short test summary info ======================================================
FAILED test.py::test_a_test_with_caplog - IndexError: list index out of range
=================================================== 1 failed, 1 xfailed in 0.04s ====================================================
```

However, if you remove the `gc.collect()` call from the test, it passes:

```bash
❯ pytest test.py
======================================================== test session starts ========================================================
platform darwin -- Python 3.8.3, pytest-6.2.5, py-1.10.0, pluggy-1.0.0
rootdir: /Users/james/code/pytest_example
collected 2 items                                                                                                                   

test.py x

[... cut by evals/fetch.py ...]

## Comment 1 — 2021-11-06T21:57:54Z — https://github.com/pytest-dev/pytest/issues/9236#issuecomment-962515313

It is impressive that you managed to create a MWE for this issue.!

I've just tested your MWE and I can reproduce your reported issue 👍🏿. I also had a quick look at the code and did some test, however I don't yet know where the problem is.

What I know so far is that when `_runtest_for` is called with `when='call'` and `item=<Function test_other_test>`, the `__enter__` of `catching_logs` ctx adds the `LogCaptureHandler` for the caplog-handler instance to the handlers of the root-logger. Exactly for this instance of the catching_logs ctx `__exit__` is called and the handler (together with the other handler) is removed from the root logger when `gc.collect()` is called in `test_a_test_with_caplog` in your MWE. Don't ask me why.

## Comment 2 — 2021-11-06T22:22:24Z — https://github.com/pytest-dev/pytest/issues/9236#issuecomment-962517594

So: `gc.collect()` deterministically triggers the `__exit__` of a `catching_logs` instance (created in a previous test), which then removes a handler from the root-loggers handlers in the middle of `test_a_test_with_caplog`. Maybe someone else can figure out why this happens.

## Comment 3 — 2021-11-06T22:36:19Z — https://github.com/pytest-dev/pytest/issues/9236#issuecomment-962518815

It's me again. In the `call` phase of `test_other_test` (the one that raises an AssertionError), the `__exit__` methods of the two `catching_logs` contexts in `_runtest_for` are not called at least not immediately, but only when `gc.collect()` is called.
