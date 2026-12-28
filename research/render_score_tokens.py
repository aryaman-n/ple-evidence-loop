#!/usr/bin/env python3
"""Original partial score/token figure from sanitized run records only.

Authoring utility; no harness, network, task assets, or trajectories accessed.
Uses the existing coverage figure's Pillow/SVG drawing primitives.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
from html import escape
import json
import math
from pathlib import Path

from render_coverage import Canvas, INK, LINE, MUTED, ROOT, SCALE

MODELS = {"openai/gpt-oss-120b": ("GPT-OSS 120B", "#2368A2"),
          "qwen/qwen3.8-27b": ("Qwen3.8 27B", "#AE5A17")}
TASKS = {"data-center-site-model": "Site", "wind-diaphragm-shear": "Wind"}


def integer(value, field):
    if type(value) is not int or value < 0:
        raise ValueError(f"{field} must be a nonnegative integer")
    return value


def reported_tokens(row):
    # Cache is already included in input and must not be added a second time.
    return row["input_tokens"] + row["output_tokens"]


def load_snapshot(path: Path) -> dict:
    if path.stat().st_size > 128 * 1024:
        raise ValueError("Sanitized input exceeds 128 KiB")
    data = json.loads(path.read_text(encoding="utf-8"))
    cutoff = datetime.fromisoformat(data["snapshot_utc"])
    ids = set()
    for row in data["runs"]:
        if row["id"] in ids:
            raise ValueError("Duplicate run identifier would double-count an experiment")
        ids.add(row["id"])
        if row["model"] not in MODELS or row["task_id"] not in TASKS:
            raise ValueError("Unrecognized model or task in this partial figure")
        if datetime.fromisoformat(row["finished_utc"]) > cutoff:
            raise ValueError("Result lies after the snapshot cutoff")
        if type(row["measured"]) is not bool:
            raise ValueError("Measured flag must be boolean")
        score = row["score"]
        if row["measured"]:
            if (isinstance(score, bool) or not isinstance(score, (int, float))
                    or not math.isfinite(score) or not 0 <= score <= 1):
                raise ValueError("Measured results need a finite score in [0, 1]")
        elif score is not None:
            raise ValueError("Unmeasured results must have a null score")
        for key in ("input_tokens", "output_tokens", "cached_input_tokens", "attempted_calls"):
            integer(row[key], key)
        if row["cached_input_tokens"] > row["input_tokens"]:
            raise ValueError("Cached input is a subset of input tokens")
        if row["unmetered_calls"] is not None:
            integer(row["unmetered_calls"], "unmetered_calls")
            if row["unmetered_calls"] > row["attempted_calls"]:
                raise ValueError("Unmetered calls cannot exceed all attempts")
        elif row["measured"]:
            raise ValueError("Measured plot points need explicit usage coverage")
        if row["measured"] and reported_tokens(row) <= 0:
            raise ValueError("Log token axis requires positive reported usage")
    return data


def plot_rows(data):
    return sorted((r for r in data["runs"] if r["measured"]),
                  key=lambda r: datetime.fromisoformat(r["finished_utc"]))


class PlotCanvas(Canvas):
    def __init__(self):
        super().__init__()
        self.svg[1] = '<title id="title">Partial task score versus reported token use</title>'
        self.svg[2] = '<desc id="desc">Individual measured selected-task experiments under mixed frozen profiles. Token totals with unmetered requests are lower bounds. Unmeasured grading failures are excluded. No fitted curve or full-set mean.</desc>'

    def point(self, x, y, model, task, radius=8, description=None, color=None):
        color = color or MODELS[model][1]
        if description:
            self.svg.append(f'<g><title>{escape(description)}</title>')
        if task == "data-center-site-model":
            self.draw.ellipse(tuple(v * SCALE for v in (x-radius, y-radius, x+radius, y+radius)), fill=color, outline="white", width=2*SCALE)
            self.svg.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" stroke="white" stroke-width="2"/>')
        else:
            points = [(x, y-radius-2), (x+radius+2, y), (x, y+radius+2), (x-radius-2, y)]
            self.draw.polygon([(a*SCALE,b*SCALE) for a,b in points], fill=color, outline="white", width=2*SCALE)
            coords = " ".join(f"{a},{b}" for a,b in points)
            self.svg.append(f'<polygon points="{coords}" fill="{color}" stroke="white" stroke-width="2"/>')
        if description:
            self.svg.append("</g>")

    def save(self, out):
        out.parent.mkdir(parents=True, exist_ok=True)
        out.with_suffix(".svg").write_text("\n".join(self.svg + ["</svg>"]) + "\n", encoding="utf-8")
        self.image.save(out.with_suffix(".png"), dpi=(300, 300))
        self.image.save(out.with_suffix(".pdf"), resolution=300.0,
                        title="Partial task score versus reported token use", author="PLE Evidence Loop",
                        subject="Individual selected-task experiments; mixed profiles; incomplete usage")


def render(data: dict, output: Path):
    rows = plot_rows(data)
    if not rows or len(rows) > 7:
        raise ValueError("This publication layout supports one to seven measured experiments")
    c = PlotCanvas()
    c.rect(56, 48, 6, 79, "#087F72")
    c.text(80, 49, "PLE  /  DEVELOPMENT EVIDENCE", 17, MUTED, True)
    c.text(80, 82, "Task score vs. reported token use", 38, INK, True)
    c.text(56, 153, f"{len(rows)} selected-task experiments · Mixed frozen profiles", 24)
    c.text(56, 190, "Status snapshot: " + data["snapshot_label"], 19, MUTED)
    c.line(56, 232, 1144, 232)
    for x, model in [(76, "openai/gpt-oss-120b"), (336, "qwen/qwen3.8-27b")]:
        c.point(x, 265, model, "data-center-site-model", 8)
        c.text(x+19, 256, MODELS[model][0], 20)
    c.point(671, 265, "openai/gpt-oss-120b", "data-center-site-model", 8, color=MUTED)
    c.text(691, 256, "Site", 20)
    c.point(801, 265, "openai/gpt-oss-120b", "wind-diaphragm-shear", 8, color=MUTED)
    c.text(821, 256, "Wind", 20)
    c.text(952, 256, "† Lower bound", 19, MUTED)

    left, right, top, bottom = 112, 1110, 351, 749
    c.text(left, 309, "Measured individual-task score", 20, INK, True)
    lower = 10 ** math.floor(math.log10(min(reported_tokens(r) for r in rows)))
    upper = 10 ** math.ceil(math.log10(max(reported_tokens(r) for r in rows)))
    if upper == lower:
        upper *= 10
    def xcoord(tokens):
        return left + math.log10(tokens/lower) / math.log10(upper/lower) * (right-left)
    def ycoord(score):
        return bottom - score * (bottom-top)
    for score in (0, 0.25, 0.5, 0.75, 1):
        y = ycoord(score)
        c.line(left, y, right, y)
        c.text(left-17, y-9, f"{score:g}", 18, MUTED, anchor="end")
    exponent = int(math.log10(lower))
    while 10**exponent <= upper:
        for multiple in (1, 2, 5):
            value = multiple * 10**exponent
            if lower <= value <= upper:
                x = xcoord(value)
                c.line(x, top, x, bottom, "#E6EBF0")
                label = f"{value//1000:,}k" if value >= 1000 else str(value)
                c.text(x, bottom+19, label, 18, MUTED, anchor="middle")
        exponent += 1
    c.line(left, top, left, bottom, INK)
    if all(r["score"] == 0 for r in rows):
        c.text((left+right)/2, top+130, f"All {len(rows)} measured task scores are 0.0.", 25, MUTED, anchor="middle")
        c.text((left+right)/2, top+171, "The plotted points do not establish a compute trend.", 19, MUTED, anchor="middle")
    placed_labels = []
    for i, row in enumerate(rows):
        tag = chr(65+i) + ("†" if row["unmetered_calls"] else "")
        x, y = xcoord(reported_tokens(row)), ycoord(row["score"])
        info = f'{tag}: {MODELS[row["model"]][0]}, {TASKS[row["task_id"]]}, score {row["score"]}, reported input + output {reported_tokens(row):,}; unmetered calls {row["unmetered_calls"]}'
        c.point(x, y, row["model"], row["task_id"], 9, info)
        lane = 0
        while any(abs(x-px) < 48 and lane == pl for px, pl in placed_labels):
            lane += 1
        label_y = y - 38 - lane * 29
        if lane:
            c.line(x, y-13, x, label_y+23, MODELS[row["model"]][1])
        placed_labels.append((x, lane))
        c.text(x, label_y, tag, 19, MODELS[row["model"]][1], True, "middle")
    c.text((left+right)/2, bottom+61, "Reported harness input + output tokens (log scale)", 22, INK, anchor="middle")
    c.text((left+right)/2, bottom+95, "Cache is included in input once. † Unmetered requests make this a lower bound.", 18, MUTED, anchor="middle")

    table_top = 913
    c.line(56, table_top-21, 1144, table_top-21, INK)
    for x, label in [(56,"RUN"),(118,"MODEL / TASK"),(388,"PROFILE / REVISION"),(783,"INPUT + OUTPUT"),(996,"UNMETERED CALLS")]:
        c.text(x, table_top, label, 15, MUTED, True)
    for i, row in enumerate(rows):
        y = table_top + 37 + i*43
        if i % 2 == 0:
            c.rect(56, y-8, 1088, 43, "#F7F9FB")
        tag = chr(65+i) + ("†" if row["unmetered_calls"] else "")
        c.text(65, y+4, tag, 19, MODELS[row["model"]][1], True)
        c.text(118, y+4, f'{MODELS[row["model"]][0]} / {TASKS[row["task_id"]]}', 18)
        profile = row["profile"].replace("baseline, ", "").replace("full review, ", "Review, ")
        c.text(388, y+4, f'{profile} · {row["source_commit"][:7]}', 17)
        c.text(910, y+4, f'{reported_tokens(row):,}' + ("†" if row["unmetered_calls"] else ""), 18, anchor="end")
        c.text(1058, y+4, str(row["unmetered_calls"]), 18, anchor="middle")
    c.line(56, 1247, 1144, 1247, INK)
    c.text(56, 1270, "SCOPE AND LIMITATIONS", 16, MUTED, True)
    notes = [
        "Each point is one measured task run, not a mean over all 29 public tasks.",
        "GPT16 site grading failed: unmeasured and excluded from the numeric plot.",
        "Profiles differ; F/G use exact Groq GPT-OSS behind a local sponsored-name alias.",
        "Unknown usage is not zero. Synthetic probes and judge work are excluded.",
        "Tokens are a resource proxy, not FLOPs, cost, or equal compute across models.",
        "No connected or fitted curve, plateau, model superiority, or review benefit is inferred.",
    ]
    for i, note in enumerate(notes):
        c.text(56, 1305+i*29, note, 18, MUTED)
    c.line(56, 1510, 1144, 1510)
    c.text(56, 1532, "Source: sanitized official run records and bounded usage summaries; hashes accompany this figure.", 16, MUTED)
    c.text(56, 1562, f'Dataset {data["dataset_revision"][:7]} · Kit {data["kit_commit"][:7]} · No incomplete trial included', 16, MUTED)
    c.save(output)
    return {"plotted_runs":len(rows), "excluded_unmeasured_runs":sum(not r["measured"] for r in data["runs"]),
            "points":[{"run":r["id"],"score":r["score"],"reported_tokens":reported_tokens(r),"lower_bound":bool(r["unmetered_calls"])} for r in rows]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=ROOT/"research/partial_score_tokens.json")
    parser.add_argument("--output",type=Path,default=ROOT/"media/partial_score_tokens")
    args = parser.parse_args()
    data = load_snapshot(args.input)
    result = render(data,args.output)
    result["input_sha256"] = hashlib.sha256(args.input.read_bytes()).hexdigest()
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
