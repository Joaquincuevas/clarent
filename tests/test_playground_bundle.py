"""Source parity and transport-boundary tests; no browser dependency needed."""
import importlib.util
import io
import json
from pathlib import Path
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_playground", ROOT / "tools/build_playground.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class PlaygroundBundleTests(unittest.TestCase):
    def test_generated_assets_are_current_and_reproducible(self):
        expected = builder.artifacts()
        self.assertEqual(expected, builder.artifacts())
        for name, content in expected.items():
            with self.subTest(asset=name):
                self.assertEqual((ROOT / "docs/playground" / name).read_bytes(), content,
                                 "Run python tools/build_playground.py")

    def test_archive_contains_exact_engine_source_and_data_bytes(self):
        with zipfile.ZipFile(io.BytesIO(builder.artifacts()["engines.zip"])) as archive:
            for name in archive.namelist():
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
            for method, package in builder.METHODS.items():
                self.assertIn(f"methods/{method}/{package}/engine.py", archive.namelist())
            self.assertIn("methods/triz-matrix/clarent_triz/data/matrix.json", archive.namelist())

    def test_all_real_ach_cases_are_shipped_without_rewriting_analysis(self):
        cases = json.loads(builder.artifacts()["cases.json"])
        paths = sorted((ROOT / "evals/ach").glob("*/analysis.json"))
        self.assertEqual(len(cases), len(paths))
        for case, path in zip(cases, paths):
            self.assertEqual(case["analysis"], json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
