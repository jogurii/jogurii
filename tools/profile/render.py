import base64, io, json, math, os, random
import numpy as np
from PIL import Image
import font5

AW = 320
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(HERE, "icons.json")))

THEMES = {
    "night": dict(
        depth=["#080e28", "#070c24", "#060a20", "#05081b", "#060a1f", "#0b0f2a"],
        ray=2, title="#ffd36b", title_sh="#2a2350", ink="#c9d2ff", ink_sh="#141a3f", ink_d="#7d86c4",
        dots="#2c3670", bubble="#3d4f9a",
        card_border="#c9971f", card_fill="#0f1739", card_top="#18224f",
        card_title="#ffd36b", card_title_sh="#2a2350", card_ink="#c9d2ff", card_ink_d="#7d86c4", glint="#fff3b0",
        tile_fill="#18224f", tile_border="#2c3670", icon="#ffd36b", bar_empty="#1d2650", scan="#fff3b0", flash="#fff3b0",
        sand=["#2a2a55", "#20214a", "#1a1b40"], grain="#34336a", weed=["#2f7a5a", "#3f9a6e", "#25604a"],
        glow=("#ffd36b", 0.32), heat=["#1a2250", "#5b4a2a", "#8a6a2a", "#c9971f", "#ffd36b"],
        foot_label=("#ffd36b", "#2a2350"), foot_note="LIGHTS OUT IN THE CITY.", other="THE DAY SIDE", fish=False,
    ),
    "day": dict(
        depth=["#1b6688", "#1f7591", "#26869e", "#3399aa", "#4aaeb5", "#6cc0bd"],
        ray=5, title="#fff6dc", title_sh="#12506b", ink="#eafcff", ink_sh="#145a75", ink_d="#c6f1f0",
        dots="#5fb3c0", bubble="#c8f4f4",
        card_border="#12506b", card_fill="#fff6dc", card_top="#ffffff",
        card_title="#c45a1c", card_title_sh="#f6dfb0", card_ink="#24566a", card_ink_d="#5b8a96", glint="#ffffff",
        tile_fill="#f3e4bd", tile_border="#d9c48f", icon="#12506b", bar_empty="#eadcb4", scan="#ffffff", flash="#f39a3c",
        sand=["#f7e3aa", "#ecd08c", "#ddbd74"], grain="#c9a660", weed=["#3fae6a", "#62c97f", "#2e8a55"],
        glow=("#fff3b0", 0.25), heat=["#d8efea", "#ffe7a3", "#f6d64a", "#e8a23a", "#c45a1c"],
        foot_label=("#12506b", "#fbefc6"), foot_note="SUN'S UP ON THE ISLAND.", other="THE NIGHT SIDE", fish=True,
    ),
}

LANG_COLORS = {"Python": "#3572a5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "HTML": "#e34c26",
               "CSS": "#663399", "C": "#555555", "Luau": "#00a2ff", "Lua": "#000080", "Java": "#b07219",
               "Makefile": "#427819", "Shell": "#89e051", "C#": "#178600", "C++": "#f34b7d"}

STAR = ["...Y...", "..YYY..", "YYYoYYY", ".YooYO.", "..YYO..", ".YO.YO.", ".O...O."]
STAR_P = {"Y": "#f6d64a", "o": "#fff3b0", "O": "#c9971f"}
GLYPHS = {
    "commit": ["...#...", "...#...", "..###..", ".#...#.", "..###..", "...#...", "...#..."],
    "pr": ["##..#..", "##.###.", ".#..#..", ".#...#.", ".#...#.", "##..##.", "##..##."],
    "issue": [".#####.", "#.....#", "#..#..#", "#..#..#", "#.....#", "#..#..#", ".#####."],
    "repo": ["######.", "#....#.", "#.##.#.", "#....#.", "#.##.#.", "######.", ".#..#.."],
}
FISH = ["O..OO.", "OOOOOO", "O.OOeO", "...OO."]
SEAWEED = [[".g.", "g..", ".g.", "..g", ".g.", "g..", ".g.", ".g."], [".g.", "..g", ".g.", "g..", ".g.", "..g", ".g.", ".g."]]

