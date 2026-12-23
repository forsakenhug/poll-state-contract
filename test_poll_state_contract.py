import unittest
from poll_state_contract import diff, load, snapshot


class PollStateContract(unittest.TestCase):
    def test_old_shape_reports_three_mismatches(self):
        mismatches = diff(load("expected.json"), load("legacy-example.json"))
        self.assertEqual(len(mismatches), 3)
        self.assertEqual(mismatches[0]["expected"]["exit_code"], 137)

    def test_metadata_does_not_change_contract(self):
        failed = {"state": "failed", "exit_code": 137}
        self.assertEqual(diff({"job": failed}, {"job": {**failed, "path": "completed"}}), [])

    def test_success_control(self):
        expected = load("expected.json")
        self.assertEqual(diff(expected, expected), [])

    def test_missing_and_extra_cases(self):
        result = {"state": "running", "exit_code": None}
        self.assertEqual([r["case"] for r in diff({"a": result}, {"b": result})], ["a", "b"])

    def test_inconsistent_state_and_status(self):
        for state, rc in [("running", 0), ("succeeded", 7), ("failed", 0), ("timed_out", 0)]:
            with self.subTest(state=state, rc=rc), self.assertRaises(ValueError):
                snapshot({"state": state, "exit_code": rc})

    def test_unavailable_code_is_not_fabricated(self):
        self.assertEqual(snapshot({"state": "failed", "exit_code": None}),
                         {"state": "failed", "exit_code": None})

    def test_missing_or_malformed_fields(self):
        for bad in [None, {"state": "running"}, {"state": "x", "exit_code": None},
                    {"state": "failed", "exit_code": True}, {"state": "failed", "exit_code": "137"}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                snapshot(bad)

    def test_empty_expected_fails(self):
        with self.assertRaises(ValueError):
            diff({}, {})


if __name__ == "__main__":
    unittest.main()
