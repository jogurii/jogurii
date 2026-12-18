import math, random
import numpy as np
import font5
from render import (BAYER, GLYPHS, ICONS, LANG_COLORS, SEAWEED, STAR, STAR_P, Page, glow, hi, png_uri, put,
                    sprite, text)

MW = 200
KB, KT = 2, 3
LINE = 9
SPARK = {"Y": "#fff3b0", "o": "#ffffff", "O": "#f6d64a"}


def wrapk(s, max_px, k):
    return font5.wrap(s, max_px // k)


def weeks_of(days):
    first = np.datetime64(days[0][0]).astype("datetime64[D]").astype(int)
    weeks, col = [], [None] * int((first + 4) % 7)
    for day in days:
        col.append(day)
        if len(col) == 7:
            weeks.append(col)
            col = []
    if col:
        weeks.append(col + [None] * (7 - len(col)))
    return weeks


def streaks(counts):
    best = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    now = 0
    for c in reversed(counts[:-1] if counts and counts[-1] == 0 else counts):
        if not c:
            break
        now += 1
    return now, best


class MobilePage(Page):
    """Same sections as Page, redrawn for a phone-width README column with text twice as large."""

    def __init__(self, cfg, data):
        self.cfg, self.data = cfg, data
        from render import THEMES
        self.T = THEMES[cfg["theme"]]
        self.out = cfg["out"]
        self.tag_lines = wrapk(" ".join(cfg["tagline"]), (MW - 16) * 2, KB)
        repos = cfg["repos"]
        self.pairs = [repos[i:i + 2] for i in range(0, len(repos), 2)]
        self.card_lines = [max(len(wrapk(r["desc"], 84 * 2, KB)) for r in pair) for pair in self.pairs]
        self.langs = sorted(data["languages"].items(), key=lambda kv: -kv[1])[:4]
        self.recent = weeks_of(data["days"])[-26:]
        rdays = [d for wk in self.recent for d in wk if d]
        now, best = streaks([d[1] for d in rdays])
        self.summary = (f"{sum(d[1] for d in rdays)} CONTRIBUTIONS · {sum(1 for d in rdays if d[1])} ACTIVE DAYS · "
                        f"STREAK {now}D · LONGEST {best}D")
        self.sum_lines = wrapk(self.summary, (MW - 18) * 2, KB)
        inv = []
        for slug in cfg["stack"]:
            inv.append(wrapk(ICONS[slug]["label"], 66 * 2, KB))
        self.inv_labels = inv
        inv_rows = math.ceil(len(inv) / 2)
        stat_h, lang_h = 16 + 5 * 11 + 3, 16 + len(self.langs) * 15 + 3
        self.order, self.hs = [], []
        self.add("intro", 7 + 11 + 5 + LINE * len(self.tag_lines) + 7)
        self.add("heading", 18)
        for lines in self.card_lines:
            self.add("cards", 3 + 15 + LINE * lines + 2 + 7 + 5 + 3)
        self.add("heading", 18)
        self.add("statlang", 3 + max(stat_h, lang_h) + 3)
        self.add("activity", 3 + 16 + 35 + 4 + LINE * len(self.sum_lines) + 4 + 3)
        self.add("inventory", 3 + 16 + inv_rows * 21 + 3 + 3)
        self.add("footer", 50)
        self.total = sum(self.hs)

    def add(self, key, h):
        self.order.append(key)
        self.hs.append(h)

    def gy(self, i):
        return sum(self.hs[:i])

    def blank(self, i, w=MW):
        art = np.zeros((self.hs[i], w, 4), np.uint8)
        self.sea(art, self.gy(i))
        return art

    def intro(self, i):
        T, cfg = self.T, self.cfg
        art = self.blank(i)
        gy0, h = self.gy(i), self.hs[i]
        ray = np.zeros((h, MW + 64, 4), np.uint8)
        for y in range(h):
            g = gy0 + y
            step = 3 if g < 12 else (2 if g < 24 else (1 if g < 34 else 0))
            if step:
                mask = ((np.arange(ray.shape[1]) + g * 0.5) % 64) < 14
                ray[y, mask, :3] = 255
                ray[y, mask, 3] = int(step * T["ray"] * 1.7)
        words = np.zeros_like(hi(art))
        text(words, cfg["title"], 16, 14, T["title"], KT, T["title_sh"])
        for j, s in enumerate(self.tag_lines):
            text(words, s, 16, 46 + j * LINE * 2, T["ink"], KB, T["ink_sh"])
        extra = self.bubbles(MW, h, 1, 4) + self.fish(MW, 1, 2, 1)
        return self.save("intro.svg", MW, h, [(hi(art), "", ""), (hi(ray), "ry", ""), (words, "", "")], extra,
                         f"{cfg['title'].lower()}: {' '.join(cfg['tagline']).capitalize()}")

    def heading(self, i, label, file):
        T = self.T
        t = hi(self.blank(i))
        x = text(t, label, 36, 8, T["title"], KT, T["title_sh"])
        for dx in range(x + 8, 2 * MW - 14, 6):
            put(t, dx, 24, T["dots"], 2, 2)
        st = np.zeros_like(t)
        sprite(st, STAR, STAR_P, 14, 12, 2)
        return self.save(file, MW, self.hs[i], [(t, "", ""), (st, "gl", "")], "", label.title())

    def card(self, i, k, repo):
        T = self.T
        name, desc = repo["name"], repo["desc"]
        info = self.data["repos"].get(name, {})
        lang = (info.get("language") or "").upper()
        w, h = MW // 2, self.hs[i]
        art = self.blank(i, w)
        x0, y0, cw, ch = (4 if k % 2 == 0 else 2), 3, 94, h - 6
        self.frame(art, x0, y0, cw, ch)
        sprite(art, STAR, STAR_P, x0 + 4, y0 + 4)
        t = hi(art)
        spark = np.zeros_like(t)
        sprite(spark, STAR, SPARK, (x0 + 4) * 2, (y0 + 4) * 2, 2)
        text(t, name.upper(), (x0 + 13) * 2, (y0 + 4) * 2, T["card_title"], KB, T["card_title_sh"])
        for j, s in enumerate(wrapk(desc, 84 * 2, KB)):
            text(t, s, (x0 + 5) * 2, (y0 + 15 + j * LINE) * 2, T["card_ink"], KB)
        ly = (y0 + ch - 11) * 2
        if lang:
            put(t, (x0 + 5) * 2, ly, LANG_COLORS.get(info.get("language"), "#8b949e"), 14, 14)
            text(t, lang, (x0 + 5) * 2 + 20, ly, T["card_ink_d"], KB)
        rx, ry, rw, rh = x0 * 4 + 2, y0 * 4 + 2, cw * 4 - 4, ch * 4 - 4
        per = 2 * (rw + rh)
        chase = (f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="none" stroke="{T["glint"]}" stroke-width="4" '
                 f'stroke-dasharray="32 {per-32}" opacity=".9"><animate attributeName="stroke-dashoffset" from="0" to="-{per}" '
                 f'dur="7s" begin="-{k*1.75:.2f}s" repeatCount="indefinite"/></rect>')
        alt = f"{name}: {desc.capitalize()}" + (f" {info.get('language')}." if lang else "")
        return self.save(f"card-{name.lower()}.svg", w, h, [(t, "", ""), (spark, "pu", f"animation-delay:{k*0.75:.2f}s")], chase, alt)

    def stats_card(self, i):
        T, d = self.T, self.data
        w, h = MW // 2, self.hs[i]
        art = self.blank(i, w)
        x0, y0, cw, ch = 4, 3, 94, h - 6
        self.frame(art, x0, y0, cw, ch)
        base = hi(art)
        text(base, "STATS", (x0 + 5) * 2, (y0 + 4) * 2, T["card_title"], KB)
        put(base, (x0 + 5) * 2, (y0 + 12) * 2, T["card_title"], 58, 2)
        rows = [("star", "STARS", d["stars"]), ("commit", "COMMITS/YR", d["commits"]), ("pr", "PULL REQS", d["prs"]),
                ("issue", "ISSUES", d["issues"]), ("repo", "REPOS", d["public_repos"])]
        layers = [(base, "", "")]
        for r, (icon, label, value) in enumerate(rows):
            lay = np.zeros_like(base)
            ry = (y0 + 16 + r * 11) * 2
            pal = STAR_P if icon == "star" else {"#": T["card_title"]}
            sprite(lay, STAR if icon == "star" else GLYPHS[icon], pal, (x0 + 5) * 2, ry, 2)
            text(lay, label, (x0 + 14) * 2, ry, T["card_ink"], KB)
            v = str(value)
            text(lay, v, (x0 + cw - 5) * 2 - font5.width(v, KB), ry, T["card_title"], KB, T["card_title_sh"])
            layers.append((lay, "in", f"animation-delay:{0.2 + r * 0.15:.2f}s"))
            flash = np.zeros_like(base)
            sprite(flash, STAR if icon == "star" else GLYPHS[icon], SPARK if icon == "star" else {"#": T["flash"]},
                   (x0 + 5) * 2, ry, 2)
            layers.append((flash, "pu", f"animation-delay:{1.2 + r * 0.6:.1f}s"))
        alt = (f"Stats: {d['stars']} stars, {d['commits']} commits in 12 months, {d['prs']} pull requests, "
               f"{d['issues']} issues, {d['public_repos']} public repos")
        return self.save("stats.svg", w, h, layers, self.shine(x0, y0, cw, ch, "st", 0.0), alt)

    def lang_card(self, i):
        T, d = self.T, self.data
        w, h = MW // 2, self.hs[i]
        art = self.blank(i, w)
        x0, y0, cw, ch = 2, 3, 94, h - 6
        self.frame(art, x0, y0, cw, ch)
        base = hi(art)
        text(base, "LANGUAGES", (x0 + 5) * 2, (y0 + 4) * 2, T["card_title"], KB)
        put(base, (x0 + 5) * 2, (y0 + 12) * 2, T["card_title"], 106, 2)
        total = sum(d["languages"].values()) or 1
        bars = np.zeros_like(base)
        top = self.langs
        for r, (name, size) in enumerate(top):
            ry = (y0 + 16 + r * 15) * 2
            text(base, name.upper(), (x0 + 5) * 2, ry, T["card_ink"], KB)
            pct = f"{round(size / total * 100)}%"
            text(base, pct, (x0 + cw - 5) * 2 - font5.width(pct, KB), ry, T["card_ink_d"], KB)
            filled = max(1, round(size / top[0][1] * 12))
            for s in range(12):
                c = LANG_COLORS.get(name, "#8b949e") if s < filled else T["bar_empty"]
                put(base if s >= filled else bars, (x0 + 5 + s * 7) * 2, ry + 18, c, 12, 6)
        extra = self.shine(x0 + 4, y0 + 15, 86, len(top) * 15, "lg", 2.5)
        alt = "Top languages: " + ", ".join(f"{n} {round(s / total * 100)}%" for n, s in top)
        return self.save("languages.svg", w, h, [(base, "", ""), (bars, "gr", "animation-delay:.3s")], extra, alt)

    def activity(self, i):
        T = self.T
        h = self.hs[i]
        art = self.blank(i)
        x0, y0, cw, ch = 4, 3, MW - 8, h - 6
        self.frame(art, x0, y0, cw, ch)
        cells = np.zeros_like(art)
        hx0 = x0 + (cw - len(self.recent) * 6 + 1) // 2
        for wi, wk in enumerate(self.recent):
            for di, day in enumerate(wk):
                if day is not None:
                    put(cells, hx0 + wi * 6, y0 + 16 + di * 5, T["heat"][min(day[2], 4)], 5, 4)
        base = hi(art)
        text(base, "ACTIVITY · 6 MONTHS", (x0 + 5) * 2, (y0 + 4) * 2, T["card_title"], KB)
        put(base, (x0 + 5) * 2, (y0 + 12) * 2, T["card_title"], 226, 2)
        for j, s in enumerate(self.sum_lines):
            text(base, s, (x0 + 5) * 2, (y0 + 16 + 35 + 4 + j * LINE) * 2, T["card_ink_d"], KB)
        scan = (f'<rect class="sc" x="{(hx0-1)*4}" y="{(y0+15)*4}" width="8" height="{36*4}" fill="{T["scan"]}" '
                f'opacity="0" style="--sc:{len(self.recent)*6*4}px"/>')
        return self.save("activity.svg", MW, h, [(base, "", ""), (hi(cells), "rv", "animation-delay:.2s")], scan,
                         "Activity in the last 6 months: " + self.summary.lower())

    def inventory(self, i):
        T, stack = self.T, self.cfg["stack"]
        h = self.hs[i]
        art = self.blank(i)
        x0, y0, cw, ch = 4, 3, MW - 8, h - 6
        self.frame(art, x0, y0, cw, ch)
        base = hi(art)
        text(base, "INVENTORY", (x0 + 5) * 2, (y0 + 4) * 2, T["card_title"], KB)
        put(base, (x0 + 5) * 2, (y0 + 12) * 2, T["card_title"], 106, 2)
        layers = [(base, "", "")]
        colw = (cw - 10) // 2
        for k, slug in enumerate(stack):
            tx, ty = x0 + 5 + (k % 2) * colw, y0 + 16 + (k // 2) * 21
            lay = np.zeros((h, MW, 4), np.uint8)
            self.frame(lay, tx, ty, 16, 16, T["tile_border"], T["tile_fill"], T["tile_fill"])
            sprite(lay, ICONS[slug]["rows"], {"#": T["icon"]}, tx + 1, ty + 1)
            L = hi(lay)
            lines = self.inv_labels[k]
            top = (ty + 8) * 2 - (len(lines) * LINE * 2 - 4) // 2
            for j, s in enumerate(lines):
                text(L, s, (tx + 20) * 2, top + j * LINE * 2, T["card_ink"], KB)
            layers.append((L, "bo", f"animation-delay:{k * 0.2:.1f}s"))
        alt = "Tools I use: " + ", ".join(ICONS[s]["label"].title() for s in stack)
        return self.save("inventory.svg", MW, h, layers, "", alt)

    def footer(self, i):
        T, other = self.T, self.cfg["other"]
        h = self.hs[i]
        art = self.blank(i)
        flip = self.cfg["theme"] == "day"
        rnd = random.Random(7)
        floor = [h - 17 + int(2 * np.sin(x / 19) + 2 * np.sin(x / 8 + 1)) for x in range(MW)]
        sand = T["sand"]
        for x in range(MW):
            for y in range(floor[x], h):
                dd = y - floor[x]
                put(art, x, y, sand[0] if dd == 0 else (sand[1] if dd < 4 or BAYER[y % 4, x % 4] > 0.5 else sand[2]))
        for _ in range(26):
            x = rnd.randrange(MW)
            put(art, x, floor[x] + rnd.randrange(2, 12), T["grain"])
        sx = 93
        sy = floor[sx] - 13
        glow(art, sx + 7, sy + 7, 24, *T["glow"])
        sprite(art, STAR, STAR_P, sx, sy, 2)
        weeds = []
        for wx in (10, 18, 44, 140, 166, 186):
            hh = rnd.randrange(9, 17)
            weeds.append((wx, floor[wx] - hh + 1, hh))
        t = hi(art)
        label = f"← {T['other']} · {other.upper()}" if flip else f"{T['other']} · {other.upper()} →"
        lw = font5.width(label, KB)
        text(t, label, (2 * MW - lw) // 2, (h - 10) * 2, T["foot_label"][0], KB, T["foot_label"][1])
        frames = []
        for f in range(2):
            layer = np.zeros((h, MW, 4), np.uint8)
            for wx, wy, hgt in weeds:
                for j in range(hgt):
                    kk = SEAWEED[(f + j) % 2][j % 8].index("g")
                    put(layer, wx + kk - 1, wy + j, T["weed"][0] if j % 3 else T["weed"][1], 2, 1)
                    if j > hgt // 2:
                        put(layer, wx + kk + 1, wy + j, T["weed"][2])
            frames.append(png_uri(hi(layer)))
        weed_svg = (f'<image x="0" y="0" width="{MW*4}" height="{h*4}" href="{frames[0]}"/>'
                    f'<image x="0" y="0" width="{MW*4}" height="{h*4}" href="{frames[1]}" opacity="0">'
                    f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;0.5;1" calcMode="discrete" dur="1.6s" repeatCount="indefinite"/></image>')
        extra = weed_svg + self.bubbles(MW, h - 17, 3, 4, (sx + 2, sx + 12)) + self.fish(MW, 8, 9, 1)
        return self.save("footer.svg", MW, h, [(t, "", "")], extra,
                         f"The sea floor with a glowing starfruit. Links to {other}, {T['other'].lower()}.")

    def build(self):
        import os
        os.makedirs(self.out, exist_ok=True)
        self.intro(0)
        self.heading(1, "PROJECTS", "h-projects.svg")
        i = 2
        for pair in self.pairs:
            for k, repo in enumerate(pair):
                self.card(i, k, repo)
            i += 1
        self.heading(i, "STATS", "h-stats.svg")
        self.stats_card(i + 1)
        self.lang_card(i + 1)
        self.activity(i + 2)
        self.inventory(i + 3)
        self.footer(i + 4)
