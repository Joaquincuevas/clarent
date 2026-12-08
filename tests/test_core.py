"""Core tests: discovery, doctor (positive and negative cases), and delegation to a method CLI.

Run from the repo root:  python -m unittest discover -s tests
"""
import datetime as dt
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from clarent import cli, registry  # noqa: E402

ACH_DIR = ROOT / "methods" / "ach"


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TempMethods(unittest.TestCase):
    """Each test gets a private copy of the ach method to break on purpose."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        shutil.copytree(ACH_DIR, self.tmp / "ach", ignore=shutil.ignore_patterns("__pycache__"))

    def method(self):
        return registry.discover(self.tmp)[0]

    def problems(self):
        return registry.doctor(self.method())


class DiscoveryTests(unittest.TestCase):
    def test_ach_is_discovered(self):
        ids = [m.id for m in registry.discover(ROOT / "methods")]
        self.assertIn("ach", ids)

    def test_list_command(self):
        code, out, _ = run("list")
        self.assertEqual(code, 0)
        self.assertIn("ach", out)

    def test_list_json(self):
        code, out, _ = run("list", "--format", "json")
        self.assertEqual(code, 0)
        self.assertTrue(any(m["id"] == "ach" for m in json.loads(out)))


class CompletionTests(unittest.TestCase):
    def test_completion_uses_methods_from_the_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            method = Path(tmp) / "custom-method"
            method.mkdir()
            (method / "method.toml").write_text('id = "custom-method"\n', encoding="utf-8")
            with mock.patch.object(registry, "methods_dir", return_value=Path(tmp)):
                for shell, registration in (
                    ("bash", "complete -o default -F _clarent_complete clarent"),
                    ("zsh", "compdef _clarent_complete clarent"),
                ):
                    with self.subTest(shell=shell):
                        code, script, err = run("completion", shell)
                        self.assertEqual((code, err), (0, ""))
                        self.assertIn(registration, script)
                        self.assertIn("custom-method", script)
                        self.assertNotIn(" ach ", script)

    def test_unsupported_completion_shell_is_rejected(self):
        with redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as caught:
                cli.main(["completion", "fish"])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("{bash,zsh}", err.getvalue())


class DoctorTests(TempMethods):
    def test_reference_method_is_healthy(self):
        self.assertEqual(self.problems(), [])

    def test_missing_card_section_is_reported(self):
        card = self.tmp / "ach" / "CARD.md"
        card.write_text(card.read_text(encoding="utf-8").replace("## Limitations", "## Notes"), encoding="utf-8")
        self.assertTrue(any("Limitations" in p for p in self.problems()))

    def test_missing_card_is_reported(self):
        (self.tmp / "ach" / "CARD.md").unlink()
        self.assertTrue(any("CARD.md is missing" in p for p in self.problems()))

    def test_blocked_or_read_source_without_url_is_reported(self):
        mf = self.tmp / "ach" / "method.toml"
        mf.write_text(mf.read_text(encoding="utf-8") + '\n[[sources]]\ntitle = "x"\nverification = "read"\n', encoding="utf-8")
        self.assertTrue(any("requires a url" in p for p in self.problems()))

    def test_invented_verification_level_is_rejected(self):
        mf = self.tmp / "ach" / "method.toml"
        text = mf.read_text(encoding="utf-8").replace('verification = "read"', 'verification = "trust-me"', 1)
        mf.write_text(text, encoding="utf-8")
        self.assertTrue(any("verification must be one of" in p for p in self.problems()))

    def test_stale_novelty_claim_is_a_warning_not_a_failure(self):
        late = dt.date(2027, 6, 1)   # > 90 days after the 2026-11-24 scan
        self.assertEqual(self.problems(), [])                                  # doctor stays green
        self.assertTrue(any("days old" in w for w in registry.stale_claims(self.method(), late)))
        self.assertEqual(registry.stale_claims(self.method(), dt.date(2026, 12, 1)), [])

    def test_long_skill_description_is_reported(self):
        sk = self.tmp / "ach" / "skill" / "SKILL.md"
        text = sk.read_text(encoding="utf-8").replace("description: ", "description: " + "x" * 400 + " ", 1)
        sk.write_text(text, encoding="utf-8")
        self.assertTrue(any("max 300" in p for p in self.problems()))

    def test_missing_tests_and_examples_are_reported(self):
        shutil.rmtree(self.tmp / "ach" / "tests")
        shutil.rmtree(self.tmp / "ach" / "examples")
        probs = self.problems()
        self.assertTrue(any("tests/" in p for p in probs))
        self.assertTrue(any("examples/" in p for p in probs))

    def test_id_must_match_folder(self):
        mf = self.tmp / "ach" / "method.toml"
        mf.write_text(mf.read_text(encoding="utf-8").replace('id = "ach"', 'id = "other"', 1), encoding="utf-8")
        self.assertTrue(any("must equal folder name" in p for p in self.problems()))

    def test_experimental_status_is_valid_and_marked(self):
        mf = self.tmp / "ach" / "method.toml"
        mf.write_text(mf.read_text(encoding="utf-8").replace('status = "reference"', 'status = "experimental"', 1),
                      encoding="utf-8")
        self.assertEqual(self.problems(), [])
        old = registry.discover
        m = self.method()
        registry.discover = lambda *a: [m]
        try:
            code, out, _ = run("doctor")
        finally:
            registry.discover = old
        self.assertEqual(code, 0)
        self.assertIn("ach (experimental)", out)

    def test_doctor_command_exit_codes(self):
        self.assertEqual(run("doctor", "ach")[0], 0)      # staleness never fails by default
        self.assertEqual(run("doctor", "nope")[0], 2)


class DoctorJsonTests(TempMethods):
    """`clarent doctor --format json` prints [{method, ok, problems: [{level, message}]}] with the text exit codes."""

    def doctor(self, *args):
        """Run `clarent doctor` on this test's copy of ach only."""
        m = self.method()
        with mock.patch.object(registry, "discover", return_value=[m]):
            return run("doctor", *args)

    def test_json_reports_every_shipped_method(self):
        code, out, _ = run("doctor", "--format", "json")
        report = json.loads(out)
        self.assertEqual([r["method"] for r in report], [m.id for m in registry.discover()])
        for r in report:
            with self.subTest(method=r["method"]):
                self.assertEqual(set(r), {"method", "ok", "problems"})
                for p in r["problems"]:
                    self.assertEqual(set(p), {"level", "message"})
                    self.assertIn(p["level"], ("error", "warning"))
                    self.assertIsInstance(p["message"], str)
                self.assertIs(r["ok"], all(p["level"] == "warning" for p in r["problems"]))
        self.assertEqual(code, 0 if all(r["ok"] for r in report) else 1)
        self.assertEqual(code, run("doctor")[0])

    def test_problem_is_an_error_and_fails_the_method(self):
        card = self.tmp / "ach" / "CARD.md"
        card.write_text(card.read_text(encoding="utf-8").replace("## Limitations", "## Notes"), encoding="utf-8")
        code, out, _ = self.doctor("--format", "json")
        self.assertEqual(code, 1)
        self.assertEqual(code, self.doctor()[0])
        [entry] = json.loads(out)
        self.assertEqual((entry["method"], entry["ok"]), ("ach", False))
        self.assertIn({"level": "error", "message": "CARD.md: missing section '## Limitations'"}, entry["problems"])

    def test_stale_claim_is_a_warning_unless_fail_on_stale(self):
        mf = self.tmp / "ach" / "method.toml"
        mf.write_text(re.sub(r'^checked_on = ".*"$', 'checked_on = "2000-01-01"', mf.read_text(encoding="utf-8"),
                             count=1, flags=re.M), encoding="utf-8")
        code, out, _ = self.doctor("--format", "json")
        [entry] = json.loads(out)
        self.assertEqual((code, entry["ok"]), (0, True))
        self.assertEqual([p["level"] for p in entry["problems"]], ["warning"])
        self.assertIn("days old", entry["problems"][0]["message"])
        code, out, _ = self.doctor("ach", "--fail-on-stale", "--format=json")   # options may follow method ids
        self.assertEqual((code, json.loads(out)[0]["ok"]), (1, False))
        self.assertEqual(code, self.doctor("ach", "--fail-on-stale")[0])

    def test_unknown_method_and_unsupported_format_exit_2(self):
        code, out, err = run("doctor", "--format", "json", "nope")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("unknown method(s): nope", err)
        for args in (("--format", "xml"), ("--format",)):
            with self.subTest(args=args), redirect_stderr(io.StringIO()) as err:
                with self.assertRaises(SystemExit) as caught:
                    cli.main(["doctor", *args])
                self.assertEqual(caught.exception.code, 2)
                self.assertIn("clarent doctor", err.getvalue())


