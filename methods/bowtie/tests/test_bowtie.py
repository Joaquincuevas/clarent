import unittest

from methods.bowtie.clarent_bowtie.cli import _check, _validate


class BowtieTests(unittest.TestCase):
    def test_unguarded_and_shared_dependency(self):
        threats, consequences, barriers = _validate({"top_event": "loss of service", "threats": [{"id": "T1", "text": "bad command"}], "consequences": [{"id": "C1", "text": "loss"}], "barriers": [{"id": "B1", "owner": "Ops", "check": "restore", "side": "preventive", "paths": ["T1"], "dependencies": ["bucket"]}, {"id": "B2", "owner": "DB", "check": "test", "side": "mitigating", "paths": ["C1"], "dependencies": ["bucket"]}]})
        result = _check(threats, consequences, barriers)
        self.assertEqual(result["shared"][0]["dependencies"], ["bucket"])
        self.assertEqual(result["threats"][0]["count"], 1)
        self.assertEqual(result["consequences"][0]["count"], 1)

    def test_unknown_path_rejected(self):
        with self.assertRaises(ValueError):
            _validate({"top_event": "loss of service", "threats": [{"id": "T1", "text": "bad"}], "consequences": [], "barriers": [{"id": "B1", "owner": "Ops", "check": "test", "side": "preventive", "paths": ["T9"]}]})

    def test_barrier_requires_owner_and_check(self):
        with self.assertRaises(ValueError):
            _validate({"top_event": "event", "threats": [{"id": "T1", "text": "bad"}], "consequences": [], "barriers": [{"id": "B1", "paths": ["T1"]}]})


    def test_rejects_non_object_items_and_wrong_barrier_side(self):
        with self.assertRaisesRegex(ValueError, "only objects"):
            _validate({"top_event": "event", "threats": [{"id": "T1", "text": "bad"}, None], "consequences": [], "barriers": []})
        with self.assertRaisesRegex(ValueError, "unknown mitigating path"):
            _validate({"top_event": "event", "threats": [{"id": "T1", "text": "bad"}], "consequences": [], "barriers": [{"id": "B1", "owner": "Ops", "check": "test", "side": "mitigating", "paths": ["T1"]}]})

    def test_rejects_non_string_path_ids(self):
        with self.assertRaisesRegex(ValueError, "unknown preventive path"):
            _validate({"top_event": "event", "threats": [{"id": "T1", "text": "bad"}], "consequences": [], "barriers": [{"id": "B1", "owner": "Ops", "check": "test", "side": "preventive", "paths": [[]]}]})


if __name__ == "__main__":
    unittest.main()
