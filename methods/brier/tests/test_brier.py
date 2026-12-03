import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from clarent_brier import engine  # noqa: E402
from clarent_brier.cli import main  # noqa: E402

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "ledger.synthetic.jsonl"


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "log.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_log_then_resolve_round_trip(self):
        engine.log(self.path, "a", 0.7, "Will it ship?", "2026-12-03T09:00:00+00:00")
        engine.resolve(self.path, "a", "yes", "2026-12-04T09:00:00+00:00")
        result = engine.score(self.path)
        self.assertEqual(result["resolved"], 1)
        self.assertAlmostEqual(result["brier"], 0.09)
        self.assertAlmostEqual(result["base_rate"], 1.0)

    def test_duplicate_id_is_refused(self):
        engine.log(self.path, "a", 0.7, "q", "t")
        with self.assertRaisesRegex(engine.BrierError, "already in the ledger"):
            engine.log(self.path, "a", 0.4, "q", "t")

    def test_probability_must_be_strictly_between_zero_and_one(self):
        for bad in (0, 1, -0.1, 1.5):
            with self.subTest(p=bad), self.assertRaisesRegex(engine.BrierError, "strictly between"):
                engine.log(self.path, "a", bad, "q", "t")

    def test_blank_question_and_blank_id_are_refused(self):
        with self.assertRaisesRegex(engine.BrierError, "question"):
            engine.log(self.path, "a", 0.5, "   ", "t")
        with self.assertRaisesRegex(engine.BrierError, "id"):
            engine.log(self.path, "  ", 0.5, "q", "t")

    def test_resolving_an_unknown_id_is_refused(self):
        with self.assertRaisesRegex(engine.BrierError, "no prediction"):
            engine.resolve(self.path, "nope", "yes", "t")

    def test_outcome_must_be_yes_or_no(self):
        engine.log(self.path, "a", 0.5, "q", "t")
        with self.assertRaisesRegex(engine.BrierError, "yes"):
            engine.resolve(self.path, "a", "maybe", "t")

    def test_a_second_resolution_replaces_the_first(self):
        engine.log(self.path, "a", 0.7, "q", "t")
        engine.resolve(self.path, "a", "yes", "t1")
        engine.resolve(self.path, "a", "no", "t2")
        result = engine.score(self.path)
        self.assertEqual(result["resolved"], 1)
        self.assertAlmostEqual(result["brier"], 0.49)

    def test_unresolved_predictions_are_not_scored(self):
        engine.log(self.path, "a", 0.7, "q", "t")
        engine.log(self.path, "b", 0.2, "q", "t")
        engine.resolve(self.path, "a", "no", "t")
        self.assertEqual(engine.score(self.path)["resolved"], 1)

    def test_a_broken_line_names_the_line_number(self):
        self.path.write_text('{"kind": "prediction", "id": "a", "p": 0.5}\nnot json\n')
        with self.assertRaisesRegex(engine.BrierError, "line 2"):
            engine.score(self.path)

    def test_score_refuses_an_empty_ledger(self):
        with self.assertRaisesRegex(engine.BrierError, "no resolved predictions"):
            engine.score(self.path)


class ScoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "log.jsonl"
        self.counter = 0

    def tearDown(self):
        self.tmp.cleanup()

    def fill(self, pairs):
        for p, outcome in pairs:
            self.counter += 1
            pid = f"p{self.counter}"
            engine.log(self.path, pid, p, "q", "t")
            engine.resolve(self.path, pid, outcome, "t")
        return engine.score(self.path)

    def test_brier_and_base_rate_are_the_mean_squared_errors(self):
        result = self.fill([(0.9, "yes"), (0.1, "no"), (0.5, "yes"), (0.5, "no")])
        expected = ((0.9 - 1) ** 2 + (0.1 - 0) ** 2 + (0.5 - 1) ** 2 + (0.5 - 0) ** 2) / 4
        self.assertAlmostEqual(result["brier"], expected)
        self.assertAlmostEqual(result["base_rate"], 0.5)
        self.assertAlmostEqual(result["base_rate_brier"], 0.25)
        self.assertTrue(result["better_than_base_rate"])

    def test_a_calibration_claim_waits_for_the_minimum_count(self):
        result = self.fill([(0.9, "yes")] * (engine.MIN_RESOLVED - 1))
        self.assertFalse(result["enough_to_conclude"])
        self.assertIn("Too few resolved predictions", engine.render(result))
        result = self.fill([(0.9, "yes")] * 1)
        self.assertEqual(result["resolved"], engine.MIN_RESOLVED)
        self.assertTrue(result["enough_to_conclude"])
        self.assertIn("enough to compare bins", engine.render(result))

    def test_bins_report_what_was_said_and_what_happened(self):
        result = self.fill([(0.7, "yes"), (0.7, "no"), (0.7, "yes"), (0.9, "no")])
        seventy = next(row for row in result["bins"] if row["low"] == 0.6)
        self.assertEqual(seventy["n"], 3)
        self.assertAlmostEqual(seventy["said"], 0.7)
        self.assertAlmostEqual(seventy["happened"], 2 / 3)
        empty = next(row for row in result["bins"] if row["low"] == 0.0)
        self.assertEqual(empty["n"], 0)
        self.assertIsNone(empty["said"])


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / "log.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def test_log_resolve_and_score_through_the_cli(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["log", "--id", "ship", "--p", "0.7", "Will it ship?", "--ledger", self.path]), 0)
            self.assertEqual(main(["resolve", "--id", "ship", "--outcome", "yes", "--ledger", self.path]), 0)
            self.assertEqual(main(["score", "--ledger", self.path]), 0)
        text = out.getvalue()
        self.assertIn("logged ship at p=0.7", text)
        self.assertIn("resolved ship as yes", text)
        self.assertIn("Brier 0.09", text)
        self.assertIn("Too few resolved predictions", text)

    def test_score_json_is_machine_readable(self):
        with redirect_stdout(io.StringIO()):
            main(["log", "--id", "ship", "--p", "0.7", "q", "--ledger", self.path])
            main(["resolve", "--id", "ship", "--outcome", "yes", "--ledger", self.path])
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["score", "--ledger", self.path, "--format", "json"]), 0)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload["resolved"], 1)
        self.assertAlmostEqual(payload["brier"], 0.09)

    def test_bad_input_exits_with_two(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(main(["resolve", "--id", "ghost", "--outcome", "yes", "--ledger", self.path]), 2)
        self.assertIn("error:", err.getvalue())

    def test_the_example_ledger_scores(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["score", "--ledger", str(EXAMPLE)]), 0)
        text = out.getvalue()
        self.assertIn("12 resolved", text)
        self.assertIn("base-rate predictor", text)
