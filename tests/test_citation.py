"""tools/check_citation.py: CITATION.cff must follow pyproject.toml and CHANGELOG.md."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_citation  # noqa: E402

PYPROJECT = '[project]\nname = "x"\nversion = "1.2.0"\n'
CHANGELOG = "# Changelog\n\n## [Unreleased]\n\n## [1.2.0] - 2026-12-03\n"


class CitationCheckTests(unittest.TestCase):
    def run_check(self, cff):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
            (root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
            if cff is not None:
                (root / "CITATION.cff").write_text(cff, encoding="utf-8")
            return check_citation.problems(root)

    def test_matching_file_passes(self):
        self.assertEqual(self.run_check('cff-version: 1.2.0\nversion: 1.2.0\ndate-released: "2026-12-03"\n'), [])

    def test_stale_version_and_date_fail(self):
        probs = self.run_check('cff-version: 1.2.0\nversion: 1.1.0\ndate-released: "2026-11-01"\n')
        self.assertEqual(len(probs), 2)

    def test_missing_file_fails(self):
        self.assertEqual(self.run_check(None), ["CITATION.cff is missing"])

    def test_repo_is_in_sync(self):
        if (ROOT / "CITATION.cff").is_file():
            self.assertEqual(check_citation.problems(), [])


if __name__ == "__main__":
    unittest.main()
