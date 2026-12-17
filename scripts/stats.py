"""Génère assets/stats*.svg à partir de l'API GraphQL de GitHub (bibliothèque standard seule).

Usage : GITHUB_TOKEN=$(gh auth token) python3 scripts/stats.py
Utiliser un token du compte lui-même : avec un autre, les commits des dépôts privés ne sont pas comptés.
"""
import json, os, urllib.request

from theme import COMPACT, GAMES, MUTED, SURFACE, SYSTEMS, WEB, WIDE, box, svg, text, write_asset

USER = "CapelleGab"
QUERY = """query($login:String!){ user(login:$login){
  followers{totalCount}
  contributionsCollection{
    totalCommitContributions totalPullRequestContributions totalIssueContributions
    contributionCalendar{ totalContributions }
  }
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
    totalCount
    nodes{ stargazerCount }
  } } }"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(body["errors"])
    u = body["data"]["user"]
    repos = u["repositories"]
    activity = u["contributionsCollection"]
    return {
        "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
        "contributions": activity["contributionCalendar"]["totalContributions"],
        "repos": repos["totalCount"],
        "followers": u["followers"]["totalCount"],
        "breakdown": [("commits", activity["totalCommitContributions"], WEB),
                      ("pull requests", activity["totalPullRequestContributions"], SYSTEMS),
                      ("issues", activity["totalIssueContributions"], GAMES)],
    }

CELLS = [("stars", "stars earned"), ("contributions", "contributions"), ("repos", "public repos"),
         ("followers", "followers")]

def render_counters(d, left, top, column_width):
    parts = [text(left, top, "$ git stats", 15, WEB)]
    for i, (key, label) in enumerate(CELLS):
        x, y = left + (i % 2) * column_width, top + 56 + (i // 2) * 78
        parts.append(text(x, y, f"{d[key]:,}", 30, weight=700) + text(x, y + 23, label, 14, MUTED))
    return "".join(parts)

def render_breakdown(d, left, right, top):
    largest = max(count for _, count, _ in d["breakdown"]) or 1
    parts = [text(left, top, "$ contributions --last-year", 15, WEB)]
    for i, (name, count, color) in enumerate(d["breakdown"]):
        y, width = top + 38 + i * 50, right - left
        parts.append(text(left, y, name, 14, MUTED) + text(right, y, f"{count:,}", 15, weight=700, anchor="end")
                     + f'<rect x="{left}" y="{y+12}" width="{width}" height="8" rx="4" fill="{SURFACE}"/>'
                     + f'<rect x="{left}" y="{y+12}" width="{max(8, width*count/largest):.1f}" height="8" rx="4" fill="{color}"/>')
    return "".join(parts)

def render(d):
    label = "GitHub statistics: " + ", ".join(f"{d[key]} {name}" for key, name in CELLS)
    wide = box(0, 0, WIDE, 222) + render_counters(d, 24, 40, 190) + render_breakdown(d, 452, 876, 40)
    compact = box(0, 0, COMPACT, 430) + render_counters(d, 20, 38, 190) + render_breakdown(d, 20, 400, 252)
    return svg(WIDE, 222, label, wide), svg(COMPACT, 430, label, compact)

if __name__ == "__main__":
    write_asset("stats", *render(fetch()))