STYLE = (
    "<style>"
    ".bu{animation:bu linear infinite}"
    "@keyframes bu{0%{transform:translateY(0);opacity:0}15%{opacity:.9}100%{transform:translateY(var(--r));opacity:0}}"
    ".fi{animation:fi linear infinite}@keyframes fi{to{transform:translateX(var(--d))}}"
    ".gl{animation:gl 2.4s steps(3) infinite}@keyframes gl{50%{opacity:.35}}"
    ".in{animation:in .6s steps(4) both}@keyframes in{from{transform:translateX(-24px);opacity:0}}"
    ".gr{animation:gr 1.2s steps(12) both}@keyframes gr{from{clip-path:inset(0 100% 0 0)}}"
    ".rv{animation:rv 1.8s steps(27) both}@keyframes rv{from{clip-path:inset(0 100% 0 0)}}"
    ".sc{animation:sc 8s steps(54) 1.8s infinite both}@keyframes sc{from{transform:translateX(0);opacity:.28}to{transform:translateX(var(--sc));opacity:.28}}"
    ".bo{animation:bo 2.4s steps(1) infinite}@keyframes bo{50%{transform:translateY(-4px)}}"
    ".ry{animation:ry 16s steps(64) infinite}@keyframes ry{to{transform:translateX(-256px)}}"
    ".pu{animation:pu 3s steps(1) infinite both}@keyframes pu{0%,70%{opacity:0}75%,95%{opacity:1}}"
    ".sh{animation:sh 5s steps(40) infinite}@keyframes sh{0%{transform:translateX(0)}60%,100%{transform:translateX(var(--sh))}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    "</style>"
)


def hx(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)


