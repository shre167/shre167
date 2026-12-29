"""Public LeetCode activity. No login cookies or private submission data."""
import datetime as dt
import json
import re
import urllib.parse
import urllib.request

from . import portfolio_panels as p

QUERY = """
query($u:String!,$year:Int!,$previous:Int!) {
  matchedUser(username:$u) {
    username
    submitStatsGlobal { acSubmissionNum { difficulty count } }
    current:userCalendar(year:$year) { streak totalActiveDays submissionCalendar }
    previous:userCalendar(year:$previous) { submissionCalendar }
  }
  recentAcSubmissionList(username:$u,limit:10) { title titleSlug timestamp }
}
"""


def fetch(username):
    now = dt.datetime.now(dt.timezone.utc)
    params = urllib.parse.urlencode({"query": QUERY, "variables": json.dumps(
        {"u": username, "year": now.year, "previous": now.year-1})})
    req = urllib.request.Request("https://leetcode.com/graphql/?"+params,
        headers={"User-Agent": "Mozilla/5.0 profile-activity", "Referer": "https://leetcode.com/"})
    with urllib.request.urlopen(req, timeout=45) as response:
        raw = json.load(response)
    if raw.get("errors") or not raw.get("data", {}).get("matchedUser"):
        raise ValueError("LeetCode public profile query failed")
    user = raw["data"]["matchedUser"]
    if user["username"].lower() != username.lower():
        raise ValueError("LeetCode username mismatch")
    counts = {x["difficulty"]: x["count"] for x in user["submitStatsGlobal"]["acSubmissionNum"]}
    if set(counts) != {"All", "Easy", "Medium", "Hard"} or any(type(v) is not int or v < 0 for v in counts.values()):
        raise ValueError("Invalid LeetCode solved counts")
    days = {}
    start = now.date()-dt.timedelta(days=364)
    for cal in (user["previous"], user["current"]):
        for stamp, count in json.loads(cal["submissionCalendar"]).items():
            date = dt.datetime.fromtimestamp(int(stamp), dt.timezone.utc).date()
            if start <= date <= now.date() and type(count) is int and count > 0:
                days[date.isoformat()] = count
    recent = [{"title": s["title"], "slug": s["titleSlug"],
               "date": dt.datetime.fromtimestamp(int(s["timestamp"]), dt.timezone.utc).date().isoformat()}
              for s in raw["data"].get("recentAcSubmissionList", [])
              if re.fullmatch(r"[a-z0-9-]+", s["titleSlug"])]
    return {"username": user["username"], "fetched_at": now.isoformat(), "from": start.isoformat(),
            "to": now.date().isoformat(), "solved": counts, "days": days, "recent": recent,
            "reported_streak": user["current"]["streak"]}


