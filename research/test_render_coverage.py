"""Offline truthfulness checks for the partial-coverage figure."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import render_coverage as coverage


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.data = coverage.load_snapshot(Path(__file__).with_name("partial_coverage.json"))

    def test_missing_cells_remain_unmeasured(self):
        cells = coverage.select_cells(self.data)
        self.assertEqual(len(cells), 58)
        self.assertEqual(sum(row is None for row in cells.values()), 55)
        self.assertEqual(sum(coverage.state(row) == "zero" for row in cells.values()), 3)
        self.assertIsNone(cells["roof-deck-design", "openai/gpt-oss-120b"])

    def test_unmeasured_later_attempt_preserves_prior_measured_result(self):
        cells = coverage.select_cells(self.data)
        self.assertEqual(cells["data-center-site-model", "openai/gpt-oss-120b"]["id"], "gpt-site-baseline")
        self.assertEqual(cells["data-center-site-model", "qwen/qwen3.8-27b"]["id"], "qwen-site-16")

    def test_positive_status_is_distinct_and_latest_selection_is_not_best_score(self):
        data = copy.deepcopy(self.data)
        row = copy.deepcopy(data["runs"][0])
        row.update(id="synthetic-fixture", score=0.25, finished_utc="2026-12-27T17:20:00+00:00")
        data["runs"].append(row)
        self.assertEqual(coverage.state(coverage.select_cells(data)[row["task_id"], row["model"]]), "positive")
        row2 = copy.deepcopy(row)
        row2.update(id="later-synthetic-fixture", score=0.0, finished_utc="2026-12-27T17:21:00+00:00")
        data["runs"].append(row2)
        self.assertEqual(coverage.state(coverage.select_cells(data)[row["task_id"], row["model"]]), "zero")

    def test_unmeasured_zero_and_future_result_are_rejected(self):
        for field, value in [("score", 0), ("finished_utc", "2027-01-01T00:00:00+00:00")]:
            data = copy.deepcopy(self.data)
            row = next(r for r in data["runs"] if not r["measured"])
            row[field] = value
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "input.json"
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    coverage.load_snapshot(path)


if __name__ == "__main__":
    unittest.main()
