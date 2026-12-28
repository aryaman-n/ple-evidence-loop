#!/usr/bin/env python3
"""Summarize official PLE results without reading task text or trajectories.

Uses only the Python standard library. This is offline analysis, not a grader.
The official evaluator's selected-task mean is deliberately not reused.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import math
from pathlib import Path
import re
from typing import Any

SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,119}$")
FAILURES = {
    "output_missing", "format_invalid", "numerical_error", "units_error",
    "infeasible_design", "source_misread", "incomplete_request",
    "tool_failure", "timeout", "unknown",
}


def number(value: Any, name: str, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite nonnegative number")
    if not math.isfinite(value) or value < 0 or (maximum is not None and value > maximum):
        raise ValueError(f"{name} is outside its allowed range")
    return float(value)


def identifier(value: Any, name: str) -> str:
    if not isinstance(value, str) or not SAFE_ID.fullmatch(value):
        raise ValueError(f"{name} is not a safe identifier")
    return value


def load_json(path: Path) -> dict:
    # Limit accidental loading of trajectory dumps or unrelated large files.
    if path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("JSON input exceeds 8 MiB")
    def reject_constant(_):
        raise ValueError("JSON contains a non-finite number")
    value = json.loads(path.read_text(encoding="utf-8"), parse_constant=reject_constant)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def read_task_ids(path: Path, expected: int = 29) -> list[str]:
    """Read the official simple `- id:` list without a third-party YAML parser."""
    ids = re.findall(r"^- id: ([a-z0-9-]+)\s*$", path.read_text(encoding="utf-8"), re.M)
    if len(ids) != expected or len(set(ids)) != expected:
        raise ValueError(f"Expected exactly {expected} unique task IDs in dev_set.yaml")
    return ids


def validate_price(price: dict) -> dict:
    if not isinstance(price, dict):
        raise ValueError("Model pricing must be an object")
    if not isinstance(price.get("input_includes_cached"), bool):
        raise ValueError("Pricing must declare input_includes_cached explicitly")
    # Provenance is required, not treated as independent verification by this tool.
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(price.get("verified_at", ""))):
        raise ValueError("Pricing needs verified_at (YYYY-MM-DD)")
    source = price.get("source_url", "")
    if not isinstance(source, str) or not source.startswith("https://"):
        raise ValueError("Pricing needs an HTTPS source_url")
    rates = price.get("usd_per_million")
    if not isinstance(rates, dict):
        raise ValueError("Pricing needs usd_per_million")
    for key in ("input", "cache", "output"):
        number(rates.get(key), f"price {key}")
    return price


def token_counts(raw: Any) -> dict | None:
    if raw is None:
        return None
    if not isinstance(raw, dict) or not raw:
        return None
    # Official writer omits zero values, hence absent categories are zero when
    # at least one category is recorded. A wholly absent record stays unknown.
    result = {}
    for key in ("input", "cache", "output"):
        value = raw.get(key, 0)
        number(value, f"tokens {key}")
        if not isinstance(value, int):
            raise ValueError("Token counts must be integers")
        result[key] = value
    return result


def estimate_cost(tokens: dict | None, price: dict | None) -> float | None:
    if tokens is None or price is None:
        return None
    validate_price(price)
    uncached = tokens["input"]
    if price["input_includes_cached"]:
        if tokens["cache"] > uncached:
            raise ValueError("Cached tokens exceed total input tokens")
        uncached -= tokens["cache"]
    rates = price["usd_per_million"]
    return (uncached * rates["input"] + tokens["cache"] * rates["cache"]
            + tokens["output"] * rates["output"]) / 1_000_000


def summarize(label: str, data: dict, task_ids: list[str], prices: dict | None = None,
              annotations: dict | None = None) -> dict:
    identifier(label, "Run label")
    model = identifier(data.get("model"), "Model")
    rows = data.get("tasks")
    if not isinstance(rows, list):
        raise ValueError("Official results must contain a tasks list")
    by_id = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("id") not in task_ids:
            raise ValueError("Results include an invalid or non-dev task")
        if row["id"] in by_id:
            raise ValueError("Results contain duplicate task IDs")
        if not isinstance(row.get("measured"), bool):
            raise ValueError("Each task must have an explicit measured flag")
        by_id[row["id"]] = row
    price = (prices or {}).get(model)
    if price is not None:
        validate_price(price)
    annotations = annotations or {}
    if set(annotations) - set(task_ids):
        raise ValueError("Failure annotations include a non-dev task")
    tasks = []
    for task_id in task_ids:
        row = by_id.get(task_id)
        measured = bool(row and row["measured"])
        score = number(row.get("score"), "score", 1) if measured else None
        seconds = (number(row["seconds"], "seconds")
                   if row and row.get("seconds") is not None else None)
        tokens = token_counts(row.get("tokens")) if row else None
        tags = annotations.get(task_id, [])
        if not isinstance(tags, list) or any(t not in FAILURES for t in tags):
            raise ValueError("Failure annotations must use documented category names")
        tasks.append({"run": label, "task": task_id, "measured": measured,
                      "score": score, "score_full_denominator": score or 0.0,
                      "seconds": seconds, "tokens": tokens,
                      "cost_usd_estimate": estimate_cost(tokens, price),
                      "manual_failure_categories": sorted(set(tags))})
    measured = [t for t in tasks if t["measured"]]
    recorded = [t for t in tasks if t["task"] in by_id]
    token_coverage = sum(t["tokens"] is not None for t in recorded)
    costs_known = bool(recorded) and all(t["cost_usd_estimate"] is not None for t in recorded)
    return {
        "label": label, "model": model, "expected_tasks": len(task_ids),
        "recorded_tasks": len(recorded), "measured_tasks": len(measured),
        "unmeasured_tasks": [t["task"] for t in tasks if not t["measured"]],
        "full_set_mean": sum(t["score_full_denominator"] for t in tasks) / len(task_ids),
        "measured_only_mean": (sum(t["score"] for t in measured) / len(measured)
                               if measured else None),
        "recorded_runtime_seconds": sum(t["seconds"] or 0 for t in tasks),
        "runtime_coverage_tasks": sum(t["seconds"] is not None for t in recorded),
        "token_coverage_tasks": token_coverage,
        "recorded_token_totals": ({k: sum((t["tokens"] or {}).get(k, 0) for t in tasks)
                                  for k in ("input", "cache", "output")} if token_coverage else None),
        "recorded_harness_cost_usd_estimate": (
            sum(t["cost_usd_estimate"] for t in recorded) if costs_known else None),
        "cost_scope": "Recorded harness trials only; excludes judge, retries omitted by results, cloud compute, taxes and unreported usage.",
        "tasks": tasks,
    }


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def score_cost_svg(runs: list[dict], metric: str = "recorded_harness_cost_usd_estimate",
                   axis: str = "Estimated recorded harness spend (USD)",
                   note: str = "Measured runs only; cost estimates exclude judge, unrecorded retries and compute") -> str:
    """Plot complete measured runs; caller excludes incomplete/unpriced data."""
    width, height, left, bottom = 820, 460, 85, 365
    xmax = max(r[metric] for r in runs) * 1.15 or 1.0
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<g font-family="Arial,sans-serif" font-size="13" fill="#17212b">',
             '<text x="85" y="30" font-size="20">PLE: full dev-set score vs recorded compute</text>',
             f'<text x="85" y="52">{html.escape(note)}</text>']
    for i in range(6):
        y = bottom - i / 5 * 270
        x = left + i / 5 * 650
        parts.extend([f'<path d="M {left} {y} H 735" stroke="#e3e8ed"/>',
                      f'<text x="48" y="{y+4}">{i/5:.1f}</text>',
                      f'<text x="{x-10}" y="391">{xmax*i/5:.2f}</text>'])
    parts += [f'<path d="M {left} 85 V {bottom} H 735" fill="none" stroke="#17212b"/>',
              f'<text x="240" y="425">{html.escape(axis)}</text>',
              '<text transform="translate(20 290) rotate(-90)">Mean score over all dev tasks</text>']
    for i, run in enumerate(runs):
        x = left + run[metric] / xmax * 650
        y = bottom - run["full_set_mean"] * 270
        label = html.escape(run["label"])
        parts += [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="#006d77"><title>{label}</title></circle>',
                  f'<text x="{min(x+8,680):.2f}" y="{y-8-(i%3)*14:.2f}">{label}</text>']
    return "\n".join(parts + ["</g></svg>"])


def render_reports(runs: list[dict], destination: Path) -> None:
    # Exclusive directory prevents a later unpriced run leaving an old plot
    # beside its new report and being mistaken for current evidence.
    destination.mkdir(parents=True, exist_ok=False)
    summary = [{k: v for k, v in r.items() if k != "tasks"} for r in runs]
    (destination / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    task_rows = []
    for run in runs:
        for task in run["tasks"]:
            task_rows.append({**task, **{f"tokens_{k}": (task["tokens"] or {}).get(k)
                                       for k in ("input", "cache", "output")},
                              "manual_failure_categories": ";".join(task["manual_failure_categories"])})
    write_csv(destination / "tasks.csv", ["run", "task", "measured", "score", "score_full_denominator",
               "seconds", "tokens_input", "tokens_cache", "tokens_output", "cost_usd_estimate",
               "manual_failure_categories"], task_rows)
    failure_rows = []
    for run in runs:
        for category in sorted(FAILURES):
            count = sum(category in t["manual_failure_categories"] for t in run["tasks"])
            if count:
                failure_rows.append({"run": run["label"], "category": category, "annotated_tasks": count})
    if failure_rows:
        write_csv(destination / "manual-failure-summary.csv", ["run", "category", "annotated_tasks"], failure_rows)
        chart_height = 100 + 30 * len(failure_rows)
        chart = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{chart_height}">',
                 '<rect width="100%" height="100%" fill="white"/>',
                 '<g font-family="Arial,sans-serif" font-size="13" fill="#17212b">',
                 '<text x="20" y="25" font-size="18">Manually reviewed failure categories</text>',
                 '<text x="20" y="48">Tags can overlap; missing annotations do not mean success. Counts are not model-inferred.</text>']
        peak = max(r["annotated_tasks"] for r in failure_rows)
        for i, r in enumerate(failure_rows):
            y = 65 + i * 30
            label = html.escape(r["run"] + ": " + r["category"])
            width = 350 * r["annotated_tasks"] / peak
            chart += [f'<text x="20" y="{y+15}">{label}</text>',
                      f'<rect x="440" y="{y}" width="{width}" height="20" fill="#006d77"/>',
                      f'<text x="{450+width}" y="{y+15}">{r["annotated_tasks"]}</text>']
        (destination / "manual-failure-summary.svg").write_text("\n".join(chart + ["</g></svg>"]), encoding="utf-8")
    eligible = [r for r in runs if r["measured_tasks"] == r["expected_tasks"]
                and r["recorded_harness_cost_usd_estimate"] is not None]
    if eligible:
        write_csv(destination / "score-vs-cost.csv", ["label", "model", "full_set_mean",
                  "recorded_harness_cost_usd_estimate", "measured_tasks"], eligible)
        (destination / "score-vs-cost.svg").write_text(score_cost_svg(eligible), encoding="utf-8")
    for metric_name, field, coverage, axis in [
        ("runtime", "recorded_runtime_seconds", "runtime_coverage_tasks", "Recorded task execution time (seconds)"),
        ("tokens", "recorded_total_tokens", "token_coverage_tasks", "Recorded input + output tokens (cache subset not added)"),
    ]:
        eligible_compute = []
        for run in runs:
            if run["measured_tasks"] != run["expected_tasks"] or run[coverage] != run["expected_tasks"]:
                continue
            # The bundled engine reports total prompt tokens including cache reads.
            # Output includes reasoning tokens as reported by the provider.
            record = dict(run)
            if metric_name == "tokens":
                record["recorded_total_tokens"] = (run["recorded_token_totals"]["input"]
                                                   + run["recorded_token_totals"]["output"])
            eligible_compute.append(record)
        if eligible_compute:
            write_csv(destination / f"score-vs-{metric_name}.csv",
                      ["label", "model", "full_set_mean", field], eligible_compute)
            (destination / f"score-vs-{metric_name}.svg").write_text(
                score_cost_svg(eligible_compute, field, axis,
                               "Measured full runs only; judge work and unrecorded retries excluded"), encoding="utf-8")
    lines = ["# Development evaluation evidence", "",
             "This report reads official evaluator summaries. It does not grade outputs or independently verify the input files.", "",
             "| Run | Model | Measured | Full-set mean | Measured-only mean | Recorded harness USD estimate |",
             "|---|---|---:|---:|---:|---:|"]
    for r in runs:
        measured_mean = "unknown" if r["measured_only_mean"] is None else f'{r["measured_only_mean"]:.4f}'
        cost = "unknown" if r["recorded_harness_cost_usd_estimate"] is None else f'{r["recorded_harness_cost_usd_estimate"]:.4f}'
        lines.append(f'| {r["label"]} | {r["model"]} | {r["measured_tasks"]}/{r["expected_tasks"]} | {r["full_set_mean"]:.4f} | {measured_mean} | {cost} |')
    lines += ["", "Unmeasured tasks contribute zero to the full-set mean; they are not evidence of an engineering failure. Pilot means are not comparable with full-run means. A score-cost plot is produced only for full, measured, priced runs.", "",
              "Token totals and costs cover the trials recorded in results.json. They exclude judge calls, other retries, cloud compute, unreported usage, taxes, and billing adjustments. A supplied flat price table is only valid if it covers the actual context tier and cache accounting. Use the provider invoice or billing ledger to enforce the total budget.", "",
              "Runtime and token figures are generated when all tasks are measured and those metrics are available, without requiring dollar prices. Token plots assume the bundled engine's input count includes cached input, and add input plus output (never cache twice).", "",
              "Failure categories are manual annotations. No engineering failure is inferred from a low score, exception message, or missing measurement. Different datasets, judge settings, model versions, or hardware confound comparisons; use matched runs."]
    if not eligible:
        lines += ["", "No score-cost figure was produced: no fully measured run with complete token usage and supplied pricing was available."]
    (destination / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="append", required=True, metavar="LABEL=RESULTS_JSON")
    parser.add_argument("--dev-set", type=Path, required=True)
    parser.add_argument("--prices", type=Path, help="Optional explicitly verified pricing JSON; never guessed")
    parser.add_argument("--failures", type=Path, help="Optional {run_label: {task_id: [manual_category]}}")
    parser.add_argument("--out", type=Path, required=True, help="New output directory (must not exist)")
    args = parser.parse_args()
    try:
        ids = read_task_ids(args.dev_set)
        prices = load_json(args.prices) if args.prices else {}
        failures = load_json(args.failures) if args.failures else {}
        runs, seen = [], set()
        for spec in args.run:
            label, sep, path = spec.partition("=")
            if not sep or label in seen:
                raise ValueError("Use distinct --run LABEL=RESULTS_JSON arguments")
            seen.add(label)
            runs.append(summarize(label, load_json(Path(path)), ids, prices, failures.get(label)))
        if set(failures) - seen:
            raise ValueError("Failure annotations include an unrequested run")
        render_reports(runs, args.out)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        # Never print arbitrary JSON fields, endpoint settings or exception URLs.
        parser.exit(2, f"Analysis failed: {type(exc).__name__}. Check input schema and output-directory availability.\n")
    print(f"Created report for {len(runs)} run(s). No model calls were made.")


if __name__ == "__main__":
    main()
