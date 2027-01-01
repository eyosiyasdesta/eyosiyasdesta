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

run = best = 0
for d in days:
    if d["contributionCount"]:
        run += 1
        best = max(best, run)
    elif d["date"] != today.isoformat():
        run = 0

with open("graph-streak.svg", "w", encoding="utf-8") as out:
    out.write('<svg xmlns="http://www.w3.org/2000/svg" width="420" height="90">'
              '<rect width="100%" height="100%" rx="6" fill="#0d1117"/>'
              '<g fill="#39d353" font-family="sans-serif" font-size="18" text-anchor="middle">'
              f'<text x="110" y="52">🔥 Current: {run}</text>'
              f'<text x="310" y="52">🏆 Longest: {best}</text></g></svg>')
