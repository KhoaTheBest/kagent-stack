import json
import tempfile
import unittest
from pathlib import Path
import runner


class RunnerTests(unittest.TestCase):
    def test_cases_are_unique(self):
        cases = runner.load_cases()
        self.assertEqual(len(cases), 18)
        self.assertEqual(len({c["id"] for c in cases}), 18)

    def test_prepare_and_validate(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.json"
            runner.prepare(path)
            data = json.loads(path.read_text())
            self.assertEqual(len(data["runs"]), 36)
            runner.validate(data, {c["id"] for c in runner.load_cases()})

    def test_rejects_invalid_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.json"
            runner.prepare(path)
            data = json.loads(path.read_text())
            data["runs"][0]["scores"]["routing"] = 3
            with self.assertRaises(ValueError):
                runner.validate(data, {c["id"] for c in runner.load_cases()})

    def test_rejects_duplicate_runs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.json"
            runner.prepare(path)
            data = json.loads(path.read_text())
            data["runs"].append(dict(data["runs"][0]))
            with self.assertRaises(ValueError):
                runner.validate(data, {c["id"] for c in runner.load_cases()})


if __name__ == "__main__":
    unittest.main()
