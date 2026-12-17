import datetime as dt
import json
import os
import re
import time
import urllib.parse
import urllib.request

API = "https://api.github.com"


def get(url, accept="application/vnd.github+json", raw=False):
    headers = {"Accept": accept, "User-Agent": "profile-readme-builder"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith(API):
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                body = r.read().decode("utf-8")
                return body if raw else json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 500, 502, 503) and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            raise


def calendar(user):
    html = get(f"https://github.com/users/{user}/contributions", accept="text/html", raw=True)
    cells = re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[\d-]+)"[^>]*data-level="(\d)"', html)
    tips = dict(re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)<', html))
    days = []
    for date, cid, level in cells:
        m = re.match(r"(\d+) contribution", tips.get(cid, ""))
        days.append([date, int(m.group(1)) if m else 0, int(level)])
    if len(days) < 300:
        raise RuntimeError(f"contribution calendar for {user} looks incomplete ({len(days)} days)")
    return sorted(days)


def search_count(kind, q):
    return get(f"{API}/search/{kind}?per_page=1&q=" + urllib.parse.quote(q))["total_count"]


def fetch(user):
    repos = [r for r in get(f"{API}/users/{user}/repos?per_page=100&type=owner") if not r["fork"] and r["name"] != user]
    langs = {}
    for r in repos:
        for name, size in get(f"{API}/repos/{user}/{r['name']}/languages").items():
            langs[name] = langs.get(name, 0) + size
    since = (dt.date.today() - dt.timedelta(days=365)).isoformat()
    return {
        "user": user,
        "days": calendar(user),
        "repos": {r["name"]: {"language": r["language"], "stars": r["stargazers_count"]} for r in repos},
        "stars": sum(r["stargazers_count"] for r in repos),
        "public_repos": len(repos),
        "languages": langs,
        "commits": search_count("commits", f"author:{user} committer-date:>={since}"),
        "prs": search_count("issues", f"author:{user} type:pr"),
        "issues": search_count("issues", f"author:{user} type:issue"),
    }


if __name__ == "__main__":
    import sys
    data = fetch(sys.argv[1])
    print(json.dumps({k: v for k, v in data.items() if k not in ("days", "repos")}))
