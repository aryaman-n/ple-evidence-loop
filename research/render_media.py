"""Render original architecture/cover art; no performance data is depicted.

Optional authoring dependency: Pillow 12.1.0. Not needed by the runtime harness.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "media"
OUT.mkdir(exist_ok=True)
FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

def font(size):
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)

BG, FG, MUTED, LINE, ACCENT = "#101e30", "#f3f7fc", "#a9bad0", "#35506b", "#5ce0bc"

def text(d, xy, content, size=26, fill=FG):
    d.text(xy, content, font=font(size), fill=fill)

def arrow(d, a, b):
    d.line([a,b], fill=ACCENT, width=4)
    x,y=b
    if a[0] == b[0]:
        s=1 if a[1] < y else -1
        d.polygon([(x,y),(x-8,y-s*14),(x+8,y-s*14)],fill=ACCENT)
    else:
        s=1 if a[0] < x else -1
        d.polygon([(x,y),(x-s*14,y-8),(x-s*14,y+8)],fill=ACCENT)

def render_architecture():
    im=Image.new("RGB",(1600,1040),BG); d=ImageDraw.Draw(im)
    text(d,(70,55),"PLE EVIDENCE LOOP",20,ACCENT)
    text(d,(70,95),"Inspect the artifacts. Verify. Repair.",48)
    text(d,(70,163),"One declared model across all roles • Fresh reviewer context • Bounded resources",25,MUTED)
    boxes=[(70,260,370,450,"01  Project inputs",["Task and requirements","Files, drawings, MCP"]),
           (460,260,760,450,"02  Engineer",["Compute and create","Save deliverables early"]),
           (850,260,1150,450,"03  Reviewer",["Fixed read-only inspection","Bounded scalar checks"]),
           (850,540,1150,730,"04  Repair",["Address specific defects","Reopen changed outputs"]),
           (1240,260,1530,450,"05  Finish",["Delivery manifest","Verification status"])]
    for x1,y1,x2,y2,title,lines in boxes:
        d.rounded_rectangle((x1,y1,x2,y2),radius=16,fill="#1b3048",outline=LINE,width=2)
        text(d,(x1+20,y1+25),title,27)
        for i,line in enumerate(lines): text(d,(x1+20,y1+83+i*36),line,22,MUTED)
    arrow(d,(370,355),(460,355));arrow(d,(760,355),(850,355));arrow(d,(1150,355),(1240,355))
    text(d,(1166,307),"PASS",18,ACCENT)
    arrow(d,(1010,450),(1010,540));text(d,(1040,480),"Defect",21,MUTED)
    d.line([(850,635),(810,635),(810,490),(910,490)],fill=ACCENT,width=4)
    arrow(d,(910,490),(910,450))
    text(d,(70,550),"Shared task workspace",28)
    text(d,(70,600),"Tools and files stay inside the competition protocol.",23,MUTED)
    text(d,(70,640),"Reviewer: fixed read-only tools; no arbitrary shell.",21,MUTED)
    text(d,(70,676),"Unsupported format checks remain unverified.",21,MUTED)
    text(d,(70,712),"MCP read-only is provider-declared; no OS-wide sandbox.",20,MUTED)
    d.rounded_rectangle((70,805,1530,925),radius=16,outline=LINE,width=2)
    text(d,(100,827),"Shared governor",26,ACCENT)
    text(d,(380,830),"Request attempts  /  Output tokens  /  Phase clocks  /  Review call reserve",25)
    text(d,(100,875),"Budget or time limit → finish with current manifest and explicit incomplete status",22,MUTED)
    text(d,(70,975),"Architecture illustration • No performance data shown",21,MUTED)
    im.save(OUT/"architecture.png")

def render_cover():
    im=Image.new("RGB",(1600,900),BG);d=ImageDraw.Draw(im)
    for x in range(0,1600,50): d.line([(x,0),(x,900)],fill="#16283c")
    for y in range(0,900,50): d.line([(0,y),(1600,y)],fill="#16283c")
    text(d,(100,100),"PHYSICAL-ENGINEERING'S LAST EXAM",24,ACCENT)
    text(d,(95,215),"PLE",130)
    text(d,(100,365),"Evidence Loop",88)
    text(d,(105,495),"Build. Inspect. Repair.",35,MUTED)
    for i,(label,y) in enumerate([("WORK",230),("VERIFY",390),("REPAIR",550)]):
        d.rounded_rectangle((1080,y,1430,y+100),18,fill="#1b3048",outline=ACCENT,width=3)
        text(d,(1130,y+30),label,31)
        if i<2: arrow(d,(1255,y+100),(1255,y+160))
    d.line([(1080,600),(1020,600),(1020,280)],fill=ACCENT,width=4)
    arrow(d,(1020,280),(1080,280))
    text(d,(105,755),"An autonomous engineering harness",28)
    text(d,(105,802),"Architecture and evaluation study • Development candidate",22,MUTED)
    im.save(OUT/"cover.png")

if __name__ == "__main__":
    render_architecture()
    render_cover()
    print(f"Wrote architecture.png and cover.png to {OUT}")
