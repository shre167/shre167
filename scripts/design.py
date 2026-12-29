"""Illustrations for the portfolio and technology sections."""
from .visuals import CYAN, INK, LIME, MUTED, PINK, VIOLET, label, panel, txt


def art(kind):
    b = []
    if kind in ("neural", "network"):
        nodes = [(18, 37), (18, 100), (74, 20), (74, 70), (74, 121), (134, 39), (134, 101), (190, 70)]
        edges = [(0,2),(0,3),(1,3),(1,4),(2,5),(3,5),(3,6),(4,6),(5,7),(6,7)]
        if kind == "network":
            edges += [(2,3),(3,4),(5,6)]
        for a, c in edges:
            x,y = nodes[a]
            u,v = nodes[c]
            b.append(f'<path d="M{x} {y}L{u} {v}" stroke="{CYAN}" stroke-opacity=".5" stroke-width="1.5"/>')
        for i,(x,y) in enumerate(nodes):
            color = [CYAN,VIOLET,LIME][i%3]
            b.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{color}" fill-opacity=".15" stroke="{color}"/><circle cx="{x}" cy="{y}" r="3" fill="{color}"/>')
    elif kind == "fields":
        for i in range(7):
            y = 24+i*15
            b.append(f'<path d="M6 {y+22} Q58 {y-18} 104 {y+4} T198 {y-8}" fill="none" stroke="{[LIME,CYAN,VIOLET][i%3]}" stroke-opacity=".8" stroke-width="2"/>')
        b.append(f'<circle cx="156" cy="23" r="10" fill="{LIME}" fill-opacity=".8"/>')
    elif kind == "retrieval":
        for i in range(3):
            x,y = 18+i*13, 25+i*23
            b.append(f'<path d="M{x} {y}l64 -15 48 20-64 16z" fill="#23375b" stroke="{[CYAN,VIOLET,LIME][i]}" stroke-width="2"/>')
        b.append(f'<path d="M151 31v70m-9-9 9 9 9-9" fill="none" stroke="{CYAN}" stroke-width="2"/>')
        b.append(f'<circle cx="174" cy="38" r="15" fill="none" stroke="{LIME}" stroke-width="2"/><path d="m185 49 12 13" stroke="{LIME}" stroke-width="3"/>')
    elif kind == "lunar":
        # Contour lines follow one shared relief function.
        for j in range(10):
            points = []
            for i in range(45):
                x = i*4.5
                y = 20+j*11 - 28*__import__("math").exp(-((x-95)/29)**2) * __import__("math").sin((j+2)*.24)
                points.append(f"{x:.1f},{y:.1f}")
            b.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{[CYAN,VIOLET,LIME][j%3]}" stroke-opacity=".8" stroke-width="1.5"/>')
    return "".join(b)


def project(p):
    wide = p["art"] == "lunar"
    w = 1100 if wide else 540
    b = [label(24, 35, p["category"]), f'<g transform="translate({800 if wide else 332} 49) scale({1.35 if wide else .95})">{art(p["art"])}</g>']
    title = p["name"]
    if len(title) > 24 and not wide:
        b += [txt(24, 77, "Multi-Agent Supply Chain", 21, INK, 700), txt(24, 106, "Command Center", 24, INK, 700)]
    else:
        b.append(txt(24, 83, title, 29 if wide else 26, INK, 700))
    if wide:
        b += [txt(24, 118, "Lunar terrain from shape-from-shading", 18, MUTED),
              txt(24, 150, "Lambertian · Hapke · DEM comparison", 15, VIOLET, 600, True)]
    else:
        b.append(txt(24, 173, p["stack"].split(" · ")[0]+" / "+p["stack"].split(" · ")[1], 13, MUTED, 500, True))
    b.append(f'<path d="M24 192h{w-48}" stroke="#33445f"/>')
    return panel(w, 214, b, p["name"])


GLYPHS = [
    '<path d="M4 12l8-8 8 8-8 8z M8 12h8"/>',
    '<path d="M5 6h14v4H5z M5 13h14v4H5z M8 19h8"/>',
    '<path d="M5 5l7 7 7-7 M12 12v8 M3 5h4 M17 5h4"/>',
    '<path d="M4 18l5-8 4 4 7-10 M4 21h16"/>',
    '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
    '<path d="M8 6l-6 6 6 6 M16 6l6 6-6 6 M14 4l-4 16"/>',
    '<path d="M3 5h18v14H3z M3 9h18 M7 7h1"/>',
    '<path d="M5 16a5 5 0 0 1 1-10 7 7 0 0 1 13 5 4 4 0 0 1 0 8H6"/>'
]


def technologies(groups):
    b = [label(30, 38, "~/technical-focus"), txt(30, 73, "Engineering toolkit", 27, INK, 700)]
    for i, (name, detail) in enumerate(groups):
        x,y = 30+(i%2)*525, 94+(i//2)*66
        color = [CYAN,VIOLET,LIME,PINK][i%4]
        b += [f'<rect x="{x}" y="{y}" width="510" height="56" rx="10" fill="#16223a" stroke="#30415c"/>',
              f'<g transform="translate({x+12} {y+15})" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[i]}</g>',
              txt(x+48,y+23,name,15,INK,650), txt(x+48,y+43,detail,13,MUTED)]
    return panel(1100, 375, b, "Technology focus areas")
