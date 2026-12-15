import io
import json
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from clarent_delphi import engine  # noqa: E402
from clarent_delphi.cli import main  # noqa: E402

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "migration-estimate.json"


def panel(values, rationales=None):
    rationales = rationales or {}
    return [
        {"id": chr(ord("A") + index), "estimate": value, **(
            {"rationale": rationales[chr(ord("A") + index)]}
            if chr(ord("A") + index) in rationales else {}
        )}
        for index, value in enumerate(values)
    ]


def spec(**overrides):
    base = {
        "question": "How long?",
        "unit": "wk",
        "convergence_threshold": 3,
        "rounds": [panel([3, 4, 6, 10, 20]), panel([5, 6, 7, 8, 9], {"E": "scope corrected"})],
    }
    base.update(overrides)
    return base


class ValidationTest(unittest.TestCase):
    def test_threshold_is_required_and_has_no_default(self):
        data = spec()
        del data["convergence_threshold"]
        with self.assertRaisesRegex(engine.DelphiError, "required; there is no default"):
            engine.analyze(data)

    def test_rejects_negative_or_non_finite_threshold(self):
        for value in (-1, math.inf, math.nan):
            with self.subTest(value=value), self.assertRaises(engine.DelphiError):
                engine.analyze(spec(convergence_threshold=value))

    def test_round_needs_two_finite_estimates(self):
        with self.assertRaisesRegex(engine.DelphiError, "at least two"):
            engine.analyze(spec(rounds=[[{"id": "A", "estimate": 1}]]))
        with self.assertRaisesRegex(engine.DelphiError, "finite"):
            engine.analyze(spec(rounds=[panel([1, math.inf])]))

    def test_duplicate_anonymous_ids_are_rejected(self):
        bad_round = [{"id": "A", "estimate": 1}, {"id": "A", "estimate": 2}]
        with self.assertRaisesRegex(engine.DelphiError, "duplicate panelist id"):
            engine.analyze(spec(rounds=[bad_round]))

    def test_rationale_must_fit_on_one_line(self):
        with self.assertRaisesRegex(engine.DelphiError, "one line"):
            engine.analyze(spec(rounds=[panel([1, 2], {"A": "first\nsecond"})]))


class AnalysisTest(unittest.TestCase):
    def test_example_statistics_match_the_issue(self):
        result = engine.analyze(spec())
        first, second = result["rounds"]
        self.assertEqual((first["median"], first["iqr"], first["iqr_width"]), (6, [4, 10], 6))
        self.assertEqual((first["range"], first["range_width"]), ([3, 20], 17))
        self.assertEqual((second["median"], second["iqr"], second["iqr_width"]), (7, [6, 8], 2))
        self.assertEqual(second["iqr_change"], -4)
        self.assertTrue(result["converged"])
        self.assertEqual(result["converged_round"], 2)

    def test_outlier_uses_one_point_five_iqr_fences(self):
        first = engine.analyze(spec())["rounds"][0]
        self.assertEqual(len(first["outliers"]), 1)
        outlier = first["outliers"][0]
        self.assertEqual((outlier["id"], outlier["estimate"]), ("E", 20))
        self.assertEqual((outlier["lower_fence"], outlier["upper_fence"]), (-5, 19))
        self.assertEqual(outlier["rationale_status"], "provided")
        self.assertEqual(outlier["rationale"], "scope corrected")

    def test_outlier_requires_next_round_rationale(self):
        with self.assertRaisesRegex(engine.DelphiError, "requires a one-line rationale"):
            engine.analyze(spec(rounds=[panel([3, 4, 6, 10, 20]), panel([5, 6, 7, 8, 9])]))

    def test_outlier_cannot_disappear_before_explaining(self):
        second = panel([5, 6, 7, 8, 9])[:-1]
        with self.assertRaisesRegex(engine.DelphiError, "must submit"):
            engine.analyze(spec(rounds=[panel([3, 4, 6, 10, 20]), second]))

    def test_final_round_outlier_is_pending_for_the_next_round(self):
        result = engine.analyze(spec(rounds=[panel([3, 4, 6, 10, 20])]))
        outlier = result["rounds"][0]["outliers"][0]
        self.assertEqual(outlier["rationale_status"], "pending")
        self.assertEqual(outlier["rationale_required_in_round"], 2)

    def test_reports_not_converged_when_latest_iqr_exceeds_threshold(self):
        result = engine.analyze(spec(convergence_threshold=1))
        self.assertFalse(result["converged"])
        self.assertIsNone(result["converged_round"])
        self.assertIn("not converged", engine.render(result))

    def test_iqr_must_be_strictly_below_threshold(self):
        result = engine.analyze(spec(convergence_threshold=2))
        self.assertFalse(result["rounds"][1]["converged"])
        self.assertFalse(result["converged"])

    def test_is_deterministic(self):
        data = spec()
        self.assertEqual(engine.analyze(data), engine.analyze(data))


class CliTest(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = main(list(argv))
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_synthetic_example_prints_summary_convergence_and_outlier(self):
        code, out, err = self.run_cli("summary", str(EXAMPLE))
        self.assertEqual((code, err), (0, ""))
        for text in (
            "round 1: median 6 wk, IQR 4-10 (6 wk)",
            "round 2: median 7 wk, IQR 6-8 (2 wk)",
            "converged (threshold 3 wk)",
            "outlier in round 1: E = 20 wk",
            "rationale provided in round 2",
        ):
            self.assertIn(text, out)

    def test_json_output_is_machine_readable(self):
        code, out, _ = self.run_cli("summary", str(EXAMPLE), "--format", "json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["converged_round"], 2)
        self.assertEqual(payload["rounds"][0]["outliers"][0]["id"], "E")

    def test_out_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "summary.txt"
            code, stdout, _ = self.run_cli("summary", str(EXAMPLE), "--out", str(output))
            self.assertEqual((code, stdout), (0, ""))
            self.assertIn("round 2", output.read_text(encoding="utf-8"))

    def test_missing_file_exits_with_two(self):
        code, _, err = self.run_cli("summary", "/nonexistent/delphi.json")
        self.assertEqual(code, 2)
        self.assertIn("file not found", err)


if __name__ == "__main__":
    unittest.main()
