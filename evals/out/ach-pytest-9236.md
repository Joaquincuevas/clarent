# ACH: pytest #9236: LogCaptureHandler removed from root logger when gc.collect() runs inside a test using caplog

**Question:** Why does gc.collect() inside test_a_test_with_caplog remove the LogCaptureHandlers from the root logger, so that caplog.messages stays empty, when a previous xfail test and a no-op hookwrapper in conftest.py are present?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): h1, h3, h4 (margin over the next: 12)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **h1** The conftest hookwrapper re-raises the failing test's exception through outcome.get_result(). This creates a reference cycle (traceback, frames, outcome) that keeps the _runtest_for frame and its catching_logs `with` blocks alive. The contexts therefore exit only when the cyclic GC runs, and the exit removes the handlers from the root logger. | 0 | alive | — |
| 1 | **h3** The logging plugin's own generator-based pytest_runtest_call hookwrapper (yield inside `with catching_logs`) is left suspended and never resumed to completion when the exception propagates through the wrapper chain. GC later closes the generator (GeneratorExit), which runs catching_logs.__exit__ and removes handlers from the root logger while another test is running. | 0 | alive | — |
| 1 | **h4** The behaviour is specific to the Python 3.8.3 / macOS interpreter's garbage collection or generator finalization and would not occur on newer Python versions. | 0 | alive | — |
| 1 | **h6** Something else, such as an interaction with pluggy hook calling or with the live-logging/file handlers, that none of the other hypotheses covers. | 0 | catch-all | — |
| 2 | **h2** pytest's own xfail and report handling of the failed test (excinfo kept in CallInfo/report) creates the reference cycle. This is independent of the conftest hookwrapper, which is incidental. | 12 | contested | e4 |
| 3 | **h5** The LogCaptureHandler objects themselves are garbage collected because nothing holds a strong reference to them, as the issue title suggests. | 45 | refuted | e5, e6, e7, e1 |

## Matrix

| Evidence | weight | h1 | h2 | h3 | h4 | h5 | h6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **e1** With the MWE, root.handlers printed before gc.collect() contains two LogCaptureHandler entries. After gc.collect() only _LiveLoggingNullHandler and _FileHandler remain. logger.error('TEST') then leaves caplog.messages empty (IndexError). _(https://github.com/pytest-dev/pytest/issues/9236)_ | 9 | C | C | C | N | I | N |
| **e2** The reporter states that removing the gc.collect() call from the test makes it pass. _(https://github.com/pytest-dev/pytest/issues/9236)_ | 6 | C | C | C | C | C | N |
| **e3** The reporter says the earlier test must be an xfail: the error is not hit if it is an empty pass. _(https://github.com/pytest-dev/pytest/issues/9236)_ | 6 | C | CC | C | N | N | N |
| **e4** The reporter says the conftest hookwrapper, although a no-op that only yields and calls outcome.get_result(), is required to hit the issue. _(https://github.com/pytest-dev/pytest/issues/9236)_ | 6 | CC | II | C | N | N | N |
| **e5** A commenter reproduced the failure. They report that when gc.collect() is called in test_a_test_with_caplog, the __exit__ of the catching_logs context created for the call phase of test_other_test runs and removes that handler and the other one from the root logger. _(https://github.com/pytest-dev/pytest/issues/9236#issuecomment-962515313)_ | 6 | C | C | C | N | II | N |
| **e6** The same commenter reports that gc.collect() deterministically triggers the __exit__ of a catching_logs instance created in a previous test, in the middle of the later test. _(https://github.com/pytest-dev/pytest/issues/9236#issuecomment-962517594)_ | 6 | C | C | C | N | II | N |
| **e7** The commenter reports that in the call phase of test_other_test, the __exit__ methods of the two catching_logs contexts in _runtest_for are not called immediately, only when gc.collect() is called. _(https://github.com/pytest-dev/pytest/issues/9236#issuecomment-962518815)_ | 6 | CC | CC | CC | N | II | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| e4 | diagnostic | 2 | 12 |
| e5 | diagnostic | 2 | 12 |
| e6 | diagnostic | 2 | 12 |
| e7 | diagnostic | 2 | 12 |
| e1 | diagnostic | 1 | 9 |
| e2 | supports-only | 0 | 0 |
| e3 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: e2, e3. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **e4** the leader becomes: h1, h2, h3, h4

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **t1** PROPOSED: Run the unchanged MWE on pytest 6.2.5 under a newer Python (for example 3.10 or 3.11), on Linux as well. Outcome rated: the failure still occurs. | 13.5 | h1, h3, h2 | h4 |
| **t2** PROPOSED: Change the conftest hookwrapper to only `yield` without calling outcome.get_result(). Outcome rated: the failure still occurs. | 13.5 | h2 | h1 |
| **t4** PROPOSED: In the later test, call gc.set_debug(gc.DEBUG_SAVEALL), then gc.collect(), then inspect gc.garbage and gc.get_referrers for the frame of _runtest_for and for generator objects of the logging plugin's pytest_runtest_call. Outcome rated: gc.garbage contains a suspended generator or frame belonging to the logging plugin's hookwrapper, which holds the catching_logs contexts. | 9.0 | h1, h3, h2 | — |
| **t3** PROPOSED: Replace the xfail test with a plain failing test (no xfail marker), keeping the hookwrapper and gc.collect(). Outcome rated: the earlier test is reported as a failure and caplog still ends up empty in the later test. | 6.0 | h1, h3 | h2 |
| **t5** PROPOSED: Print id() of the handlers in logging.root.handlers during test_other_test's call phase and again in test_a_test_with_caplog. Outcome rated: the handlers removed at gc.collect() are the same objects that were installed for the earlier test, not new objects collected from memory. | 3.0 | h1, h3, h2 | — |

## Warnings

- h2 passes the refutation threshold on a single item (e4), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check e4 and its rating.
- h6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing e4 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
