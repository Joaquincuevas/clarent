import json
import tempfile
import unittest
from pathlib import Path

from methods.axiomatic.clarent_axiomatic.cli import _check, _validate


class AxiomaticTests(unittest.TestCase):
    def test_uncoupled(self):
        frs, dps, cells = _validate({"frs": [{"id": "FR1", "text": "A"}], "dps": [{"id": "DP1", "text": "X"}], "cells": [{"fr": "FR1", "dp": "DP1", "reason": "direct"}]})
        self.assertEqual(_check(frs, dps, cells)["classification"], "Uncoupled")

    def test_coupled(self):
        frs, dps, cells = _validate({"frs": [{"id": "FR1", "text": "A"}, {"id": "FR2", "text": "B"}], "dps": [{"id": "DP1", "text": "X"}, {"id": "DP2", "text": "Y"}], "cells": [{"fr": "FR1", "dp": "DP1", "reason": "one"}, {"fr": "FR1", "dp": "DP2", "reason": "two"}, {"fr": "FR2", "dp": "DP1", "reason": "three"}]})
        self.assertEqual(_check(frs, dps, cells)["classification"], "Coupled")

    def test_unknown_fr_rejected(self):
        with self.assertRaises(ValueError):
            _validate({"frs": [{"id": "FR1", "text": "A"}], "dps": [{"id": "DP1", "text": "X"}], "cells": [{"fr": "FR2", "dp": "DP1", "reason": "bad"}]})


if __name__ == "__main__":
    unittest.main()
