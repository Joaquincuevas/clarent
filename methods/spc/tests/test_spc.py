"""SPC tests. Stdlib only: `python -m unittest discover -s methods/spc/tests` (from any directory)."""
import io
import json
import random
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from clarent_spc import engine, i18n, main
from clarent_spc.cli import runs_to_series
from clarent_spc.model import Point, Series, SPCError, aggregate, from_rows
from clarent_spc.render import markdown, svg

EX = Path(__file__).resolve().parent.parent / "examples"
# NIST/SEMATECH e-Handbook 6.3.2.2, flow-rate example: x-bar 50.81, MR-bar 1.8778, UCL 55.8041, LCL 45.8159
NIST = [49.6, 47.6, 49.9, 51.3, 47.8, 51.2, 52.6, 52.4, 53.6, 52.1]


def setUpModule():
    i18n.set_lang("en")


def series(values, kind="xmr"):
    return Series("t", "value", kind, tuple(Point(i + 1, v) for i, v in enumerate(values)))


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class Limits(unittest.TestCase):
    def test_matches_the_nist_individuals_example(self):
        r = engine.chart(series(NIST), baseline=10)
        self.assertAlmostEqual(r.limits.centre, 50.81, places=2)
        self.assertAlmostEqual(r.limits.ucl, 55.8041, places=2)
        self.assertAlmostEqual(r.limits.lcl, 45.8159, places=2)
        self.assertEqual(r.episodes, ())   # NIST: "the process is in control"

    def test_p_chart_uses_pooled_proportion(self):
        rows = [{"failed": 2, "total": 100}] * 10 + [{"failed": 20, "total": 100}]
        r = engine.chart(from_rows(rows), baseline=10)
        self.assertEqual(r.kind, "p")
        self.assertAlmostEqual(r.limits.centre, 0.02)
        self.assertIn("beyond-3sigma", r.signals[11])


class Rules(unittest.TestCase):
    def test_each_rule_by_definition(self):
        z = {"beyond-3sigma": [0, 3.5], "2-of-3-beyond-2sigma": [2.5, 0, 2.5],
             "4-of-5-beyond-1sigma": [1.5, 1.5, 0, 1.5, 1.5], "run": [0.1] * 8}
        for rule, zs in z.items():
            hits = engine.detect(zs, 8, (rule,))
            self.assertIn(len(zs) - 1, hits, rule)

    def test_sides_do_not_mix(self):
        self.assertEqual(engine.detect([2.5, 0, -2.5], 8, ("2-of-3-beyond-2sigma",)), {})
        self.assertEqual(engine.detect([0.1] * 4 + [-0.1] * 4, 8, ("run",)), {})

    def test_run_length_is_configurable_and_named_by_definition(self):
        self.assertEqual(engine.detect([0.1] * 8, 9, ("run",)), {})
        self.assertIn(8, engine.detect([0.1] * 9, 9, ("run",)))
        rng = random.Random(3)
        vals = [rng.gauss(0, 1) for _ in range(20)] + [0.5] * 9
        r = engine.chart(series(vals), baseline=20, run_length=9, rules=("run",))
        self.assertIn("9 consecutive points on the same side of the centre line", markdown(series(vals), r))


class Detection(unittest.TestCase):
    def test_a_shift_is_found_within_three_points(self):
        rng = random.Random(1931)
        base = [rng.gauss(10, 1) for _ in range(30)]
        after = [rng.gauss(13, 1) for _ in range(10)]   # +3 sigma shift starting at point 31
        r = engine.chart(series(base + after), baseline=30)
        first = min(i for i in r.signals if i > 30)
        self.assertLessEqual(first - 30, 3)

    def test_false_alarm_rate_is_the_documented_one(self):
        # documented in CARD.md: pure noise, 1000 series of 50 points, seed 1931, baseline 20
        self.assertAlmostEqual(engine.false_alarm_rate(1000, 50), 0.491, places=3)
        self.assertAlmostEqual(engine.false_alarm_rate(1000, 50, rules=("beyond-3sigma", "run")), 0.355, places=3)
        self.assertAlmostEqual(engine.false_alarm_rate(1000, 50, rules=("beyond-3sigma",)), 0.229, places=3)

    def test_candidate_commits_span_the_episode(self):
        pts = tuple(Point(i + 1, 10.0 + (i % 2) * 0.5, sha=f"{i:040x}") for i in range(20))
        pts += tuple(Point(21 + i, 20.0, sha=f"{20 + i:040x}") for i in range(3))
        r = engine.chart(Series("t", "v", "xmr", pts), baseline=20)
        self.assertEqual(r.episodes[0].commits, f"{19:040x}"[:12] + ".." + f"{20:040x}"[:12])


