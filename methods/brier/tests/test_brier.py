import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from clarent_brier import engine, i18n  # noqa: E402
from clarent_brier.cli import main  # noqa: E402

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "ledger.synthetic.jsonl"
SPANISH_EXAMPLE = EXAMPLE.with_name("ledger.synthetic.es.jsonl")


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
        self.path.write_text('{"kind": "prediction", "id": "a", "p": 0.5, "question": "q"}\nnot json\n')
        with self.assertRaisesRegex(engine.BrierError, "line 2"):
            engine.score(self.path)

    def test_a_hand_edited_line_is_an_error_not_a_traceback(self):
        for bad in ('{"kind": "prediction", "id": "a", "p": "0.7", "question": "q"}',
                    '{"kind": "prediction", "p": 0.7, "question": "q"}',
                    '{"kind": "prediction", "id": "a", "p": 0.7}',
                    '{"kind": "resolution", "id": "a", "outcome": "maybe"}'):
            self.path.write_text(bad + "\n")
            with self.assertRaises(engine.BrierError) as cm:
                engine.score(self.path)
            self.assertIn("line 1", str(cm.exception))

    def test_an_id_is_compared_after_stripping(self):
        engine.log(self.path, "a", 0.7, "q", "t")
        with self.assertRaisesRegex(engine.BrierError, "already in the ledger"):
            engine.log(self.path, " a", 0.4, "q", "t")
        self.assertEqual(engine.log(self.path, "  b  ", 0.4, "q", "t")["id"], "b")
        self.assertEqual(engine.resolve(self.path, " b ", "yes", "t")["id"], "b")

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
        self.assertLess(result["brier"], result["base_rate_brier"])

    def test_clearly_better_ledger_claims_better_than_base_rate(self):
        result = self.fill([(0.9, "yes"), (0.1, "no")] * 12)
        self.assertTrue(result["better_than_base_rate"])
        self.assertEqual(result["base_rate_verdict"], "better than")
        self.assertIn("better than always predicting the base rate", engine.render(result))

    def test_clearly_worse_ledger_claims_worse_than_base_rate(self):
        result = self.fill([(0.1, "yes"), (0.9, "no")] * 12)
        self.assertFalse(result["better_than_base_rate"])
        self.assertEqual(result["base_rate_verdict"], "worse than")
        self.assertIn("worse than always predicting the base rate", engine.render(result))

    def test_near_tie_ledger_reports_no_detectable_difference(self):
        # 25 predictions with tiny edge over base rate (0.52 vs 0.50 on alternating outcomes)
        cases = [(0.501, "yes"), (0.499, "no")] * 12 + [(0.501, "yes")]
        result = self.fill(cases)
        self.assertLess(result["brier"], result["base_rate_brier"])
        self.assertFalse(result["better_than_base_rate"])
        self.assertEqual(result["base_rate_verdict"], "no detectable difference from")
        self.assertIn("no detectable difference from always predicting the base rate", engine.render(result))

    def test_the_bootstrap_recomputes_the_base_rate_in_each_resample(self):
        # Every forecast is the in-sample base rate, so with b held fixed every d_i is 0 and the interval is [0, 0].
        # With b recomputed per resample the mean difference is (b - b*)^2 >= 0, so the interval opens upwards.
        result = self.fill([(0.5, "yes"), (0.5, "no")] * 10)
        low, high = result["base_rate_diff_ci"]
        self.assertAlmostEqual(low, 0.0)
        self.assertGreater(high, 0.0)
        self.assertEqual(result["base_rate_verdict"], "no detectable difference from")

    def test_the_bootstrap_interval_is_pinned_on_a_small_ledger(self):
        # Fixed seed and resample count: the same ledger always gives the same interval.
        cases = [(0.9, "yes"), (0.2, "no"), (0.7, "yes"), (0.6, "no"), (0.3, "yes"), (0.1, "no")]
        low, high = self.fill(cases)["base_rate_diff_ci"]
        self.assertAlmostEqual(low, -0.197222222, places=6)
        self.assertAlmostEqual(high, 0.142777778, places=6)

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

    def test_a_bin_below_the_minimum_is_shown_but_not_compared(self):
        # 20 resolved so the run may conclude, but the 0.8-1.0 bin holds only two of them.
        ledger = Path(self.path)
        for i in range(18):
            engine.log(ledger, f"n{i}", 0.3, "q", "t")
            engine.resolve(ledger, f"n{i}", "no" if i % 3 else "yes", "t")
        for i in range(2):
            engine.log(ledger, f"h{i}", 0.9, "q", "t")
            engine.resolve(ledger, f"h{i}", "yes", "t")
        result = engine.score(ledger)
        top = [b for b in result["bins"] if b["high"] == 1.0][0]
        self.assertEqual((top["n"], top["compared"]), (2, False))
        text = engine.render(result)
        self.assertIn("| 80%-100% | 2 | - | - |", text)
        self.assertIn("fewer than 5 cases", text)
        self.assertIn("Murphy decomposition", text)
        self.assertIn("in-sample", text)
        spanish = engine.render(result, lang="es")
        self.assertIn("| intervalo | n | probabilidad pronosticada | frecuencia observada |", spanish)
        self.assertIn("| 80%-100% | 2 | - | - |", spanish)
        self.assertIn("Descomposición de Murphy", spanish)
        self.assertIn("menos de 5 casos", spanish)

    def test_the_murphy_terms_add_up_to_the_brier_score(self):
        ledger = Path(self.path)
        # One forecast value per bin, so the three-term identity is exact.
        for i in range(10):
            engine.log(ledger, f"lo{i}", 0.1, "q", "t")
            engine.resolve(ledger, f"lo{i}", "no", "t")
            engine.log(ledger, f"hi{i}", 0.9, "q", "t")
            engine.resolve(ledger, f"hi{i}", "yes", "t")
        result = engine.score(ledger)
        m = result["murphy"]
        self.assertAlmostEqual(result["brier"], m["reliability"] - m["resolution"] + m["uncertainty"], places=12)
        self.assertAlmostEqual(m["residual"], 0.0, places=12)
        self.assertAlmostEqual(m["uncertainty"], result["base_rate"] * (1 - result["base_rate"]), places=12)
        self.assertGreater(m["resolution"], 0.0)   # the bins do separate yes from no

    def test_a_mixed_bin_leaves_a_residual_that_is_reported(self):
        ledger = Path(self.path)
        for i in range(24):
            engine.log(ledger, f"p{i}", 0.1 + 0.03 * i, "q", "t")
            engine.resolve(ledger, f"p{i}", "yes" if i % 4 else "no", "t")
        result = engine.score(ledger)
        m = result["murphy"]
        self.assertAlmostEqual(m["residual"],
                               result["brier"] - (m["reliability"] - m["resolution"] + m["uncertainty"]), places=12)
        self.assertNotEqual(round(m["residual"], 6), 0.0)
        self.assertIn("residual", engine.render(result))

    def _residual_of(self, name, pairs):
        ledger = Path(self.path).with_name(name)
        for i, (p, yes) in enumerate(pairs):
            engine.log(ledger, f"m{i}", p, "q", "t")
            engine.resolve(ledger, f"m{i}", "yes" if yes else "no", "t")
        return engine.score(ledger)["murphy"]["residual"]

    def test_residual_comes_from_the_spread_of_forecasts_not_of_outcomes(self):
        # Equal forecasts per bin, mixed outcomes: the identity is exact.
        self.assertAlmostEqual(self._residual_of("equal.jsonl", [(0.7, 1), (0.7, 0), (0.7, 1), (0.3, 0), (0.3, 1)] * 5),
                               0.0, places=12)
        # Different forecasts within a bin, all-yes or all-no outcomes per bin: a residual is left.
        self.assertGreater(self._residual_of("spread.jsonl", [(0.61, 1), (0.79, 1), (0.21, 0), (0.39, 0)] * 5), 0.001)

    def test_log_resolve_and_score_through_the_cli(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["log", "--id", "ship", "--p", "0.7", "Will it ship?", "--ledger", self.path]), 0)
            self.assertEqual(main(["resolve", "--id", "ship", "--outcome", "yes", "--ledger", self.path]), 0)
            self.assertEqual(main(["score", "--ledger", self.path]), 0)
        text = out.getvalue()
        self.assertIn("logged ship at p=0.7", text)
        self.assertIn("resolved ship as yes", text)
        self.assertIn("Too few resolved predictions to conclude: 1 resolved, need >= 20", text)
        # Below the minimum there is no verdict at all: one prediction is not a calibration finding.
        self.assertNotIn("base rate.", text)
        self.assertNotIn("better than", text)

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
        # 12 resolved is below the minimum, so the run prints the refusal and no verdict.
        self.assertEqual(text, "Too few resolved predictions to conclude: 12 resolved, need >= 20.\n")

    def test_both_languages_have_the_same_message_keys(self):
        self.assertEqual(i18n.M["en"].keys(), i18n.M["es"].keys())

    def test_spanish_example_scores_with_language_from_environment(self):
        args = ["score", "--ledger", str(SPANISH_EXAMPLE)]
        out = io.StringIO()
        with patch.dict(os.environ, CLARENT_LANG="es"), redirect_stdout(out):
            self.assertEqual(main(args), 0)
            self.assertEqual(main(["--lang", "en", *args]), 0)
        self.assertEqual(out.getvalue().splitlines(), [
            "No hay suficientes predicciones resueltas para sacar conclusiones: 12 de 20 necesarias.",
            "Too few resolved predictions to conclude: 12 resolved, need >= 20.",
        ])
        self.assertEqual(engine.score(SPANISH_EXAMPLE)["brier"], engine.score(EXAMPLE)["brier"])

    def test_spanish_output_keeps_ledger_and_json_values(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["--lang", "es", "log", "--id", "ship", "--p", "0.7", "¿Saldrá?",
                                   "--ledger", self.path]), 0)
            self.assertEqual(main(["--lang", "es", "resolve", "--id", "ship", "--outcome", "yes",
                                   "--ledger", self.path]), 0)
        self.assertEqual(out.getvalue().splitlines(), ["se registró ship con p=0.7", "se resolvió ship como sí"])
        rows = [json.loads(line) for line in Path(self.path).read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[1]["outcome"], "yes")
        reports = []
        for lang in ("en", "es"):
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["--lang", lang, "score", "--ledger", self.path, "--format", "json"]), 0)
            reports.append(out.getvalue())
        self.assertEqual(reports[0], reports[1])

    def test_spanish_validation_keeps_line_number_and_exit_code(self):
        Path(self.path).write_text('{"kind": "prediction", "id": "a", "p": 3, "question": "q"}\n', encoding="utf-8")
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(main(["--lang", "es", "score", "--ledger", self.path]), 2)
        self.assertIn("línea 1: p debe estar estrictamente entre 0 y 1", err.getvalue())
