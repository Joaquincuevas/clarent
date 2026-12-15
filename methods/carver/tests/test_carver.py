import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from clarent_carver import engine  # noqa: E402
from clarent_carver.cli import main  # noqa: E402

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "services.synthetic.json"


def target(name, scores=None):
    values = {factor: 5 for factor in engine.FACTORS}
    values.update(scores or {})
    return {
        "name": name,
        "factors": {
            factor: {"score": values[factor], "reason": f"Reason for {name} {factor}."}
            for factor in engine.FACTORS
        },
    }


def spec(*targets):
    return {"title": "Owned service priorities", "targets": list(targets)}


class ValidationTest(unittest.TestCase):
    def test_requires_at_least_two_targets(self):
        with self.assertRaisesRegex(engine.CarverError, "at least two"):
            engine.analyze(spec(target("only")))

    def test_rejects_missing_factor(self):
        item = target("one")
        del item["factors"]["effect"]
        with self.assertRaisesRegex(engine.CarverError, "missing factors: effect"):
            engine.analyze(spec(item, target("two")))

    def test_rejects_unknown_factor(self):
        item = target("one")
        item["factors"]["impact"] = {"score": 5, "reason": "Not a CARVER factor."}
        with self.assertRaisesRegex(engine.CarverError, "unknown factors: impact"):
            engine.analyze(spec(item, target("two")))

    def test_every_factor_requires_a_reason(self):
        item = target("one")
        item["factors"]["criticality"]["reason"] = "  "
        with self.assertRaisesRegex(engine.CarverError, "reason must be a non-empty string"):
            engine.analyze(spec(item, target("two")))

    def test_reason_must_fit_on_one_line(self):
        item = target("one")
        item["factors"]["criticality"]["reason"] = "first\nsecond"
        with self.assertRaisesRegex(engine.CarverError, "one line"):
            engine.analyze(spec(item, target("two")))

    def test_scores_are_integers_from_one_to_ten(self):
        for score in (0, 11, 1.5, True, "5"):
            with self.subTest(score=score):
                item = target("one")
                item["factors"]["criticality"]["score"] = score
                with self.assertRaises(engine.CarverError):
                    engine.analyze(spec(item, target("two")))

    def test_duplicate_target_names_are_rejected(self):
        with self.assertRaisesRegex(engine.CarverError, "duplicate target name"):
            engine.analyze(spec(target("same"), target("same")))


class AnalysisTest(unittest.TestCase):
    def test_synthetic_example_matches_issue_totals(self):
        result = engine.analyze(engine.load(EXAMPLE))
        first, second = result["rankings"]
        self.assertEqual((first["name"], first["total"]), ("payments-api", 47))
        self.assertEqual((second["name"], second["total"]), ("auth-service", 44))
        self.assertEqual(
            [(factor["label"], factor["score"]) for factor in first["dominant_factors"]],
            [("Effect", 10), ("Criticality", 9)],
        )
        self.assertEqual(second["dominant_factors"][0]["label"], "Accessibility")

    def test_source_factor_order_is_preserved(self):
        result = engine.analyze(spec(target("one"), target("two")))
        self.assertEqual(tuple(result["rankings"][0]["factors"]), engine.FACTORS)

    def test_competition_ranks_and_ties_are_reported(self):
        result = engine.analyze(
            spec(target("alpha"), target("beta"), target("gamma", {factor: 4 for factor in engine.FACTORS}))
        )
        self.assertEqual([item["rank"] for item in result["rankings"]], [1, 1, 3])
        self.assertEqual(result["ties"], [{"rank": 1, "total": 30, "targets": ["alpha", "beta"]}])
        self.assertIn("Tie at rank 1", engine.render(result))

    def test_example_top_rank_is_stable_to_one_point(self):
        result = engine.analyze(engine.load(EXAMPLE))
        self.assertTrue(result["sensitivity"]["stable"])
        self.assertEqual(result["sensitivity"]["changes"], [])

    def test_one_point_change_that_creates_tie_is_sensitive(self):
        leader = target("leader", {factor: 8 for factor in engine.FACTORS})
        runner = target("runner", {factor: 8 for factor in engine.FACTORS})
        runner["factors"]["criticality"]["score"] = 7
        result = engine.analyze(spec(leader, runner))
        self.assertFalse(result["sensitivity"]["stable"])
        self.assertTrue(
            any(change["top_rank"] == ["leader", "runner"] for change in result["sensitivity"]["changes"])
        )
        self.assertIn("Top rank is sensitive", engine.render(result))

    def test_top_tie_is_sensitive_when_a_member_moves(self):
        result = engine.analyze(spec(target("alpha"), target("beta")))
        self.assertEqual(result["top_rank"], ["alpha", "beta"])
        self.assertFalse(result["sensitivity"]["stable"])

    def test_dominant_factors_fall_back_to_max_below_top_band(self):
        one = target("one", {"criticality": 8, "accessibility": 8})
        result = engine.analyze(spec(one, target("two")))
        by_name = {item["name"]: item for item in result["rankings"]}
        self.assertEqual(
            [factor["factor"] for factor in by_name["one"]["dominant_factors"]],
            ["criticality", "accessibility"],
        )

    def test_analysis_is_deterministic(self):
        data = engine.load(EXAMPLE)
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

    def test_example_prints_ranking_dominance_and_sensitivity(self):
        code, out, err = self.run_cli("rank", str(EXAMPLE))
        self.assertEqual((code, err), (0, ""))
        self.assertIn("1. payments-api   47  (Effect 10, Criticality 9)", out)
        self.assertIn("2. auth-service   44  (Accessibility 9)", out)
        self.assertIn("Top rank is stable to ±1 on any single score.", out)

    def test_json_output_is_machine_readable_and_keeps_reasons(self):
        code, out, _ = self.run_cli("rank", str(EXAMPLE), "--format", "json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["top_rank"], ["payments-api"])
        self.assertIn("reason", payload["rankings"][0]["factors"]["effect"])

    def test_out_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "carver.txt"
            code, stdout, _ = self.run_cli("rank", str(EXAMPLE), "--out", str(output))
            self.assertEqual((code, stdout), (0, ""))
            self.assertIn("payments-api", output.read_text(encoding="utf-8"))

    def test_missing_file_exits_with_two(self):
        code, _, err = self.run_cli("rank", "/nonexistent/carver.json")
        self.assertEqual(code, 2)
        self.assertIn("file not found", err)


if __name__ == "__main__":
    unittest.main()
