"""tools/action.py: dispatch, the extension point and the summary. No network: comments are off and spc is not run."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import action  # noqa: E402


class Action(unittest.TestCase):
    def run_action(self, **inputs):
        with tempfile.TemporaryDirectory() as tmp:
            summary = Path(tmp) / "summary.md"
            env = {**os.environ, "GITHUB_STEP_SUMMARY": str(summary), "INPUT_COMMENT": "false",
                   "PYTHONPATH": str(ROOT / "src"), **{f"INPUT_{k.upper()}": v for k, v in inputs.items()}}
            with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
                code = action.main()
            return code, summary.read_text(encoding="utf-8")

    def test_redteam_checks_committed_findings(self):
        code, body = self.run_action(methods="redteam",
                                     redteam_findings=str(ROOT / "methods/redteam/examples/pr/findings.json"))
        self.assertEqual(code, 0)
        self.assertTrue(body.startswith(action.MARKER))
        self.assertIn("(exit 0)", body)

    def test_no_findings_gives_the_checklist(self):
        code, body = self.run_action(methods="redteam", redteam_findings="nowhere/*.json")
        self.assertIn("No findings file in this PR", body)

    def test_unknown_method_points_at_the_extension_point(self):
        code, body = self.run_action(methods="gate")
        self.assertEqual(code, 0)
        self.assertIn("No handler for `gate`", body)


if __name__ == "__main__":
    unittest.main()
