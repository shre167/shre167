"""Fetch public GitHub data, optionally enriched with a token. Never store secrets."""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.error
import urllib.request
from html.parser import HTMLParser


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.tips = {}
        self.tip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            self.cells[a.get("id", "")] = (a["data-date"], int(a["data-level"]))
        if tag == "tool-tip":
            self.tip = a.get("for")

    def handle_data(self, data):
        if self.tip:
            self.tips[self.tip] = self.tips.get(self.tip, "") + data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip = None

    def days(self):
        result = []
        for key, (date, level) in self.cells.items():
            tip = self.tips.get(key, "").strip()
            m = re.match(r"([\d,]+) contributions? on ", tip)
            if tip.startswith("No contributions on "):
                count = 0
            elif m:
                count = int(m.group(1).replace(",", ""))
            else:
                raise ValueError(f"Missing exact contribution count for {date}")
            if bool(count) != bool(level):
                raise ValueError(f"Inconsistent contribution level for {date}")
            dt.date.fromisoformat(date)
            result.append({"date": date, "count": count, "level": level})
        result.sort(key=lambda x: x["date"])
        if len(result) < 350 or len({x["date"] for x in result}) != len(result):
            raise ValueError("Incomplete or duplicate contribution calendar")
        dates = [dt.date.fromisoformat(x["date"]) for x in result]
        if any((b - a).days != 1 for a, b in zip(dates, dates[1:])):
            raise ValueError("Contribution calendar contains missing days")
        return result


def request(url, payload=None, token=None):
    headers = {"User-Agent": "shre167-profile-alive", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if payload is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None, headers=headers)
    with urllib.request.urlopen(req, timeout=45) as response:
        return response.read().decode("utf-8")


def public_calendar(login):
    parser = CalendarParser()
    parser.feed(request(f"https://github.com/users/{login}/contributions"))
    return parser.days()


QUERY = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$from,to:$to) {
      totalCommitContributions totalPullRequestContributions
      totalIssueContributions totalPullRequestReviewContributions restrictedContributionsCount
      commitContributionsByRepository(maxRepositories:100) {
        repository { name visibility url }
        contributions(first:1) { totalCount }
      }
    }
  }
}
"""


def graphql_details(login, days, token):
    # GitHub limits each contributionsCollection to one year. Split the calendar
    # into non-overlapping windows even when GitHub includes partial weeks.
    first, last = dt.date.fromisoformat(days[0]["date"]), dt.date.fromisoformat(days[-1]["date"])
    totals = dict.fromkeys(("commits", "pull_requests", "issues", "reviews", "restricted"), 0)
    repos = {}
    while first <= last:
        end = min(first + dt.timedelta(days=363), last)
        variables = {"login": login, "from": first.isoformat() + "T00:00:00Z",
                     "to": end.isoformat() + "T23:59:59Z"}
        data = json.loads(request("https://api.github.com/graphql", {"query": QUERY, "variables": variables}, token))
        if data.get("errors") or not data.get("data", {}).get("user"):
            raise ValueError("GitHub GraphQL contribution query failed")
        c = data["data"]["user"]["contributionsCollection"]
        for key, field in [("commits", "totalCommitContributions"), ("pull_requests", "totalPullRequestContributions"),
                           ("issues", "totalIssueContributions"), ("reviews", "totalPullRequestReviewContributions"),
                           ("restricted", "restrictedContributionsCount")]:
            totals[key] += c[field]
        for x in c["commitContributionsByRepository"]:
            r = x["repository"]
            if r["visibility"] == "PUBLIC":
                entry = repos.setdefault(r["url"], {"name": r["name"], "url": r["url"], "count": 0})
                entry["count"] += x["contributions"]["totalCount"]
        first = end + dt.timedelta(days=1)
    totals["commit_repositories"] = list(repos.values())
    return totals


def public_commits(login, end):
    """Search public default-branch commits over 91 days, with complete pagination."""
    start = end - dt.timedelta(days=90)
    query = f"author:{login} is:public committer-date:{start.isoformat()}..{end.isoformat()}"
    from urllib.parse import urlencode
    entries, seen = [], set()
    total = None
    for page in range(1, 11):
        url = "https://api.github.com/search/commits?" + urlencode(
            {"q": query, "per_page": 100, "page": page, "sort": "committer-date", "order": "desc"})
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        result = json.loads(request(url, token=token))
        total = result["total_count"]
        if result["incomplete_results"] or total > 1000:
            raise ValueError("Public commit search is incomplete")
        for item in result["items"]:
            repo = item["repository"]
            if repo["private"] or (item.get("author") or {}).get("login", "").lower() != login.lower():
                continue
            key = (repo["full_name"], item["sha"])
            if key not in seen:
                seen.add(key)
                entries.append({"repo": key[0], "sha": key[1], "date": item["commit"]["committer"]["date"]})
        if page * 100 >= total:
            break
    if len(entries) != total:
        raise ValueError("Public commit search changed during pagination")
    return {"from": start.isoformat(), "to": end.isoformat(), "total": total, "entries": entries}


def collect(login):
    days = public_calendar(login)
    base = "https://api.github.com"
    repos = []
    for page in range(1, 101):
        batch = json.loads(request(f"{base}/users/{login}/repos?per_page=100&page={page}&type=owner"))
        repos.extend(r for r in batch if not r["private"])
        if len(batch) < 100:
            break
    else:
        raise ValueError("Repository pagination exceeded safety limit")
    languages = {}
    for r in repos:
        if r["language"] and not r["fork"]:
            languages[r["language"]] = languages.get(r["language"], 0) + 1
    events = []
    for page in range(1, 4):
        batch = json.loads(request(f"{base}/users/{login}/events/public?per_page=100&page={page}"))
        for e in batch:
            if not e.get("public"):
                continue
            name = e["repo"]["name"]
            # Public events only. Never persist payloads or arbitrary message text.
            kind = e["type"]
            if kind not in {"PushEvent", "PullRequestEvent", "IssuesEvent", "PullRequestReviewEvent", "CreateEvent", "ReleaseEvent"}:
                continue
            item = {"type": kind, "repo": name, "date": e["created_at"], "url": "https://github.com/" + name}
            head = e.get("payload", {}).get("head", "")
            if kind == "PushEvent" and re.fullmatch(r"[0-9a-f]{40}", head):
                item["url"] += "/commit/" + head
            events.append(item)
        if len(batch) < 100:
            break
    events.sort(key=lambda e: e["date"], reverse=True)
    commits = public_commits(login, dt.datetime.now(dt.timezone.utc).date())
    details = None
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        details = graphql_details(login, days, token)
    return {"login": login, "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "source": "GitHub public contribution calendar", "days": days,
            "repositories": len(repos), "stars": sum(r["stargazers_count"] for r in repos if not r["fork"]),
            "languages": languages, "events": events, "commits": commits, "details": details}
