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


def lane():
    """beach, grass and a path; repeats every four stops"""
    w, h = 4 * STOP, 104
    p = Px(w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    rng = np.random.default_rng(4)
    a = 2 * math.pi * np.arange(w) / w
    shore = 9 + 1.8 * np.sin(a + 1) + 1.2 * np.sin(3 * a) + .8 * np.sin(7 * a + 2)
    mix = noise2(h, w, 13, 9, 3, wrap=8) * .6 + noise2(h, w, 4, 3, 8, wrap=26) * .4
    land = yy >= np.round(shore)[None, :]
    p.fill(land, dither(.12 + .76 * mix, ["#5aa04a", "#6fb84f", "#86c85a", "#a2d568"], 2.2))
    p.fill(land & (yy < np.round(shore)[None, :] + 4 + 1.5 * np.sin(5 * a)[None, :]), "#f2dfa2")
    p.fill(land & (yy < np.round(shore)[None, :] + 1), "#fff3cf")
    d = shore[None, :] - yy
    p.fill(~land & (d < 2.4), "#b9ecd9")
    p.fill(~land & (d >= 2.4) & (d < 5) & ((xx + yy) % 2 == 0), "#8adccb")
    c = np.array([lane_y(x) for x in range(w)])
    u = yy - c[None, :]
    p.fill(np.abs(u) < 4.8, "#c79a5e")
    p.fill(np.abs(u + .6) < 3.8, dither(.2 + .7 * noise2(h, w, 4, 3, 8, wrap=26), ["#dcb878", "#ecd09a", "#f6e0b0"], 2.4))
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
            tone = [("#3f9147", "#2c6f3c"), ("#2f7a4e", "#1f5c40")][int(rng.integers(0, 2))]
            for j, row in enumerate(["..a..", ".aab.", "aaabb", "aabbb", ".abb.", "..c.."]):
                for i, ch in enumerate(row):
                    if ch != ".":
                        dot(i - 2, j - 5, {"a": tone[0], "b": tone[1], "c": "#5a4030"}[ch])
        elif kind < .78:
            col = ["#ffffff", "#ffd25a", "#f49aa8", "#e2483d"][int(rng.integers(0, 4))]
            dot(0, 0, col); dot(1, 1, col); dot(1, 0, "#4b9340"); dot(0, 1, "#4b9340")
        else:
            dot(0, 0, "#4b9340"); dot(2, 0, "#4b9340"); dot(1, 1, "#4b9340")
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
    lane().save(ROOT / "img" / "lane.png")
    water(0).save(ROOT / "img" / "water0.png")
    water(1).save(ROOT / "img" / "water1.png")
    paper().save(ROOT / "img" / "paper.png")
    icon().save(ROOT / "img" / "icon.png", 9)
    me = WARDROBE["lasithi"]().trimmed()
    me.save(ROOT / "img" / "me.png")
    print("scenes")


if __name__ == "__main__":
    build()
