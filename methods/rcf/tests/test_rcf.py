"""rcf tests. Stdlib only: `python -m unittest discover -s methods/rcf/tests` (from any directory)."""
import datetime as dt
import io
import json
import random
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from clarent_rcf import engine, i18n, main
from clarent_rcf.model import Item, from_gh_prs, from_git, save

EX = Path(__file__).resolve().parent.parent / "examples"
T0 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)


def setUpModule():
    i18n.set_lang("en")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def synthetic(seed=1, n=60):
    """Two kinds of work: docs (short) and parser (long). Fixed seed: reproducible."""
    rng, out = random.Random(seed), []
    for i in range(n):
        kind = "docs" if i % 2 else "parser"
        days = rng.uniform(0.2, 1.0) if kind == "docs" else rng.uniform(5, 15)
        start = T0 + dt.timedelta(days=i)
        paths = ("docs/guide/a.md",) if kind == "docs" else ("src/parser/core.py", "tests/parser/test_core.py")
        out.append(Item(f"#{i}", start, start + dt.timedelta(days=days), paths, (kind,), 20 if kind == "docs" else 300,
                        "bot[bot]" if i % 10 == 0 else "dev"))
    return out


class Engine(unittest.TestCase):
    def test_quantiles_interpolate(self):
        self.assertEqual(engine.quantile([1, 2, 3, 4, 5], 0.5), 3)
        self.assertAlmostEqual(engine.quantile([1, 2, 3, 4, 5], 0.8), 4.2)

    def test_similar_work_forms_the_class(self):
        f = engine.forecast(synthetic(), engine.Target(("src/parser/x.py",)))
        self.assertFalse(f.refused)
        self.assertEqual(f.n, 30)
        self.assertGreater(f.quantiles["p50"], 5)
        d = engine.forecast(synthetic(), engine.Target(("docs/guide/b.md",)))
        self.assertLess(d.quantiles["p90"], 1.0)

    def test_refuses_below_ten(self):
        f = engine.forecast(synthetic(n=15), engine.Target(("src/parser/x.py",)))
        self.assertTrue(f.refused)
        self.assertEqual(f.quantiles, {})

    def test_excluded_authors_labels_and_size(self):
        items = synthetic()
        n = engine.forecast(items, engine.Target(("src/parser/x.py",)), exclude_authors=("bot*",)).n
        self.assertEqual(n, 24)
        self.assertEqual(engine.forecast(items, engine.Target((), ("docs",))).n, 30)
        self.assertEqual(engine.forecast(items, engine.Target((), (), 20)).n, 30)

    def test_reproducible_and_inside_view(self):
        a = engine.forecast(synthetic(), engine.Target(("src/parser/x.py",)), inside=1.0)
        b = engine.forecast(synthetic(), engine.Target(("src/parser/x.py",)), inside=1.0)
        self.assertEqual(a, b)
        self.assertEqual(a.inside_percentile, 0.0)
        lo, hi = a.intervals["p80"]
        self.assertLessEqual(lo, a.quantiles["p80"])
        self.assertLessEqual(a.quantiles["p80"], hi)

    def test_backtest_has_no_look_ahead(self):
        items = synthetic(n=80)
        b = engine.backtest(items, 20)
        self.assertEqual(b.tested + b.refused, 20)
        self.assertGreater(b.coverage["p90"], 0.6)   # stationary synthetic history: roughly calibrated


class Build(unittest.TestCase):
    def test_from_gh_prs(self):
        prs = [{"number": 1, "createdAt": "2026-01-01T00:00:00Z", "mergedAt": "2026-01-03T00:00:00Z", "additions": 3,
                "deletions": 1, "labels": [{"name": "bug"}], "author": {"login": "a"}, "files": [{"path": "src/x.py"}]},
               {"number": 2, "createdAt": "2026-01-01T00:00:00Z", "mergedAt": None}]
        items = from_gh_prs(prs)
        self.assertEqual(len(items), 1)
        self.assertEqual((items[0].days, items[0].size, items[0].labels), (2.0, 4, ("bug",)))

    def test_from_git_merges(self):
        with tempfile.TemporaryDirectory() as tmp:
            g = lambda *a, **env: subprocess.run(["git", *a], cwd=tmp, check=True, capture_output=True,  # noqa: E731
                                                 env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@e",
                                                      "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@e",
                                                      "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin", **env})
            g("init", "-q", "-b", "main")
            Path(tmp, "a.txt").write_text("a\n")
            g("add", ".")
            g("commit", "-qm", "init", GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
            g("checkout", "-qb", "feat")
            Path(tmp, "src").mkdir()
            Path(tmp, "src", "b.py").write_text("b\n")
            g("add", ".")
            g("commit", "-qm", "feat", GIT_AUTHOR_DATE="2026-01-02T00:00:00Z", GIT_COMMITTER_DATE="2026-01-02T00:00:00Z")
            g("checkout", "-q", "main")
            g("merge", "-q", "--no-ff", "-m", "merge", "feat", GIT_COMMITTER_DATE="2026-01-05T00:00:00Z",
              GIT_AUTHOR_DATE="2026-01-05T00:00:00Z")
            items = from_git(Path(tmp))
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0].paths, ("src/b.py",))
            self.assertEqual(items[0].days, 3.0)


class Cli(unittest.TestCase):
    def test_forecast_log_score_and_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            h, log = str(Path(tmp) / "h.json"), str(Path(tmp) / "log.jsonl")
            save(h, synthetic(), "test")
            code, out, _ = run("forecast", h, "--path", "src/parser/x.py", "--inside", "1")
            self.assertEqual(code, 0)
            self.assertLess(out.index("Outside view"), out.index("Inside view"))
            self.assertIn("more optimistic than", out)
            self.assertEqual(run("forecast", h, "--path", "nowhere/x.py")[0], 1)
            self.assertEqual(run("log", h, "--path", "src/parser/x.py", "--id", "w1", "--log", log)[0], 0)
            code, out, _ = run("score", "--log", log, "--actual", "w1", "100")
            self.assertIn("| 1 | 1 | 0% | 0% | 0% |", out)
            self.assertEqual(run("forecast", str(Path(tmp) / "missing.json"))[0], 2)

    def test_example_and_spanish(self):
        h = str(EX / "history.synthetic.json")
        self.assertEqual(run("forecast", h, "--path", "src/parser/x.py")[0], 0)
        code, out, _ = run("--lang", "es", "backtest", h, "--last", "20")
        i18n.set_lang("en")
        self.assertIn("probados", out)


if __name__ == "__main__":
    unittest.main()
