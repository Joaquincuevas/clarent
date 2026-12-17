import unittest

from methods.qfd.clarent_qfd.cli import _rank, _validate


class QfdTests(unittest.TestCase):
    def test_rank_and_unserved_need(self):
        needs, requirements, cells, roof = _validate({"needs": [{"id": "N1", "text": "A", "weight": 5}, {"id": "N2", "text": "B", "weight": 2}], "requirements": [{"id": "TR1", "text": "X"}, {"id": "TR2", "text": "Y"}], "cells": [{"need": "N1", "requirement": "TR1", "value": 9, "reason": "direct"}]})
        result = _rank(needs, requirements, cells, roof)
        self.assertEqual(result["ranking"][0]["id"], "TR1")
        self.assertIn("N2", result["unserved"])
        self.assertIn("TR2", result["empty_requirements"])

    def test_invalid_relationship_rejected(self):
        with self.assertRaises(ValueError):
            _validate({"needs": [{"id": "N1", "text": "A", "weight": 1}], "requirements": [{"id": "TR1", "text": "X"}], "cells": [{"need": "N1", "requirement": "TR1", "value": 4, "reason": "bad"}]})

    def test_unknown_need_rejected(self):
        with self.assertRaises(ValueError):
            _validate({"needs": [{"id": "N1", "text": "A", "weight": 1}], "requirements": [{"id": "TR1", "text": "X"}], "cells": [{"need": "N9", "requirement": "TR1", "value": 9, "reason": "bad"}]})

    def test_validates_roof_and_reports_negative_top_three(self):
        needs, requirements, cells, roof = _validate({
            "needs": [{"id": "N1", "text": "A", "weight": 5}],
            "requirements": [{"id": "TR1", "text": "X"}, {"id": "TR2", "text": "Y"}],
            "cells": [
                {"need": "N1", "requirement": "TR1", "value": 9, "reason": "direct"},
                {"need": "N1", "requirement": "TR2", "value": 3, "reason": "indirect"},
            ],
            "roof": [{"left": "TR1", "right": "TR2", "correlation": "negative"}],
        })
        result = _rank(needs, requirements, cells, roof)
        self.assertEqual(result["negative_roof"], roof)
        self.assertEqual(sum(result["relative_importance"].values()), 100.0)

    def test_rejects_unknown_roof_requirement_and_boolean_relationship(self):
        base = {
            "needs": [{"id": "N1", "text": "A", "weight": 5}],
            "requirements": [{"id": "TR1", "text": "X"}],
            "cells": [],
        }
        with self.assertRaisesRegex(ValueError, "unknown technical requirement"):
            _validate({**base, "roof": [{"left": "TR1", "right": "TR9", "correlation": "negative"}]})
        with self.assertRaisesRegex(ValueError, "9, 3, or 1"):
            _validate({**base, "cells": [{"need": "N1", "requirement": "TR1", "value": True, "reason": "bad"}]})

    def test_rejects_non_string_relationship_ids(self):
        with self.assertRaisesRegex(ValueError, "IDs must be strings"):
            _validate({
                "needs": [{"id": "N1", "text": "A", "weight": 5}],
                "requirements": [{"id": "TR1", "text": "X"}],
                "cells": [{"need": [], "requirement": "TR1", "value": 9, "reason": "bad"}],
            })


if __name__ == "__main__":
    unittest.main()
