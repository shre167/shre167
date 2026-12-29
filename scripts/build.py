"""Generate the profile from a validated snapshot. Run with -m scripts.build."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

from . import design, fish, visuals
from .data import collect

ROOT = Path(__file__).resolve().parents[1]
LIVE = "https://raw.githubusercontent.com/shre167/shre167/refs/heads/profile/live-data/assets/"
DYNAMIC = {"contribution-city.svg", "fish-tank.svg", "calendar.svg", "statistics.svg", "activity.svg"}


def validate(data, login):
    if data["login"] != login:
        raise ValueError("Snapshot login does not match profile")
    days = data["days"]
    if not 350 <= len(days) <= 373:
        raise ValueError("Unexpected calendar length")
    dates = [dt.date.fromisoformat(d["date"]) for d in days]
    if any((b-a).days != 1 for a,b in zip(dates, dates[1:])):
        raise ValueError("Calendar is not contiguous")
    for d in days:
        if type(d["count"]) is not int or d["count"] < 0 or d["level"] not in range(5):
            raise ValueError("Invalid contribution day")
        if bool(d["count"]) != bool(d["level"]):
            raise ValueError("Inconsistent contribution intensity")
    commits = data["commits"]
    if commits["total"] != len(commits["entries"]):
        raise ValueError("Incomplete commit search")
    if any(not re.fullmatch(r"[\w.-]+/[\w.-]+", c["repo"]) or not re.fullmatch(r"[0-9a-f]{40}", c["sha"])
           for c in commits["entries"]):
        raise ValueError("Invalid public commit reference")


def weeks(days):
    out = []
    previous = -1
    for col, row, d in visuals.positions(days):
        if col != previous:
            out.append({"contributionDays": []})
            previous = col
        out[-1]["contributionDays"].append({"date": d["date"], "weekday": row, "contributionCount": d["count"]})
    return out


def fish_panel(days):
    if all(d["count"] for d in days):
        return visuals.panel(1100, 160, [visuals.label(30, 40, "~/fish-tank"),
            visuals.txt(30, 85, "Every displayed day has contributions.", 22),
            visuals.txt(30, 120, "There are no empty days for the fish to visit.", 15)], "Contribution fish tank")
    svg = fish.render(weeks(days), sum(d["count"] for d in days))
    svg = svg.replace("<stop stop-color=", '<stop offset="0" stop-color=')
    svg = svg.replace('fill="url(#tank)"', 'fill="#101a32"')
    svg = svg.replace('fill="url(#ray)"', 'fill="#58dce8" fill-opacity=".04"')
    svg = svg.replace('fill="url(#fb)"', 'fill="#ff9c54"')
    # A small static fish in the header also identifies the panel in still-image viewers.
    icon = '<g transform="translate(275 30) scale(.55)">'+fish.fish_shape()+'</g>'
    return svg.replace("</svg>", icon+"</svg>")


def activity_markdown(data):
    lines = ["# Public development activity", "", "Updated " + data["fetched_at"][:10] + " UTC.", "",
             "## Recent searchable commits", ""]
    for c in data["commits"]["entries"][:15]:
        lines.append(f'- [{c["repo"]} · {c["sha"][:7]}](https://github.com/{c["repo"]}/commit/{c["sha"]}) · {c["date"][:10]}')
    lines += ["", "## Recent public events", ""]
    for e in data["events"][:15]:
        if not re.fullmatch(r"https://github\.com/[\w./-]+", e["url"]):
            continue
        lines.append(f'- [{e["repo"]}]({e["url"]}) · {e["type"]} · {e["date"][:10]}')
    return "\n".join(lines)+"\n"


def image(name, alt, preview=False):
    src = ("assets/" if preview or name not in DYNAMIC else LIVE) + name
    return f'<img src="{src}" alt="{escape(alt, quote=True)}" width="100%"/>'


def content(p, preview=False):
    img = lambda name, alt: image(name, alt, preview)
    e = escape
    parts = [img("hero.svg", p["name"]+" — Associate Software Engineer"),
             "<h2>About</h2>", "<p>"+e(p["about"])+"</p>",
             f'<p><a href="https://github.com/{p["username"]}">GitHub</a> · <a href="{e(p["linkedin"], quote=True)}">LinkedIn</a></p>',
             "<h2>Selected work</h2>"]
    cards = []
    for i, project in enumerate(p["projects"]):
        link = e(project["repository"], quote=True)
        card = [f'<a href="{link}">{img(f"project-{i+1}.svg", project["name"])}</a>',
                f'<p><strong><a href="{link}">{e(project["name"])}</a></strong><br/>{e(project["description"])}</p>',
                f'<p><sub>{e(project["stack"])}</sub></p>']
        if project.get("demo"):
            card.append(f'<p><a href="{e(project["demo"], quote=True)}">Live demo</a></p>')
        cards.append("".join(card))
    if preview:
        parts.append('<div class="projects">'+"".join('<article>'+c+'</article>' for c in cards[:4])+'</div>')
        parts.append('<article class="lunar">'+cards[4]+'</article>')
    else:
        parts.append("<table><tr>"+"".join('<td width="50%" valign="top">'+c+'</td>' for c in cards[:2])+"</tr><tr>"
                     +"".join('<td width="50%" valign="top">'+c+'</td>' for c in cards[2:4])+"</tr></table>")
        parts.append(cards[4])
    parts += ["<h2>Technical focus</h2>", img("technologies.svg", "Engineering toolkit"),
              "<h2>GitHub activity</h2>", img("calendar.svg", "Contribution calendar"),
              img("contribution-city.svg", "Isometric contribution city"),
              img("fish-tank.svg", "Fish tank visiting empty contribution days"),
              img("statistics.svg", "GitHub statistics and language distribution"),
              img("activity.svg", "Public commit trends and active repositories"),
              f'<p><a href="https://github.com/{p["username"]}/{p["username"]}/blob/profile/live-data/profile-data/activity.md">Recent commits and events</a> · '
              f'<a href="https://github.com/{p["username"]}?tab=overview">GitHub activity</a></p>',
              "<p><sub>Calendar and streaks use GitHub’s publicly visible contribution data. Commit trends use public default-branch search. Visuals refresh daily.</sub></p>"]
    if not preview:
        parts.append('<p><a href="docs/PROFILE.md">Profile maintenance and data definitions</a></p>')
    return "\n\n".join(parts)


CSS = """
*{box-sizing:border-box}html{color-scheme:dark}body{margin:0;background:#080e1d;color:#e6edf9;font:16px/1.65 system-ui,Segoe UI,sans-serif}
main{max-width:1140px;margin:auto;padding:24px 20px 48px}img{display:block;max-width:100%;height:auto;margin:12px 0}
h2{font-size:24px;margin:32px 0 12px;letter-spacing:-.025em}p{color:#b5c2d9;margin:10px 0}a{color:#58dce8;text-decoration:none}a:hover{text-decoration:underline}
.projects{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}article{padding:12px 16px 16px;background:#101a30;border:1px solid #2c3b57;border-radius:16px}
article img{margin:0}article p{font-size:14px}article strong{font-size:17px}.lunar{margin-top:14px}sub{font-size:12px;color:#a4b3ce}
@media(max-width:650px){main{padding:10px 10px 30px}.projects{grid-template-columns:1fr}h2{font-size:21px}}
"""


def preview(p, assets, destination):
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copytree(assets, destination/"assets", dirs_exist_ok=True)
    page = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    page += '<title>Shreya Samal · GitHub profile preview</title><style>'+CSS+'</style></head><body><main>'
    page += content(p, True) + "</main></body></html>"
    (destination/"index.html").write_text(page, encoding="utf-8")


def generate(p, data, destination):
    validate(data, p["username"])
    assets = destination/"assets"
    assets.mkdir(parents=True, exist_ok=True)
    days = data["days"]
    panels = {"hero.svg": visuals.hero(), "technologies.svg": design.technologies(p["focus"]),
              "calendar.svg": visuals.calendar(days), "contribution-city.svg": visuals.city(days),
              "fish-tank.svg": fish_panel(days),
              "statistics.svg": visuals.stats(data), "activity.svg": visuals.activity(data)}
    for i, project in enumerate(p["projects"]):
        panels[f"project-{i+1}.svg"] = design.project(project)
    # Parse every image before replacing any existing file.
    for name, svg in panels.items():
        ET.fromstring(svg)
    for name, svg in panels.items():
        (assets/name).write_text(svg, encoding="utf-8")
    (destination/"README.md").write_text(content(p)+"\n", encoding="utf-8")
    folder = destination/"profile-data"
    folder.mkdir(exist_ok=True)
    (folder/"snapshot.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    (folder/"activity.md").write_text(activity_markdown(data), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Fetch fresh public GitHub data")
    parser.add_argument("--preview", type=Path, help="Write a standalone HTML preview to this directory")
    args = parser.parse_args()
    profile = json.loads((ROOT/"profile.json").read_text(encoding="utf-8"))
    data = collect(profile["username"]) if args.refresh else json.loads((ROOT/"profile-data/snapshot.json").read_text(encoding="utf-8"))
    # Stage and validate the entire generation before touching tracked outputs.
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        generate(profile, data, stage)
        for name in ("assets", "profile-data"):
            shutil.copytree(stage/name, ROOT/name, dirs_exist_ok=True)
        shutil.copy2(stage/"README.md", ROOT/"README.md")
    if args.preview:
        preview(profile, ROOT/"assets", args.preview.resolve())
    print("Profile generated and SVGs validated.")


if __name__ == "__main__":
    main()
