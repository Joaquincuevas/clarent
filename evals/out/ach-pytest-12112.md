# ACH: pytest 8.1.1: ModuleNotFoundError for 'test.*' when collecting tests in namespace package layouts (#12112)

**Question:** Why does pytest 8.1.1 fail to collect tests with ModuleNotFoundError ('test.foo', 'test.bar', 'test.support') in namespace-package layouts that collected correctly under 8.0.2?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H2, H5 (margin over the next: 6)
- ⚠ **Fragile** conclusion (see Sensitivity).
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Project layout error, not pytest: a stray __init__.py at the distribution root (e.g. python/ns/bar/__init__.py) and/or missing __init__.py in ns/bar and ns/foo means the packages are not valid PEP 420 namespace packages. 8.0.2 tolerated this and 8.1 is stricter. (Raised by the reporter in comment 6.) | 0 | alive | — |
| 1 | **H2** Module name collision: both distributions ship an identically named 'test' package (ns.test), or the name 'test' collides with the stdlib 'test'. Once the 'ns' prefix is dropped, the first 'test' module imported shadows the others. (Raised in comment 3 and implied by comment 11.) | 0 | alive | — |
| 1 | **H5** Invocation difference: 'python -m pytest' adds the current directory to sys.path while bare 'pytest' does not, which changes how modules are resolved and imported. (Raised in comment 4.) | 0 | alive | — |
| 1 | **H6** Something else not listed above (for example an interaction with Python version, platform, or another plugin). | 0 | catch-all | — |
| 2 | **H3** Regression in pytest 8.1 module-name resolution: the namespace-package prefix ('ns' or 'jaraco') is not recognized when resolving the root and module name of a test or doctest file, so the file is imported as top-level 'test.<mod>' even though the namespace package is importable. (Raised in comment 11, which links it to #3396.) | 6 | contested | E5 |
| 3 | **H4** Environment/sys.path configuration: the namespace portions are not all on sys.path or PYTHONPATH (or are not installed correctly), so 'ns' is not importable as a namespace package independent of pytest. (Raised in comments 2, 5 and 9.) | 13 | refuted | E7, E8 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** With the posted tree (test dirs containing __init__.py), pytest 8.0.2 with --import-mode=importlib collects correctly; pytest 8.1.1 with --import-mode=importlib -o consider_namespace_packages=true fails with 'ModuleNotFoundError: No module named test.bar' / 'test.foo' on 'from .bar import value'. The failing module name is the top-level 'test', not 'ns.test'. _(https://github.com/pytest-dev/pytest/issues/12112)_ | 9 | C | C | CC | N | N | N |
| **E2** The maintainer put ns/python/bar and ns/python/foo on PYTHONPATH (Windows, Python 3.12.2) and the example collected 2 items and passed with --import-mode=importlib -o consider_namespace_packages=true. 'import ns.bar.test.test_bar' and 'import ns.foo.test.test_foo' worked in the REPL and 'ns' showed as a namespace module with both paths. The pytest version is not stated and the test dirs in that output are under ns/bar/test, which differs from the posted tree. _(https://github.com/pytest-dev/pytest/issues/12112#issuecomment-1992749675)_ | 6 | N | N | N | CC | N | N |
| **E3** A commenter saw the same failure, deleted the __init__.py files in the test directories, and the run then succeeded with --import-mode=importlib -o consider_namespace_packages=true. Without consider_namespace_packages it still failed. _(https://github.com/pytest-dev/pytest/issues/12112#issuecomment-1992789802)_ | 6 | C | CC | C | N | N | N |
| **E4** The same commenter reports that running 'python -m pytest ...' instead of 'pytest ...' avoids the need to delete the __init__.py files, though consider_namespace_packages is required either way. On 8.0.2 both invocations work, but without __init__.py relative imports in the test dir fail. _(https://github.com/pytest-dev/pytest/issues/12112#issuecomment-1992808013)_ | 4 | N | N | C | C | CC | N |
| **E5** The reporter says the posted example was incomplete: adding __init__.py to ns/bar/ns/bar and ns/foo/ns/foo made pytest run successfully. In their real project there was an erroneous __init__.py next to pyproject.toml/setup.py (e.g. python/ns/bar/__init__.py). 8.0.2 collected it, while 8.1.1 raised 'attempted relative import beyond top-level package' and ModuleNotFoundError. The reporter considers the 8.1.1 behavior correct per PEP 420 and withdrew the report. This describes the reporter's real project, not the posted tree. _(https://github.com/pytest-dev/pytest/issues/12112#issuecomment-1992868678)_ | 6 | CC | N | I | N | N | N |
| **E6** A commenter reports that the REPL tip showed their imports were being masked and that the package was not being treated as a namespace package even before pytest ran. _(https://github.com/pytest-dev/pytest/issues/12112#issuecomment-1992880943)_ | 4 | C | C | N | CC | N | N |
| **E7** In jaraco.test CI (pytest 8.1.1, Python 3.12.2, doctest collection, package installed, no path manipulation), doctests in jaraco/test/cpython.py fail with 'No module named test.support'. In pdb, 'test.__file__' is jaraco/test/__init__.py, so jaraco.test was imported as top-level 'test' and shadows the stdlib 'test'. Pinning pytest < 8.1 works around it. Whether consider_namespace_packages or importlib mode was in use is not stated. _(https://github.com/pytest-dev/pytest/issues/12112#issuecomment-2009186758)_ | 9 | N | CC | CC | I | N | N |
| **E8** The jaraco failure can be reproduced by cloning jaraco/jaraco.test@23d6c10 and running tox, merely running the tests with the package under test installed. _(https://github.com/pytest-dev/pytest/issues/12112#issuecomment-2009189965)_ | 4 | N | N | C | I | N | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E7 | diagnostic | 1 | 9 |
| E5 | diagnostic | 1 | 6 |
| E8 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E2 | supports-only | 0 | 0 |
| E3 | supports-only | 0 | 0 |
| E4 | supports-only | 0 | 0 |
| E6 | supports-only | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2, E3, E4, E6. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- Without **E5** the leader becomes: H1, H2, H3, H5

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: In a fresh venv with both ns.foo and ns.bar installed from the repro repo, run 'python -c "import ns.foo.test.test_foo, ns.bar.test.test_bar; import ns; print(ns.__path__)"' with no pytest involved, from a directory outside the repo. Ratings assume the outcome: the import succeeds and ns.__path__ lists both portions. | 18.0 | H3 | H1 |
| **T2** PROPOSED: On pytest 8.1.1 with the exact posted tree, rename the test packages to unique names (ns/foo/test -> ns/foo/foo_tests, ns/bar/test -> ns/bar/bar_tests), keeping their __init__.py files, and rerun with --import-mode=importlib -o consider_namespace_packages=true. Ratings assume the outcome: collection passes. | 13.5 | H2 | H3 |
| **T4** PROPOSED: In jaraco.test@23d6c10, run 'pytest --doctest-modules jaraco/test/cpython.py' under pytest 8.0.2 and 8.1.1 in otherwise identical venvs, and print sys.modules['test'].__file__ at failure. Ratings assume the outcome: it passes on 8.0.2 and fails on 8.1.1 with 'test' pointing to jaraco/test/__init__.py. | 13.5 | H2, H3 | H1 |
| **T5** PROPOSED: In the posted tree on 8.1.1, run 'pytest' and 'python -m pytest' (same options, same cwd) and print sys.path[0] in a conftest or via '-p' plugin for each, then compare the outcomes. Ratings assume the outcome: collection results differ between the two invocations. | 6.0 | H5 | — |
| **T3** PROPOSED: With the posted tree, with both portions importable (T1 passes), print the module name pytest 8.1.1 computes for ns/foo/test/test_foo.py (for example by running with -p no:cacheprovider under a debugger breakpoint in resolve_pkg_root_and_module_name in _pytest/pathlib.py) and compare it with 8.0.2. Ratings assume the outcome: 8.1.1 resolves 'test.test_foo' instead of 'ns.test.test_foo'. | 9.0 | H2, H3 | — |

## Warnings

- H3 passes the refutation threshold on a single item (E5), so it is kept alive as contested. One observation is a weak reason to discard a cause: re-check E5 and its rating.
- H6 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.
- Fragile conclusion: removing E5 changes the leader. Verify that evidence first.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
