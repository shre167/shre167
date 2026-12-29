"""Self-contained SVG panels for GitHub's image renderer."""
from __future__ import annotations

import datetime as dt
import math
from html import escape

INK = "#e6edf9"
MUTED = "#a4b3ce"
LIME = "#c4f75b"
CYAN = "#58dce8"
VIOLET = "#ab91ff"
PINK = "#ed87c6"
BG = "#0b1225"
COLORS = ["#202c43", "#284756", "#347281", "#43a9ab", LIME]


def level(n):
    return 0 if n == 0 else 1 if n < 3 else 2 if n < 6 else 3 if n < 10 else 4


def txt(x, y, value, size=16, color=INK, weight=400, mono=False, extra=""):
    font = "ui-monospace,Consolas,monospace" if mono else "Segoe UI,Helvetica,Arial,sans-serif"
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" {extra}>{escape(str(value))}</text>')


def panel(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(title, quote=True)}"><title>{escape(title)}</title>'
            '<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#182544"/>'
            '<stop offset=".55" stop-color="#101a32"/><stop offset="1" stop-color="#090f20"/>'
            '</linearGradient><linearGradient id="accent" x2="1" y2="1"><stop stop-color="#58dce8"/>'
            '<stop offset="1" stop-color="#ab91ff"/></linearGradient></defs>'
            f'<rect x=".8" y=".8" width="{w-1.6}" height="{h-1.6}" rx="20" fill="#111c34" stroke="#324260"/>'
            f'<path d="M20 2H{w-20}Q{w-2} 2 {w-2} 20V48L20 {min(h-2,120)}Q2 {min(h-2,120)} 2 20Q2 2 20 2Z" fill="#1a2948" fill-opacity=".55"/>'
            + "".join(body) + '</svg>')


def label(x, y, s):
    return txt(x, y, s, 13, CYAN, 600, True, 'letter-spacing="1.5"')