class Warnings(unittest.TestCase):
    def test_autocorrelated_series_warns_and_window_helps(self):
        rng = random.Random(7)
        x, vals = 0.0, []
        for _ in range(200):
            x = 0.9 * x + rng.gauss(0, 1)
            vals.append(x)
        r = engine.chart(series(vals), baseline=100)
        self.assertTrue(any("autocorrelation" in w for w in r.warnings))
        self.assertEqual(len(aggregate(series(vals), 5).points), 40)

    def test_short_baseline_and_default_baseline_warn(self):
        r = engine.chart(series(NIST + [50.0] * 15))
        self.assertTrue(any("first 20 points" in w for w in r.warnings))
        r = engine.chart(series(NIST), baseline=10)
        self.assertTrue(any("Baseline has 10 points" in w for w in r.warnings))


class Input(unittest.TestCase):
    def test_bad_values_are_refused(self):
        with self.assertRaises(SPCError):
            from_rows([{"value": "x"}])
        with self.assertRaises(SPCError):
            from_rows([{"failed": 5, "total": 2}])
        with self.assertRaises(SPCError):
            from_rows([])

    def test_gh_runs_keep_only_completed_successes_in_time_order(self):
        runs = [{"number": 2, "startedAt": "2026-01-02T00:00:00Z", "updatedAt": "2026-01-02T00:10:00Z",
                 "headSha": "b" * 40, "conclusion": "success", "status": "completed"},
                {"number": 1, "startedAt": "2026-01-01T00:00:00Z", "updatedAt": "2026-01-01T00:05:00Z",
                 "headSha": "a" * 40, "conclusion": "success", "status": "completed"},
                {"number": 3, "startedAt": "2026-01-03T00:00:00Z", "updatedAt": "2026-01-03T00:01:00Z",
                 "headSha": "c" * 40, "conclusion": "failure", "status": "completed"}]
        s = runs_to_series(runs, "duration")
        self.assertEqual([p.value for p in s.points], [5.0, 10.0])
        p = runs_to_series(runs, "failure-rate")
        self.assertEqual(p.kind, "p")


class Cli(unittest.TestCase):
    def test_examples_run(self):
        for f in sorted(EX.iterdir()):
            args = ["chart", "--gh-json", str(f)] if f.name.startswith("gh-") else ["chart", str(f)]
            code, out, err = run(*args)
            self.assertEqual(code, 0, f.name + err)
            self.assertIn("# SPC", out)

    def test_fail_on_signal_svg_json_and_spanish(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv = Path(tmp) / "s.csv"
            csv.write_text("value\n" + "\n".join(str(v) for v in NIST + [70]) + "\n", encoding="utf-8")
            self.assertEqual(run("chart", str(csv), "--baseline", "10")[0], 0)
            self.assertEqual(run("chart", str(csv), "--baseline", "10", "--fail-on-signal")[0], 1)
            out_svg = Path(tmp) / "c.svg"
            run("chart", str(csv), "--baseline", "10", "--svg", str(out_svg))
            self.assertTrue(out_svg.read_text(encoding="utf-8").startswith("<svg"))
            data = json.loads(run("chart", str(csv), "--baseline", "10", "--format", "json")[1])
            self.assertEqual(data["signals"], {"11": ["beyond-3sigma"]})
            code, out, _ = run("--lang", "es", "chart", str(csv), "--baseline", "10")
            self.assertIn("1 punto más allá de 3 sigma", out)
            i18n.set_lang("en")
            self.assertEqual(run("chart", str(csv), "--rules", "nope")[0], 2)
            self.assertEqual(run("chart", str(Path(tmp) / "missing.csv"))[0], 2)

    def test_svg_has_one_marker_per_point(self):
        s = series(NIST)
        self.assertEqual(svg(s, engine.chart(s, baseline=10)).count("<circle"), 10)


if __name__ == "__main__":
    unittest.main()
