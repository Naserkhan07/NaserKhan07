"""Read public data from the GitHub API. Uses only the standard library."""
import json
import os
import urllib.request

USER = os.environ.get("ARCADE_USER", "Naserkhan07")
_CALENDAR = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""
_LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def call(path, body=None):
    req = urllib.request.Request("https://api.github.com/" + path,
                                 data=json.dumps(body).encode() if body else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "readme-arcade")
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def calendar():
    """Return {'total': n, 'days': [{date, week, day, count, level}]}."""
    data = call("graphql", {"query": _CALENDAR, "variables": {"u": USER}})
    if data.get("errors"):
        raise SystemExit(f"GitHub refused the calendar query: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return {"total": cal["totalContributions"], "days": [
        {"date": d["date"], "week": w, "day": d["weekday"], "count": d["contributionCount"],
         "level": _LEVEL[d["contributionLevel"]]}
        for w, week in enumerate(cal["weeks"]) for d in week["contributionDays"]]}


def repos():
    """Public repositories you own, newest push first, without forks or the profile itself."""
    found = call(f"users/{USER}/repos?per_page=100&sort=pushed&type=owner")
    return [r for r in found if not r["fork"] and r["name"].lower() != USER.lower()]
