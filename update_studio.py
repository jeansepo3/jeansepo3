import os, re, json, urllib.request

USERNAME = "jeansepo3"
LAT, LON = 37.7749, -122.4194

def get_weather():
    host = "https://open-meteo.com"
    u = f"https://{host}/v1/forecast?latitude={LAT}&longitude={LON}&current=weather_code,is_day"
    try:
        d = json.loads(urllib.request.urlopen(u, timeout=10).read().decode())["current"]
        return d.get("weather_code", 0), d.get("is_day", 1)
    except Exception:
        return 0, 0

def get_github():
    h = {"User-Agent": USERNAME}
    if os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    commits, langs = [], []
    host = "https://github.com"
    try:
        req = urllib.request.Request(f"https://{host}/users/{USERNAME}/events/public?per_page=15", headers=h)
        events = json.loads(urllib.request.urlopen(req, timeout=10).read().decode())
        for ev in events:
            if ev.get("type") == "PushEvent":
                repo = ev["repo"]["name"].split("/")[-1]
                for c in ev.get("payload", {}).get("commits", []):
                    commits.append(f"{repo}: {c['message'].splitlines()[0][:20]}")
                    if len(commits) >= 5:
                        break
            if len(commits) >= 5:
                break
    except Exception:
        pass
    try:
        req = urllib.request.Request(f"https://{host}/users/{USERNAME}/repos?per_page=30&sort=updated", headers=h)
        repos = json.loads(urllib.request.urlopen(req, timeout=10).read().decode())
        for r in repos:
            if r.get("language") and r["language"] not in langs:
                langs.append(r["language"])
            if len(langs) >= 5:
                break
    except Exception:
        pass
    return commits or ["jeansepo3: studio live"], langs or ["HTML", "CSS", "JavaScript"]

def main():
    code, is_day = get_weather()
    commits, langs = get_github()
    is_rain = code in [51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99]

    if is_rain:
        sky = "#131836"
        weather = '<rect x="75" y="70" width="2" height="12" fill="#00f0ff"/><rect x="145" y="85" width="2" height="12" fill="#00f0ff"/><rect x="210" y="75" width="2" height="12" fill="#00f0ff"/>'
    elif is_day:
        sky = "#4ea8de"
        weather = '<rect x="200" y="68" width="24" height="24" fill="#ffb800"/>'
    else:
        sky = "#0b0d26"
        weather = '<rect class="star-1" x="80" y="75" width="4" height="4" fill="#fff"/><rect class="star-2" x="140" y="68" width="4" height="4" fill="#ff7eb6"/><rect class="star-3" x="220" y="82" width="4" height="4" fill="#00f0ff"/>'

    colors = {"JavaScript": "#f7df1e", "Python": "#3572A5", "HTML": "#e34c26", "CSS": "#ff2a85", "TypeScript": "#3178c6"}
    books = "\n".join(f'  <rect x="{690 + i*10}" y="90" width="8" height="28" fill="{colors.get(l, "#00f0ff")}"><title>{l}</title></rect>' for i, l in enumerate(langs))
    lines = "\n".join(f'      <text x="368" y="{156 + i*12}" fill="{"#00f0ff" if i%2==0 else "#ff2a85"}">$ {c}</text>' for i, c in enumerate(commits + commits))

    with open("studio.svg", "r", encoding="utf-8") as f:
        svg = f.read()

    for old_sky in ["#0b0d26", "#4ea8de", "#131836"]:
        svg = svg.replace(f'width="208" height="180" fill="{old_sky}"', f'width="208" height="180" fill="{sky}"')

    svg = re.sub(r"<!-- WEATHER_START -->.*?<!-- WEATHER_END -->", f"<!-- WEATHER_START -->\n  {weather}\n  <!-- WEATHER_END -->", svg, flags=re.S)
    svg = re.sub(r"<!-- BOOKS_START -->.*?<!-- BOOKS_END -->", f"<!-- BOOKS_START -->\n{books}\n  <!-- BOOKS_END -->", svg, flags=re.S)
    svg = re.sub(r"<!-- COMMITS_START -->.*?<!-- COMMITS_END -->", f"<!-- COMMITS_START -->\n{lines}\n      <!-- COMMITS_END -->", svg, flags=re.S)

    with open("studio.svg", "w", encoding="utf-8") as f:
        f.write(svg)

if __name__ == "__main__":
    main()
