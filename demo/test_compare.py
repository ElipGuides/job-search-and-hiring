import json
import unittest
from pathlib import Path

from compare import compare, status


class JobComparisonTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).with_name("example.json")
        self.data = json.loads(path.read_text(encoding="utf-8"))

    def test_only_management_changes(self):
        output = compare(self.data)
        self.assertIn("[A2] [P1] Matches preference → [P2] Different from preference", output)
        self.assertIn("[B2] [P1] Different from preference → [P2] Matches preference", output)
        self.assertIn("[C2] [P1] Unknown → [P2] Unknown", output)
        for key, result in (("A1", "Meets requirement"), ("B1", "Unknown"), ("C1", "Conflict")):
            self.assertIn(f"[M1, {key}] {result} (both times)", output)

    def test_missing_fact_cannot_satisfy_negative_preference(self):
        del self.data["jobs"][0]["reports"]["value"]
        self.assertIn("[A2] [P1] Unknown → [P2] Unknown", compare(self.data))
        self.assertEqual(status(False, False), "Matches preference")

    def test_past_work_does_not_set_future_preferences(self):
        original = compare(self.data).splitlines()[1:]
        self.data["resume"]["excerpt"] = "Managed three teams."
        self.assertEqual(original, compare(self.data).splitlines()[1:])

    def test_every_open_question_has_a_source(self):
        output = compare(self.data)
        for key in ("B1", "C1", "C2"):
            self.assertIn(f"Ask [{key}]", output)
        self.assertEqual(output.count("Ask ["), 3)

    def test_confirming_location_changes_no_other_role(self):
        original = compare(self.data).split("\n\n")
        self.data["jobs"][1]["remote"]["confirmation"] = {
            "id": "B3", "value": True,
            "excerpt": "Fully remote from Portugal is permitted.",
        }
        updated = compare(self.data).split("\n\n")
        self.assertEqual(original[:2] + original[3:], updated[:2] + updated[3:])
        self.assertIn("[M1, B3] Meets requirement", updated[2])
        self.assertIn(original[2].splitlines()[1], updated[2])
        self.assertIn("Follow-up [B3]", updated[2])
        self.assertNotIn("Ask [B1]", updated[2])
        self.assertIn(original[2].splitlines()[4], updated[2])

    def test_confirmation_with_a_negative_answer(self):
        self.data["jobs"][1]["remote"]["confirmation"] = {
            "id": "B3", "value": False,
            "excerpt": "We cannot employ someone working from Portugal.",
        }
        result = compare(self.data)
        self.assertIn("[M1, B3] Conflict", result)
        self.assertNotIn("Ask [B1]", result)
        self.assertIn("Ask [C1]", result)

    def test_confirmation_needs_a_new_source_and_an_answer(self):
        for row in ({"id": "B1", "value": True, "excerpt": "Yes"},
                    {"id": "B3", "value": None, "excerpt": "Unclear"},
                    {"id": "B3", "value": False},
                    {"id": "A1", "value": True, "excerpt": "Yes"},
                    {"id": "B3", "value": False, "excerpt": "   "}, None):
            self.data["jobs"][1]["remote"]["confirmation"] = row
            with self.subTest(row=row), self.assertRaises(ValueError):
                compare(self.data)

    def test_bad_data_is_not_treated_as_true_or_false(self):
        for value in ("false", 0, 1, []):
            with self.subTest(value=value), self.assertRaises(ValueError):
                status(value, False)
        with self.assertRaises(ValueError):
            status(None, None)


if __name__ == "__main__":
    unittest.main()