class Page:
    def __init__(self, cfg, data):
        self.cfg, self.data = cfg, data
        self.T = THEMES[cfg["theme"]]
        n_rows = math.ceil(len(cfg["repos"]) / 2)
        inv_rows = math.ceil(len(cfg["stack"]) / 4)
        self.heights = {"intro": 40, "heading": 16, "cards": 46, "statlang": 72, "activity": 60,
                        "inventory": 22 + inv_rows * 22, "footer": 56}
        self.order = ["intro", "heading"] + ["cards"] * n_rows + ["heading", "statlang", "activity", "inventory", "footer"]
        self.total = sum(self.heights[k] for k in self.order)
        self.out = cfg["out"]

    def gy(self, i):
        return sum(self.heights[k] for k in self.order[:i])

    def canvas(self, key, w=AW):
        return np.zeros((self.heights[key], w, 4), np.uint8)

    def sea(self, img, gy0):
        depth = self.T["depth"]
        n = len(depth) - 1
        for y in range(img.shape[0]):
            t = (gy0 + y) / (self.total - 1) * n
            i = min(int(t), n - 1)
            f = t - i
            hi_c, lo_c = hx(depth[i + 1]), hx(depth[i])
            row = np.where((f > BAYER[(gy0 + y) % 4, np.arange(img.shape[1]) % 4])[:, None], hi_c, lo_c)
            img[y, :, :3] = row
            img[y, :, 3] = 255

    def rays(self, img, gy0):
        for y in range(img.shape[0]):
            g = gy0 + y
            step = 3 if g < 12 else (2 if g < 24 else (1 if g < 34 else 0))
            if step:
                mask = ((np.arange(img.shape[1]) + g * 0.5) % 64) < 14
                img[y, mask, :3] = np.minimum(img[y, mask, :3].astype(int) + step * self.T["ray"], 255)

    def frame(self, art, x0, y0, w, h, border=None, fill=None, top=None):
        T = self.T
        put(art, x0 + 1, y0, border or T["card_border"], w - 2, 1)
        put(art, x0 + 1, y0 + h - 1, border or T["card_border"], w - 2, 1)
        put(art, x0, y0 + 1, border or T["card_border"], 1, h - 2)
        put(art, x0 + w - 1, y0 + 1, border or T["card_border"], 1, h - 2)
        put(art, x0 + 1, y0 + 1, fill or T["card_fill"], w - 2, h - 2)
        put(art, x0 + 1, y0 + 1, top or T["card_top"], w - 2, 1)

    def bubbles(self, w, h, seed, n, x_range=None):
        rnd = random.Random(seed)
        out = []
        for _ in range(n):
            x = rnd.randrange(*(x_range or (8, w - 8))) * 4
            dur = rnd.uniform(5, 9)
            rise = rnd.randrange(h // 2, h - 4) * 4
            s = rnd.choice([4, 4, 8])
            out.append(f'<rect class="bu" x="{x}" y="{h*4-4}" width="{s}" height="{s}" fill="{self.T["bubble"]}" '
                       f'style="--r:-{rise}px;animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/>')
        return "".join(out)

    def fish(self, w, y, seed, n=2):
        if not self.T["fish"]:
            return ""
        rnd = random.Random(seed)
        out = []
        for i, col in enumerate(["#f39a3c", "#fff6dc"][:n]):
            img = np.zeros((4, 6, 4), np.uint8)
            for j, row in enumerate(FISH):
                for k, ch in enumerate(row):
                    if ch in "Oe":
                        put(img, k, j, col if ch == "O" else "#12506b")
            dur = rnd.uniform(16, 24)
            out.append(f'<image class="fi" x="-40" y="{(y + i * 9) * 4}" width="24" height="16" href="{png_uri(img, 4)}" '
                       f'style="--d:{w*4+80}px;animation-duration:{dur:.0f}s;animation-delay:-{rnd.uniform(0, dur):.0f}s"/>')
        return "".join(out)

    def shine(self, x0, y0, w, h, cid, delay):
        px, py, pw, ph = (x0 + 1) * 4, (y0 + 1) * 4, (w - 2) * 4, (h - 2) * 4
        return (f'<clipPath id="{cid}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>'
                f'<g clip-path="url(#{cid})"><rect class="sh" x="{px-24}" y="{py}" width="12" height="{ph}" fill="#ffffff" '
                f'opacity=".3" style="--sh:{pw+36}px;animation-delay:{delay}s"/></g>')

    def save(self, name, w_art, h_art, layers, extra, alt):
        w_px, h_px = w_art * 4, h_art * 4
        body = "".join(
            f'<image x="0" y="0" width="{arr.shape[1]*2}" height="{arr.shape[0]*2}" href="{png_uri(arr)}"'
            + (f' class="{cls}"' if cls else "") + (f' style="{style}"' if style else "") + "/>"
            for arr, cls, style in layers
        ) + extra
        alt = alt.replace("&", "and").replace('"', "'")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px}" height="{h_px}" viewBox="0 0 {w_px} {h_px}" '
               f'role="img" aria-label="{alt}" shape-rendering="crispEdges"><title>{alt}</title>{STYLE}'
               f'<svg width="{w_px}" height="{h_px}" overflow="hidden">{body}</svg></svg>')
        open(os.path.join(self.out, name), "w", encoding="utf-8").write(svg)
        return name

    def intro(self, idx):
        T, cfg = self.T, self.cfg
        art = self.canvas("intro")
        self.sea(art, self.gy(idx))
        gy0 = self.gy(idx)
        ray = np.zeros((art.shape[0], AW + 64, 4), np.uint8)
        for y in range(ray.shape[0]):
            g = gy0 + y
            step = 3 if g < 12 else (2 if g < 24 else (1 if g < 34 else 0))
            if step:
                mask = ((np.arange(ray.shape[1]) + g * 0.5) % 64) < 14
                ray[y, mask, :3] = 255
                ray[y, mask, 3] = int(step * T["ray"] * 1.7)
        words = np.zeros_like(hi(art))
        text(words, cfg["title"], 24, 18, T["title"], 2, T["title_sh"])
        for i, s in enumerate(cfg["tagline"]):
            text(words, s, 24, 46 + i * 11, T["ink"], 1, T["ink_sh"])
        extra = self.bubbles(AW, self.heights["intro"], 1, 6) + self.fish(AW, 2, 2, 1)
        layers = [(hi(art), "", ""), (hi(ray), "ry", ""), (words, "", "")]
        return self.save("intro.svg", AW, self.heights["intro"], layers, extra,
                         f"{cfg['title'].lower()}: {' '.join(cfg['tagline']).capitalize()}")

    def heading(self, idx, label, file):
        T = self.T
        art = self.canvas("heading")
        self.sea(art, self.gy(idx))
        t = hi(art)
        x = text(t, label, 42, 10, T["title"], 2, T["title_sh"])
        for dx in range(x + 8, 2 * AW - 24, 6):
            put(t, dx, 19, T["dots"], 2, 2)
        st = np.zeros_like(t)
        sprite(st, STAR, STAR_P, 24, 10, 2)
        return self.save(file, AW, self.heights["heading"], [(t, "", ""), (st, "gl", "")], "", label.title())

    def card(self, idx, i, repo):
        T = self.T
        name, desc = repo["name"], repo["desc"]
        info = self.data["repos"].get(name, {})
        lang = (info.get("language") or "").upper()
        lc = LANG_COLORS.get(info.get("language"), "#8b949e")
        w, h = AW // 2, self.heights["cards"]
        art = self.canvas("cards", w)
        self.sea(art, self.gy(idx))
        cx0, cy0, cw, ch = (6 if i % 2 == 0 else 2), 3, w - 8, h - 6
        self.frame(art, cx0, cy0, cw, ch)
        sprite(art, STAR, STAR_P, cx0 + 5, cy0 + 5)
        t = hi(art)
        spark = np.zeros_like(t)
        sprite(spark, STAR, {"Y": "#fff3b0", "o": "#ffffff", "O": "#f6d64a"}, (cx0 + 5) * 2, (cy0 + 5) * 2, 2)
        text(t, name.upper(), (cx0 + 15) * 2, (cy0 + 5) * 2, T["card_title"], 2, T["card_title_sh"])
        for j, s in enumerate(font5.wrap(desc, (cw - 12) * 2)):
            text(t, s, (cx0 + 5) * 2, (cy0 + 17) * 2 + j * 11, T["card_ink"])
        ly = (cy0 + ch - 8) * 2
        if lang:
            put(t, (cx0 + 5) * 2, ly, lc, 7, 7)
            text(t, lang, (cx0 + 5) * 2 + 12, ly, T["card_ink_d"])
        text(t, "→", (cx0 + cw - 9) * 2, ly, T["card_ink_d"])
        rx, ry, rw, rh = cx0 * 4 + 2, cy0 * 4 + 2, cw * 4 - 4, ch * 4 - 4
        per = 2 * (rw + rh)
        chase = (f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="none" stroke="{T["glint"]}" stroke-width="4" '
                 f'stroke-dasharray="40 {per-40}" opacity=".9"><animate attributeName="stroke-dashoffset" from="0" to="-{per}" '
                 f'dur="7s" begin="-{i*1.75:.2f}s" repeatCount="indefinite"/></rect>')
        alt = f"{name}: {desc.capitalize()}" + (f" {info.get('language')}." if lang else "")
        layers = [(t, "", ""), (spark, "pu", f"animation-delay:{i*0.75:.2f}s")]
        return self.save(f"card-{name.lower()}.svg", w, h, layers, chase, alt)

    def stats_card(self, idx):
        T, d = self.T, self.data
        w, h = AW // 2, self.heights["statlang"]
        art = self.canvas("statlang", w)
        self.sea(art, self.gy(idx))
        x0, y0, cw, ch = 6, 3, w - 8, h - 6
        self.frame(art, x0, y0, cw, ch)
        base = hi(art)
        text(base, "STATS", (x0 + 5) * 2, (y0 + 5) * 2, T["card_title"])
        put(base, (x0 + 5) * 2, (y0 + 10) * 2, T["card_title"], 30, 2)
        rows = [("star", "STARS EARNED", d["stars"]), ("commit", "COMMITS · 12 MO", d["commits"]),
                ("pr", "PULL REQUESTS", d["prs"]), ("issue", "ISSUES OPENED", d["issues"]),
                ("repo", "PUBLIC REPOS", d["public_repos"])]
        layers = [(base, "", "")]
        for k, (icon, label, value) in enumerate(rows):
            lay = np.zeros_like(base)
            ry = (y0 + 15 + k * 10) * 2
            if icon == "star":
                sprite(lay, STAR, STAR_P, (x0 + 5) * 2, ry, 2)
            else:
                sprite(lay, GLYPHS[icon], {"#": T["card_title"]}, (x0 + 5) * 2, ry, 2)
            text(lay, label, (x0 + 15) * 2, ry + 4, T["card_ink"])
            v = str(value)
            text(lay, v, (x0 + cw - 5) * 2 - font5.width(v, 2), ry, T["card_title"], 2, T["card_title_sh"])
            layers.append((lay, "in", f"animation-delay:{0.2 + k * 0.15:.2f}s"))
            flash = np.zeros_like(base)
            if icon == "star":
                sprite(flash, STAR, {"Y": "#fff3b0", "o": "#ffffff", "O": "#f6d64a"}, (x0 + 5) * 2, ry, 2)
            else:
                sprite(flash, GLYPHS[icon], {"#": T["flash"]}, (x0 + 5) * 2, ry, 2)
            layers.append((flash, "pu", f"animation-delay:{1.2 + k * 0.6:.1f}s"))
        alt = ", ".join(f"{v} {l.lower().replace(' · 12 mo', ' in 12 months')}" for _, l, v in rows)
        return self.save("stats.svg", w, h, layers, self.shine(x0, y0, cw, ch, "st", 0.0), "Stats: " + alt)

    def lang_card(self, idx):
        T, d = self.T, self.data
        w, h = AW // 2, self.heights["statlang"]
        art = self.canvas("statlang", w)
        self.sea(art, self.gy(idx))
        x0, y0, cw, ch = 2, 3, w - 8, h - 6
        self.frame(art, x0, y0, cw, ch)
        base = hi(art)
        text(base, "LANGUAGES", (x0 + 5) * 2, (y0 + 5) * 2, T["card_title"])
        put(base, (x0 + 5) * 2, (y0 + 10) * 2, T["card_title"], 54, 2)
        total = sum(d["languages"].values()) or 1
        top = sorted(d["languages"].items(), key=lambda kv: -kv[1])[:6]
        layers = [(base, "", "")]
        bars = np.zeros_like(base)
        for k, (name, size) in enumerate(top):
            ry = (y0 + 16 + k * 8) * 2
            text(base, name.upper(), (x0 + 5) * 2, ry, T["card_ink"])
            pct = f"{round(size / total * 100)}%"
            text(base, pct, (x0 + cw - 5) * 2 - font5.width(pct), ry, T["card_ink_d"])
            filled = max(1, round(size / top[0][1] * 12))
            for s in range(12):
                c = LANG_COLORS.get(name, "#8b949e") if s < filled else T["bar_empty"]
                put(base if s >= filled else bars, (x0 + 40 + s * 5) * 2, ry, c, 8, 7)
        layers.append((bars, "gr", "animation-delay:.3s"))
        self._lang_extra = self.shine(x0 + 40, y0 + 15, 60, len(top) * 8, "lg", 2.5)
        alt = "Top languages: " + ", ".join(f"{n} {round(s / total * 100)}%" for n, s in top)
        return self.save("languages.svg", w, h, layers, self._lang_extra, alt)

    def activity(self, idx):
        T, days = self.T, self.data["days"]
        h = self.heights["activity"]
        art = self.canvas("activity")
        self.sea(art, self.gy(idx))
        x0, y0, cw, ch = 6, 3, AW - 12, h - 6
        self.frame(art, x0, y0, cw, ch)
        counts = [c for _, c, _ in days]
        total, active = sum(counts), sum(1 for c in counts if c)
        best = cur = 0
        for c in counts:
            cur = cur + 1 if c else 0
            best = max(best, cur)
        now = 0
        for c in reversed(counts[:-1] if counts and counts[-1] == 0 else counts):
            if not c:
                break
            now += 1
        first = np.datetime64(days[0][0]).astype("datetime64[D]").astype(int)
        weeks, col = [], [None] * int((first + 4) % 7)
        for day in days:
            col.append(day)
            if len(col) == 7:
                weeks.append(col)
                col = []
        if col:
            weeks.append(col + [None] * (7 - len(col)))
        hx0 = x0 + (cw - len(weeks) * 5 + 1) // 2
        cells = self.canvas("activity")
        for wi, wk in enumerate(weeks):
            for di, day in enumerate(wk):
                if day is not None:
                    put(cells, hx0 + wi * 5, y0 + 15 + di * 4, T["heat"][min(day[2], 4)], 4, 3)
        base = hi(art)
        text(base, "ACTIVITY · LAST 12 MONTHS", (x0 + 5) * 2, (y0 + 5) * 2, T["card_title"])
        put(base, (x0 + 5) * 2, (y0 + 10) * 2, T["card_title"], 146, 2)
        summary = f"{total} CONTRIBUTIONS · {active} ACTIVE DAYS · CURRENT STREAK {now}D · LONGEST {best}D"
        text(base, summary, (x0 + 5) * 2, (y0 + 45) * 2, T["card_ink_d"])
        scan = (f'<rect class="sc" x="{(hx0-1)*4}" y="{(y0+14)*4}" width="8" height="{29*4}" fill="{T["scan"]}" '
                f'opacity="0" style="--sc:{len(weeks)*5*4}px"/>')
        alt = f"Activity in the last 12 months: {total} contributions over {active} active days, current streak {now} days, longest {best} days."
        return self.save("activity.svg", AW, h, [(base, "", ""), (hi(cells), "rv", "animation-delay:.2s")], scan, alt)

    def inventory(self, idx):
        T, stack = self.T, self.cfg["stack"]
        h = self.heights["inventory"]
        art = self.canvas("inventory")
        self.sea(art, self.gy(idx))
        x0, y0, cw, ch = 6, 3, AW - 12, h - 6
        self.frame(art, x0, y0, cw, ch)
        base = hi(art)
        text(base, "INVENTORY", (x0 + 5) * 2, (y0 + 5) * 2, T["card_title"])
        put(base, (x0 + 5) * 2, (y0 + 10) * 2, T["card_title"], 54, 2)
        layers = [(base, "", "")]
        colw = (cw - 10) // 4
        for k, slug in enumerate(stack):
            ic = ICONS[slug]
            tx, ty = x0 + 5 + (k % 4) * colw, y0 + 15 + (k // 4) * 22
            lay = np.zeros((h, AW, 4), np.uint8)
            self.frame(lay, tx, ty, 18, 18, T["tile_border"], T["tile_fill"], T["tile_fill"])
            sprite(lay, ic["rows"], {"#": T["icon"]}, tx + 2, ty + 2)
            L = hi(lay)
            text(L, ic["label"], (tx + 22) * 2, (ty + 6) * 2, T["card_ink"])
            layers.append((L, "bo", f"animation-delay:{k * 0.2:.1f}s"))
        alt = "Tools I use: " + ", ".join(ICONS[s]["label"].title() for s in stack)
        return self.save("inventory.svg", AW, h, layers, "", alt)

    def footer(self, idx):
        T, other = self.T, self.cfg["other"]
        h = self.heights["footer"]
        art = self.canvas("footer")
        self.sea(art, self.gy(idx))
        flip = self.cfg["theme"] == "day"
        rnd = random.Random(7)
        floor = [h - 16 + int(3 * np.sin(x / 23) + 2 * np.sin(x / 9 + 1)) for x in range(AW)]
        sand = T["sand"]
        for x in range(AW):
            for y in range(floor[x], h):
                dd = y - floor[x]
                put(art, x, y, sand[0] if dd == 0 else (sand[1] if dd < 4 or BAYER[y % 4, x % 4] > 0.5 else sand[2]))
        for _ in range(40):
            x = rnd.randrange(AW)
            put(art, x, floor[x] + rnd.randrange(2, 12), T["grain"])
        sx = 152
        sy = floor[sx] - 13
        glow(art, sx + 7, sy + 7, 30, *T["glow"])
        sprite(art, STAR, STAR_P, sx, sy, 2)
        kx = 140 if flip else 174
        for i, c in enumerate(["#c9971f", "#c9971f", "#f6d64a", "#c9971f"]):
            put(art, kx + i, floor[kx] - 2, c)
        put(art, kx + 4, floor[kx] - 3, "#c9971f", 2, 3)
        weeds = []
        for wx in (18, 27, 61, 96, 205, 238, 290, 301):
            hh = rnd.randrange(10, 20)
            weeds.append((wx, floor[wx] - hh + 1, hh))
        t = hi(art)
        label = f"← {T['other']} · {other.upper()}" if flip else f"{T['other']} · {other.upper()} →"
        if flip:
            text(t, label, 24, (h - 11) * 2 - 2, T["foot_label"][0], 2, T["foot_label"][1])
            text(t, T["foot_note"], 2 * AW - 24 - font5.width(T["foot_note"]), (h - 9) * 2, T["card_ink_d"])
        else:
            text(t, T["foot_note"], 24, (h - 9) * 2, T["ink_d"])
            text(t, label, 2 * AW - 24 - font5.width(label, 2), (h - 11) * 2 - 2, T["foot_label"][0], 2, T["foot_label"][1])
        frames = []
        for f in range(2):
            layer = self.canvas("footer")
            for wx, wy, hgt in weeds:
                for j in range(hgt):
                    k = SEAWEED[(f + j) % 2][j % 8].index("g")
                    put(layer, wx + k - 1, wy + j, T["weed"][0] if j % 3 else T["weed"][1], 2, 1)
                    if j > hgt // 2:
                        put(layer, wx + k + 1, wy + j, T["weed"][2])
            frames.append(png_uri(hi(layer)))
        weed_svg = (f'<image x="0" y="0" width="{AW*4}" height="{h*4}" href="{frames[0]}"/>'
                    f'<image x="0" y="0" width="{AW*4}" height="{h*4}" href="{frames[1]}" opacity="0">'
                    f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;0.5;1" calcMode="discrete" dur="1.6s" repeatCount="indefinite"/></image>')
        extra = weed_svg + self.bubbles(AW, h - 16, 3, 5, (sx + 2, sx + 12)) + self.fish(AW, 10, 9)
        return self.save("footer.svg", AW, h, [(t, "", "")], extra,
                         f"The sea floor with a glowing starfruit. Links to {other}, {T['other'].lower()}.")

    def build(self):
        os.makedirs(self.out, exist_ok=True)
        files = {}
        files["intro"] = self.intro(0)
        files["h_projects"] = self.heading(1, "PROJECTS", "h-projects.svg")
        files["cards"] = []
        for i, repo in enumerate(self.cfg["repos"]):
            files["cards"].append((repo, self.card(2 + i // 2, i, repo)))
        j = 2 + math.ceil(len(self.cfg["repos"]) / 2)
        files["h_stats"] = self.heading(j, "STATS", "h-stats.svg")
        files["stats"] = self.stats_card(j + 1)
        files["languages"] = self.lang_card(j + 1)
        files["activity"] = self.activity(j + 2)
        files["inventory"] = self.inventory(j + 3)
        files["footer"] = self.footer(j + 4)
        return files


def put(img, x, y, c, w=1, h=1):
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, img.shape[1]), min(y + h, img.shape[0])
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1, :3] = hx(c)
        img[y0:y1, x0:x1, 3] = 255


def sprite(img, rows, pal, x, y, k=1):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in pal:
                put(img, x + i * k, y + j * k, pal[ch], k, k)


def glow(img, cx, cy, r, c, amt):
    col = hx(c).astype(float)
    for y in range(max(0, cy - r), min(img.shape[0], cy + r)):
        for x in range(max(0, cx - r), min(img.shape[1], cx + r)):
            d = ((x - cx) ** 2 + ((y - cy) * 1.4) ** 2) ** 0.5 / r
            if d < 1:
                level = int((1 - d) * 4) / 4 * amt
                img[y, x, :3] = (img[y, x, :3] * (1 - level) + col * level).astype(np.uint8)


def hi(art):
    return np.repeat(np.repeat(art, 2, 0), 2, 1)


def text(img, s, x, y, c, k=1, shadow=None):
    if shadow:
        font5.draw(lambda px, py, kk: put(img, px + kk, py + kk, shadow, kk, kk), s, x, y, k)
    return font5.draw(lambda px, py, kk: put(img, px, py, c, kk, kk), s, x, y, k)


def png_uri(arr, up=2):
    im = Image.fromarray(arr, "RGBA")
    im = im.resize((im.width * up, im.height * up), Image.NEAREST)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
