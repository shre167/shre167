#!/usr/bin/env python3
"""Generate self-hosted SVG contribution visuals from GitHub's public contribution calendar."""
from __future__ import annotations
import re
import xml.sax.saxutils as xu
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = "shre167"
ACCENT = "#9B8CFF"
CYAN = "#62D6E8"
TEXT = "#E8ECF7"
MUTED = "#9AA7C2"

def contributions():
    req = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions",
        headers={"User-Agent": "Mozilla/5.0 profile-visualizer"}
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        html = response.read().decode("utf-8", "replace")
    found = []
    for cell in re.findall(r"<[^>]+>", html):
        d = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', cell)
        lvl = re.search(r'data-level="(\d)"', cell)
        if d and lvl:
            found.append((d.group(1), int(lvl.group(1))))
    if not found:
        # Current GitHub markup may place the attributes on a parent element.
        pattern = re.compile(r'data-date="(\d{4}-\d{2}-\d{2})".{0,300}?data-level="(\d)"', re.S)
        found = [(m.group(1), int(m.group(2))) for m in pattern.finditer(html)]
    if not found:
        raise RuntimeError("Could not read contribution cells. Keeping the existing SVGs unchanged.")
    return found[-364:]

def label(x,y,value,size=12,color=TEXT,weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Inter,Arial,sans-serif" font-size="{size}" font-weight="{weight}">{xu.escape(str(value))}</text>'

def build_city(days):
    w,h=1100,390
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
       '<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#111A2E"/><stop offset="1" stop-color="#080F1D"/></linearGradient><linearGradient id="glow" x2="1"><stop stop-color="#62D6E8"/><stop offset="1" stop-color="#9B8CFF"/></linearGradient></defs>',
       f'<rect width="{w}" height="{h}" rx="20" fill="url(#bg)"/>',
       label(30,42,"CONTRIBUTION LANDSCAPE",12,CYAN,700),
       label(30,78,f"{sum(1 for _,v in days if v)} active days",26,TEXT,700),
       label(30,102,"A year of public GitHub activity · one block per day",12,MUTED)]
    palette=["#1A2940","#28445B","#37677D","#4C8298","#9B8CFF"]
    for i,(_,level) in enumerate(days):
        col,row=divmod(i,7)
        x=520+col*10-row*6
        y=115+col*4.4+row*7.2
        z=5+level*7
        s.append(f'<polygon points="{x},{y-z} {x+5},{y-z-3} {x+10},{y-z} {x+5},{y-z+3}" fill="url(#glow)" opacity="{.3+level*.16:.2f}"/>')
        s.append(f'<polygon points="{x},{y-z} {x+5},{y-z+3} {x+5},{y+3} {x},{y}" fill="{palette[level]}"/>')
        s.append(f'<polygon points="{x+5},{y-z+3} {x+10},{y-z} {x+10},{y} {x+5},{y+3}" fill="{palette[max(0,level-1)]}"/>')
    s += [label(30,340,"LESS",10,MUTED,600),label(160,340,"MORE",10,MUTED,600),
          '<rect x="30" y="352" width="18" height="8" rx="2" fill="#1A2940"/>',
          '<rect x="55" y="352" width="18" height="8" rx="2" fill="#28445B"/>',
          '<rect x="80" y="352" width="18" height="8" rx="2" fill="#37677D"/>',
          '<rect x="105" y="352" width="18" height="8" rx="2" fill="#4C8298"/>',
          '<rect x="130" y="352" width="18" height="8" rx="2" fill="#9B8CFF"/>',
          label(30,378,"Generated from the public contribution calendar",10,MUTED),"</svg>"]
    (ROOT/"assets/contribution-city.svg").write_text("\n".join(s),encoding="utf-8")

def build_fish(days):
    w,h=1100,190
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
       '<defs><linearGradient id="bg" x2="0" y2="1"><stop stop-color="#14243A"/><stop offset="1" stop-color="#091321"/></linearGradient></defs>',
       f'<rect width="{w}" height="{h}" rx="20" fill="url(#bg)"/>',
       label(28,32,"ACTIVITY TANK",12,CYAN,700),
       label(1070,32,"Contribution rhythm · recent 140 days",11,MUTED,400)]
    for i,(_,level) in enumerate(days[-140:]):
        x=30+(i%70)*15
        y=52+(i//70)*43
        color=["#17243A","#29445A","#37657A","#4A8797",CYAN][level]
        s.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="3" fill="{color}"/>')
    # Decorative animated fish; the activity cells remain unobstructed.
    s += ['<g><animateTransform attributeName="transform" type="translate" values="900 140;965 140;900 140" dur="12s" repeatCount="indefinite"/><ellipse rx="20" ry="10" fill="#F0A36B"/><path d="M18 0 L34 -11 L34 11 Z" fill="#D77F58"/><circle cx="-8" cy="-2" r="2" fill="#10182C"/></g>',
          label(30,170,"Each square represents one day · brighter squares indicate more public contributions",10,MUTED),"</svg>"]
    (ROOT/"assets/fish-tank.svg").write_text("\n".join(s),encoding="utf-8")

def main():
    (ROOT/"assets").mkdir(exist_ok=True)
    days=contributions()
    build_city(days)
    build_fish(days)
    print(f"Updated visuals from {len(days)} public contribution days.")

if __name__=="__main__":
    main()
