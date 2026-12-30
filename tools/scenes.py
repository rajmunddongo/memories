"""The path under the postcards and the water behind them."""
import math
from pathlib import Path

import numpy as np

from hero import WARDROBE
from pixelkit import Px, dither, noise2

ROOT = Path(__file__).resolve().parent.parent

STOP = 26                          # art pixels between two postcards on the path


def lane_y(x):
    return 40 + 3 * math.sin(2 * math.pi * x / (4 * STOP))


LANE = {  # grass, beach, its edge, foam, path and its edge, trees, flowers, blades of grass
    "summer": (["#5aa04a", "#6fb84f", "#86c85a", "#a2d568"], "#f2dfa2", "#fff3cf", "#b9ecd9", ["#dcb878", "#ecd09a", "#f6e0b0"], "#c79a5e",
               [("#3f9147", "#2c6f3c"), ("#2f7a4e", "#1f5c40")], ["#ffffff", "#ffd25a", "#f49aa8", "#e2483d"], "#4b9340"),
    "spring": (["#63b04a", "#7cc954", "#97da62", "#b4e878"], "#f5e6b0", "#fff6d8", "#c6f2e0", ["#dcb878", "#ecd09a", "#f6e0b0"], "#c79a5e",
               [("#ffc2d6", "#ee8fb2"), ("#2f7a4e", "#1f5c40"), ("#ffffff", "#f2c4d4"), ("#58ad4a", "#3a8840")], ["#ffffff", "#ffd23a", "#f48fb4", "#e2483d", "#b98be0"], "#4f9f42"),
    "autumn": (["#93a046", "#b4b04c", "#d3bb58", "#e6cd72"], "#ecd49a", "#f9e8bd", "#bfe0d2", ["#d3ab70", "#e4c48f", "#f0d7a8"], "#b98a52",
               [("#e8812f", "#b9551f"), ("#d24a30", "#9c2f2a"), ("#f0a637", "#c97a24"), ("#2f7a4e", "#1f5c40")], ["#e8812f", "#d24a30", "#f0a637", "#c97a24"], "#8a8438"),
    "winter": (["#c3d5ea", "#d8e5f3", "#ebf3fb", "#ffffff"], "#d3dcea", "#ffffff", "#d3edf3", ["#cbb692", "#dccba8", "#ebdfc2"], "#a8b4cc",
               [("#2f7a4e", "#1f5c40"), ("#8b6f63", "#5d4a4c")], ["#ffffff", "#b4c7e0"], "#9fb4d2"),
}


