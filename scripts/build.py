"""Generate the profile from a validated snapshot. Run with -m scripts.build."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from . import fish, visuals, portfolio, city_panel, leetcode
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


def content(p, preview=False):
    return portfolio.readme(p, preview)


CSS = """
*{box-sizing:border-box}html{color-scheme:light}body{margin:0;background:#fff;color:#24292f;font:16px/1.5 system-ui,Segoe UI,sans-serif}
main{max-width:1040px;margin:20px auto;padding:16px 24px;border:1px solid #d0d7de;border-radius:8px}
p[align=center]{text-align:center;margin:10px 0}img{max-width:100%;height:auto;vertical-align:top;margin:3px 0}
a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}
@media(max-width:650px){main{margin:0;padding:8px;border:0}p[align=center]{margin:6px 0}}
"""


def preview(p, assets, destination):
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copytree(assets, destination/"assets", dirs_exist_ok=True)
    page = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    page += '<title>Shreya Samal · GitHub profile preview</title><style>'+CSS+'</style></head><body><main>'
    page += content(p, True) + "</main></body></html>"
    (destination/"index.html").write_text(page, encoding="utf-8")


def generate(p, data, destination, lc):
    validate(data, p["username"])
    assets = destination/"assets"
    assets.mkdir(parents=True, exist_ok=True)
    days = data["days"]
    panels = {"calendar.svg": visuals.calendar(days), "contribution-city.svg": city_panel.from_snapshot(data, weeks(days)),
              "fish-tank.svg": fish_panel(days),
              "statistics.svg": visuals.stats(data), "activity.svg": visuals.activity(data), "leetcode.svg": leetcode.compact(lc)}
    # Parse every image before replacing any existing file.
    for name, svg in panels.items():
        ET.fromstring(svg)
    for name, svg in panels.items():
        (assets/name).write_text(svg, encoding="utf-8")
    portfolio.render(p, assets)
    for svg in assets.glob("*.svg"):
        ET.parse(svg)
    (destination/"README.md").write_text(content(p).rstrip()+"\n", encoding="utf-8")
    folder = destination/"profile-data"
    folder.mkdir(exist_ok=True)
    (folder/"snapshot.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    (folder/"leetcode.json").write_text(json.dumps(lc, indent=2)+"\n", encoding="utf-8")
    (folder/"activity.md").write_text(activity_markdown(data), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Fetch fresh public GitHub data")
    parser.add_argument("--preview", type=Path, help="Write a standalone HTML preview to this directory")
    args = parser.parse_args()
    profile = json.loads((ROOT/"profile.json").read_text(encoding="utf-8"))
    data = collect(profile["username"]) if args.refresh else json.loads((ROOT/"profile-data/snapshot.json").read_text(encoding="utf-8"))
    lc = json.loads((ROOT/"profile-data/leetcode.json").read_text(encoding="utf-8"))
    if args.refresh:
        try:
            lc = leetcode.fetch(profile["leetcode"])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f"LeetCode unavailable ({type(exc).__name__}); retaining snapshot.")
    # Stage and validate the entire generation before touching tracked outputs.
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        generate(profile, data, stage, lc)
        for name in ("assets", "profile-data"):
            shutil.copytree(stage/name, ROOT/name, dirs_exist_ok=True)
        shutil.copy2(stage/"README.md", ROOT/"README.md")
    if args.preview:
        preview(profile, ROOT/"assets", args.preview.resolve())
    print("Profile generated and SVGs validated.")


if __name__ == "__main__":
    main()
