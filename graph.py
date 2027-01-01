import json, os, datetime, urllib.request

COLORS = {"NONE": "#161b22", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32",
          "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}
QUERY = """query($f:DateTime!,$t:DateTime!){user(login:"eyosiyasdesta"){
contributionsCollection(from:$f,to:$t){contributionCalendar{
totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"""

for year in range(2026, datetime.date.today().year + 1):
    body = {"query": QUERY, "variables": {"f": f"{year}-01-01T00:00:00Z", "t": f"{year}-12-31T23:59:59Z"}}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps(body).encode(),
                                 {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    boxes = "".join(
        f'<rect x="{15 + x*13}" y="{35 + d["weekday"]*13}" width="10" height="10" rx="2" fill="{COLORS[d["contributionLevel"]]}"/>'
        for x, w in enumerate(cal["weeks"]) for d in w["contributionDays"])
    width = len(cal["weeks"]) * 13 + 27
    with open(f"graph-{year}.svg", "w") as out:
        out.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="140">'
                  f'<rect width="100%" height="100%" rx="6" fill="#0d1117"/>'
                  f'<text x="15" y="22" fill="#c9d1d9" font-family="sans-serif" font-size="14">'
                  f'{cal["totalContributions"]} contributions in {year}</text>{boxes}</svg>')
