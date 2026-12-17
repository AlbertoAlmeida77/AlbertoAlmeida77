"""Generate self-hosted, dependency-free profile SVGs from the GitHub API."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "assets"
LOGIN = "AlbertoAlmeida77"
COLORS = ["#203044", "#235e54", "#268d69", "#38bd82", "#75edaa"]

def api(url, token, payload=None):
    req = Request(url, data=None if payload is None else json.dumps(payload).encode(),
                  headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                           "Content-Type": "application/json", "User-Agent": "asm-profile"})
    with urlopen(req, timeout=30) as res:
        return json.load(res)

def canvas(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{escape(title)}</title><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="#0d1824" stroke="#304555"/>'
            f'<g font-family="monospace">{body}</g></svg>\n')

def label(x, y, s, size=13, color="#a5bac9"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(s))}</text>'

def render(user):
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = calendar["weeks"]
    if not 1 <= len(weeks) <= 54:
        raise ValueError("Unexpected calendar length")
    points = []
    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count, row = day["contributionCount"], day["weekday"]
            if not isinstance(count, int) or count < 0 or not 0 <= row <= 6:
                raise ValueError("Invalid contribution data")
            points.append((col, row, count))
    total = calendar["totalContributions"]
    active = sum(n > 0 for _, _, n in points)
    maximum = max((n for _, _, n in points), default=1) or 1
    level = lambda n: 0 if n == 0 else min(4, 1 + (n * 3 // maximum))
    metrics = label(24, 27, "VISIBLE GITHUB ACTIVITY / LAST 12 MONTHS", 12, "#62e6ac")
    for i, (title, value) in enumerate([("Contributions", total), ("Active days", active),
          ("Public repositories", user["repositories"]["totalCount"]), ("Followers", user["followers"]["totalCount"])]):
        x = 20 + i * 220
        metrics += f'<rect x="{x}" y="43" width="200" height="80" rx="7" fill="#142435" stroke="#293e51"/>'
        metrics += label(x+12, 65, title, 11) + label(x+12, 105, value, 29, "#eff9fc")
    iso = label(24, 27, "CONTRIBUTION LANDSCAPE / 3D", 12, "#62e6ac")
    for col, row, n in sorted(points, key=lambda p: (p[0]+p[1], p[0])):
        x = 75 + col * 14 - row * 7
        y = 107 + row * 6 + col * .95
        h = 3 + level(n)*9
        c = COLORS[level(n)]
        iso += f'<path d="M{x},{y-h} l7,-4 7,4 -7,4Z" fill="{c}"/><path d="M{x},{y-h} l7,4 v{h} l-7,-4Z" fill="{c}" opacity=".75"/><path d="M{x+7},{y-h+4} l7,-4 v{h} l-7,4Z" fill="{c}" opacity=".48"/>'
    iso += label(24, 223, "Height and color represent contribution intensity", 11)
    arcade = label(24, 27, "CONTRIBUTION ARCADE / PAC-MAN STYLE", 12, "#62e6ac")
    for col, row, n in points:
        x, y = 24 + col * 16, 42 + row * 16
        arcade += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{COLORS[level(n)]}"/>'
    right = 30 + (len(weeks)-1)*16
    route = "M30 48"
    for row in range(7):
        route += f" H{right if row%2==0 else 30}"
        if row < 6: route += " v16"
    arcade += f'<g><animateMotion path="{route}" dur="32s" repeatCount="indefinite" rotate="auto"/><path d="M0 0 L9 -6 A11 11 0 1 0 9 6 Z" fill="#f6ce6a" stroke="#0d1824" stroke-width="1.5"><animate attributeName="d" dur=".4s" repeatCount="indefinite" values="M0 0 L9 -6 A11 11 0 1 0 9 6 Z;M0 0 L11 -1 A11 11 0 1 0 11 1 Z;M0 0 L9 -6 A11 11 0 1 0 9 6 Z"/></path></g>'
    arcade += label(24, 175, "Animated traversal of the contribution calendar", 11)
    return {"metrics.svg": canvas(900, 140, "Visible GitHub activity", metrics),
            "contributions-3d.svg": canvas(900, 240, "Isometric contribution calendar", iso),
            "pacman.svg": canvas(900, 190, "Animated contribution arcade", arcade)}

def main():
    token = os.environ["GITHUB_TOKEN"]
    query = """query($login:String!){user(login:$login){repositories(privacy:PUBLIC,ownerAffiliations:[OWNER]){totalCount} followers{totalCount} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionCount}}}}}}"""
    result = api("https://api.github.com/graphql", token, {"query": query, "variables": {"login": LOGIN}})
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError("GitHub GraphQL request failed; check token access and workflow logs.")
    for name, svg in render(result["data"]["user"]).items():
        (DIR / name).write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
