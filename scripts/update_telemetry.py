"""Refresh a GitHub profile's public telemetry SVG using GitHub's API."""
import argparse
import json
import os
import urllib.request
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
      orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      nodes { stargazerCount primaryLanguage { name } }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { weekday contributionCount date } }
      }
    }
  }
}
"""

def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json",
                 "User-Agent": "aay-profile-telemetry"},
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError("GitHub did not return profile telemetry: " + str(result.get("errors")))
    return result["data"]["user"]

def render(user=None):
    def text(x, y, value, size=15, color="#a9becb", weight=400, spacing=1):
        return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" font-weight="{weight}" fill="{color}" letter-spacing="{spacing}">{escape(str(value))}</text>'
    actual = user is not None
    repos = user["repositories"] if actual else {}
    calendar = user["contributionsCollection"]["contributionCalendar"] if actual else {}
    weeks = calendar.get("weeks", [])[-53:]
    langs = Counter(n["primaryLanguage"]["name"] for n in repos.get("nodes", []) if n.get("primaryLanguage"))
    counts = [day["contributionCount"] for week in weeks for day in week["contributionDays"]]
    max_count = max(counts, default=0)
    palette = ["#18242d", "#194757", "#2d8193", "#61c8d8", "#b0f3ff"]
    def color(count):
        return palette[0 if not count else min(4, max(1, (count * 4 + max_count - 1) // max_count))]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="340" viewBox="0 0 1200 340" role="img">',
           '<title>GitHub public activity telemetry</title>',
           '<defs><pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="#7896ac" stroke-opacity=".08"/></pattern><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#070b10"/><stop offset=".6" stop-color="#0b1018"/><stop offset="1" stop-color="#220e14"/></linearGradient></defs>',
           '<rect width="1200" height="340" rx="14" fill="url(#bg)"/><rect x="1" y="1" width="1198" height="338" rx="13" fill="url(#grid)" stroke="#324350"/><path d="M18 64V18H80M1120 18H1182V64M18 276V322H80M1120 322H1182V276" fill="none" stroke="#bc8053" stroke-width="2"/>',
           text(44, 49, "GITHUB / PUBLIC TELEMETRY", 17, "#8ee9f5", 600, 2)]
    metrics = [
        ("CONTRIBUTIONS / YEAR", calendar.get("totalContributions", "—")),
        ("PUBLIC ORIGINAL REPOS", repos.get("totalCount", "—")),
        ("FOLLOWERS", user["followers"]["totalCount"] if actual else "—"),
    ]
    for i, (label, value) in enumerate(metrics):
        x = 44 + i * 385
        svg += [f'<rect x="{x}" y="70" width="345" height="70" rx="4" fill="#101a22" stroke="#354854"/>',
                text(x+15, 91, label, 11, "#91a9b6", 600, 1.2),
                text(x+15, 125, f"{value:,}" if isinstance(value, int) else value, 26, "#e4f6f7", 700)]
    svg += [text(44, 173, "CONTRIBUTION HISTORY", 13, "#dcb27c", 600, 1.5),
            text(831, 173, "PRIMARY REPO LANGUAGES", 13, "#dcb27c", 600, 1.2),
            '<path d="M810 157V305" stroke="#405461"/>']
    for i in range(53):
        cells = {d["weekday"]: d["contributionCount"] for d in weeks[i]["contributionDays"]} if i < len(weeks) else {}
        for day in range(7):
            svg.append(f'<rect x="{44+i*14}" y="{188+day*14}" width="11" height="11" rx="2" fill="{color(cells.get(day,0))}"/>')
    for i, (lang, count) in enumerate(langs.most_common(3)):
        y=196+i*34
        svg += [text(831,y,lang[:23],13,"#d6e5e8",600,.3), text(1115,y,count,13,"#b7d0d9",400,.3),
                f'<rect x="831" y="{y+6}" width="290" height="5" rx="2.5" fill="#1a2a34"/><rect x="831" y="{y+6}" width="{290*count/max(langs.values()):.1f}" height="5" rx="2.5" fill="#76d5e5"/>']
    if not langs:
        svg.append(text(831, 211, "Awaiting data" if not actual else "No language records", 13, "#9fb3bf", 400, .2))
    svg += [text(44, 307, "Less", 12, "#90a4b2", 400, .3)]
    for i, c in enumerate(palette):
        svg.append(f'<rect x="{90+15*i}" y="295" width="11" height="11" rx="2" fill="{c}"/>')
    svg += [text(172, 307, "More", 12, "#90a4b2", 400, .3),
            text(831, 307, "Most recent 100 public original repos", 11, "#90a4b2", 400, .1)]
    if not actual:
        svg.append(text(276, 307, "Awaiting first workflow sync", 12, "#dcb27c", 600, .5))
    svg.append("</svg>")
    return "".join(svg)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--placeholder", action="store_true")
    args = parser.parse_args()
    login = os.environ.get("GITHUB_REPOSITORY_OWNER", "AdeelAliYousaf")
    user = None if args.placeholder else fetch(login, os.environ["GITHUB_TOKEN"])
    path = Path(__file__).resolve().parents[1] / "assets" / "telemetry.svg"
    path.write_text(render(user), encoding="utf-8")

if __name__ == "__main__":
    main()
