"""Génère assets/stats.svg à partir de l'API GraphQL de GitHub (bibliothèque standard seule)."""
import json, os, pathlib, re, urllib.request
from html import escape

USER = "CapelleGab"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "stats.svg"
QUERY = """query($login:String!){ user(login:$login){
  followers{totalCount}
  contributionsCollection{ totalCommitContributions }
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
    totalCount
    nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{name color} } } }
  } } }"""

LIGHT = {"#e6edf3": "#1f2328", "#fff": "#1f2328", "#8b949e": "#59636e", "#30363d": "#d1d9e0", "#21262d": "#eff2f5",
         "#0d1117": "#ffffff", "#ff7a45": "#bc4c00", "#3ddbd9": "#0f766e", "#a78bfa": "#6e40c9",
         "#f7df1e": "#8a7500", "#a8b9cc": "#57606a"}

def light(svg):
    """Variante pour le thème clair de GitHub."""
    pattern = "|".join(re.escape(k) + r"(?![0-9a-fA-F])" for k in LIGHT)
    svg = re.sub(pattern, lambda m: LIGHT[m.group(0)], svg)
    return svg.replace('fill="#eff2f5" stroke="#d1d9e0"', 'fill="#f6f8fa" stroke="#d1d9e0"')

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

def render(d):
    p = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="230" viewBox="0 0 900 230" role="img" aria-label="GitHub statistics">',
         '<style>text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#e6edf3}.m{fill:#8b949e;font-size:13px}.n{font-size:30px;font-weight:700}.h{font-size:14px;fill:#ff7a45}</style>',
         '<rect x=".5" y=".5" width="899" height="229" rx="6" fill="none" stroke="#30363d"/>',
         '<text class="h" x="32" y="40">$ git stats</text><text class="h" x="452" y="40">$ languages --top 5</text>']
    cells = [("stars", "stars earned"), ("commits", "commits, last year"), ("repos", "public repos"), ("followers", "followers")]
    for i, (key, label) in enumerate(cells):
        x, y = 32 + (i % 2) * 190, 98 + (i // 2) * 78
        p.append(f'<text class="n" x="{x}" y="{y}">{d[key]}</text><text class="m" x="{x}" y="{y+22}">{label}</text>')
    for i, (name, color, pct) in enumerate(d["languages"]):
        y = 74 + i * 31
        p.append(f'<text class="m" x="452" y="{y}">{escape(name)}</text>'
                 f'<rect x="560" y="{y-9}" width="240" height="8" rx="4" fill="#21262d"/>'
                 f'<rect x="560" y="{y-9}" width="{max(8, 2.4*pct):.1f}" height="8" rx="4" fill="{color}"/>'
                 f'<text class="m" x="868" y="{y}" text-anchor="end">{pct:.1f}%</text>')
    return "".join(p) + "</svg>"

if __name__ == "__main__":
    card = render(fetch())
    OUT.write_text(card, encoding="utf-8")
    OUT.with_name("stats-light.svg").write_text(light(card), encoding="utf-8")
