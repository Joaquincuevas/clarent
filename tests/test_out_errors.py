"""Regression tests for issue #88: an unwritable --out/--svg path must print
`error: <path>: <OS error>` to stderr and exit 2, without a traceback.

Each command is run through `python -m clarent` in a subprocess so the exit
code and the real stderr are observed (not just the in-process return value).

Run from the repo root:  python -m unittest discover -s tests
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "methods" / "ach" / "examples"


def run_cmd(*argv):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + env.get("PYTHONPATH", "")
    return subprocess.run(
        [sys.executable, "-m", "clarent", *argv],
        cwd=ROOT, env=env, capture_output=True, text=True,
    )


class OutWriteErrors(unittest.TestCase):
    def assert_clean_error(self, proc, path):
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("error:", proc.stderr)
        self.assertIn(path, proc.stderr)

    def test_ach_score(self):
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("ach", "score", str(EX / "flaky-test.json"), "--out", bad), bad)

    def test_aar_review(self):
        p = ROOT / "methods" / "aar" / "examples" / "release.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("aar", "report", str(p), "--out", bad), bad)

    def test_carver_rank(self):
        p = ROOT / "methods" / "carver" / "examples" / "services.synthetic.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("carver", "rank", str(p), "--out", bad), bad)

    def test_delphi_summary(self):
        p = ROOT / "methods" / "delphi" / "examples" / "migration-estimate.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("delphi", "summary", str(p), "--out", bad), bad)

    def test_fermi_run(self):
        p = ROOT / "methods" / "fermi" / "examples" / "log-storage.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("fermi", "run", str(p), "--out", bad), bad)

    def test_redteam_check(self):
        p = ROOT / "methods" / "redteam" / "examples" / "design-doc" / "findings.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("redteam", "check", str(p), "--out", bad), bad)

    def test_spc_chart_out_only(self):
        p = ROOT / "methods" / "spc" / "examples" / "flaky-rate.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("spc", "chart", str(p), "--out", bad), bad)

    def test_spc_chart_out_and_svg(self):
        p = ROOT / "methods" / "spc" / "examples" / "flaky-rate.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            # Failure on --svg is reported before any "written" line.
            self.assert_clean_error(
                run_cmd("spc", "chart", str(p), "--svg", bad + ".svg", "--out", bad), bad)

    def test_triz_analyze(self):
        p = ROOT / "methods" / "triz-matrix" / "examples" / "search-api.json"
        with tempfile.TemporaryDirectory() as d:
            bad = str(Path(d) / "missing" / "x.md")
            self.assert_clean_error(run_cmd("triz-matrix", "analyze", str(p), "--out", bad), bad)


class ValidOutStillWorks(unittest.TestCase):
    def test_ach_score_valid_out(self):
        with tempfile.TemporaryDirectory() as d:
            good = str(Path(d) / "report.md")
            proc = run_cmd("ach", "score", str(EX / "flaky-test.json"), "--out", good)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(Path(good).exists())
            self.assertGreater(Path(good).stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
