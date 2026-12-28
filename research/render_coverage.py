#!/usr/bin/env python3
"""Render a partial PLE coverage matrix from sanitized numeric evidence.

No task contents, private assets, trajectories, network, or runtime imports.
SVG uses the standard library; PNG/PDF use existing Pillow (authoring only).
Missing or unmeasured results are never converted into zero scores.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
from html import escape
import json
import math
from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT, SCALE = 1200, 1620, 2
INK, MUTED, LINE = "#172D42", "#536679", "#D7DFE7"
ZERO, POSITIVE, UNKNOWN = "#B65B19", "#087F72", "#EDF1F5"


def load_snapshot(path: Path) -> dict:
    if path.stat().st_size > 128 * 1024:
        raise ValueError("Sanitized input exceeds 128 KiB")
    data = json.loads(path.read_text(encoding="utf-8"))
    tasks, models = data["task_ids"], [m["id"] for m in data["models"]]
    if len(tasks) != 29 or len(set(tasks)) != 29 or data["expected_tasks"] != 29:
        raise ValueError("Expected exactly 29 unique public task IDs")
    if any(not re.fullmatch(r"[a-z0-9-]+", t) for t in tasks):
        raise ValueError("Invalid public task ID")
    if models != ["openai/gpt-oss-120b", "qwen/qwen3.8-27b"]:
        raise ValueError("Expected the two declared pilot model columns")
    cutoff = datetime.fromisoformat(data["snapshot_utc"])
    for row in data["runs"]:
        if row["task_id"] not in tasks or row["model"] not in models:
            raise ValueError("Result references an unknown task or model")
        if datetime.fromisoformat(row["finished_utc"]) > cutoff:
            raise ValueError("Result lies after the snapshot cutoff")
        if type(row["measured"]) is not bool:
            raise ValueError("Measured flag must be a boolean")
        score = row["score"]
        if row["measured"]:
            if (isinstance(score, bool) or not isinstance(score, (int, float))
                    or not math.isfinite(score) or not 0 <= score <= 1):
                raise ValueError("Measured results require a finite score in [0, 1]")
        elif score is not None:
            raise ValueError("Unmeasured results must have a null score")
    return data


def select_cells(data: dict) -> dict:
    """Latest measured observation; unmeasured attempts never erase evidence."""
    cells = {(task, model["id"]): None
             for task in data["task_ids"] for model in data["models"]}
    for row in sorted(data["runs"], key=lambda r: datetime.fromisoformat(r["finished_utc"])):
        if row["measured"]:
            cells[row["task_id"], row["model"]] = row
    return cells


def state(row: dict | None) -> str:
    return "unmeasured" if row is None else "zero" if row["score"] == 0 else "positive"


class Canvas:
    """One geometry source for vector SVG and high-resolution raster output."""
    def __init__(self):
        self.image = Image.new("RGB", (WIDTH * SCALE, HEIGHT * SCALE), "white")
        self.draw = ImageDraw.Draw(self.image)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">',
                    '<title id="title">Partial PLE development-task coverage</title>',
                    '<desc id="desc">A 29-row, two-model status matrix. Missing results are unmeasured, never zero. Mixed frozen pilot profiles; no full-set score or causal comparison.</desc>',
                    '<rect width="100%" height="100%" fill="white"/>']
        self.fonts = {}

    def font(self, size, bold=False):
        key = (size, bold)
        if key not in self.fonts:
            candidates = (["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
                          if bold else ["/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
            found = next((p for p in candidates if Path(p).is_file()), None)
            if found is None:
                raise RuntimeError("Install-free rendering needs existing Arial or DejaVu Sans")
            self.fonts[key] = ImageFont.truetype(found, size * SCALE)
        return self.fonts[key]

    def text(self, x, y, value, size=20, fill=INK, bold=False, anchor="start"):
        font = self.font(size, bold)
        measured = self.draw.textlength(value, font=font) / SCALE
        left = x - measured / 2 if anchor == "middle" else x - measured if anchor == "end" else x
        if left < 0 or left + measured > WIDTH:
            raise ValueError("Text would overflow the figure")
        self.draw.text((left * SCALE, y * SCALE), value, font=font, fill=fill, anchor="lt")
        self.svg.append(f'<text x="{x}" y="{y}" dominant-baseline="hanging" text-anchor="{anchor}" font-family="Arial, DejaVu Sans, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{fill}">{escape(value)}</text>')

    def rect(self, x, y, w, h, fill, outline=None, radius=0):
        box = tuple(v * SCALE for v in (x, y, x + w, y + h))
        self.draw.rounded_rectangle(box, radius * SCALE, fill=fill, outline=outline, width=SCALE)
        stroke = f' stroke="{outline}"' if outline else ""
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"{stroke}/>')

    def line(self, x1, y1, x2, y2, fill=LINE):
        self.draw.line(tuple(v * SCALE for v in (x1, y1, x2, y2)), fill=fill, width=SCALE)
        self.svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{fill}"/>')

    def mark(self, x, y, status, label=None, width=74):
        fill = {"zero": ZERO, "positive": POSITIVE, "unmeasured": UNKNOWN}[status]
        value = label or {"zero": "0", "positive": ">0", "unmeasured": "—"}[status]
        self.rect(x - width / 2, y, width, 26, fill, LINE if status == "unmeasured" else None, 4)
        if status == "unmeasured":
            self.line(x - 9, y + 13, x + 9, y + 13, MUTED)
        else:
            self.text(x, y + 4, value, 18, "white", True, "middle")

    def save(self, out: Path):
        out.parent.mkdir(parents=True, exist_ok=True)
        out.with_suffix(".svg").write_text("\n".join(self.svg + ["</svg>"]) + "\n", encoding="utf-8")
        self.image.save(out.with_suffix(".png"), dpi=(300, 300))
        self.image.save(out.with_suffix(".pdf"), resolution=300.0, title="Partial PLE development-task coverage", author="PLE Evidence Loop", subject="Mixed frozen pilot profiles; incomplete evaluation")


def render(data: dict, output: Path) -> dict:
    cells = select_cells(data)
    counts = {m["id"]: sum(cells[t, m["id"]] is not None for t in data["task_ids"])
              for m in data["models"]}
    c = Canvas()
    c.rect(56, 48, 6, 79, POSITIVE)
    c.text(80, 49, "PLE  /  DEVELOPMENT EVIDENCE", 17, MUTED, True)
    c.text(80, 82, "Partial task coverage", 41, INK, True)
    c.text(56, 153, "29 public task IDs · Mixed frozen pilot profiles", 24, INK)
    c.text(56, 190, "Status snapshot: " + data["snapshot_label"], 19, MUTED)
    c.line(56, 232, 1144, 232)
    c.mark(82, 255, "zero", width=50)
    c.text(118, 260, "Measured zero", 19)
    c.mark(362, 255, "positive", width=50)
    positive_label = "Measured positive" + (" (none yet)" if not any(state(r) == "positive" for r in cells.values()) else "")
    c.text(398, 260, positive_label, 19)
    c.mark(802, 255, "unmeasured", width=50)
    c.text(838, 260, "Unmeasured", 19)
    c.text(56, 310, "PUBLIC TASK ID", 15, MUTED, True)
    centers = [793, 1023]
    for x, model in zip(centers, data["models"]):
        c.text(x, 305, model["label"], 23, INK, True, "middle")
        c.text(x, 339, f'{counts[model["id"]]} / 29 tasks measured', 17, MUTED, False, "middle")
    c.line(56, 371, 1144, 371, INK)
    top, pitch = 382, 29
    for i, task in enumerate(data["task_ids"]):
        y = top + pitch * i
        if i % 2 == 0:
            c.rect(56, y - 1, 1088, pitch, "#F7F9FB")
        c.text(70, y + 5, task, 19)
        for x, model in zip(centers, data["models"]):
            row = cells[task, model["id"]]
            label = f'{row["score"]:.2g}' if row and row["score"] > 0 else None
            c.mark(x, y, state(row), label)
    end = top + pitch * 29 + 7
    c.line(56, end, 1144, end, INK)
    c.text(56, end + 27, "HOW TO READ THIS FIGURE", 16, MUTED, True)
    notes = [
        "Each cell shows the latest valid measured result for that task and model.",
        "Repeated pilots do not expand coverage. Missing results remain unmeasured.",
        "Different code revisions, limits and review settings prevent a matched model comparison.",
        "GPT16 site attempt: grading failed; unmeasured. The earlier measured site result is retained.",
        "Latest wind: exact Groq GPT-OSS via local alias; no gateway-equivalence claim.",
        "Partial status only: no 29-task mean, failure analysis, or reviewer-benefit estimate.",
    ]
    for i, note in enumerate(notes):
        c.text(56, end + 59 + i * 29, note, 18, MUTED)
    c.line(56, 1457, 1144, 1457)
    c.text(56, 1477, "Cell provenance", 16, INK, True)
    commits = ", ".join(sorted({r["source_commit"][:7] for r in cells.values() if r}))
    c.text(56, 1504, f"Displayed source commits: {commits} (mixed configurations).", 16, MUTED)
    c.text(56, 1530, "Per-cell run IDs, request ceilings and complete source hashes accompany this figure.", 16, MUTED)
    c.text(56, 1570, f'Source: sanitized official result records · Dataset {data["dataset_revision"][:7]} · Kit {data["kit_commit"][:7]}', 15, MUTED)
    c.save(output)
    return {"measured_tasks": counts, "cells": {s: sum(state(row) == s for row in cells.values())
                                               for s in ("zero", "positive", "unmeasured")}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "research/partial_coverage.json")
    parser.add_argument("--output", type=Path, default=ROOT / "media/partial_coverage")
    args = parser.parse_args()
    data = load_snapshot(args.input)
    result = render(data, args.output)
    result["input_sha256"] = hashlib.sha256(args.input.read_bytes()).hexdigest()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
