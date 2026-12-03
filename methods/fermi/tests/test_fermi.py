import io
import json
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from clarent_fermi import engine  # noqa: E402
from clarent_fermi.cli import main  # noqa: E402

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "log-storage.json"


def spec(**overrides):
    base = {
        "formula": "a * b",
        "factors": {
            "a": {"low": 1, "high": 4, "reason": "synthetic bound"},
            "b": {"low": 10, "high": 10.0001, "reason": "synthetic bound"},
        },
    }
    base.update(overrides)
    return base


class FormulaTest(unittest.TestCase):
    def test_parses_products_and_quotients(self):
        self.assertEqual(engine.parse_formula("a * b / c"), [(1, "a"), (1, "b"), (-1, "c")])

    def test_rejects_two_operators_in_a_row(self):
        with self.assertRaises(engine.FermiError):
            engine.parse_formula("a ** b")

    def test_rejects_a_trailing_operator(self):
        with self.assertRaises(engine.FermiError):
            engine.parse_formula("a *")


class ValidationTest(unittest.TestCase):
    def test_rejects_a_factor_without_a_reason(self):
        bad = spec()
        del bad["factors"]["a"]["reason"]
        with self.assertRaisesRegex(engine.FermiError, "reason"):
            engine.estimate(bad)

    def test_rejects_an_interval_where_low_is_not_below_high(self):
        bad = spec(factors={"a": {"low": 5, "high": 5, "reason": "x"}, "b": {"low": 1, "high": 2, "reason": "y"}})
        with self.assertRaisesRegex(engine.FermiError, "below high"):
            engine.estimate(bad)

    def test_rejects_a_non_positive_bound(self):
        bad = spec(factors={"a": {"low": 0, "high": 4, "reason": "x"}, "b": {"low": 1, "high": 2, "reason": "y"}})
        with self.assertRaisesRegex(engine.FermiError, "greater than zero"):
            engine.estimate(bad)

    def test_rejects_an_unknown_factor(self):
        bad = spec(formula="a * c")
        with self.assertRaisesRegex(engine.FermiError, "unknown factor"):
            engine.estimate(bad)


class EstimateTest(unittest.TestCase):
    def test_median_and_interval_follow_the_log_space_formula(self):
        result = engine.estimate(spec())
        log_median = (math.log(1) + math.log(4)) / 2 + (math.log(10) + math.log(10.0001)) / 2
        var = (math.log(4) - math.log(1)) ** 2 / 12 + (math.log(10.0001) - math.log(10)) ** 2 / 12
        self.assertAlmostEqual(result["median"], math.exp(log_median), places=9)
        self.assertAlmostEqual(result["interval90"][0], math.exp(log_median - engine.Z90 * math.sqrt(var)), places=6)
        self.assertAlmostEqual(result["interval90"][1], math.exp(log_median + engine.Z90 * math.sqrt(var)), places=6)
        self.assertLess(result["interval90"][0], result["median"])
        self.assertLess(result["median"], result["interval90"][1])

    def test_shares_sum_to_one_and_name_the_widest_factor(self):
        result = engine.estimate(spec())
        self.assertAlmostEqual(sum(row["share"] for row in result["factors"]), 1.0, places=12)
        self.assertEqual(result["dominant"]["factor"], "a")
        self.assertTrue(result["warn_dominant"])

    def test_spread_shared_by_three_factors_does_not_warn(self):
        even = {"formula": "a * b * c", "factors": {
            "a": {"low": 1, "high": 10, "reason": "x"},
            "b": {"low": 1, "high": 10, "reason": "y"},
            "c": {"low": 1, "high": 10, "reason": "z"},
        }}
        result = engine.estimate(even)
        self.assertAlmostEqual(result["dominant"]["share"], 1 / 3, places=12)
        self.assertFalse(result["warn_dominant"])

    def test_scale_only_converts_the_displayed_result(self):
        scaled = engine.estimate(spec(scale=1000))
        plain = engine.estimate(spec())
        self.assertAlmostEqual(scaled["median"], plain["median"] / 1000)
        self.assertEqual([row["share"] for row in scaled["factors"]], [row["share"] for row in plain["factors"]])

    def test_quotient_terms_subtract_in_log_space(self):
        ratio = engine.estimate({"formula": "a / b", "factors": {
            "a": {"low": 10, "high": 10.0001, "reason": "x"},
            "b": {"low": 2, "high": 2.0001, "reason": "y"},
        }})
        self.assertAlmostEqual(ratio["median"], 5.0, places=3)


class CliTest(unittest.TestCase):
    def test_example_prints_a_median_an_interval_and_a_dominant_factor(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["run", str(EXAMPLE)]), 0)
        text = out.getvalue()
        self.assertIn("Median", text)
        self.assertIn("90% interval", text)
        self.assertIn("Dominant factor:", text)
        self.assertIn("| factor |", text)

    def test_json_output_is_machine_readable(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["run", str(EXAMPLE), "--format", "json"]), 0)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload["dominant"]["factor"], "retention_days")
        self.assertEqual(len(payload["factors"]), 3)

    def test_invalid_input_exits_with_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps({"formula": "a", "factors": {"a": {"low": 2, "high": 1, "reason": "x"}}}))
            err = io.StringIO()
            with redirect_stderr(err):
                self.assertEqual(main(["run", str(path)]), 2)
            self.assertIn("error:", err.getvalue())

    def test_missing_file_exits_with_two(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(main(["run", "/nonexistent/estimate.json"]), 2)
        self.assertIn("file not found", err.getvalue())


if __name__ == "__main__":
    unittest.main()