class DelegationTests(unittest.TestCase):
    EXAMPLE = str(ACH_DIR / "examples" / "flaky-test.json")

    def test_ach_validate_through_core(self):
        code, out, _ = run("ach", "validate", self.EXAMPLE, "--strict")
        self.assertEqual(code, 0)
        self.assertIn("6 hypotheses", out)

    def test_ach_score_through_core_matches_expected_leaders(self):
        code, out, _ = run("ach", "score", self.EXAMPLE, "--format", "json")
        self.assertEqual(code, 0)
        self.assertEqual(tuple(json.loads(out)["leaders"]), ("H1", "H5"))

    def test_unknown_command(self):
        code, _, err = run("does-not-exist")
        self.assertEqual(code, 2)
        self.assertIn("unknown command", err)



class CliValidationTests(unittest.TestCase):
    def test_unknown_method_suggests_closest_and_lists_installed(self):
        code, out, err = run("acch", "score", "example.json")
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("did you mean 'ach'?", err)
        for method in registry.discover():
            self.assertIn(method.id, err)

    def test_unrelated_unknown_command_does_not_invent_suggestion(self):
        code, _, err = run("zzzzzzzzzzzzzzzz")
        self.assertEqual(code, 2)
        self.assertNotIn("did you mean", err)
        self.assertIn("Installed methods:", err)

    def test_unsupported_list_format_is_rejected(self):
        for args in (("--format", "xml"), ("--format",), ("--unknown",)):
            with self.subTest(args=args), redirect_stderr(io.StringIO()) as err:
                with self.assertRaises(SystemExit) as caught:
                    cli.main(["list", *args])
                self.assertEqual(caught.exception.code, 2)
                self.assertIn("clarent list", err.getvalue())

    def test_explicit_text_and_default_list_are_identical(self):
        self.assertEqual(run("list"), run("list", "--format", "text"))

    def test_equals_json_format_is_supported(self):
        code, out, _ = run("list", "--format=json")
        self.assertEqual(code, 0)
        self.assertIsInstance(json.loads(out), list)

    def test_missing_subcommand_names_choices_for_every_method(self):
        for method in registry.discover():
            with self.subTest(method=method.id), redirect_stderr(io.StringIO()) as err:
                with self.assertRaises(SystemExit) as caught:
                    registry.get_main(method)([])
                self.assertEqual(caught.exception.code, 2)
                self.assertIn("<command>", err.getvalue())
                self.assertIn("{", err.getvalue())
                self.assertNotIn("required: cmd", err.getvalue())


if __name__ == "__main__":
    unittest.main()
