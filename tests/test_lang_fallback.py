"""Language handling at the core CLI dispatch boundary."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ACH = ("ach", "score", "methods/ach/examples/flaky-test.json")


def run_cli(*args, lang="en"):
    return subprocess.run(
        [sys.executable, "-m", "clarent", *args], cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "CLARENT_LANG": lang},
        capture_output=True, text=True, encoding="utf-8",
    )


class LangFallbackTests(unittest.TestCase):
    def test_unsupported_flag(self):
        result = run_cli("--lang", "xx", *ACH)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "warning: ach has no 'xx' messages; using English\n")
        self.assertIn("## Conclusion", result.stdout)

    def test_unsupported_environment(self):
        result = run_cli(*ACH, lang="xx")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "warning: ach has no 'xx' messages; using English\n")
        self.assertIn("## Conclusion", result.stdout)

    def test_supported_spanish(self):
        result = run_cli("--lang", "es", *ACH)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("## Conclusión", result.stdout)

    def test_method_without_i18n(self):
        args = ("fermi", "run", "methods/fermi/examples/log-storage.json")
        result = run_cli("--lang", "xx", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, run_cli(*args).stdout)
