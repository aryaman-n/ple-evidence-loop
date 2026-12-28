"""Authoring checks for partial failure evidence; no runtime/model calls."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import render_failure_breakdown as figure


class FailureFigureTests(unittest.TestCase):
    def setUp(self):
        self.data = figure.load_snapshot(Path(__file__).with_name("partial_failure_breakdown.json"))

    def validate(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            path.write_text(json.dumps(data))
            return figure.load_snapshot(path)

    def test_snapshot_separates_repeated_runs_missing_cells_and_overlapping_events(self):
        stats = figure.summarize(self.data)
        self.assertEqual(stats["measured_zero_runs"], 7)
        self.assertEqual(stats["unmeasured_grader_failures"], 1)
        self.assertEqual(stats["category_counts"], {
            "api_failure": 6, "format_failure": 3,
            "request_limit": 1, "input_limit": 1})
        cells = figure.coverage.select_cells(self.data)
        self.assertEqual(sum(r is None for r in cells.values()), 55)
        self.assertEqual(cells["data-center-site-model", "openai/gpt-oss-120b"]["id"], "gpt-site-baseline")
        self.assertEqual(cells["data-center-site-model", "qwen/qwen3.8-27b"]["id"], "qwen-site-16")
        self.assertEqual(cells["wind-diaphragm-shear", "openai/gpt-oss-120b"]["id"], "recovery-wind32-001")

    def test_unmeasured_append_does_not_replace_latest_measured_or_count_as_failure(self):
        data = copy.deepcopy(self.data)
        row = copy.deepcopy(data["runs"][-1])
        row.update(id="synthetic-unmeasured", measured=False, score=None,
                   finished_utc="2026-12-27T20:00:00+00:00", observed_categories=[],
                   category_evidence=[], unmeasured_reason="transport_failure")
        data["snapshot_utc"] = row["finished_utc"]
        data["runs"].append(row)
        data = self.validate(data)
        self.assertEqual(figure.summarize(data)["measured_zero_runs"], 7)
        self.assertEqual(figure.summarize(data)["unmeasured_runs"], 2)
        self.assertEqual(figure.coverage.select_cells(data)[row["task_id"],row["model"]]["id"], "recovery-wind32-001")

    def test_later_positive_append_replaces_cell_but_does_not_become_zero_failure(self):
        data = copy.deepcopy(self.data)
        row = copy.deepcopy(data["runs"][-1])
        row.update(id="synthetic-positive", score=0.25,
                   finished_utc="2026-12-27T20:00:00+00:00", observed_categories=[], category_evidence=[])
        data["snapshot_utc"] = row["finished_utc"]
        data["runs"].append(row)
        data = self.validate(data)
        stats = figure.summarize(data)
        self.assertEqual(stats["measured_runs"], 8)
        self.assertEqual(stats["measured_zero_runs"], 7)
        selected = figure.coverage.select_cells(data)[row["task_id"],row["model"]]
        self.assertEqual(figure.coverage.state(selected), "positive")
        self.assertEqual(selected["observed_categories"], [])

    def test_duplicate_run_and_unsupported_categories_are_rejected(self):
        mutations = (
            lambda d: d["runs"].append(copy.deepcopy(d["runs"][0])),
            lambda d: d["runs"][0].update(observed_categories=["engineering_wrong"]),
            lambda d: d["runs"][0].update(observed_categories=["api_failure", "api_failure"]),
            lambda d: d["runs"][0].update(category_evidence=[]),
            lambda d: next(r for r in d["runs"] if not r["measured"]).update(observed_categories=["api_failure"]),
        )
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                data = copy.deepcopy(self.data)
                mutate(data)
                with self.assertRaises(ValueError):
                    self.validate(data)

    def test_missing_score_requires_explicit_unmeasured_and_never_coerces_zero(self):
        for measured, score in [(True, None), (False, 0.0)]:
            with self.subTest(measured=measured, score=score):
                data = copy.deepcopy(self.data)
                data["runs"][0].update(measured=measured, score=score)
                with self.assertRaises(ValueError):
                    self.validate(data)


if __name__ == "__main__":
    unittest.main()