def hero():
    b = [label(40, 42, "~/shre167 / developer profile"),
         txt(40, 108, "Shreya Samal", 54, INK, 750),
         txt(42, 148, "Associate Software Engineer", 24, LIME, 600),
         txt(42, 185, "Building intelligent systems that connect", 19, MUTED),
         txt(42, 212, "research, reasoning and real-world workflows.", 19, MUTED)]
    for i, (name, color) in enumerate([("AGENTIC AI", CYAN), ("ML RESEARCH", VIOLET), ("FULL STACK", LIME)]):
        x = 42 + i * 151
        b += [f'<rect x="{x}" y="244" width="139" height="29" rx="8" fill="{color}" fill-opacity=".10" stroke="{color}" stroke-opacity=".45"/>',
              txt(x+10, 263, name, 11, color, 650, True)]
    # Decorative orbit geometry has no relationship to contribution data.
    cx, cy = 840, 151
    b.append('<g opacity=".65" stroke="#33496a" stroke-width="1">')
    for x in range(640, 1080, 24):
        b.append(f'<path d="M{x} 28v248"/>')
    for y in range(32, 280, 24):
        b.append(f'<path d="M630 {y}h430"/>')
    b.append('</g>')
    for r, color in [(105, VIOLET), (78, CYAN), (49, LIME)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-opacity=".5" stroke-dasharray="3 7"/>')
    for angle in (0, 60, 120):
        b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="108" ry="39" transform="rotate({angle} {cx} {cy})" fill="none" stroke="{CYAN}" stroke-opacity=".6"/>')
    b.append(f'<path d="M840 104l41 24v46l-41 24-41-24v-46z" fill="#1d304a" stroke="{LIME}" stroke-width="2"/>')
    b.append(txt(840, 162, "S", 34, LIME, 700, False, 'text-anchor="middle"'))
    b.append(f'<g><circle cx="945" cy="151" r="5" fill="{PINK}"/><animateTransform attributeName="transform" type="rotate" from="0 840 151" to="360 840 151" dur="24s" repeatCount="indefinite"/></g>')
    return panel(1100, 305, b, "Shreya Samal, associate software engineer")


def positions(days):
    first = dt.date.fromisoformat(days[0]["date"])
    sunday = first - dt.timedelta(days=(first.weekday()+1) % 7)
    for d in days:
        date = dt.date.fromisoformat(d["date"])
        yield (date-sunday).days//7, (date.weekday()+1) % 7, d


def calendar(days):
    cells = list(positions(days))
    n = cells[-1][0] + 1
    pitch = min(19, 1000/n)
    b = [label(30, 38, "~/contribution-calendar"),
         txt(30, 72, f'{sum(d["count"] for d in days):,} contributions', 25, INK, 700),
         txt(1070, 70, f'{days[0]["date"]} — {days[-1]["date"]}', 13, MUTED, 400, True, 'text-anchor="end"')]
    for col, row, d in cells:
        x, y = 65+col*pitch, 101+row*pitch
        b.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{pitch-3:.2f}" height="{pitch-3:.2f}" rx="3" fill="{COLORS[d["level"]]}"><title>{d["date"]}: {d["count"]} contributions</title></rect>')
    for row, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        b.append(txt(26, round(113+row*pitch), name, 10, MUTED, 500, True))
    b.append(txt(30, 254, "GitHub public calendar · hover a day for its count", 12, MUTED))
    b.append(txt(895, 254, "Less", 11, MUTED))
    for i, color in enumerate(COLORS):
        b.append(f'<rect x="{935+i*19}" y="242" width="14" height="14" rx="3" fill="{color}"/>')
    b.append(txt(1034, 254, "More", 11, MUTED))
    return panel(1100, 275, b, "GitHub contribution calendar")


def city(days):
    cells = sorted(positions(days), key=lambda p: (p[0]+p[1], p[0]))
    max_count = max(d["count"] for d in days) or 1
    b = [label(30, 38, "~/contribution-city"), txt(30, 76, "A year in the city", 29, INK, 700),
         txt(30, 105, "One building per day · height follows contribution volume", 15, MUTED),
         txt(1068, 44, f'{sum(d["count"] for d in days):,}', 26, LIME, 700, True, 'text-anchor="end"'),
         txt(1068, 65, "CONTRIBUTIONS", 11, MUTED, 600, True, 'text-anchor="end"')]
    for col, row, d in cells:
        x, y = 140+col*15.5-row*15.5, 207+col*5.2+row*8.5
        h = 2 if not d["count"] else 8+65*math.sqrt(d["count"]/max_count)
        top = [f"{x:.1f},{y-h:.1f}", f"{x+7.75:.1f},{y-h-4.25:.1f}",
               f"{x+15.5:.1f},{y-h:.1f}", f"{x+7.75:.1f},{y-h+4.25:.1f}"]
        left = [top[0], top[3], f"{x+7.75:.1f},{y+4.25:.1f}", f"{x:.1f},{y:.1f}"]
        right = [top[3], top[2], f"{x+15.5:.1f},{y:.1f}", f"{x+7.75:.1f},{y+4.25:.1f}"]
        colors = [("#25334a", "#172338", "#34435b"), ("#286073", "#194353", "#58a8b5"),
                  ("#35889a", "#235467", CYAN), ("#6659a5", "#453e7b", VIOLET),
                  ("#699e47", "#416b35", LIME)]
        l, r, t = colors[d["level"]]
        b.append(f'<g><title>{d["date"]}: {d["count"]} contributions</title>')
        for points, fill in [(left, l), (right, r), (top, t)]:
            b.append(f'<polygon points="{" ".join(points)}" fill="{fill}" stroke="#101a30" stroke-width=".45" stroke-linejoin="round"/>')
        b.append('</g>')
    b.append(txt(30, 548, "Low activity", 12, MUTED))
    for i, color in enumerate(COLORS):
        b.append(f'<rect x="{115+i*21}" y="537" width="16" height="13" rx="3" fill="{color}"/>')
    b.append(txt(226, 548, "High activity", 12, MUTED))
    b.append(txt(1070, 548, f'{days[0]["date"]} — {days[-1]["date"]}', 12, MUTED, 400, True, 'text-anchor="end"'))
    return panel(1100, 570, b, "Isometric city of actual contribution days")


def streaks(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        best = max(best, run)
    # An unfinished final day does not break yesterday's streak.
    current = 0
    scan = days[:-1] if not days[-1]["count"] else days
    for d in reversed(scan):
        if not d["count"]:
            break
        current += 1
    return current, best


def stats(data):
    days = data["days"]
    current, best = streaks(days)
    b = [label(30, 38, "~/github-statistics"), txt(30, 75, "Activity in numbers", 28, INK, 700)]
    metrics = [(f'{sum(d["count"] for d in days):,}', "Visible contributions"),
               (str(current), "Current streak"),
               (str(best), "Longest streak"),
               (str(data["repositories"]), "Public repositories"),
               (str(data["stars"]), "Stars on owned originals")]
    for i, (value, title) in enumerate(metrics):
        x = 30+i*209
        b += [f'<rect x="{x}" y="97" width="197" height="81" rx="12" fill="#17233b" stroke="#33445f"/>',
              txt(x+13, 131, value, 25, [LIME, CYAN, VIOLET, CYAN, PINK][i], 700, True),
              txt(x+13, 157, title, 12, MUTED)]
    b += [label(30, 214, "LANGUAGES / PUBLIC NON-FORK REPOS"),
          label(575, 214, "CONTRIBUTION TYPES" if data.get("details") else "RECENT PUBLIC EVENT TYPES")]
    langs = sorted(data["languages"].items(), key=lambda x: (-x[1], x[0]))[:6]
    largest = max((v for _, v in langs), default=1)
    for i, (name, count) in enumerate(langs):
        y = 243+i*25
        b += [txt(30, y, name, 13, INK), f'<rect x="185" y="{y-11}" width="300" height="8" rx="4" fill="#26344d"/>',
              f'<rect x="185" y="{y-11}" width="{300*count/largest:.1f}" height="8" rx="4" fill="{CYAN}"/>',
              txt(500, y, count, 12, MUTED, 500, True)]
    details = data.get("details")
    if details:
        for i, (key, name) in enumerate([("commits", "Commit contributions"), ("pull_requests", "Pull requests"),
                                         ("issues", "Issues"), ("reviews", "Reviews"), ("restricted", "Restricted contributions")]):
            b.append(txt(575, 244+i*25, f'{name}  ·  {details[key]:,}', 14, INK))
    else:
        events = {}
        for event in data["events"]:
            kind = event["type"].replace("Event", "")
            events[kind] = events.get(kind, 0)+1
        for i, (kind, count) in enumerate(sorted(events.items(), key=lambda x: (-x[1], x[0]))[:5]):
            b.append(txt(575, 244+i*25, f"{kind} events  ·  {count}", 14, INK))
        b.append(txt(575, 384, "Event counts reflect GitHub’s limited public feed.", 12, MUTED))
    b.append(txt(30, 407, "Streaks use the displayed calendar window. Language bars count repositories by primary language.", 12, MUTED))
    return panel(1100, 429, b, "GitHub statistics")


def activity(data):
    c = data["commits"]
    start = dt.date.fromisoformat(c["from"])
    bins = [0]*13
    for entry in c["entries"]:
        date = dt.datetime.fromisoformat(entry["date"].replace("Z", "+00:00")).astimezone(dt.timezone.utc).date()
        index = (date-start).days//7
        if 0 <= index < 13:
            bins[index] += 1
    b = [label(30, 38, "~/development-activity"), txt(30, 75, "Commit rhythm", 28, INK, 700),
         txt(30, 100, "Public default-branch commit search · 7-day intervals (UTC)", 14, MUTED),
         label(650, 38, "ACTIVE REPOSITORIES / 91 DAYS")]
    peak = max(bins) or 1
    for i, count in enumerate(bins):
        x = 35+i*45
        h = max(2, count/peak*135)
        date = start+dt.timedelta(days=i*7)
        b += [f'<rect x="{x}" y="{268-h:.1f}" width="30" height="{h:.1f}" rx="5" fill="{[CYAN,VIOLET][i%2]}"><title>{date}: {count} commits</title></rect>',
              txt(x+15, 288, date.strftime("%m/%d"), 9, MUTED, 400, True, 'text-anchor="middle"')]
    b.append(txt(30, 321, f'{c["total"]:,} searchable commits in the period', 15, LIME, 600))
    counts = {}
    for e in c["entries"]:
        counts[e["repo"]] = counts.get(e["repo"], 0)+1
    for i, (repo, count) in enumerate(sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:5]):
        b.append(txt(650, 76+i*31, repo[:39], 13, INK, 600))
        b.append(txt(1065, 76+i*31, count, 13, CYAN, 600, True, 'text-anchor="end"'))
    b.append(label(650, 257, "LATEST PUBLIC EVENT"))
    if data["events"]:
        e = data["events"][0]
        b += [txt(650, 286, e["type"].replace("Event", "")+" · "+e["date"][:10], 15, INK),
              txt(650, 310, e["repo"][:42], 13, MUTED)]
    else:
        b.append(txt(650, 286, "No supported recent events returned", 14, MUTED))
    b.append(txt(30, 357, "Search excludes private repositories and may differ from contribution-calendar counts.", 12, MUTED))
    return panel(1100, 379, b, "Public commit trends and recent activity")
