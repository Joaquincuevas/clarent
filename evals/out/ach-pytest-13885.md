# ACH: Autouse fixture defined inside a unittest.TestCase runs even though the class is skipped with unittest.skipIf

**Question:** Why does an autouse fixture defined inside a TestCase class decorated with unittest.skipIf(True) execute during setup in pytest 8.1.0 and later, when the same test is reported as skipped in 8.0.2 and earlier?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H4 (margin over the next: 15)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Regression from #11780 (commit c8792bd, first released in 8.1.0): it changed how fixtures defined in unittest TestCase classes are collected or injected, so they now run in pytest's setup phase before unittest's own skip handling takes effect. | 0 | alive | — |
| 1 | **H4** Before 8.1.0 the fixture method on the TestCase was registered or applied only through unittest's own per-test path (TestCaseFunction setup), which a class-level skip bypassed. After the change it is registered as a regular pytest fixture on the class, so it is requested by every item regardless of unittest skip markers. | 0 | alive | — |
| 2 | **H5** Something else (for example an interaction with fixture-closure computation, an argument-name or self-binding detail, or a different change between 8.0.2 and 8.1.0). | 9 | catch-all | E5 |
| 3 | **H2** Long-standing design: pytest does not check unittest's __unittest_skip__ before fixture setup, so autouse fixtures always run for skipIf-decorated classes, unlike pytest.mark.skip, which is evaluated before fixtures. Only the placement of the fixture (in the class vs. at module level) changed what is observed. | 15 | refuted | E5, E4 |
| 4 | **H3** Environment, configuration or plugin differences between reporters (setup.cfg, conftest, plugins, Python version) explain the conflicting results; pytest's behaviour itself is unchanged. | 24 | refuted | E5, E4 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** Reporter states that on pytest 8.4.2 a skipIf(True) TestCase with an in-class autouse fixture containing assert 0 hits the assert although all tests are skipped. Replacing unittest skipIf with pytest.mark.skipif avoids the problem. _(https://github.com/pytest-dev/pytest/issues/13885)_ | 6 | C | C | N | C | N |
| **E2** On pytest 7.4.4 (also reported for 7.0.0 and 6.2.5), a commenter reproduces an ERROR at setup of Foo.test_bar. The traceback shows the fixture defined as `def something():` without self, i.e. at module level rather than inside the class. _(https://github.com/pytest-dev/pytest/issues/13885#issuecomment-3503073975)_ | 6 | N | CC | N | N | N |
| **E3** On pytest 7.4.4 another commenter gets '1 skipped' for their a.py (contents not shown), also in a fresh venv with only pytest==7.4.4 installed. The first run used a rootdir with setup.cfg. _(https://github.com/pytest-dev/pytest/issues/13885#issuecomment-3503110003)_ | 1 | C | N | N | C | N |
| **E4** In a clean python:3.13-slim Docker image with only pytest==7.4.4 and the in-class fixture file, the test is skipped. The same commenter states the behaviour changed between 8.0.2 and 8.1.0. _(https://github.com/pytest-dev/pytest/issues/13885#issuecomment-3503380753)_ | 6 | CC | I | I | C | N |
| **E5** A commenter notes the earlier reproduction used different code (fixture moved out of the class). With the in-class code they get the OP's behaviour and bisect it to commit c8792bd0800b8ffc536a6ce251f9eb3075b5f5fa (#11780). _(https://github.com/pytest-dev/pytest/issues/13885#issuecomment-3503498742)_ | 9 | CC | I | II | C | I |
| **E6** With the fixture at module level (the shape of the reproduction in the first comment), a commenter says the behaviour is not a regression. They are surprised that unittest.skipIf and pytest.mark.skip differ here. _(https://github.com/pytest-dev/pytest/issues/13885#issuecomment-3503510386)_ | 4 | N | CC | N | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E5 | diagnostic | 2 | 18 |
| E4 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E3, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T2** Read the diff of #11780 and check whether it changes how TestCase-defined fixtures are registered (for example via the class's fixture collection instead of unittest's setup path) and whether anything there checks __unittest_skip__. This distinguishes H1 from H4: a plain accidental regression vs. a registration-path change. | 4.5 | H1, H4 | — |
| **T5** On 8.4.2, put the fixture in a mixin base class or use scope='class' / a setUp-based equivalent, and check whether it still runs for the skipped class. Prediction: H4 expects behaviour to depend on how the fixture is registered on the TestCase; H2 expects it to always run; an unexpected pattern points to H5. | 2.0 | H1, H4 | — |

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