def render(data):
    start, end = dt.date.fromisoformat(data["from"]), dt.date.fromisoformat(data["to"])
    sunday = start-dt.timedelta(days=(start.weekday()+1)%7)
    orange = "#ffad42"
    body = f'<text x="34" y="42" {p.MONO} font-size="15" fill="{orange}">~/leetcode-activity</text>'
    body += '<text x="34" y="80" class="sg" font-size="30" fill="#fff">Problem solving</text>'
    body += f'<text x="1166" y="43" text-anchor="end" class="in" font-size="15" fill="#aab2d3">@{p.esc(data["username"])} · updated {data["fetched_at"][:10]}</text>'
    for i, (key, color) in enumerate([("All", orange), ("Easy", "#5ddbb4"), ("Medium", "#f2c35b"), ("Hard", "#ff758e")]):
        x = 34+i*290
        body += (f'<rect x="{x}" y="99" width="274" height="63" rx="12" fill="#ffffff" fill-opacity=".06" stroke="#ffffff" stroke-opacity=".12"/>'
                 f'<text x="{x+14}" y="121" class="in" font-size="14" fill="#aab2d3">{ "Solved" if key == "All" else key }</text>'
                 f'<text x="{x+14}" y="150" class="sg" font-size="25" fill="{color}">{data["solved"][key]}</text>')
    body += f'<text x="34" y="193" {p.MONO} font-size="13" fill="#aab2d3">SUBMISSIONS · LAST 365 DAYS</text>'
    body += f'<text x="1166" y="193" text-anchor="end" class="in" font-size="14" fill="#aab2d3">{len(data["days"])} active days · {data["reported_streak"]} day current-year streak</text>'
    colors = ["#252d45", "#60452c", "#a5682e", "#e18d32", orange]
    cols = (end-sunday).days//7+1
    pitch = min(20, 1120/cols)
    for offset in range((end-start).days+1):
        date = start+dt.timedelta(days=offset)
        col, row = (date-sunday).days//7, (date.weekday()+1)%7
        count = data["days"].get(date.isoformat(), 0)
        level = 0 if not count else 1 if count == 1 else 2 if count < 4 else 3 if count < 8 else 4
        x, y = 34+col*pitch, 210+row*pitch
        body += f'<rect x="{x:.1f}" y="{y:.1f}" width="{pitch-3:.1f}" height="{pitch-3:.1f}" rx="3" fill="{colors[level]}"><title>{date}: {count} submissions</title></rect>'
    y = 374
    body += f'<text x="34" y="{y}" {p.MONO} font-size="13" fill="{orange}">RECENT ACCEPTED</text>'
    for i, item in enumerate(data["recent"][:3]):
        body += f'<text x="34" y="{y+25+i*22}" class="in" font-size="16" fill="#e2e6f5">{p.esc(item["title"])} · {item["date"]}</text>'
    return p.panel(1200, 475, "", body, "LeetCode solved problems and submission activity", orange)


def compact(data):
    orange = "#ffad42"
    body = f'<text x="34" y="42" {p.MONO} font-size="15" fill="{orange}">~/leetcode</text>'
    body += '<text x="34" y="82" class="sg" font-size="28" fill="#fff">Problem solving</text>'
    body += f'<text x="34" y="112" class="in" font-size="16" fill="#aab2d3">@{p.esc(data["username"])} · updated {data["fetched_at"][:10]}</text>'
    for i,(key,color) in enumerate([("All",orange),("Easy","#5ddbb4"),("Medium","#f2c35b"),("Hard","#ff758e")]):
        x=370+i*200
        body += f'<rect x="{x}" y="38" width="186" height="88" rx="14" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".12"/><text x="{x+16}" y="63" class="in" font-size="15" fill="#aab2d3">{ "Solved" if key == "All" else key }</text><text x="{x+16}" y="103" class="sg" font-size="28" fill="{color}">{data["solved"][key]}</text>'
    body += f'<text x="34" y="155" {p.MONO} font-size="13" fill="{orange}">SUBMISSIONS · LAST 365 DAYS</text><text x="1166" y="155" text-anchor="end" class="in" font-size="14" fill="#aab2d3">{len(data["days"])} active days</text>'
    start=dt.date.fromisoformat(data["from"]);end=dt.date.fromisoformat(data["to"]);sun=start-dt.timedelta(days=(start.weekday()+1)%7)
    pitch=min(20,1120/((end-sun).days//7+1))
    for n in range((end-start).days+1):
        day=start+dt.timedelta(days=n);count=data["days"].get(day.isoformat(),0);x=34+((day-sun).days//7)*pitch;y=170+((day.weekday()+1)%7)*pitch
        color="#252d45" if not count else "#a5682e" if count<4 else orange
        body+=f'<rect x="{x:.1f}" y="{y:.1f}" width="{pitch-3:.1f}" height="{pitch-3:.1f}" rx="3" fill="{color}"><title>{day}: {count} submissions</title></rect>'
    return p.panel(1200, 315, "", body, "LeetCode solving activity", orange)
