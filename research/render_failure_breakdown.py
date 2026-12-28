#!/usr/bin/env python3
"""Render only evidenced failure categories from sanitized completed pilots.

No automatic inference from zero scores. No task, trajectory, model, grader or
network access. Existing Pillow/SVG primitives are authoring dependencies only.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from PIL import Image, ImageDraw
import render_coverage as coverage

ROOT, SCALE = coverage.ROOT, coverage.SCALE
INK, MUTED, LINE = coverage.INK, coverage.MUTED, coverage.LINE
WIDTH, HEIGHT = 1200, 1900
CATEGORIES = ("api_failure", "format_failure", "request_limit", "input_limit")
CODES = {"api_failure":"API", "format_failure":"FMT", "request_limit":"REQ", "input_limit":"IN"}
LABELS = {"api_failure":"Model/API failure", "format_failure":"Official format rejection",
          "request_limit":"Request-limit stop", "input_limit":"Input-limit stop"}
COLORS = {"api_failure":"#28658C", "format_failure":"#A34619", "request_limit":"#665191", "input_limit":"#836836"}


def load_snapshot(path):
    data = coverage.load_snapshot(path)
    seen = set()
    for row in data["runs"]:
        if row["id"] in seen:
            raise ValueError("Duplicate run ID would inflate category counts")
        seen.add(row["id"])
        categories = row.get("observed_categories")
        if (not isinstance(categories,list) or len(categories)!=len(set(categories))
                or any(c not in CATEGORIES for c in categories)):
            raise ValueError("Categories must be unique, recognized observed events")
        if not row["measured"] and categories:
            raise ValueError("Unmeasured runs must stay separate from measured failure categories")
        supported = set()
        for evidence in row.get("category_evidence",[]):
            if (not isinstance(evidence.get("path"),str)
                    or not re.fullmatch(r"[0-9a-f]{64}",str(evidence.get("sha256","")))):
                raise ValueError("Category evidence needs an identified, fingerprinted source")
            supported.update(evidence.get("categories",[]))
        if not set(categories)<=supported:
            raise ValueError("Do not infer a failure category without evidence")
    return data


def summarize(data):
    measured = [r for r in data["runs"] if r["measured"]]
    zero = [r for r in measured if r["score"] == 0]
    counts = Counter(c for r in zero for c in r["observed_categories"])
    return {"measured_runs":len(measured), "measured_zero_runs":len(zero),
            "unmeasured_runs":len(data["runs"])-len(measured),
            "unmeasured_grader_failures":sum(not r["measured"] and r.get("unmeasured_reason")=="grader_failure" for r in data["runs"]),
            "category_counts":{c:counts[c] for c in CATEGORIES}}


class FailureCanvas(coverage.Canvas):
    def __init__(self):
        super().__init__()
        self.image = Image.new("RGB",(WIDTH*SCALE,HEIGHT*SCALE),"white")
        self.draw = ImageDraw.Draw(self.image)
        self.svg[0] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">'
        self.svg[1] = '<title id="title">Partial development-set failure breakdown</title>'
        self.svg[2] = '<desc id="desc">All 29 public task IDs and two models. Latest measured cell scores and evidenced failure categories; other cells are unmeasured. Repeated-run categories are counted separately and overlap. Mixed frozen profiles; no inferred engineering root causes.</desc>'

    def chip(self,x,y,label,fill,color="white",width=58):
        self.rect(x-width/2,y,width,25,fill,radius=4)
        if label == "—":
            self.line(x-9,y+12.5,x+9,y+12.5,color)
        else:
            self.text(x,y+4,label,17,color,True,"middle")

    def cell(self,x,y,row):
        if row is None:
            self.rect(x-90,y,180,25,"#EDF1F5",LINE,4)
            self.line(x-9,y+12.5,x+9,y+12.5,MUTED)
            return
        categories = row["observed_categories"]
        order = [c for c in ("format_failure","api_failure","request_limit","input_limit") if c in categories]
        tags = " + ".join(CODES[c] for c in order) or "not classified"
        label = f'{row["score"]:g} · {tags}'
        # A later positive score is distinct even if an earlier phase had an API
        # event. No category is inferred from the score itself.
        if row["score"]>0:
            fill,color = "#DDEEE8","#12644F"
        elif "format_failure" in categories:
            fill,color = "#F8E5D9",COLORS["format_failure"]
        else:
            fill,color = "#E1ECF4",COLORS.get(order[0],MUTED) if order else MUTED
        if len(label)>22:
            raise ValueError("Cell label needs a deliberate layout update")
        self.chip(x,y,label,fill,color,width=180)

    def save(self,out):
        out.parent.mkdir(parents=True,exist_ok=True)
        out.with_suffix(".svg").write_text("\n".join(self.svg+["</svg>"])+"\n",encoding="utf-8")
        self.image.save(out.with_suffix(".png"),dpi=(300,300))
        self.image.save(out.with_suffix(".pdf"),resolution=300.0,
                        title="Partial development-set failure breakdown",author="PLE Evidence Loop",
                        subject="Observed categories only; partial coverage; mixed profiles")


def render(data,out):
    cells = coverage.select_cells(data)
    stats = summarize(data)
    c = FailureCanvas()
    c.rect(56,48,6,79,"#A34619")
    c.text(80,49,"PLE  /  DEVELOPMENT EVIDENCE",17,MUTED,True)
    c.text(80,82,"Partial dev-set failure breakdown",38,INK,True)
    c.text(56,153,"29 tasks × 2 models · Latest measured result · Mixed frozen profiles",22)
    c.text(56,190,"Snapshot: "+data["snapshot_label"],19,MUTED)
    c.line(56,230,1144,230)
    c.chip(85,250,"API",COLORS["api_failure"])
    c.text(126,254,"Model/API failure",18)
    c.chip(444,250,"FMT",COLORS["format_failure"])
    c.text(487,254,"Official format rejection",18)
    c.chip(872,250,"—","#EDF1F5",MUTED)
    c.text(915,254,"Unmeasured",18)
    c.text(56,300,"PUBLIC TASK ID",15,MUTED,True)
    centers = [794,1031]
    for x,model in zip(centers,data["models"]):
        n = sum(cells[t,model["id"]] is not None for t in data["task_ids"])
        c.text(x,298,model["label"],22,INK,True,"middle")
        c.text(x,331,f"{n} / 29 tasks measured",17,MUTED,anchor="middle")
    c.line(56,362,1144,362,INK)
    for i,task in enumerate(data["task_ids"]):
        y = 373+i*29
        if i%2==0:
            c.rect(56,y-1,1088,29,"#F7F9FB")
        c.text(70,y+5,task,19)
        for x,model in zip(centers,data["models"]):
            c.cell(x,y,cells[task,model["id"]])
    c.line(56,1221,1144,1221,INK)
    c.text(56,1244,"Run-level categories: repeats included",24,INK,True)
    c.text(56,1280,f'{stats["measured_zero_runs"]} measured-zero runs; categories overlap and must not be added as distinct failures.',18,MUTED)
    for i,category in enumerate(CATEGORIES):
        y = 1325+i*37
        count = stats["category_counts"][category]
        c.text(56,y+3,LABELS[category],18)
        c.rect(325,y,445,24,"#EDF1F5",radius=3)
        if count:
            c.rect(325,y,445*count/max(1,stats["measured_zero_runs"]),24,COLORS[category],radius=3)
        c.text(799,y+3,f'{count} / {stats["measured_zero_runs"]}',18,MUTED)
    c.rect(916,1321,228,140,"#F2F4F7",LINE,7)
    c.text(935,1340,"SEPARATE / UNMEASURED",13,MUTED,True)
    c.text(935,1370,f'{stats["unmeasured_grader_failures"]} grader failure'+("" if stats["unmeasured_grader_failures"]==1 else "s"),21,INK,True)
    c.text(935,1412,"No valid score",17,MUTED)
    c.text(56,1490,"Counts describe recorded events, not engineering root causes. Each run counts once per category.",17,MUTED)
    c.line(56,1531,1144,1531)
    c.text(56,1556,"INTERPRETATION AND LIMITS",16,MUTED,True)
    observed = sum(row is not None for row in cells.values())
    wind = cells.get(("wind-diaphragm-shear","openai/gpt-oss-120b"))
    wind_tags = []
    if wind:
        for category in ("format_failure","api_failure","request_limit","input_limit"):
            if category not in wind["observed_categories"]:
                continue
            wind_tags.append("first-worker-request API failure" if category == "api_failure"
                             and wind.get("api_failure_phase") == "work_before_tools"
                             else LABELS[category].lower().replace("api", "API"))
    wind_note = "Latest wind: " + " + ".join(wind_tags) + "." if wind_tags else "No verified failure category is assigned to the latest measured wind result."
    notes = [
        "Cell labels show measured score · verified categories. Missing cells are unmeasured, never zero.",
        f"Only {observed} of 58 task/model cells are measured; repeated pilots do not expand task coverage.",
        "GPT16 site: grader failure and no valid score. The earlier measured site result is retained.",
        wind_note,
        "Different profiles prevent causal comparisons. This is not a complete dev-set failure analysis.",
        "GPT includes the exact Groq model via a local sponsored-name alias; no gateway equivalence.",
    ]
    for i,note in enumerate(notes):
        c.text(56,1592+i*29,note,18,MUTED)
    c.line(56,1795,1144,1795)
    commits = ", ".join(sorted({r["source_commit"][:7] for r in cells.values() if r}))
    c.text(56,1815,f"Displayed source commits: {commits}. Full run/category evidence accompanies this figure.",16,MUTED)
    c.text(56,1846,f'Dataset {data["dataset_revision"][:7]} · Kit {data["kit_commit"][:7]} · Completed sanitized evidence only',16,MUTED)
    c.save(out)
    return {**stats,"measured_cells":observed,"unmeasured_cells":len(cells)-observed,
            "latest_cells":[{"task":t,"model":m,"run":r["id"],"score":r["score"],"categories":r["observed_categories"]}
                            for (t,m),r in cells.items() if r]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=ROOT/"research/partial_failure_breakdown.json")
    parser.add_argument("--output",type=Path,default=ROOT/"media/partial_failure_breakdown")
    args = parser.parse_args()
    data = load_snapshot(args.input)
    result = render(data,args.output)
    result["input_sha256"] = hashlib.sha256(args.input.read_bytes()).hexdigest()
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
