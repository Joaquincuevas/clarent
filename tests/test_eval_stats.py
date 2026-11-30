"""Wilson intervals used in evals/RESULTS.md (reference values: Wilson 1927 score interval, z = 1.96)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals"))
import run  # noqa: E402


class Wilson(unittest.TestCase):
    def test_reference_values(self):
        self.assertEqual(run.wilson(5, 10), [0.237, 0.763])
        self.assertEqual(run.wilson(10, 10), [0.722, 1.0])
        self.assertEqual(run.wilson(0, 10), [0.0, 0.278])
        self.assertEqual(run.wilson(3, 5), [0.231, 0.882])
        self.assertIsNone(run.wilson(0, 0))


if __name__ == "__main__":
    unittest.main()
