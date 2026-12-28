"""Synthetic fixtures for report correctness; these are NOT benchmark results."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("analysis", Path(__file__).resolve().parents[1] / "research/analyze.py")
analysis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(analysis)


def fixture(rows):
    return {"model": "synthetic-test-model", "score": 0.999,
            "model_base_url": "https://example.invalid/?key=DO_NOT_EXPORT_SECRET",
            "tasks": rows}


def row(task="a", score=0.8, measured=True, tokens=None):
    return {"id": task, "score": score, "measured": measured,
            "seconds": 12, "tokens": tokens}


PRICE = {"input_includes_cached": True, "source_url": "https://example.invalid/synthetic-test-price",
         "verified_at": "2026-12-27", "usd_per_million": {"input": 2, "cache": 0.2, "output": 8}}


class AnalysisTests(unittest.TestCase):
    def test_full_denominator_and_unmeasured_are_explicit(self):
        result = analysis.summarize("fixture", fixture([row(), row("b", 0.9, False)]), ["a", "b", "c"])
        self.assertAlmostEqual(result["full_set_mean"], 0.8 / 3)
        self.assertEqual(result["measured_only_mean"], 0.8)
        self.assertEqual(result["unmeasured_tasks"], ["b", "c"])
        self.assertIsNone(result["tasks"][1]["score"])
        self.assertIsNone(result["recorded_harness_cost_usd_estimate"])

    def test_cache_is_not_double_billed(self):
        self.assertAlmostEqual(analysis.estimate_cost({"input": 1000, "cache": 600, "output": 100}, PRICE), 0.00172)
        with self.assertRaises(ValueError):
            analysis.estimate_cost({"input": 100, "cache": 600, "output": 100}, PRICE)

    def test_missing_tokens_are_unknown_not_free(self):
        result = analysis.summarize("fixture", fixture([row()]), ["a"], {"synthetic-test-model": PRICE})
        self.assertIsNone(result["recorded_harness_cost_usd_estimate"])
        self.assertEqual(result["token_coverage_tasks"], 0)
        self.assertIsNone(result["recorded_token_totals"])

    def test_missing_tokens_allow_runtime_report_without_token_plot(self):
        result = analysis.summarize("fixture", fixture([row()]), ["a"])
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "reports"
            analysis.render_reports([result], dest)
            self.assertTrue((dest / "score-vs-runtime.svg").is_file())
            self.assertFalse((dest / "score-vs-tokens.svg").exists())
            self.assertIsNone(json.loads((dest / "summary.json").read_text())[0]["recorded_token_totals"])

    def test_explicit_zero_tokens_are_recorded_and_partial_totals_are_lower_bounds(self):
        zeros = {"input": 0, "cache": 0, "output": 0}
        result = analysis.summarize("fixture", fixture([row(tokens=zeros), row("b")]), ["a", "b"])
        self.assertEqual(result["token_coverage_tasks"], 1)
        self.assertEqual(result["recorded_token_totals"], zeros)

    def test_duplicate_or_out_of_range_results_rejected(self):
        for rows in [[row(), row()], [row(score=1.2)], [row(score=float("nan"))], [row("unknown")]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                analysis.summarize("fixture", fixture(rows), ["a"])

    def test_manual_failures_only(self):
        result = analysis.summarize("fixture", fixture([row(score=0)]), ["a"])
        self.assertEqual(result["tasks"][0]["manual_failure_categories"], [])
        result = analysis.summarize("fixture", fixture([row(score=0)]), ["a"], annotations={"a": ["units_error"]})
        self.assertEqual(result["tasks"][0]["manual_failure_categories"], ["units_error"])
        with self.assertRaises(ValueError):
            analysis.summarize("fixture", fixture([row()]), ["a"], annotations={"a": ["made_up"]})

    def test_unpriced_complete_run_generates_compute_figures_only(self):
        result = analysis.summarize("fixture", fixture([row(tokens={"input": 1000, "cache": 100, "output": 100})]), ["a"])
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "reports"
            analysis.render_reports([result], dest)
            self.assertTrue((dest / "score-vs-tokens.svg").is_file())
            self.assertTrue((dest / "score-vs-runtime.svg").is_file())
            self.assertFalse((dest / "score-vs-cost.svg").exists())
            self.assertNotIn("DO_NOT_EXPORT_SECRET", "".join(p.read_text() for p in dest.iterdir()))
            self.assertIn("1100", (dest / "score-vs-tokens.csv").read_text())
            with self.assertRaises(FileExistsError):
                analysis.render_reports([result], dest)

    def test_partial_run_generates_no_comparison_figure(self):
        result = analysis.summarize("fixture", fixture([row(tokens={"input": 10})]), ["a", "b"], {"synthetic-test-model": PRICE})
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "reports"
            analysis.render_reports([result], dest)
            self.assertEqual(list(dest.glob("*.svg")), [])

    def test_priced_complete_run_generates_dollar_figure(self):
        result = analysis.summarize("fixture", fixture([row(tokens={"input": 10})]), ["a"], {"synthetic-test-model": PRICE})
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "reports"
            analysis.render_reports([result], dest)
            self.assertTrue((dest / "score-vs-cost.svg").is_file())

    def test_price_requires_provenance_and_cache_definition(self):
        for missing in ("verified_at", "source_url", "input_includes_cached"):
            price = {k: v for k, v in PRICE.items() if k != missing}
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                analysis.validate_price(price)


if __name__ == "__main__":
    unittest.main()
