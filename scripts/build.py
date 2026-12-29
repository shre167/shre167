#!/usr/bin/env python3
"""Build lightweight, self-hosted SVG visuals from a public GitHub profile."""
from __future__ import annotations
import json, re, urllib.request, xml.sax.saxutils as xu
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
USER = PROFILE["username"]
ACCENT = PROFILE.get("accent", "#8B8CF8")
CYAN = PROFILE.get("accent_secondary", "#58C7D9")
TEXT = "#E8ECF7"
MUTED = "#9AA7C2"

def fetch_contributions():
    url = f"https://github.com/users/{USER}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "github-profile-visualizer/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        html = response.read().decode("utf-8", "replace")
    days = []
    for cell in re.findall(r"<[^>]+>", html):
        d = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', cell)
        level = re.search(r'data-level="(\d)"', cell)
        if d and level:
            days.append((d.group(1), int(level.group(1))))
    if not days:
        pattern = re.compile(r'data-date="(\d{4}-\d{2}-\d{2})".{0,300}?data-level="(\d)"', re.S)
        days = [(m.group(1), int(m.group(2))) for m in pattern.finditer(html)]
    if not days:
        raise RuntimeError("Could not parse the public contribution graph; existing SVGs remain unchanged.")
    return days[-371:]

def svg_text(x, y, text, size=12, fill=TEXT, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{xu.escape(str(text))}</text>'

def build_city(days):
    width, height = 1100, 430
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
             '<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#10182C"/><stop offset="1" stop-color="#0A1020"/></linearGradient>',
             f'<linearGradient id="top" x2="1" y2="1"><stop stop-color="{CYAN}"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient></defs>',
             '<rect width="100%" height="100%" rx="22" fill="url(#bg)"/>']
    total = sum(1 for _, level in days if level > 0)
    parts += [svg_text(34,45,"CONTRIBUTION LANDSCAPE",13,CYAN,700,'letter-spacing="2"'),
              svg_text(34,83,f"{total} active days",28,TEXT,650),
              svg_text(34,108,"Each isometric tower represents one day of activity",13,MUTED)]
    cells = days[-364:]
    for i, (_, level) in enumerate(cells):
        col, row = divmod(i, 7)
        x = 520 + col*10.0 - row*6.0
        y = 115 + col*4.7 + row*8.0
        h = 5 + level*8
        top = f'<polygon points="{x},{y-h} {x+5},{y-h-3} {x+10},{y-h} {x+5},{y-h+3}" fill="url(#top)" opacity="{0.35+level*0.15:.2f}"/>'
        left = f'<polygon points="{x},{y-h} {x+5},{y-h+3} {x+5},{y+3} {x},{y}" fill="{["#26334D","#334C69","#426B88","#567FA8",ACCENT][level]}"/>'
        right = f'<polygon points="{x+5},{y-h+3} {x+10},{y-h} {x+10},{y} {x+5},{y+3}" fill="{["#18243A","#253D5B","#315674","#405F8D","#6668C7"][level]}"/>'
        parts.extend([left,right,top])
    parts += [svg_text(34,340,"LOW ACTIVITY",10,MUTED,600),svg_text(164,386,"HIGH ACTIVITY",10,MUTED,600),
              '<rect x="34" y="378" width="18" height="8" rx="2" fill="#26334D"/>',
              '<rect x="58" y="378" width="18" height="8" rx="2" fill="#334C69"/>',
              '<rect x="82" y="378" width="18" height="8" rx="2" fill="#426B88"/>',
              '<rect x="106" y="378" width="18" height="8" rx="2" fill="#567FA8"/>',
              f'<rect x="130" y="378" width="18" height="8" rx="2" fill="{ACCENT}"/>',
              svg_text(34,414,"Public GitHub contribution data · refreshed daily",10,MUTED),'</svg>']
    (ROOT/"assets"/"contribution-city.svg").write_text("\n".join(parts),encoding="utf-8")

def build_fish(days):
    width,height=1100,210
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
           '<defs><linearGradient id="tank" x2="0" y2="1"><stop stop-color="#101D32"/><stop offset="1" stop-color="#0B1425"/></linearGradient></defs>',
           '<rect width="100%" height="100%" rx="22" fill="url(#tank)"/>',
           svg_text(30,34,"ACTIVITY TANK",12,CYAN,700,'letter-spacing="2"'),
           svg_text(1070,34,"A small swim through quieter days",11,MUTED,400,'text-anchor="end"')]
    cells=days[-140:]
    empty_positions=[]
    for i,(_,level) in enumerate(cells):
        x=30+(i%70)*15
        y=60+(i//70)*47
        fill=["#17243A","#29445A","#37657A","#4A8797",CYAN][level]
        parts.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="3" fill="{fill}"/>')
        if level==0:
            empty_positions.append((x+5.5,y+5.5))
    # Fish coordinates are selected only from zero-contribution cells.
    if not empty_positions:
        empty_positions=[(1060,160)]
    path=";".join(f"{x:.1f} {y:.1f}" for x,y in empty_positions)
    duration=max(12,len(empty_positions)*0.22)
    parts += [f'<g><animateTransform attributeName="transform" type="translate" values="{path}" dur="{duration:.1f}s" repeatCount="indefinite"/><ellipse rx="12" ry="7" fill="#F0A36B"/><path d="M10 0 L22 -8 L22 8 Z" fill="#D77F58"/><circle cx="-5" cy="-2" r="1.5" fill="#10182C"/></g>',
              svg_text(30,190,"The fish swims only through zero-contribution days",10,MUTED),'</svg>']
    (ROOT/"assets"/"fish-tank.svg").write_text("\n".join(parts),encoding="utf-8")

def main():
    (ROOT/"assets").mkdir(exist_ok=True)
    days=fetch_contributions()
    build_city(days)
    build_fish(days)
    print(f"Updated contribution visuals for @{USER} ({len(days)} days).")

if __name__=="__main__":
    main()
