import argparse, json, os
from fetch import fetch
from render import Page

HERE = os.path.dirname(os.path.abspath(__file__))


def readme(cfg, files):
    other = cfg["other"]
    lines = ['<p align="center">',
             f'<a href="https://github.com/{other}"><img src="./assets/banner.svg" width="100%" align="top" alt="{cfg["banner_alt"]}"></a>',
             f'<img src="./assets/{files["intro"]}" width="100%" align="top" alt="{cfg["title"].lower()}: {" ".join(cfg["tagline"]).capitalize()}">',
             f'<img src="./assets/{files["h_projects"]}" width="100%" align="top" alt="Projects">']
    cards = files["cards"]
    for i in range(0, len(cards), 2):
        row = ""
        for repo, f in cards[i:i + 2]:
            url = repo.get("url") or f'https://github.com/{cfg["user"]}/{repo["name"]}'
            row += f'<a href="{url}"><img src="./assets/{f}" width="50%" align="top" alt="{repo["name"]}: {repo["desc"].capitalize()}"></a>'
        lines.append(row)
    lines += [f'<img src="./assets/{files["h_stats"]}" width="100%" align="top" alt="Stats">',
              f'<img src="./assets/{files["stats"]}" width="50%" align="top" alt="GitHub stats"><img src="./assets/{files["languages"]}" width="50%" align="top" alt="Top languages">',
              f'<img src="./assets/{files["activity"]}" width="100%" align="top" alt="Contribution activity in the last 12 months">',
              f'<img src="./assets/{files["inventory"]}" width="100%" align="top" alt="Tools I use">',
              f'<a href="https://github.com/{other}"><img src="./assets/{files["footer"]}" width="100%" align="top" alt="Links to {other}, the other side."></a>',
              "</p>", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Fetch public GitHub stats and draw the profile README.")
    ap.add_argument("--repo", default=os.path.join(HERE, "..", ".."), help="profile repo root")
    ap.add_argument("--data", help="use a saved data.json instead of fetching")
    a = ap.parse_args()
    root = os.path.abspath(a.repo)
    cfg = json.load(open(os.path.join(root, "profile.json"), encoding="utf-8"))
    data = json.load(open(a.data)) if a.data else fetch(cfg["user"])
    json.dump(data, open(os.path.join(root, "tools", "profile", "data.json"), "w"), indent=0)
    cfg["out"] = os.path.join(root, "assets")
    files = Page(cfg, data).build()
    open(os.path.join(root, "README.md"), "w", encoding="utf-8", newline="\n").write(readme(cfg, files))
    print(json.dumps({"user": cfg["user"], "contributions": sum(d[1] for d in data["days"]), "commits": data["commits"],
                      "repos": data["public_repos"], "files": len(os.listdir(cfg["out"]))}))
