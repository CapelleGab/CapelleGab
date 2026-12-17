"""Génère assets/stats*.svg à partir de l'API GraphQL de GitHub (bibliothèque standard seule)."""
import json, os, urllib.request

from theme import COMPACT, MUTED, SURFACE, WEB, WIDE, box, svg, text, write_asset

USER = "CapelleGab"
QUERY = """query($login:String!){ user(login:$login){
  followers{totalCount}
  contributionsCollection{ totalCommitContributions }
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
    totalCount
    nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{name color} } } }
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
    sizes = {}
    for repo in repos["nodes"]:
        for e in repo["languages"]["edges"]:
            name, color = e["node"]["name"], e["node"]["color"] or "#8b949e"
            sizes[(name, color)] = sizes.get((name, color), 0) + e["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:5]
    return {
        "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
        "commits": u["contributionsCollection"]["totalCommitContributions"],
        "repos": repos["totalCount"],
        "followers": u["followers"]["totalCount"],
        "languages": [(n, c, 100 * s / total) for (n, c), s in top],
    }

CELLS = [("stars", "stars earned"), ("commits", "commits, last year"), ("repos", "public repos"),
         ("followers", "followers")]

def render_counters(d, left, top, column_width):
    parts = [text(left, top, "$ git stats", 15, WEB)]
    for i, (key, label) in enumerate(CELLS):
        x, y = left + (i % 2) * column_width, top + 56 + (i // 2) * 78
        parts.append(text(x, y, str(d[key]), 30, weight=700) + text(x, y + 23, label, 14, MUTED))
    return "".join(parts)

def render_languages(d, left, right, top):
    bar_x, bar_width = left + 100, right - left - 164
    parts = [text(left, top, "$ languages --top 5", 15, WEB)]
    for i, (name, color, pct) in enumerate(d["languages"]):
        y = top + 36 + i * 30
        parts.append(text(left, y, name, 14, MUTED)
                     + f'<rect x="{bar_x}" y="{y-9}" width="{bar_width}" height="8" rx="4" fill="{SURFACE}"/>'
                     + f'<rect x="{bar_x}" y="{y-9}" width="{max(8, bar_width*pct/100):.1f}" height="8" rx="4" fill="{color}"/>'
                     + text(right, y, f"{pct:.1f}%", 14, MUTED, anchor="end"))
    return "".join(parts)

def render(d):
    label = "GitHub statistics: " + ", ".join(f"{d[key]} {name}" for key, name in CELLS)
    wide = box(0, 0, WIDE, 222) + render_counters(d, 24, 40, 190) + render_languages(d, 452, 876, 40)
    compact = box(0, 0, COMPACT, 430) + render_counters(d, 20, 38, 190) + render_languages(d, 20, 400, 252)
    return svg(WIDE, 222, label, wide), svg(COMPACT, 430, label, compact)

if __name__ == "__main__":
    write_asset("stats", *render(fetch()))