def lane(season="summer"):
    """beach, grass and a path; repeats every four stops"""
    grass, beach, edge, foam, path, kerb, trees, flowers, blade = LANE[season]
    w, h = 4 * STOP, 104
    p = Px(w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    rng = np.random.default_rng(4)
    a = 2 * math.pi * np.arange(w) / w
    shore = 9 + 1.8 * np.sin(a + 1) + 1.2 * np.sin(3 * a) + .8 * np.sin(7 * a + 2)
    mix = noise2(h, w, 13, 9, 3, wrap=8) * .6 + noise2(h, w, 4, 3, 8, wrap=26) * .4
    land = yy >= np.round(shore)[None, :]
    p.fill(land, dither(.12 + .76 * mix, grass, 2.2))
    p.fill(land & (yy < np.round(shore)[None, :] + 4 + 1.5 * np.sin(5 * a)[None, :]), beach)
    p.fill(land & (yy < np.round(shore)[None, :] + 1), edge)
    d = shore[None, :] - yy
    p.fill(~land & (d < 2.4), foam)
    p.fill(~land & (d >= 2.4) & (d < 5) & ((xx + yy) % 2 == 0), "#8adccb")
    c = np.array([lane_y(x) for x in range(w)])
    u = yy - c[None, :]
    p.fill(np.abs(u) < 4.8, kerb)
    p.fill(np.abs(u + .6) < 3.8, dither(.2 + .7 * noise2(h, w, 4, 3, 8, wrap=26), path, 2.4))
    taken = []
    for _ in range(1500):
        x, y = int(rng.integers(0, w)), int(rng.integers(18, h - 1))
        if abs(y - c[x]) < 10 or 46 < y < 62 or any(min(abs(x - q), w - abs(x - q)) < 6 and abs(y - r) < 5 for q, r in taken):
            continue
        taken.append((x, y))
        if len(taken) > 34:
            break
    for x, y in sorted(taken, key=lambda t: t[1]):
        kind = rng.random()
        def dot(i, j, col):
            p.dot((x + i) % w, y + j, col)
        if kind < .42:
            tone = trees[int(rng.random() * len(trees))]
            art = ["..a..", ".aab.", "aaabb", "aabbb", ".abb.", "..c.."]
            if season == "winter":
                art = ["..a..", ".awb.", ".aab.", "awwab", "aaabb", "..c.."] if tone == trees[0] else ["a.b.a", ".abb.", "a.b.b", ".bbb.", "..b..", "..b.."]
            for j, row in enumerate(art):
                for i, ch in enumerate(row):
                    if ch != ".":
                        dot(i - 2, j - 5, {"a": tone[0], "b": tone[1], "c": "#5a4030", "w": "#ffffff"}[ch])
        elif kind < .78:
            col = flowers[int(rng.random() * len(flowers))]
            dot(0, 0, col); dot(1, 1, col); dot(1, 0, blade); dot(0, 1, blade)
        else:
            dot(0, 0, blade); dot(2, 0, blade); dot(1, 1, blade)
    return p


def trim():
    """What lies on the upper edge of the panel: snow, flowers, bunting, leaves. Four strips of 14 pixels, the edge itself is the seventh line."""
    w, h, line = 96, 14, 6
    p = Px(w, 4 * h)
    rng = np.random.default_rng(12)
    ink = "#23204a"
    loop = lambda k, o: np.sin(2 * math.pi * (np.arange(w) * k / w) + o)
    # winter: a soft blanket that hangs over the edge
    up, down = np.round(2.6 + 1.1 * loop(3, 0) + .8 * loop(7, 2)), np.round(2.4 + 1.2 * loop(5, 1) + 1.1 * loop(11, 0))
    q = Px(w + 2, h)
    for x in range(-1, w + 1):
        a, b = int(up[x % w]), int(max(1, down[x % w]))
        q.rect(x + 1, line - a, 1, a + b + 1, "#ffffff"); q.rect(x + 1, line + b, 1, 1, "#b4c7e0"); q.rect(x + 1, line - a, 1, 1, "#ffffff")
    m = q.a[..., 3] > 0
    for x in range(1, w + 1):
        y = int(m[:, x].argmax()) - 1
        q.dot(x, y, ink)
        for side in (-1, 1):
            while y + 1 < h and not m[y + 1, x + side] and m[y + 1, x]:
                y += 1
                q.dot(x + side, y, ink)
            y = int(m[:, x].argmax()) - 1
    r = Px(w, h)
    r.a = q.a[:, 1:-1].copy()
    p.paste(r, 0, 0)
    # spring: grass and flowers
    y0 = h
    for x in range(w):
        k = int(rng.integers(1, 4)) if rng.random() < .62 else 0
        p.rect(x, y0 + line - k, 1, k, ["#4f9f42", "#63b04a", "#3a8840"][x % 3])
    for i, x in enumerate(range(4, w - 3, 11)):
        x += int(rng.integers(-2, 3))
        c, t = [("#e2483d", 5), ("#ffd23a", 4), ("#f48fb4", 5), ("#ffffff", 4), ("#b98be0", 5)][i % 5]
        p.rect(x, y0 + line - t + 1, 1, t - 1, "#3a8840")
        if i % 2 == 0:
            p.rows(x - 1, y0 + line - t - 1, ["c.c", "ccc", ".c."], {"c": c})
        else:
            p.rows(x - 1, y0 + line - t - 1, [".c.", "cyc", ".c."], {"c": c, "y": "#f2a53a" if c != "#ffd23a" else "#c9862a"})
    # summer: bunting
    y0 = 2 * h
    for i, x in enumerate(range(0, w, 8)):
        c, d = [("#e2483d", "#a92f3f"), ("#ffd25a", "#d99a2e"), ("#3d8bd4", "#2a5c9e"), ("#4fa64a", "#2f7a45")][i % 4]
        for j in range(4):
            p.rect(x + 1 + j, y0 + line + 1 + j, 6 - 2 * j, 1, c)
            if 6 - 2 * j > 1:
                p.rect(x + 6 - j, y0 + line + 1 + j, 1, 1, d)
    # autumn: leaves that came down on it
    y0 = 3 * h
    leaf = [([".oo.", "oooo", ".oo.", "..s."], 4), (["o.o.", "oooo", ".oo.", ".s.."], 4), (["..oo", "oooo", "ooo.", "s..."], 4)]
    x = 1
    while x < w - 5:
        c = ["#e8812f", "#d24a30", "#f0a637", "#e9c23f", "#b9551f"][int(rng.integers(0, 5))]
        t, k = leaf[int(rng.integers(0, 3))]
        b = Px(w, h).rows(x + 1, line - 3 + int(rng.integers(0, 3)), t, {"o": c, "s": "#8a5a3a"}).outline(ink)
        p.paste(b, 0, y0)
        x += int(rng.integers(5, 14))
    return p


def falling(season):
    """What comes down behind the postcards and in front of the house; repeats in both directions."""
    p = Px(96, 96)
    rng = np.random.default_rng(21)
    for i in range({"winter": 22, "spring": 7, "autumn": 8}[season]):
        x, y, k = int(rng.integers(0, 92)), int(rng.integers(0, 92)), rng.random()
        if season == "winter":
            n = 1 if k < .45 else 2
            p.rect(x + 1, y + 1, n, n, "#8fa9d0"); p.rect(x, y, n, n, "#ffffff")
        else:
            c = {"spring": ["#ffffff", "#ffc2d6", "#ff9dbf"], "autumn": ["#e8562f", "#f7b733", "#c23a2a", "#ffd24a"]}[season][i % (3 if season == "spring" else 4)]
            p.rect(x, y, 2 if k < .5 else 1, 1 if k < .5 else 2, c)
            if season == "autumn":
                p.dot(x + 1, y + 1, c)
    return p


def water(f):
    p = Px(104, 104)
    rng = np.random.default_rng(5)
    for gy in range(0, 104, 13):
        for gx in range(0, 104, 13):
            x, y, on = gx + int(rng.integers(0, 9)), gy + int(rng.integers(0, 10)), rng.random() < .5
            if on == bool(f):
                for i, o in enumerate((1, 0, 0, 1)):
                    p.dot(x + i, y + o, "#5fb4c6")
    return p


def paper():
    """the faint wavy print on passport pages; repeats in both directions"""
    p = Px(48, 48, "#fbf1d8")
    for k in range(0, 48, 6):
        for x in range(48):
            y = k + 2.2 * math.sin(2 * math.pi * x / 24 + k * .52)
            p.dot(x, round(y) % 48, "#f0e2c2" if k % 12 else "#e3e3d2")
            if k % 12 == 0 and x % 4 == 0:
                p.dot(x, round(y + 3) % 48, "#f3dccb")
    return p


def icon():
    """a postcard on the sea, for the browser tab and the home screen"""
    from sprites import badge
    p = Px(20, 20, "#1c5f86")
    for x, y in [(2, 3), (14, 2), (4, 16), (13, 17)]:
        p.dot(x, y + 1, "#5fb4c6"); p.rect(x + 1, y, 2, 1, "#5fb4c6"); p.dot(x + 3, y + 1, "#5fb4c6")
    return p.paste(badge(), 4, 6)


def build():
    for season in LANE:
        lane(season).save(ROOT / "img" / f"lane-{season}.png")
    for season in ("winter", "spring", "autumn"):
        falling(season).save(ROOT / "img" / f"fall-{season}.png")
    trim().save(ROOT / "img" / "trim.png")
    water(0).save(ROOT / "img" / "water0.png")
    water(1).save(ROOT / "img" / "water1.png")
    paper().save(ROOT / "img" / "paper.png")
    icon().save(ROOT / "img" / "icon.png", 9)
    me = WARDROBE["lasithi"]().trimmed()
    me.save(ROOT / "img" / "me.png")
    print("scenes")


if __name__ == "__main__":
    build()
