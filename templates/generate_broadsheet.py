#!/usr/bin/env python3
"""
Winning-broadsheet generator for make.fun "news-image" daily bounty.

Renders the format that wins the prize every day (see references/winning-design-spec.md):
cream newspaper broadsheet, serif masthead, red deck, stats strip, 3x4 story-card
grid with annotated flat vignettes, world map, "more stories" ticker, provenance footer.

Usage:
    python3 generate_broadsheet.py content.json entry.png

content.json schema (all keys required; see content.example.json):
{
  "date_line":  "Thursday 27 November 2026",
  "date_short": "27 November 2026",
  "kicker_right":"40 STORIES \u2022 10 REGIONS \u2022 10 FIELDS \u2022 ALL DATED THURSDAY 27 NOVEMBER 2026",
  "deck":       "Lead story one \u2022 Lead story two \u2022 Lead story three",
  "stats":      [{"n":"900K+","c":"US homes without power","t":"AP 06:40","red":false}, ... 6-8],
  "regions":    [["EUROPE",6],["ASIA",7],["AMERICAS",6],["AFRICA",1],["MEAST",2],["PACIFIC",1]],
  "stories": [ 12 items {
      "no":1,"cat":"CONFLICT & SECURITY","cat_color":"red","status":"CONFIRMED","time":"03:30 UTC",
      "vignette":{"kind":"drones","bg":"navy","labels":["+12,021 Russian losses","03:30 UTC"]},
      "headline":"Drone debris kills two Italian technicians in Kuwait",
      "body":"2-3 lines of specific factual body text with numbers and names.",
      "src":"WSJ, Reuters",
      "map":[30.0,48.0]   # lon, lat on the world map, optional
  }],
  "legend":     [["Europe",6],["East & SE Asia",4],["Americas",3],["Middle East",2]],
  "also_title": "ALSO ON THURSDAY'S NEWSROOM \u2014 24 MORE DATED STORIES",
  "also":       [["London","One-line dated fact", "Reuters","14:02"], ... 20-24 items],
  "footer_l":   "Every story reported or first reported Thursday 27 November 2026 \u2022 0 speculation \u2022 0 items dated any other day",
  "footer_r":   "Reuters \u00b7 AP \u00b7 FT \u00b7 NYT \u00b7 Guardian \u00b7 Al Jazeera \u00b7 WSJ \u00b7 CNN \u00b7 DW \u00b7 SCMP"
}
"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER   = "#f6f1e4"
INK     = "#1a1a1a"
GRAY    = "#55554f"
RED     = "#c0392b"
NAVY    = "#16213e"
GREEN   = "#1e6b3a"
AMBER   = "#b8860b"
TEAL    = "#0f6b6b"
VIOLET  = "#5b3a7e"
GOLD    = "#d4a017"
SEA     = "#dbe7ea"
LAND    = "#efe6cf"
LANDBRD = "#8a7d5a"

CAT_COLORS = {"red": RED, "green": GREEN, "navy": NAVY, "amber": AMBER,
              "teal": TEAL, "violet": VIOLET, "gray": "#5a5a52"}
BG_COLORS  = {"navy": "#16213e", "red": "#7a1f1f", "teal": "#0f4c4c",
              "forest": "#1e4d2b", "plum": "#4a2c4e", "amber": "#8a5a1e"}

def F(size, bold=True, serif=True):
    name = "DejaVuSerif-Bold.ttf" if (serif and bold) else \
           "DejaVuSerif.ttf" if serif else \
           "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, size)
    except OSError:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)

def text(draw, xy, s, font, fill=INK, anchor="la"):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)

def wrap(draw, s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def fit_headline(draw, s, maxw, start=22):
    for size in range(start, 13, -1):
        f = F(size)
        if len(wrap(draw, s, f, maxw)) <= 2:
            return f
    return F(13)

# ---------- vignettes (flat vector art, annotated) ----------
def vg_drones(d, x, y, w, h, labels):
    for i,(fx,fy) in enumerate([(0.18,0.30),(0.52,0.22),(0.80,0.38)]):
        cx,cy = x+fx*w, y+fy*h
        d.polygon([(cx,cy-14),(cx+10,cy),(cx,cy+14),(cx-10,cy)], fill="#3a4a6a")
        d.line([(cx-16,cy),(cx+16,cy)], fill="#8fa3c8", width=2)
        d.ellipse([cx-3,cy-3,cx+3,cy+3], fill=GOLD)
    d.line([(x+0.1*w, y+0.75*h),(x+0.9*w, y+0.75*h)], fill="#44557a", width=2)

def vg_chart(d, x, y, w, h, labels):
    pts=[(0.08,0.78),(0.28,0.55),(0.44,0.66),(0.66,0.32),(0.9,0.14)]
    d.line([(x+a*w,y+b*h) for a,b in pts], fill=GOLD, width=3)
    for a,b in pts: d.ellipse([x+a*w-4,y+b*h-4,x+a*w+4,y+b*h+4], fill="#f2e8cf")

def vg_flags(d, x, y, w, h, labels):
    fx=[0.12,0.40,0.68]
    cols=[("#c0392b","#ffffff"),("#1e6b3a","#f6f1e4"),("#16213e","#d4a017")]
    for i,(a,b) in enumerate(cols):
        d.rectangle([x+fx[i]*w, y+0.18*h, x+fx[i]*w+0.22*w, y+0.62*h], fill=a)
        d.rectangle([x+fx[i]*w, y+0.34*h, x+fx[i]*w+0.22*w, y+0.44*h], fill=b)

def vg_buildings(d, x, y, w, h, labels):
    for i,(fx,fh,c) in enumerate([(0.1,0.6,"#243352"),(0.32,0.85,"#2c3d60"),(0.56,0.5,"#243352"),(0.75,0.7,"#2c3d60")]):
        d.rectangle([x+fx*w, y+h-(fh*h), x+(fx+0.16)*w, y+h], fill=c)
        for wy in range(int(y+h-fh*h)+8, int(y+h)-4, 12):
            d.line([(x+fx*w+4,wy),(x+(fx+0.16)*w-4,wy)], fill="#5a7bb0", width=1)

def vg_candles(d, x, y, w, h, labels):
    for i in range(6):
        cx = x + (0.12+0.15*i)*w
        fh = h*(0.30+0.07*((i*3)%4))
        d.line([(cx,y+0.16*h),(cx,y+0.85*h)], fill="#e8d9a0", width=2)
        d.rectangle([cx-5, y+h-fh, cx+5, y+h-fh+18], fill="#f2e2b0")

def vg_shield(d, x, y, w, h, labels):
    cx = x+w/2
    d.polygon([(cx-w*0.22,y+0.15*h),(cx+w*0.22,y+0.15*h),(cx+w*0.22,y+0.55*h),
               (cx,y+0.85*h),(cx-w*0.22,y+0.55*h)], fill="#28406b", outline=GOLD)
    d.line([(cx-w*0.12,y+0.45*h),(cx-2,y+0.6*h),(cx+w*0.14,y+0.32*h)], fill=GOLD, width=4)

def vg_plane(d, x, y, w, h, labels):
    cx,cy=x+w*0.42,y+h*0.45
    d.polygon([(cx-40,cy),(cx+30,cy-10),(cx+45,cy),(cx+30,cy+10)], fill="#cfd8e8")
    d.polygon([(cx-8,cy),(cx+8,cy-26),(cx+16,cy-24),(cx+8,cy)], fill="#aebbd4")
    d.polygon([(cx-8,cy),(cx+8,cy+26),(cx+16,cy+24),(cx+8,cy)], fill="#aebbd4")
    d.line([(x+0.1*w, y+0.8*h),(x+0.9*w, y+0.8*h)], fill="#44557a", width=2)

def vg_globe(d, x, y, w, h, labels):
    cx,cy,r=x+w*0.5,y+h*0.5,min(w,h)*0.32
    d.ellipse([cx-r,cy-r,cx+r,cy+r], fill="#1d3a5f", outline=GOLD, width=2)
    d.arc([cx-r,cy-r,cx+r,cy+r], 200, 340, fill="#6b88b0", width=2)
    d.arc([cx-r*0.5,cy-r,cx+r*0.5,cy+r], 110, 250, fill="#6b88b0", width=2)
    d.line([(cx-r,cy),(cx+r,cy)], fill="#6b88b0", width=2)

VG = {"drones":vg_drones,"chart":vg_chart,"flags":vg_flags,"buildings":vg_buildings,
      "candles":vg_candles,"shield":vg_shield,"plane":vg_plane,"globe":vg_globe}

STATUS_COLOR = {"CONFIRMED": GREEN, "REPORTED": AMBER, "UNCONFIRMED": RED, "CLASH": RED}

# ---------- world map (flat equirectangular blocks) ----------
def draw_map(d, x, y, w, h, markers):
    d.rectangle([x, y, x+w, y+h], fill=SEA)
    # very rough continent blobs (lon/lat rect polygons)
    blobs = [
        (-9,36,32,70),(32,36,60,70),            # Europe
        (-17,15,50,35),(-17,-35,50,12),         # Africa N/S
        (-10,55,140,72),(60,5,150,30),(95,-10,150,-38),(110,-45,155,-8),  # Asia/Oceania
        (-130,15,-60,50),(-60,-55,-35,12),(-170,50,-130,70),              # Americas
    ]
    for a,b,c,dd in blobs:
        ax = x + (a+180)/360*w; bx = x + (c+180)/360*w
        ay = y + (90-dd)/140*h; by = y + (90-b)/140*h
        if ay > by: ay, by = by, ay
        d.rectangle([ax,ay,bx,by], fill=LAND, outline=LANDBRD)
    for i,(lon,lat) in enumerate(markers):
        mx = x + (lon+180)/360*w; my = y + (90-lat)/140*h
        d.ellipse([mx-6,my-6,mx+6,my+6], fill=RED, outline=PAPER, width=2)
        d.text((mx,my-1), str(i+1), font=F(9), fill="white", anchor="mm")

# ---------- main render ----------
def render(c, out):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # kicker
    d.rectangle([0,0,W,26], fill="#efe6cf")
    text(d,(14,4),"THE WORLD IN ONE DAY",F(12),RED)
    text(d,(W-14,5),c["kicker_right"],F(9,bold=False,serif=False),GRAY,anchor="ra")
    d.line([(0,27),(W,27)], fill=INK, width=2)

    # masthead
    mf = F(56) if d.textlength(c["date_line"],font=F(56)) < W-60 else F(46)
    text(d,(W/2,40),c["date_line"],mf,INK,anchor="ma")
    y=112
    d.line([(24,y),(W-24,y)], fill=INK, width=1)

    # deck (red lead)
    yy=y+8
    for ln in wrap(d,c["deck"],F(15),W-120)[:2]:
        text(d,(W/2,yy),ln,F(15),RED,anchor="ma"); yy+=20
    d.line([(24,yy+4),(W-24,yy+4)], fill=INK, width=1)

    # stats strip
    sy=yy+12; sh=44
    n=len(c["stats"]); cw=(W-32)/n
    for i,s in enumerate(c["stats"]):
        x0=16+i*cw
        d.rectangle([x0+3,sy,x0+cw-9,sy+sh], outline="#b9ad8f", width=1, fill="#f9f4e7")
        text(d,(x0+(cw-6)/2,sy+4),s["n"],F(16),RED if s.get("red") else INK,anchor="ma")
        text(d,(x0+(cw-6)/2,sy+26),s["c"][:24],F(8,bold=False),GRAY,anchor="ma")
        text(d,(x0+(cw-6)/2,sy+35),s.get("t",""),F(7,bold=False,serif=False),GRAY,anchor="ma")

    # region ribbon
    ry=sy+sh+6
    text(d,(16,ry+4),"REGIONS DATED TODAY:",F(8,bold=False,serif=False),GRAY)
    rx=170
    for name,cnt in c["regions"]:
        s=f"{name} {cnt}"
        tw=d.textlength(s,font=F(8,bold=True,serif=False))+10
        d.rectangle([rx,ry+1,rx+tw,ry+16], outline="#b9ad8f", fill="#f9f4e7")
        text(d,(rx+5,ry+4),s,F(8,bold=True,serif=False),NAVY)
        rx+=tw+6

    # story grid 3x4
    gy=ry+24; gx0=16; gut=8
    colw=(W-32-2*gut)/3
    rowh=(790-gy)/4
    markers=[]
    for i,st in enumerate(c["stories"][:12]):
        col=i%3; row=i//3
        x0=gx0+col*(colw+gut); y0=gy+row*rowh
        cc=CAT_COLORS.get(st["cat_color"],GRAY)
        # tag row
        tagw=d.textlength(st["cat"],font=F(8,bold=True,serif=False))+8
        d.rectangle([x0,y0,x0+tagw,y0+12], fill=cc)
        text(d,(x0+4,y0+2),st["cat"],F(8,bold=True,serif=False),"white")
        stx=x0+tagw+6
        d.text((stx,y0+1),"№"+str(st["no"]),font=F(8),fill=INK)
        scw=d.textlength(st["status"],font=F(7,bold=True,serif=False))+6
        d.rectangle([x0+colw-scw,y0,x0+colw,y0+12], fill=STATUS_COLOR.get(st["status"],GRAY))
        d.text((x0+colw-scw/2,y0+2),st["status"],font=F(7,bold=True,serif=False),fill="white",anchor="ma")
        d.text((x0+colw-scw-46,y0+2),st["time"],font=F(7,bold=False,serif=False),fill=GRAY,anchor="ra")
        # vignette
        vy=y0+14; vh=60
        bg=BG_COLORS.get(st["vignette"]["bg"],NAVY)
        d.rectangle([x0,vy,x0+colw,vy+vh], fill=bg)
        VG.get(st["vignette"]["kind"],vg_globe)(d,x0+4,vy+3,colw-8,vh-14,None)
        for j,lab in enumerate(st["vignette"].get("labels",[])[:2]):
            d.text((x0+6,vy+vh-11-10*j),lab,font=F(7,bold=True,serif=False),fill="#f2e8cf")
        # headline
        hy=vy+vh+4
        hf=fit_headline(d,st["headline"],colw-4,start=17)
        hl=wrap(d,st["headline"],hf,colw-4)[:2]
        for ln in hl:
            text(d,(x0,hy),ln,hf); hy+=hf.size-1
        # body
        bf=F(8,bold=False)
        by=hy+2
        for ln in wrap(d,st["body"],bf,colw-4)[:2]:
            text(d,(x0,by),ln,bf,fill="#3c3c34"); by+=10
        # source
        d.text((x0,y0+rowh-11),"WHAT IT TAKES: "+st["src"],font=F(7,bold=False,serif=False),fill=GRAY)
        if st.get("map"): markers.append(st["map"])

    # bottom band: map + also-list
    byy=792
    # left: map
    mw=int(W*0.34)
    d.text((16,byy-2),"WHERE IT HAPPENED",font=F(9,bold=True,serif=False),fill=NAVY)
    draw_map(d,16,byy+14,mw-16,120,markers)
    ly=byy+140
    for name,cnt in c.get("legend",[]):
        d.text((16,ly),f"• {name} ({cnt})",font=F(8,bold=False),fill=GRAY); ly+=12
    # right: also list (3 columns)
    ax0=16+mw; aw=W-ax0-16
    d.text((ax0,byy-2),c["also_title"],font=F(9,bold=True,serif=False),fill=NAVY)
    d.line([(ax0,byy+12),(W-16,byy+12)], fill=INK, width=1)
    items=c["also"]; coln=3
    rows=math.ceil(len(items)/coln)
    colw2=aw/coln
    f8=F(7,bold=False)
    for i,item in enumerate(items):
        cx=ax0+(i//rows)*colw2; cy=byy+16+(i%rows)*13
        city,fact,src,tm=item
        line=f"{city}: {fact} ({src})"
        # truncate to column width
        while line and d.textlength(line,font=f8) > colw2-14:
            line=line[:-1]
        d.text((cx+8,cy),line,font=f8,fill="#3c3c34")
        d.ellipse([cx,cy+2,cx+5,cy+7], fill=NAVY)

    # footer
    d.rectangle([0,H-26,W,H], fill=NAVY)
    d.text((14,H-19),c["footer_l"][:130],font=F(8,bold=False,serif=False),fill="#f2e8cf")
    d.text((W-14,H-19),c["footer_r"],font=F(8,bold=False,serif=False),fill=GOLD,anchor="ra")

    img.save(out, optimize=True)
    import os
    return os.path.getsize(out)

if __name__ == "__main__":
    content = json.load(open(sys.argv[1]))
    size = render(content, sys.argv[2])
    print("wrote", sys.argv[2], size, "bytes")
