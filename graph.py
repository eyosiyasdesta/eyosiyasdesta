import json, os, datetime, urllib.request

COLORS = {"NONE": "#161b22", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32",
          "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}
QUERY = """query($f:DateTime!,$t:DateTime!){user(login:"eyosiyasdesta"){
contributionsCollection(from:$f,to:$t){contributionCalendar{
totalContributions weeks{contributionDays{weekday contributionLevel contributionCount date}}}}}}"""

today = datetime.date.today()
days = []

for year in range(2026, today.year + 1):
    body = {"query": QUERY, "variables": {"f": f"{year}-01-01T00:00:00Z", "t": f"{year}-12-31T23:59:59Z"}}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps(body).encode(),
                                 {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days += [d for w in cal["weeks"] for d in w["contributionDays"] if d["date"] <= today.isoformat()]
    boxes = "".join(
        f'<rect x="{15 + x*13}" y="{35 + d["weekday"]*13}" width="10" height="10" rx="2" fill="{COLORS[d["contributionLevel"]]}"/>'
        for x, w in enumerate(cal["weeks"]) for d in w["contributionDays"])
    width = len(cal["weeks"]) * 13 + 27
    with open(f"graph-{year}.svg", "w") as out:
        out.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="140">'
                  f'<rect width="100%" height="100%" rx="6" fill="#0d1117"/>'
                  f'<text x="15" y="22" fill="#c9d1d9" font-family="sans-serif" font-size="14">'
                  f'{cal["totalContributions"]} contributions in {year}</text>{boxes}</svg>')

total = sum(d["contributionCount"] for d in days)
run = best = 0
start = best_start = best_end = ""
for d in days:
    if d["contributionCount"]:
        if run == 0:
            start = d["date"]
        run += 1
        if run > best:
            best, best_start, best_end = run, start, d["date"]
    elif d["date"] != today.isoformat():
        run = 0

def fmt(s):
    return datetime.date.fromisoformat(s).strftime("%b %d, %Y") if s else "-"

def text(x, y, value, size=13, color="#c9d1d9"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>'

first = next((d["date"] for d in days if d["contributionCount"]), "")
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="180" font-family="sans-serif" text-anchor="middle">'
       '<rect width="600" height="180" rx="8" fill="#0d1117"/>'
       '<path d="M200 30V150M400 30V150" stroke="#26a641"/>'
       '<circle cx="300" cy="66" r="38" fill="none" stroke="#39d353" stroke-width="5"/>'
       + text(300, 30, "🔥", 20)
       + text(100, 75, total, 30) + text(100, 110, "Total Contributions")
       + text(100, 138, "Since " + fmt(first), 11, "#39d353")
       + text(300, 76, run, 28) + text(300, 130, "Current Streak", 14, "#39d353")
       + text(300, 153, "Since " + fmt(start) if run else "-", 11, "#8b949e")
       + text(500, 75, best, 30) + text(500, 110, "Longest Streak")
       + text(500, 138, fmt(best_start), 11, "#39d353")
       + text(500, 153, "to " + fmt(best_end), 11, "#39d353")
       + '</svg>')

with open("graph-streak.svg", "w", encoding="utf-8") as out:
    out.write(svg)erif" font-size="18" text-anchor="middle">'
              f'<text x="110" y="52">🔥 Current: {run}</text>'
              f'<text x="310" y="52">🏆 Longest: {best}</text></g></svg>')
