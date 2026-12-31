"""Draws every small picture on the map and packs them into img/sprites.png + js/sprites.js."""
import json
import math
from pathlib import Path

import numpy as np

import night
import seasons
from pixelkit import Px, B4, dither, noise2, rgb

ROOT = Path(__file__).resolve().parent.parent
INK = "#23204a"
C = dict(K=INK, W="#ffffff", w="#dfe3f0", g="#a9b0ca", G="#6e7699", R="#e2483d", r="#a92f3f", O="#f28a3c", Y="#ffd25a", y="#fff0b3", B="#3d8bd4", b="#2a5c9e",
         C="#74d3e0", N="#7c4b35", n="#b9774a", T="#e9c08a", t="#fff3d6", E="#4fa64a", e="#2f7a45", L="#9bd45e", P="#f49aa8", V="#8b6fc0", S="#f0d99a",
         H="#4a2c2a", F="#f3b98d", f="#d98f6a", D="#3a3560", M="#c9ccd8", o="#c96a2e", q="#5a4030", k="#2b2836")


def art(rows, outline=True):
    w = max(map(len, rows))
    p = Px(w + 2, len(rows) + 2).rows(1, 1, rows, C)
    return p.outline(INK) if outline else p


# ---------------------------------------------------------------- places with a postcard
def crete():
    p = Px(26, 24)
    p.poly([(1, 22), (3, 17), (9, 15), (18, 15), (23, 18), (25, 22)], "#c9a066")
    p.poly([(1, 22), (3, 18), (8, 17), (9, 22)], "#dcb878")
    p.rect(1, 21, 24, 2, "#3d8bd4"); p.rect(4, 21, 5, 1, "#74d3e0"); p.rect(15, 22, 6, 1, "#74d3e0")
    p.rect(6, 10, 12, 8, "#ffffff"); p.rect(14, 10, 4, 8, "#d5dcef"); p.rect(5, 9, 14, 1, "#eef1fa")
    p.ellipse(11.5, 8.5, 4.4, 4.6, "#2f7fd0"); p.ellipse(10.4, 7, 1.5, 1.7, "#6db4ee"); p.rect(6, 9, 12, 1, "#eef1fa"); p.rect(14, 6, 2, 3, "#235fa6")
    p.rect(11, 1, 1, 3, "#ffd25a"); p.rect(10, 2, 3, 1, "#ffd25a")
    p.rect(19, 7, 4, 11, "#ffffff"); p.rect(22, 7, 1, 11, "#d5dcef"); p.rect(20, 9, 2, 3, "#2a5c9e"); p.rect(20, 10, 2, 1, "#ffd25a"); p.rect(19, 6, 4, 1, "#d5dcef")
    p.rect(9, 14, 3, 4, "#2f7fd0"); p.rect(14, 12, 2, 2, "#2f7fd0"); p.rect(7, 12, 1, 2, "#2f7fd0")
    p.dot(4, 17, "#f0588c"); p.dot(3, 18, "#f0588c"); p.dot(5, 18, "#d13b72"); p.dot(4, 19, "#4fa64a")
    return p.outline(INK)


def amsterdam():
    p = Px(27, 25)
    for i, (a, b, top) in enumerate([("#a8452f", "#7d2f27", "step"), ("#e8d7b0", "#c2a878", "bell"), ("#4a5f7e", "#354662", "neck")]):
        x = 1 + i * 8
        p.rect(x, 8, 8, 13, a); p.rect(x + 7, 8, 1, 13, b)
        if top == "step":
            for r in range(4):
                p.rect(x + 3 - r, 4 + r, 2 + 2 * r, 1, a)
        elif top == "bell":
            p.rect(x + 2, 4, 4, 2, a); p.rect(x + 1, 6, 6, 2, a); p.rect(x + 3, 3, 2, 1, "#ffffff")
        else:
            p.rect(x + 2, 3, 4, 5, a); p.rect(x + 1, 7, 6, 1, "#ffffff"); p.rect(x + 3, 2, 2, 1, "#ffffff")
        for wy in (9, 13, 17):
            for wx in (1, 4):
                if wy == 17 and wx == 4:
                    p.rect(x + wx, 17, 2, 4, ["#2f7a45", "#7a2f3a", "#e2483d"][i])
                else:
                    p.rect(x + wx, wy, 2, 2, "#ffe9a8" if (wx + wy + i) % 3 else "#bfe3f0")
        p.rect(x, 20, 8, 1, "#ffffff" if i == 1 else b)
    p.rect(0, 21, 27, 3, "#3d8bd4"); p.rect(3, 22, 6, 1, "#74d3e0"); p.rect(15, 23, 7, 1, "#74d3e0"); p.rect(19, 21, 4, 1, "#a8d8f0")
    return p.outline(INK)


def paris():
    p = Px(26, 27)
    p.rect(12, 1, 2, 3, "#ffd25a"); p.rect(11, 4, 4, 3, "#e9e2d2")
    p.ellipse(12.5, 11.5, 5.6, 5.2, "#7f97b8"); p.ellipse(11, 9.8, 2.2, 2.6, "#a9bdd6"); p.rect(16, 8, 2, 4, "#5f769a"); p.rect(6, 12, 14, 6, "#00000000"[:7])
    p.a[12:18, 6:20, 3] = 0
    p.rect(7, 12, 12, 1, "#f3ead6"); p.rect(8, 13, 10, 4, "#d8cbb0")
    for x in range(8, 18, 2):
        p.rect(x, 13, 1, 4, "#fff8e6")
    p.rect(7, 17, 12, 1, "#f3ead6")
    p.poly([(4, 21), (12.5, 17), (21, 21)], "#efe4cb"); p.rect(3, 21, 20, 1, "#fff8e6"); p.rect(3, 22, 20, 3, "#cbbb9c")
    for x in range(4, 23, 3):
        p.rect(x, 22, 1, 3, "#fff8e6")
    p.rect(12, 22, 2, 3, "#6b4a3a"); p.rect(2, 25, 22, 1, "#a99a80")
    return p.outline(INK)


def prague():
    p = Px(32, 24)
    p.rect(2, 13, 29, 4, "#c9a876"); p.rect(2, 13, 29, 1, "#ecd3a4"); p.rect(2, 17, 29, 1, "#9b7b52")
    for x in (4, 12, 20, 28):
        p.rect(x - 2, 17, 4, 5, "#b8955f"); p.rect(x + 1, 17, 1, 5, "#8f7048")
    for x in (8, 16, 24):
        p.rect(x - 1, 17, 1, 1, "#b8955f"); p.rect(x + 2, 17, 1, 1, "#b8955f")
    p.rect(1, 21, 30, 2, "#3d8bd4"); p.rect(5, 22, 6, 1, "#74d3e0"); p.rect(18, 21, 7, 1, "#74d3e0")
    p.rect(9, 6, 8, 8, "#8a7a68"); p.rect(15, 6, 2, 8, "#6b5d4f"); p.poly([(8, 6), (13, 0), (17, 6)], "#4a5270"); p.rect(8, 3, 1, 3, "#4a5270"); p.rect(17, 3, 1, 3, "#4a5270"); p.dot(12, 0, "#ffd25a")
    p.rect(11, 9, 3, 5, "#2f2838"); p.rect(10, 7, 1, 1, "#ffe08a"); p.rect(14, 7, 1, 1, "#ffe08a")
    for x in (4, 21, 26):
        p.rect(x, 10, 1, 3, "#5c5148"); p.dot(x, 9, "#5c5148")
    return p.outline(INK)


def vasa():
    p = Px(32, 28)
    for x, top in ((9, 3), (17, 1), (24, 5)):
        p.rect(x, top, 1, 18 - top + 1, "#6b4530")
    for x, y, w, h in ((5, 5, 8, 5), (5, 11, 9, 5), (13, 3, 9, 5), (12, 9, 11, 6), (21, 7, 7, 4), (21, 12, 7, 4)):
        p.rect(x, y, w, h, "#fff3d6"); p.rect(x, y + h - 1, w, 1, "#e3cb9c"); p.rect(x + w - 2, y, 2, h, "#ecd9b2")
    p.poly([(2, 18), (30, 16), (30, 22), (26, 25), (6, 25), (3, 22)], "#8a5233"); p.poly([(3, 22), (30, 21), (26, 25), (6, 25)], "#643a28")
    p.rect(3, 19, 27, 1, "#d9a24a"); p.poly([(26, 13), (31, 12), (31, 21), (26, 21)], "#d9a24a"); p.rect(27, 15, 3, 1, "#ffe08a"); p.rect(27, 17, 3, 1, "#7a4a2a"); p.rect(27, 19, 3, 1, "#ffe08a")
    for x in (7, 11, 15, 19, 23):
        p.rect(x, 21, 2, 1, "#2b1c22")
    p.line(2, 18, -2, 15, "#6b4530"); p.rect(0, 16, 3, 1, "#6b4530")
    for x, y in ((10, 3), (18, 1), (25, 5)):
        p.rect(x, y, 3, 1, "#2f6fb8"); p.dot(x + 1, y, "#ffd25a")
    p.outline(INK)
    for x, w in ((0, 8), (11, 9), (23, 8)):
        p.rect(x, 26, w, 1, "#a5e0ee")
    return p


def tenerife():
    p = Px(29, 25)
    p.poly([(4, 21), (15, 5), (18, 5), (28, 21)], "#8a5a4a"); p.poly([(16, 5), (18, 5), (28, 21), (18, 21)], "#64404a"); p.poly([(12, 10), (15, 5), (18, 5), (20, 9), (17, 8), (16, 11), (14, 9)], "#ffffff"); p.rect(17, 5, 2, 4, "#c9d6ee")
    p.rect(2, 20, 26, 3, "#4fa64a"); p.rect(2, 22, 26, 1, "#2f7a45"); p.rect(1, 23, 27, 1, "#3a3038")
    for i, y in enumerate(range(20, 9, -1)):
        x = 6 + (1 if i > 3 else 0) + (1 if i > 7 else 0)
        p.rect(x, y, 2, 1, "#8a5a3a" if y % 2 else "#a8734a")
    for pts in [[(8, 9), (5, 7), (2, 8), (1, 11)], [(8, 9), (6, 5), (3, 4)], [(9, 9), (9, 5), (11, 2)], [(9, 9), (12, 7), (15, 8), (16, 11)], [(9, 9), (12, 5), (14, 5)], [(8, 10), (5, 11), (4, 14)], [(9, 10), (12, 11), (13, 14)]]:
        for a, b in zip(pts, pts[1:]):
            p.line(*a, *b, "#3fa04e"); p.line(a[0], a[1] + 1, b[0], b[1] + 1, "#256b3c")
    p.dot(24, 19, "#e2483d"); p.dot(22, 20, "#e2483d"); p.dot(26, 20, "#ff8fb0")
    return p.outline(INK)


def london():
    p = Px(30, 29)
    p.rect(3, 8, 7, 18, "#d9b36c"); p.rect(8, 8, 2, 18, "#b58c4a"); p.rect(2, 7, 9, 1, "#f2d79a"); p.rect(3, 10, 7, 6, "#f4e3b8"); p.ellipse(6, 12.5, 2.4, 2.4, "#ffffff"); p.rect(6, 11, 1, 2, INK); p.rect(6, 12, 2, 1, INK)
    p.poly([(2, 7), (6, 1), (10, 7)], "#4a5a78"); p.rect(6, 0, 1, 2, "#ffd25a")
    for y in (18, 21, 24):
        p.rect(4, y, 1, 2, "#8f6c38"); p.rect(6, y, 1, 2, "#8f6c38")
    p.rect(12, 13, 17, 13, "#d8322f"); p.rect(27, 14, 2, 12, "#a92330"); p.rect(12, 13, 17, 1, "#ff6a58"); p.rect(12, 19, 17, 1, "#fff3d6")
    for x in (13, 17, 21, 25):
        p.rect(x, 15, 3, 3, "#cdeaf4"); p.rect(x, 15, 1, 1, "#ffffff")
    p.rect(13, 21, 4, 4, "#cdeaf4"); p.rect(18, 21, 3, 2, "#cdeaf4"); p.rect(22, 21, 3, 2, "#cdeaf4"); p.rect(26, 20, 2, 6, "#7a1f2a")
    p.rect(14, 25, 4, 3, "#2b2836"); p.rect(23, 25, 4, 3, "#2b2836"); p.rect(15, 26, 2, 1, "#a9b0ca"); p.rect(24, 26, 2, 1, "#a9b0ca"); p.dot(12, 24, "#ffe08a")
    return p.outline(INK)


def neuschwanstein():
    p = Px(31, 30)
    p.poly([(1, 28), (4, 20), (12, 18), (22, 17), (28, 21), (30, 28)], "#7d8096"); p.poly([(1, 28), (4, 20), (10, 19), (14, 24), (8, 28)], "#f4f8ff"); p.poly([(18, 28), (22, 21), (28, 21), (30, 28)], "#5f6280"); p.rect(13, 25, 8, 3, "#e4ecfa")
    W, S, R1, R2 = "#fffdf6", "#cfd6ea", "#4e74a8", "#35537f"
    p.rect(8, 12, 14, 9, W); p.rect(18, 12, 4, 9, S); p.poly([(7, 12), (10, 8), (19, 8), (22, 12)], R1); p.poly([(15, 8), (19, 8), (22, 12), (17, 12)], R2)
    p.rect(4, 9, 5, 13, W); p.rect(7, 9, 2, 13, S); p.poly([(3, 9), (6, 2), (9, 9)], R1); p.rect(7, 6, 2, 3, R2)
    p.rect(21, 6, 4, 16, W); p.rect(23, 6, 2, 16, S); p.poly([(20, 6), (22.5, -1), (25, 6)], R1); p.rect(23, 3, 2, 3, R2)
    p.rect(12, 5, 3, 5, W); p.rect(14, 5, 1, 5, S); p.poly([(11, 5), (13, 1), (15, 5)], R1)
    for x, y in ((5, 12), (5, 16), (10, 15), (13, 15), (16, 15), (22, 9), (22, 13), (22, 17), (10, 18), (16, 18)):
        p.rect(x, y, 1, 2, "#e8a84c" if (x + y) % 3 else "#4a5a86")
    p.rect(13, 18, 2, 3, "#8a4a3a")
    for x, y in ((2, 23), (27, 22), (25, 25)):
        p.rows(x - 2, y - 3, ["..w..", ".wE.", ".EEe.", "wEEee", "..q.."], C)
    return p.outline(INK)


def caleche():
    """a horse carriage"""
    p = Px(39, 23)
    p.rows(1, 1, [
        "..tttttttttt.........................",
        ".tTTtTTtTTtTt........................",
        "tTTTTTTTTTTTTt.......................",
        "t.t.t.t.t.t.t........................",
        "..q....TT...q.................gg.....",
        "..q...TTTT..q................gMgg....",
        ".rR....FF...q...............kgMgkg...",
        ".rRR..OOO..RRRRPP..........kkgg.ggg..",
        ".rRRR.OOO.RRRRRPP..ggMMMMggkgMg......",
        ".rRRRRFFRRRRRRRW..kgMMMMgggggMg......",
        ".rrRRRRRRRRRRRRW.kkgggggggqqggR......",
        "..rrRRRRRRRRRRR.qqqqqqqqqqqqqgR......",
        "..WWWrRRRRRrWWW..k.gGGGGGGGGgg.......",
        ".WkkkWRRRRrWkkkW.k.gg.gG...gg.G......",
        ".k.W.kWWWWWk.W.k...g...G...g...G.....",
        ".kWYWk.....kWYWk...g...G...g...G.....",
        ".k.W.k.....k.W.k...g...G...g...G.....",
        "..kkk.......kkk....K...K...K...K.....",
    ], dict(C, M="#c6cbd9", g="#a0a7bb", G="#747b94"))
    return p.outline(INK).trimmed()


def crayfish():
    """a plate of crayfish"""
    p = Px(27, 22)
    p.ellipse(13, 14, 12, 6.4, "#ffffff"); p.ellipse(13, 15, 12, 6.0, "#d5dcef"); p.ellipse(13, 13.4, 12, 6.0, "#ffffff"); p.ellipse(13, 13.6, 8.4, 3.8, "#e6eaf5")
    q = Px(27, 22).rows(5, 1, [
        ".R...........R..",
        "R.R.........R.R.",
        "RoR.........RoR.",
        ".RoR.......RoR..",
        "..RR..k.k..RR...",
        "...RRoRRRoRR....",
        "..r..RoRRR..r...",
        "...rrRoRRRrr....",
        "..r..RoRRR..r...",
        ".r.rrRRRRRrr.r..",
        "......RoRr......",
        "......RRRr......",
        "......RoRr......",
        ".....RRRRRr.....",
        "....RRR.RRRr....",
    ], dict(R="#e2352f", r="#a92330", o="#ff8a6b", k="#7a1418"))
    p.paste(q, 0, 0)
    p.dot(21, 15, "#4fa64a"); p.dot(22, 14, "#4fa64a"); p.dot(20, 16, "#2f7a45"); p.dot(4, 14, "#4fa64a"); p.dot(5, 15, "#2f7a45")
    return p.outline(INK)


def portofino():
    """painted houses around a small harbour"""
    p = Px(33, 26)
    p.poly([(1, 18), (4, 10), (10, 6), (18, 4), (26, 7), (31, 13), (31, 18)], "#3f8a45"); p.poly([(1, 18), (4, 10), (10, 6), (14, 8), (8, 18)], "#5aa04a")
    for x, y in [(6, 10), (22, 7), (27, 11)]:
        p.rect(x, y, 2, 2, "#2f7a45"); p.dot(x, y - 1, "#7fc24f")
    p.rect(13, 2, 3, 8, "#f4ead2"); p.rect(15, 2, 1, 8, "#cdbb94"); p.rect(14, 0, 1, 2, "#e0693f"); p.dot(14, 4, "#5a4a5a")
    for i, (x, w, top, c, d) in enumerate([(2, 5, 12, "#e2583d", "#ab3a30"), (7, 5, 10, "#f7c95a", "#cf9a35"), (12, 5, 12, "#f6b7a6", "#cf8478"), (17, 5, 9, "#f08a3c", "#b9602b"), (22, 5, 11, "#fbe6b0", "#d3b57c"), (27, 4, 13, "#d84a4f", "#9c2f3c")]):
        p.rect(x, top, w, 21 - top, c); p.rect(x + w - 1, top, 1, 21 - top, d); p.rect(x, top, w, 1, "#fff3d6")
        for y in range(top + 2, 18, 3):
            p.rect(x + 1, y, 1, 2, "#2f5a6a"); p.rect(x + 3, y, 1, 2, "#2f5a6a") if w > 4 else None
        p.rect(x + 1, 19, 2, 2, "#5a3a3a")
    p.rect(1, 21, 31, 4, "#3d8bd4"); p.rect(4, 23, 5, 1, "#74d3e0"); p.rect(24, 22, 6, 1, "#74d3e0")
    p.rect(12, 22, 9, 2, "#ffffff"); p.rect(13, 21, 5, 1, "#dfe3f0"); p.rect(14, 24, 6, 1, "#2a5c9e"); p.rect(19, 18, 1, 4, "#5a4030"); p.poly([(20, 18), (23, 21), (20, 21)], "#ffffff")
    return p.outline(INK)


def ibiza():
    """a red cliff, pines, a white house and a cove"""
    p = Px(30, 24)
    p.poly([(1, 20), (2, 11), (6, 8), (14, 9), (19, 12), (23, 17), (28, 20)], "#c9764a"); p.poly([(1, 20), (2, 11), (6, 8), (8, 13), (6, 20)], "#e6a070"); p.poly([(14, 9), (19, 12), (23, 17), (28, 20), (17, 20)], "#a3563a")
    p.rect(2, 8, 13, 3, "#5aa04a"); p.rect(2, 8, 13, 1, "#8cc95a"); p.rect(14, 10, 3, 1, "#5aa04a")
    p.rect(6, 3, 8, 6, "#ffffff"); p.rect(12, 3, 2, 6, "#d5dcef"); p.rect(5, 5, 3, 4, "#ffffff"); p.rect(8, 6, 2, 3, "#3d8bd4"); p.dot(11, 5, "#2a5c9e"); p.rect(9, 1, 2, 2, "#ffffff"); p.dot(10, 2, "#2a5c9e")
    p.rect(17, 5, 1, 6, "#6b4530"); p.ellipse(17, 4, 3.6, 2.2, "#2f7a45"); p.rect(15, 2, 4, 1, "#5aa04a"); p.rect(2, 4, 1, 4, "#6b4530"); p.ellipse(2.4, 3.4, 2, 1.8, "#3f8a45")
    p.rect(0, 20, 30, 3, "#3dbccf"); p.rect(3, 21, 6, 1, "#a5ecec"); p.rect(19, 20, 7, 1, "#a5ecec"); p.rect(8, 19, 9, 2, "#f6dfa6")
    p.rect(11, 16, 1, 4, "#ffffff"); p.rect(9, 15, 5, 1, "#e2483d"); p.rect(10, 14, 3, 1, "#ff8a6b")
    p.rect(20, 20, 6, 1, "#ffffff"); p.rect(22, 14, 1, 6, "#5a4030"); p.poly([(23, 14), (26, 18), (23, 18)], "#ffffff")
    return p.outline(INK)


def mosque():
    """white domes, gold tips, a long pool"""
    p = Px(37, 30)
    W, S, D, Y = "#ffffff", "#dfe3f0", "#b4bcd6", "#ffd25a"
    for x in (2, 32):
        p.rect(x, 7, 3, 17, W); p.rect(x + 2, 7, 1, 17, D); p.rect(x, 12, 3, 1, S); p.rect(x - 1, 11, 5, 1, W); p.rect(x, 17, 3, 1, D); p.rect(x + 1, 3, 1, 4, S); p.rect(x + 1, 1, 1, 2, Y)
    for cx, foot, r in [(9, 16, 3.6), (27, 16, 3.6), (18, 13, 6.2)]:
        for j in range(int(r * 1.3) + 1):
            f = j / (r * 1.3)
            hw = r * math.sqrt(max(0, 1 - max(0, f - .15) ** 2 / .74))
            for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
                p.dot(x, foot - j, D if x > cx + hw * .55 else (S if x > cx + hw * .1 else W))
        t = foot - int(r * 1.3)
        p.rect(cx, t - 3, 1, 3, Y); p.dot(cx, t - 4, "#fff0b3")
    p.rect(5, 16, 27, 8, W); p.rect(5, 16, 27, 1, S); p.rect(28, 17, 4, 7, S); p.rect(12, 13, 13, 4, W); p.rect(12, 14, 13, 1, D)
    for x in (7, 11, 22, 26):
        p.rect(x, 19, 3, 5, "#6f7fb0"); p.rect(x + 1, 18, 1, 1, "#6f7fb0"); p.rect(x - 1, 19, 1, 2, Y)
    p.rect(16, 18, 5, 6, "#5a6aa0"); p.rect(17, 17, 3, 1, "#5a6aa0"); p.rect(15, 18, 1, 2, Y); p.rect(21, 18, 1, 2, Y)
    p.rect(1, 24, 35, 4, "#2f6fb8"); p.rect(1, 24, 35, 1, "#eef1fa"); p.rect(8, 26, 3, 1, "#a8d8f0"); p.rect(17, 26, 3, 1, "#ffffff"); p.rect(26, 27, 5, 1, "#74d3e0"); p.rect(13, 27, 2, 1, "#74d3e0")
    return p.outline(INK)


def hohewand():
    """a limestone wall with pines on top and somebody on the rope"""
    p = Px(31, 30)
    p.poly([(2, 27), (3, 15), (6, 9), (10, 7), (15, 8), (20, 6), (25, 9), (28, 16), (29, 27)], "#a9afc4")
    p.poly([(2, 27), (3, 15), (6, 9), (10, 7), (11, 15), (8, 27)], "#dfe3f0"); p.poly([(20, 6), (25, 9), (28, 16), (29, 27), (21, 27), (22, 16)], "#7f87a5"); p.poly([(13, 27), (14, 17), (16, 12), (18, 18), (18, 27)], "#c9cee0")
    for a, b in [((11, 9), (12, 16)), ((16, 9), (15, 15)), ((19, 19), (20, 26)), ((6, 14), (7, 21)), ((24, 13), (25, 21))]:
        p.line(*a, *b, "#6e7699")
    for x, y, h in [(6, 9, 6), (11, 8, 8), (17, 8, 6), (22, 8, 9), (26, 11, 6)]:
        for j in range(h):
            w = 0 if j == 0 else 1 + (j - 1) // 3 if j % 3 else 1 + j // 3
            p.rect(x - w, y - h + j, 2 * w + 1, 1, "#3f9147" if j % 3 else "#2f7a4e"); p.dot(x - w, y - h + j, "#7fc24f")
        p.dot(x, y, "#6b4530")
    p.rect(0, 26, 31, 3, "#4fa64a"); p.rect(0, 26, 31, 1, "#8cc95a"); p.rect(3, 27, 3, 1, "#2f7a45"); p.rect(22, 27, 4, 1, "#2f7a45")
    p.line(16, 9, 17, 25, "#3a3560")                              # rope, helmet, climber
    p.rect(14, 15, 3, 2, "#e8f02c"); p.dot(14, 15, "#fbff8a"); p.rect(14, 17, 3, 1, "#f3b98d"); p.rect(13, 18, 4, 3, "#3d6fd0"); p.dot(17, 17, "#f3b98d"); p.dot(17, 16, "#f3b98d"); p.rect(13, 21, 2, 1, "#2b2836"); p.rect(16, 21, 2, 1, "#2b2836"); p.dot(12, 22, "#f3b98d"); p.dot(17, 22, "#f3b98d"); p.dot(12, 23, "#2b2836"); p.dot(18, 23, "#2b2836")
    return p.outline(INK)


def peak():
    """a small limestone peak for the map: snow on top, a fir, somebody in a yellow helmet"""
    p = Px(19, 18)
    p.poly([(2, 15), (5, 8), (8, 3), (9, 2), (12, 6), (14, 10), (16, 15)], "#a9afc4"); p.poly([(2, 15), (5, 8), (8, 3), (9, 2), (9, 8), (7, 15)], "#dfe3f0"); p.poly([(12, 6), (14, 10), (16, 15), (12, 15), (11, 10)], "#7f87a5")
    p.poly([(6, 6), (8, 3), (9, 2), (11, 5), (9, 5), (8, 7)], "#ffffff"); p.line(10, 8, 11, 12, "#6e7699"); p.dot(5, 11, "#b9bfd4"); p.dot(4, 13, "#b9bfd4")
    p.rect(8, 9, 2, 1, "#f2f53c"); p.rect(8, 10, 2, 2, "#3d6fd0"); p.dot(8, 12, "#2b2836"); p.dot(9, 13, "#2b2836"); p.dot(10, 9, "#f3b98d")      # the climber
    p.rows(13, 9, ["..l..", ".lg..", ".lgg.", "..g..", ".lgg.", "llggd", "..b.."], dict(l="#7fc24f", g="#3f9147", d="#2f7a4e", b="#6b4530"))
    p.rows(1, 11, [".l.", ".g.", "lgg", "lgd"], dict(l="#7fc24f", g="#3f9147", d="#2f7a4e"))
    p.rect(1, 15, 17, 2, "#4fa64a"); p.rect(1, 15, 17, 1, "#8cc95a")
    return p.outline(INK)


def basalt():
    """the black beach at Reynisfjara: a cliff of basalt pillars, a cave, a needle in the sea"""
    p = Px(33, 27)
    p.poly([(1, 22), (1, 6), (5, 3), (10, 2), (15, 4), (18, 9), (21, 15), (23, 22)], "#7a6d59")
    for x in range(1, 23):                                          # pillars, lit and dark in turn
        top = [6, 6, 5, 4, 3, 3, 3, 3, 3, 3, 4, 5, 5, 6, 8, 9, 10, 12, 14, 16, 17, 19][x - 1]
        c = ["#c0b190", "#9c8d72", "#5b5042"][x % 3]
        p.rect(x, top, 1, 22 - top, c)
        if x % 4 == 1:
            p.dot(x, top + 6 + x % 5, "#40372e")
    p.poly([(1, 7), (5, 3), (10, 1), (15, 3), (17, 7), (11, 5), (5, 6)], "#dfbd74"); p.poly([(1, 7), (5, 3), (10, 1), (10, 3), (4, 6)], "#f1d998"); p.rect(4, 12, 4, 1, "#dfbd74"); p.rect(14, 10, 3, 1, "#dfbd74")
    p.poly([(8, 22), (9, 15), (12, 12), (15, 14), (17, 18), (17, 22)], "#15141a"); p.rect(14, 17, 1, 5, "#35323a"); p.rect(16, 18, 1, 4, "#35323a")
    p.rect(22, 18, 11, 4, "#3d8bd4"); p.rect(24, 19, 6, 1, "#74d3e0"); p.rect(22, 21, 11, 1, "#ffffff")
    p.poly([(26, 19), (27, 11), (28, 9), (29, 13), (31, 19)], "#2f2f3c"); p.rect(29, 13, 1, 6, "#565668"); p.rect(25, 19, 7, 1, "#ffffff")
    p.rect(0, 22, 33, 4, "#33333d"); p.rect(0, 22, 21, 1, "#5f5f6b"); p.rect(4, 24, 5, 1, "#4a4a55"); p.rect(17, 24, 6, 1, "#4a4a55"); p.rect(26, 23, 4, 1, "#5f5f6b")
    return p.outline(INK)


def bari():
    """a red house with an arched door and too many plants"""
    p = Px(27, 30)
    p.rect(2, 4, 23, 23, "#b5432f"); p.rect(2, 4, 4, 23, "#dd7c57"); p.rect(20, 4, 5, 23, "#872b20"); p.rect(1, 2, 25, 2, "#ecd2a2"); p.rect(1, 3, 25, 1, "#bb8f58")
    p.poly([(7, 27), (7, 15), (9, 11), (13, 9), (17, 11), (19, 15), (19, 27)], "#e8c690"); p.poly([(9, 27), (9, 15), (11, 12), (13, 11), (15, 12), (17, 15), (17, 27)], "#fff6e0")
    p.poly([(10, 27), (10, 15), (12, 13), (14, 13), (16, 15), (16, 27)], "#4e271c"); p.rect(10, 15, 7, 3, "#e0a845"); p.rect(11, 14, 5, 1, "#e0a845"); p.rect(10, 18, 7, 1, "#fff6e0"); p.rect(13, 13, 1, 14, "#fff6e0"); p.dot(15, 22, "#e8c690")
    p.rect(3, 7, 3, 4, "#2f5a6a"); p.rect(3, 7, 3, 1, "#74b0d0"); p.rect(21, 7, 3, 4, "#24465a"); p.rect(20, 11, 6, 1, "#ecd2a2"); p.rect(2, 11, 5, 1, "#ecd2a2")
    for x in (20, 22, 24):
        p.rect(x, 9, 1, 2, "#2b2836")
    for x, y in [(3, 22), (4, 19), (2, 17), (5, 16), (3, 14), (5, 21), (21, 21), (23, 19), (22, 17), (24, 22), (21, 15), (24, 16)]:
        p.rect(x, y, 2, 2, "#2f7a45"); p.dot(x, y, "#7fc24f"); p.dot(x + 1, y + 1, "#1f5a3a")
    p.rect(2, 24, 5, 3, "#c9643f"); p.rect(2, 24, 5, 1, "#e88a62"); p.rect(20, 24, 5, 3, "#c9643f"); p.rect(20, 24, 5, 1, "#e88a62")
    p.rect(0, 27, 27, 2, "#b9a894"); p.rect(0, 27, 27, 1, "#dccbb4"); p.rect(5, 28, 1, 1, "#8d7b70"); p.rect(14, 28, 1, 1, "#8d7b70"); p.rect(21, 28, 1, 1, "#8d7b70")
    return p.outline(INK)


def orava():
    """a castle stacked up its rock"""
    p = Px(31, 34)
    p.poly([(1, 31), (4, 22), (9, 17), (22, 14), (27, 20), (30, 31)], "#8f8a86"); p.poly([(1, 31), (4, 22), (9, 17), (11, 22), (8, 31)], "#c4bdb0"); p.poly([(22, 14), (27, 20), (30, 31), (22, 31), (24, 22)], "#625d66")
    for x, y in [(6, 27), (12, 28), (18, 29), (25, 27), (15, 25)]:
        p.rect(x, y, 3, 1, "#6d6870")
    p.rect(17, 6, 7, 12, "#efdcae"); p.rect(22, 6, 2, 12, "#c79c5e"); p.poly([(15, 6), (20, 0), (21, 0), (26, 6)], "#3a3547"); p.poly([(15, 6), (20, 0), (20, 6)], "#5d5870"); p.rect(19, 9, 2, 2, "#3a3040"); p.rect(16, 12, 9, 1, "#8a5a34"); p.dot(20, 0, "#ffd84d")
    p.rect(6, 11, 8, 8, "#e4c98f"); p.rect(12, 11, 2, 8, "#b98d56"); p.poly([(4, 11), (7, 7), (12, 7), (15, 11)], "#3a3547"); p.rect(7, 7, 4, 1, "#5d5870"); p.dot(8, 14, "#3a3040"); p.dot(11, 14, "#3a3040")
    p.rect(3, 18, 20, 7, "#f3e2b8"); p.rect(20, 18, 3, 7, "#d3b27c"); p.rect(2, 16, 22, 2, "#3a3547"); p.rect(2, 16, 22, 1, "#5d5870")
    for x in (5, 9, 14, 18):
        p.rect(x, 20, 2, 2, "#a8543a"); p.dot(x, 21, "#2b2836"); p.dot(x + 1, 21, "#2b2836")
    p.poly([(18, 28), (18, 23), (22, 20), (28, 20), (29, 28)], "#ffffff"); p.rect(27, 20, 2, 8, "#ccd2de"); p.line(18, 22, 22, 19, "#6b3a2a"); p.line(22, 19, 28, 19, "#6b3a2a"); p.rect(21, 23, 2, 2, "#9b2f38"); p.rect(25, 23, 2, 2, "#9b2f38")
    p.rect(0, 30, 31, 3, "#4fa64a"); p.rect(0, 30, 31, 1, "#8cc95a")
    for x, y, c, d in [(3, 27, "#e08a3c", "#b8552c"), (27, 28, "#2f7a45", "#1f5a3a"), (12, 29, "#e8a850", "#b8552c")]:
        p.rect(x - 1, y, 4, 3, c); p.rect(x, y - 1, 2, 1, c); p.rect(x + 1, y + 1, 2, 2, d)
    return p.outline(INK)


def brandenburg():
    """the Brandenburg Gate, Victoria and her four horses on top"""
    rows = """
        ...............Q...............
        ..............QQQ..............
        ...............q...............
        ..........Q...QQQ...Q..........
        .........QQQ.QQQQQ.QQQ.........
        .........QqQQQqQqQQQqQ.........
        .........Q.Q.qqqqq.Q.Q.........
        ........LLLLLLLLLLLLLLL........
        ........SsSSsSSsSSsSSsd........
        ...LLLLLLLLLLLLLLLLLLLLLLLLL...
        ..LSSSSSSSSSSSSSSSSSSSSSSSSSs..
        ..dddddddddddddddddddddddddddd.
        ...SsSSsSSsSSsSSsSSsSSsSSsSd...
        ...LLLLLLLLLLLLLLLLLLLLLLLLs...
        ...SSyyySSyyySSyyySSyyySSySd...
        """.split()
    c = dict(L="#fff6dc", S="#e9d8b0", s="#c3ab80", d="#86725a", Q="#8fd9bf", q="#3f8f7c")
    p = Px(33, 28).rows(1, 1, rows[:14], c)
    for x in (0, 26):                                              # the two small wings
        p.rect(x + 1, 17, 5, 2, c["L"]); p.rect(x + 1, 18, 5, 1, c["s"]); p.rect(x + 1, 19, 5, 6, "#4a4058")
        for i in (0, 2, 4):
            p.rect(x + 1 + i, 19, 1, 6, c["S"])
    p.rect(4, 15, 25, 10, "#4a4058"); p.rect(4, 15, 25, 1, "#ffd98a")
    for i, x in enumerate((4, 9, 13, 18, 22, 27)):
        p.rect(x, 15, 2, 10, c["S"]); p.rect(x + 1, 15, 1, 10, c["s"]); p.rect(x, 15, 1, 1, c["L"])
        if i < 5:
            p.rect(x + 2, 16, 1, 8, "#ffd98a" if i < 3 else "#8a6a4a")
    p.rect(1, 25, 31, 2, "#b9b2b4"); p.rect(1, 25, 31, 1, "#ded8d4")
    return p.outline(INK)


def krakow():
    """St. Mary's Basilica, one tower taller than the other"""
    p = Px(27, 38)

    def shaft(x, w, y0):
        p.rect(x, y0, w, 35 - y0, "#c2503f"); p.rect(x, y0, 1, 35 - y0, "#e2775a"); p.rect(x + w - 2, y0, 2, 35 - y0, "#8f2f2c")
        for y in range(34 - 5, y0 - 1, -5):
            p.rect(x, y, w, 1, "#f3e0c4"); p.rect(x + w // 2 - 1, y + 2, 2, 2, "#fff6e0"); p.rect(x + w // 2 - 1, y + 2, 1, 2, "#2b2836")
    p.rect(9, 19, 9, 16, "#b0463a"); p.poly([(8, 19), (13, 11), (18, 19)], "#4a4460"); p.poly([(8, 19), (13, 11), (13, 19)], "#6a648a")
    p.rect(11, 21, 5, 7, "#fff6e0"); p.rect(12, 20, 3, 1, "#fff6e0"); p.rect(12, 21, 3, 7, "#33405e"); p.rect(13, 21, 1, 7, "#8fa4c4")
    shaft(2, 8, 12); shaft(17, 8, 17)
    p.rect(3, 9, 6, 3, "#c2503f"); p.rect(7, 9, 2, 3, "#8f2f2c"); p.poly([(3, 9), (5.5, -1), (8, 9)], "#4d6478"); p.poly([(3, 9), (5.5, -1), (5, 9)], "#7d97aa"); p.rect(3, 5, 5, 1, "#ffd84d"); p.rect(1, 8, 1, 4, "#4d6478"); p.rect(10, 8, 1, 4, "#4d6478"); p.dot(1, 7, "#ffd84d"); p.dot(10, 7, "#ffd84d")
    p.rect(18, 13, 6, 4, "#4d6478"); p.rect(19, 12, 4, 1, "#7d97aa"); p.rect(18, 14, 3, 2, "#7d97aa"); p.rect(20, 9, 2, 3, "#4d6478"); p.dot(20, 8, "#ffd84d"); p.dot(21, 8, "#ffd84d"); p.dot(17, 15, "#ffd84d"); p.dot(24, 15, "#ffd84d")
    p.rect(11, 29, 5, 6, "#e8d3a4"); p.rect(11, 28, 5, 1, "#4f8a72"); p.rect(12, 27, 3, 1, "#86bfa2"); p.rect(12, 31, 3, 4, "#4a2a1e")
    p.rect(0, 35, 27, 2, "#b5a8a4"); p.rect(0, 35, 27, 1, "#dcd2ca"); p.rect(4, 36, 3, 1, "#8d8084"); p.rect(18, 36, 4, 1, "#8d8084")
    return p.outline(INK)


def cruise():
    """the ship that sails your cruise, facing right"""
    p = Px(40, 20)
    p.poly([(1, 11), (38, 11), (34, 17), (4, 17)], "#ffffff"); p.poly([(2, 14), (36, 14), (34, 17), (4, 17)], "#dbe3f2"); p.rect(4, 16, 30, 1, "#2a5c9e"); p.rect(2, 12, 34, 1, "#3d8bd4")
    p.rect(3, 8, 31, 3, "#ffffff"); p.rect(5, 5, 26, 3, "#f3f6fc"); p.rect(9, 3, 19, 2, "#ffffff"); p.rect(24, 3, 7, 2, "#dbe3f2")
    for y, a, b in ((9, 5, 33), (6, 7, 30)):
        for x in range(a, b, 2):
            p.dot(x, y, "#3a5f94")
    for x in range(11, 27, 3):
        p.rect(x, 7, 2, 1, "#f2a24a")
    p.rect(12, 0, 5, 3, "#f0b73f"); p.rect(12, 1, 5, 1, "#2a5c9e"); p.rect(16, 0, 1, 3, "#c98e2a"); p.rect(26, 0, 1, 3, "#6e7699"); p.rect(24, 1, 5, 1, "#6e7699"); p.rect(31, 6, 3, 2, "#8fd0e8")
    return p.outline(INK)


def liner():
    """the same ship, small enough for the map"""
    p = Px(29, 14)
    p.poly([(1, 7), (27, 7), (24, 12), (3, 12)], "#ffffff"); p.rect(3, 11, 21, 1, "#2a5c9e"); p.rect(2, 9, 24, 1, "#dbe3f2"); p.rect(2, 8, 25, 1, "#3d8bd4")
    p.rect(3, 5, 21, 2, "#ffffff"); p.rect(6, 3, 14, 2, "#f3f6fc")
    for x in range(5, 23, 2):
        p.dot(x, 6, "#3a5f94")
    for x in range(8, 19, 2):
        p.dot(x, 4, "#f2a24a")
    p.rect(8, 0, 4, 3, "#f0b73f"); p.rect(8, 1, 4, 1, "#2a5c9e"); p.rect(18, 1, 1, 2, "#6e7699"); p.rect(21, 4, 2, 1, "#8fd0e8")
    return p.outline(INK)


# ---------------------------------------------------------------- scenery that wakes up with its country
def geyser(f):
    p = Px(15, 24)
    if f:
        h = (0, 6, 13, 9)[f]
        for y in range(h):
            half = 1 + (y > h * .6) + (y > h * .82) * 1
            for i in range(-half, half + 1):
                if (i + y) % 3 or abs(i) < 2:
                    p.dot(7 + i, 19 - y, "#ffffff" if i < 1 else "#bfe3f4")
        for x, y in ((3, 19 - h + 2), (11, 19 - h + 1), (5, 19 - h - 1), (9, 19 - h)):
            p.dot(x, y, "#dff2fb")
    p.poly([(1, 23), (4, 19), (11, 19), (14, 23)], "#6a6a72"); p.rect(4, 19, 7, 1, "#8fd3e6"); p.rect(5, 20, 5, 1, "#4a9fbe"); p.rect(2, 22, 11, 1, "#4a4a55")
    return p


def tram():
    p = art([
        "......kkkk......", ".......kk.......", ".tttttttttttttt.", "YYYYYYYYYYYYYYYY", "YCCYCCYCCYCCYNNO", "YCCYCCYCCYCCYNNO", "YYYYYYYYYYYYYNNO", "WWWWWWWWWWWWWNNw", "WwWwWwWwWwWwWNNw", ".kk.kk....kk.kk."])
    return p


def church():
    return art(["...Y.....Y...", "...G.....b...", "..GGb...GGb..", "..GGb...GGb..", "..RRr...GGb..", "..RRr...RRr..", "..RyrRRRRyr..", "..RRrRyRRRr..", ".RRRRRRRRRRr.", ".RRyRRRRRyRr.", ".RRRRRHRRRRr.", ".RRyRHHHRyRr.", ".rrrrHHHrrrr."])


def hillcastle():
    p = Px(26, 22)
    p.poly([(1, 20), (7, 11), (12, 9), (19, 10), (25, 20)], "#7f9a5a"); p.poly([(14, 10), (19, 10), (25, 20), (17, 20)], "#5f7a48"); p.poly([(5, 15), (8, 11), (12, 9), (18, 10), (20, 14), (12, 13)], "#b8b4a4")
    p.rect(6, 8, 14, 4, "#e4dcc6"); p.rect(16, 8, 4, 4, "#bdb39a"); p.rect(10, 2, 4, 8, "#efe7d2"); p.rect(13, 2, 1, 8, "#bdb39a"); p.rect(9, 1, 1, 2, "#efe7d2"); p.rect(11, 1, 1, 2, "#efe7d2"); p.rect(14, 1, 1, 2, "#bdb39a")
    for x in (6, 8, 16, 18):
        p.dot(x, 7, "#efe7d2")
    p.rect(11, 5, 1, 2, "#4a4458"); p.rect(8, 9, 1, 2, "#4a4458"); p.rect(16, 9, 1, 2, "#4a4458")
    return p.outline(INK)


def chapel():
    p = Px(24, 22)
    p.poly([(1, 17), (9, 4), (14, 11), (17, 7), (23, 17)], "#8d86a6"); p.poly([(9, 4), (14, 11), (12, 17), (10, 17)], "#625d86"); p.poly([(9, 4), (12, 8), (9, 9), (6, 8)], "#ffffff"); p.poly([(17, 7), (19, 10), (15, 10)], "#ffffff")
    p.rect(12, 12, 8, 6, "#fff3d6"); p.rect(18, 12, 2, 6, "#e9c08a"); p.poly([(11, 12), (13, 9), (19, 9), (21, 12)], "#c2503f"); p.rect(10, 8, 4, 10, "#ffffff"); p.rect(13, 8, 1, 10, "#d5dcef")
    for r in range(6):
        w = 1 if r < 2 else 2 if r < 4 else 4
        p.rect(12 - (w + 1) // 2, 2 + r, w, 1, "#2a5c9e")
    p.rect(11, 14, 1, 3, "#7c4b35"); p.rect(16, 14, 1, 2, "#2a5c9e"); p.rect(1, 18, 22, 3, "#3d8bd4"); p.rect(3, 19, 5, 1, "#74d3e0"); p.rect(14, 20, 6, 1, "#74d3e0")
    return p.outline(INK)


def lakechurch():
    p = Px(24, 20)
    p.ellipse(11.5, 14.5, 11, 4.4, "#2f8fbe"); p.ellipse(11.5, 14, 10, 3.6, "#4db3cf"); p.rect(2, 15, 4, 1, "#a5e6ee"); p.rect(17, 14, 4, 1, "#a5e6ee"); p.rect(8, 17, 5, 1, "#a5e6ee")
    p.ellipse(11.5, 12.6, 6, 2.6, "#4fa64a"); p.rect(6, 13, 12, 1, "#2f7a45")
    p.rect(10, 7, 6, 5, "#ffffff"); p.rect(14, 7, 2, 5, "#d5dcef"); p.poly([(9, 7), (11, 5), (15, 5), (17, 7)], "#c2503f"); p.rect(7, 4, 3, 8, "#ffffff"); p.rect(9, 4, 1, 8, "#d5dcef"); p.poly([(6, 4), (8, 0), (10, 4)], "#5a4a58"); p.rect(8, 6, 1, 1, INK); p.rect(12, 9, 1, 2, "#7c4b35")
    p.rows(3, 9, [".E.", "EEe", "EEe", ".q."], C); p.rows(17, 9, [".E.", "EEe", ".q."], C)
    return p.outline(INK)


def walled():
    p = Px(25, 19)
    p.rect(1, 9, 23, 7, "#f3dfb0"); p.rect(16, 9, 8, 7, "#d9bd86")
    for x in range(1, 24, 3):
        p.rect(x, 7, 2, 2, "#f3dfb0" if x < 16 else "#d9bd86")
    for x, y, w in ((3, 5, 5), (9, 3, 6), (16, 5, 5)):
        p.rect(x, y + 1, w, 4, "#fff3d6"); p.poly([(x - 1, y + 1), (x + w / 2 - .5, y - 2), (x + w, y + 1)], "#e2703a")
    p.rect(11, 1, 2, 5, "#fff3d6"); p.rect(11, 0, 2, 1, "#c2503f"); p.rect(11, 11, 3, 5, "#6b4a3a"); p.rect(5, 12, 1, 2, "#8a6a4a"); p.rect(19, 12, 1, 2, "#8a6a4a")
    p.rect(0, 16, 25, 2, "#3d8bd4"); p.rect(3, 17, 6, 1, "#a5e6ee"); p.rect(15, 16, 6, 1, "#a5e6ee")
    return p.outline(INK)


def bran():
    p = Px(24, 26)
    p.poly([(1, 24), (5, 15), (12, 13), (19, 15), (23, 24)], "#6f7f5f"); p.poly([(13, 13), (19, 15), (23, 24), (15, 24)], "#4f5f4c"); p.poly([(6, 18), (9, 14), (16, 14), (18, 18)], "#9a958a")
    p.rect(5, 9, 13, 7, "#efe3cc"); p.rect(14, 9, 4, 7, "#cbb99a"); p.poly([(4, 9), (7, 5), (15, 5), (19, 9)], "#a8412f"); p.poly([(12, 5), (15, 5), (19, 9), (14, 9)], "#7d2c28")
    p.rect(3, 6, 4, 10, "#efe3cc"); p.rect(6, 6, 1, 10, "#cbb99a"); p.poly([(2, 6), (5, 0), (7, 6)], "#a8412f"); p.rect(16, 5, 4, 11, "#e4d6ba"); p.rect(19, 5, 1, 11, "#bda988"); p.poly([(15, 5), (18, -1), (20, 5)], "#8f3529")
    for x, y in ((4, 9), (8, 11), (11, 11), (17, 8), (17, 12)):
        p.rect(x, y, 1, 2, "#3a2f3f")
    p.dot(10, 3, INK); p.dot(9, 2, INK); p.dot(11, 2, INK)
    return p.outline(INK)


def luzzu():
    return art(["..........N.....", "..........N.....", ".........TT.....", "Y........TT....Y", "YY.......TT...YY", "BYYYYYYYYYYYYYYB", "RBBBBBBBBBBBWkBR", ".RRRRRRRRRRRRRR.", "..EEEEEEEEEEEE.."])


def camel():
    return art([".........TT.", "..n......TTk", ".nnn..n..TTT", "nnnnnnnn.T..", "nTTTTTTTTT..", "nTTTTTTTTT..", ".TTTTTTTT...", ".T.T..T.T...", ".T.T..T.T...", ".o.o..o.o..."])


def balloon(cs):
    p = Px(13, 18)
    a, b, c = cs
    for y in range(11):
        half = [2, 4, 5, 5, 5, 5, 5, 4, 3, 2, 1][y]
        for i in range(-half, half + 1):
            p.dot(6 + i, 1 + y, a if abs(i) < 2 else b if abs(i) < 4 else c)
    p.dot(4, 12, "#6b4c42"); p.dot(8, 12, "#6b4c42"); p.dot(5, 13, "#6b4c42"); p.dot(7, 13, "#6b4c42"); p.rect(5, 14, 3, 2, "#b9774a"); p.rect(5, 14, 3, 1, "#e9c08a")
    return p.outline(INK)


def dubai():
    p = Px(28, 32)
    for i, (x0, x1) in enumerate([(12, 13), (12, 13), (12, 14), (11, 14), (11, 15), (10, 15), (10, 16), (9, 16)]):
        p.rect(x0, 1 + i * 3 + (0 if i else 1), x1 - x0 + 1, 30, "#bfe0ea")
        p.rect(x1 - 1, 1 + i * 3 + (0 if i else 1), 2, 30, "#7fb0c6")
    p.a[28:, :, 3] = 0
    for y in range(8, 27, 3):
        p.rect(11, y, 3, 1, "#eafaff")
    p.poly([(18, 27), (18, 11), (22, 14), (24, 20), (24, 27)], "#f4f8ff"); p.poly([(20, 27), (20, 14), (22, 14), (24, 20), (24, 27)], "#a9c7dc"); p.rect(18, 10, 1, 3, "#f4f8ff")
    p.rect(3, 15, 5, 13, "#e9c08a"); p.rect(7, 15, 1, 13, "#c2935c"); p.rect(4, 13, 3, 2, "#e9c08a")
    for y in range(17, 27, 3):
        p.rect(4, y, 1, 1, "#7a5a40"); p.rect(6, y, 1, 1, "#7a5a40")
    p.rect(1, 27, 26, 2, "#f0d99a"); p.rect(1, 29, 26, 1, "#c79a5e")
    p.outline(INK); p.rows(24, 22, ["e.e.", ".eEe", "e.q.", "..q.", "..q."], C)
    return p


def pisa():
    p = Px(16, 25)
    for i in range(7):
        x = 3 + (6 - i) // 2
        y = 20 - i * 3
        p.rect(x, y - 2, 8, 3, "#fff6df"); p.rect(x + 6, y - 2, 2, 3, "#dcc9a4"); p.rect(x, y - 2, 8, 1, "#c9b48a")
        for k in range(1, 7, 2):
            p.dot(x + k, y - 1 + 0, "#a88f68"); p.dot(x + k, y, "#a88f68")
    p.rect(6, 1, 6, 2, "#fff6df"); p.rect(10, 1, 2, 2, "#dcc9a4"); p.rect(1, 21, 13, 2, "#6fb84f"); p.rect(1, 23, 13, 1, "#3f8f45")
    return p.outline(INK)


def mancha(f):
    p = Px(21, 23)
    p.poly([(6, 21), (7, 9), (14, 9), (15, 21)], "#ffffff"); p.poly([(12, 9), (14, 9), (15, 21), (12, 21)], "#d5dcef"); p.poly([(6, 9), (10, 4), (15, 9)], "#4a4458"); p.rect(9, 16, 3, 5, "#2f6fb8"); p.rect(9, 12, 2, 2, "#4a4458")
    p.outline(INK)
    for k in range(1, 9):
        for dx, dy in (((1, 1), (-1, 1), (1, -1), (-1, -1)) if f else ((1, 0), (-1, 0), (0, 1), (0, -1))):
            x, y = 10 + dx * k, 9 + dy * k
            p.dot(x, y, "#7c4b35")
            if k > 2:
                p.dot(x + (dy if f == 0 else 0), y + (dx if f == 0 else -dy if dx * dy > 0 else dy), "#f0e0c0")
    p.dot(10, 9, INK)
    return p


def dutchmill(f):
    p = Px(23, 26)
    p.poly([(7, 24), (8, 11), (15, 11), (16, 24)], "#b9774a"); p.poly([(13, 11), (15, 11), (16, 24), (13, 24)], "#8a5233"); p.rect(7, 9, 9, 2, "#e2483d"); p.rect(8, 7, 7, 2, "#c23a35"); p.rect(10, 6, 3, 1, "#a92f3f"); p.rect(6, 16, 11, 1, "#fff3d6"); p.rect(10, 20, 3, 4, "#4a2c2a"); p.rect(10, 13, 2, 2, "#ffe08a")
    p.outline(INK)
    for k in range(1, 10):
        for dx, dy in (((1, 1), (-1, 1), (1, -1), (-1, -1)) if f else ((1, 0), (-1, 0), (0, 1), (0, -1))):
            x, y = 11 + dx * k, 9 + dy * k
            p.dot(x, y, "#5a3a2c")
            if k > 2:
                p.dot(x + (dy if f == 0 else 0), y + (dx if f == 0 else -dy if dx * dy > 0 else dy), "#fffdf0")
    p.dot(11, 9, INK)
    return p


def moose():
    return art(["n.n.....n.n", "nnn.....nnn", ".nnn...nnn.", "...qqqqq...", "...qkqkq...", "...qqqqq...", "....nnn....", ".qqqqqqqqq.", ".qqqqqqqqqq", ".qqqqqqqqqq", ".qq.qq.qqq.", ".o..o..o.o."])


def home(f):
    p = Px(26, 27)
    for x, y, r in (((18, 5, 1.6), (20, 2, 1.9)) if f else ((18, 4, 1.8), (21, 1, 1.4))):
        p.ellipse(x, y, r * 1.1, r, "#eef1fa")
    q = Px(26, 27)
    q.rect(16, 7, 3, 6, "#b0563f"); q.rect(16, 7, 3, 1, "#e8a084"); q.rect(4, 14, 17, 10, "#fff3d6"); q.rect(17, 14, 4, 10, "#e9c08a"); q.poly([(1, 14), (7, 7), (17, 7), (24, 14)], "#d9503f"); q.poly([(14, 7), (17, 7), (24, 14), (18, 14)], "#a8342f")
    for y in (9, 11):
        for x in range(6, 16, 3):
            q.dot(x + (y == 11), y, "#f08068")
    q.rect(10, 17, 4, 7, "#2f7a58"); q.dot(13, 20, "#ffd25a"); q.rect(5, 17, 3, 3, "#8fd3ea"); q.rect(6, 17, 1, 3, "#ffffff"); q.rect(16, 17, 3, 3, "#8fd3ea"); q.rect(17, 17, 1, 3, "#ffffff"); q.rect(5, 20, 3, 1, "#e2483d"); q.rect(16, 20, 3, 1, "#e2483d")
    q.rect(1, 24, 24, 2, "#6fb84f"); q.rect(1, 25, 24, 1, "#3f8f45"); q.dot(3, 23, "#ffd25a"); q.dot(22, 23, "#f49aa8"); q.dot(23, 22, "#ffd25a")
    q.outline(INK)
    p.paste(q, 0, 0)
    return p.paste(satchel(), 18, 16)


def satchel():
    """The backpack leaning on the house; backpack.py draws the large one."""
    return Px(7, 8).rows(0, 0, ["..KKK..", ".KnKnK.", "KBBBBBK", "KBlBdBK", "KBWWWDK", "KBBBDDK", "KBBDDDK", ".KKKKK."], dict(K=INK, B="#a05a34", l="#d69258", D="#7d4427", d="#7d4427", W="#fff6e2", n="#bd7446"))


def pack():
    """The backpack in the corner of the screen; backpack.py draws the large one."""
    p = Px(28, 28)
    a, b, c, d, e = "#e0a26b", "#bf7444", "#a05c37", "#7d4426", "#5a2f20"
    p.rect(3, 12, 2, 12, c); p.rect(2, 13, 1, 9, b); p.rect(23, 12, 2, 12, d); p.rect(25, 13, 1, 9, e)          # straps
    p.rect(5, 9, 18, 17, c); p.rect(19, 9, 4, 17, d); p.rect(6, 26, 16, 1, e)
    p.rect(5, 8, 18, 8, b); p.rect(18, 8, 5, 8, c); p.rect(5, 8, 18, 1, a); p.rect(5, 16, 18, 1, e)              # the lid
    p.rect(3, 2, 22, 6, "#3d8bd4"); p.rect(3, 2, 22, 1, "#74b3e8"); p.rect(3, 6, 22, 2, "#2a5c9e")               # a blanket on top
    p.rect(3, 3, 1, 4, "#fff6df"); p.rect(24, 3, 1, 4, "#dfe3f0"); p.dot(24, 4, "#2a5c9e"); p.dot(24, 5, "#2a5c9e")
    for x in (8, 18):
        p.rect(x, 1, 2, 17, d); p.rect(x, 1, 1, 7, c); p.rect(x, 13, 2, 2, "#ffd25a")
    p.rect(8, 18, 12, 7, b); p.rect(17, 18, 3, 7, c); p.rect(8, 18, 12, 1, a); p.rect(8, 21, 12, 1, e)            # the pocket
    p.rect(13, 20, 2, 3, "#ffd25a")
    p.outline(INK)
    p.rows(22, 17, [".OO.", "O..O", "O..O", "O..O", ".OO."], {"O": "#e2483d"})                                       # and a carabiner
    return p


def cody(f):
    """Our dog, wagging his tail."""
    tail = [[".K", ".K", "KB"], ["K.", "KK", "KB"]][f]
    return Px(14, 9).rows(0, 0, [tail[0] + ".......KKK..", tail[1] + "......KBBK.", tail[2] + "KKKKKKKKBTTK", "KBSSSSSSSBBTTK", ".KBBBBBBBBBKK.", ".KBBBBBBBBBK..", ".KBBBBBBBBBK..", ".KTTKKKKKTTK..", "..KK.....KK..."], dict(K=INK, B="#22212f", T="#e09a4e", S="#4a4f74"))


# ---------------------------------------------------------------- flags, 12 x 8
F = dict(R="#d8323c", W="#f7f4ea", B="#2a5fa8", b="#1f3f86", K="#2b2836", Y="#ffcf4a", E="#2f9a52", O="#f28a3c", g="#9aa3b8", c="#74b3e8", d="#8f2a3a", V="#6b3fa0")
three = lambda a, b, c: [a * 12] * 3 + [b * 12] * 2 + [c * 12] * 3
bars = lambda a, b, c: [a * 4 + b * 4 + c * 4] * 8
FLAGS = {
    "Iceland": ["BBBWRWBBBBBB"] * 3 + ["WWWWRWWWWWWW", "RRRRRRRRRRRR"] + ["BBBWRWBBBBBB"] * 3,
    "Sweden": ["BBBYYBBBBBBB"] * 3 + ["YYYYYYYYYYYY"] * 2 + ["BBBYYBBBBBBB"] * 3,
    "United Kingdom": ["RWbbWRRWbbWR", "WRWbWRRWbWRW", "WWWWWRRWWWWW", "RRRRRRRRRRRR", "RRRRRRRRRRRR", "WWWWWRRWWWWW", "WRWbWRRWbWRW", "RWbbWRRWbbWR"],
    "Netherlands": three("R", "W", "B"), "Poland": ["W" * 12] * 4 + ["R" * 12] * 4, "Germany": ["K" * 12] * 3 + ["R" * 12] * 2 + ["Y" * 12] * 3,
    "Czechia": ["BWWWWWWWWWWW", "BBWWWWWWWWWW", "BBBWWWWWWWWW", "BBBBWWWWWWWW", "BBBBRRRRRRRR", "BBBRRRRRRRRR", "BBRRRRRRRRRR", "BRRRRRRRRRRR"],
    "Slovakia": ["WWWWWWWWWWWW", "WWWWWWWWWWWW", "WWRRRRWWWWWW", "BWRWWRWBBBBB", "BWRWWRWBBBBB", "RWRBBRWRRRRR", "RRWWWWRRRRRR", "RRRRRRRRRRRR"],
    "France": bars("B", "W", "R"), "Austria": three("R", "W", "R"), "Romania": bars("b", "Y", "R"), "Italy": bars("E", "W", "R"), "Hungary": three("R", "W", "E"),
    "Slovenia": ["WWWWWWWWWWWW", "WWBBBWWWWWWW", "WWBWBWWWWWWW", "BBWWWBBBBBBB", "BBBWBBBBBBBB", "RRRRRRRRRRRR", "RRRRRRRRRRRR", "RRRRRRRRRRRR"],
    "Croatia": ["RRRRRRRRRRRR", "RRRRccccRRRR", "RRRRRWRWRRRR", "WWWWWRWRWWWW", "WWWWRWRWWWWW", "BBBBWRWRBBBB", "BBBBBBBBBBBB", "BBBBBBBBBBBB"],
    "Portugal": ["EEEEERRRRRRR", "EEEEERRRRRRR", "EEEEYYRRRRRR", "EEEYWWYRRRRR", "EEEYWWYRRRRR", "EEEEYYRRRRRR", "EEEEERRRRRRR", "EEEEERRRRRRR"],
    "Spain": ["R" * 12] * 2 + ["Y" * 12, "YYRRYYYYYYYY", "YYRRYYYYYYYY", "Y" * 12] + ["R" * 12] * 2,
    "Turkey": ["RRRRRRRRRRRR", "RRRWWWRRRRRR", "RRWWRRRRRRRR", "RRWRRRRWRRRR", "RRWRRRWWWRRR", "RRWWRRRWRRRR", "RRRWWWRRRRRR", "RRRRRRRRRRRR"],
    "Tunisia": ["RRRRRRRRRRRR", "RRRRWWWWRRRR", "RRRWWRRWWRRR", "RRRWRWRRWRRR", "RRRWRWWRWRRR", "RRRWWRRWWRRR", "RRRRWWWWRRRR", "RRRRRRRRRRRR"],
    "Malta": ["WWWWWWRRRRRR", "WgWgWWRRRRRR", "WWgWWWRRRRRR", "WgWgWWRRRRRR"] + ["WWWWWWRRRRRR"] * 4,
    "United Arab Emirates": ["RRREEEEEEEEE"] * 3 + ["RRRWWWWWWWWW"] * 2 + ["RRRKKKKKKKKK"] * 3,
    "Greece": ["BBWBBWWWWWWW"[:12], "BBWBBBBBBBBB", "WWWWWWWWWWWW", "BBWBBBBBBBBB", "BBWBBWWWWWWW", "BBBBBBBBBBBB", "WWWWWWWWWWWW", "BBBBBBBBBBBB"],
    # not visited yet, ready for when it happens
    "any": ["VVVVVVVVVVVV", "VVVVVYYVVVVV", "VVVVVYYVVVVV", "VVYYYYYYYYVV", "VVVYYYYYYVVV", "VVVVYYYYVVVV", "VVVYYVVYYVVV", "VVVVVVVVVVVV"],
    "Norway": ["RRWBWRRRRRRR"] * 3 + ["WWWBWWWWWWWW", "BBBBBBBBBBBB", "WWWBWWWWWWWW"] + ["RRWBWRRRRRRR"] * 2, "Denmark": ["RRRWWRRRRRRR"] * 3 + ["W" * 12] * 2 + ["RRRWWRRRRRRR"] * 3,
    "Finland": ["WWWBBWWWWWWW"] * 3 + ["B" * 12] * 2 + ["WWWBBWWWWWWW"] * 3, "Estonia": three("B", "K", "W"), "Latvia": three("d", "W", "d"), "Lithuania": three("Y", "E", "R"),
    "Switzerland": ["R" * 12] + ["RRRRRWWRRRRR"] * 2 + ["RRRWWWWWWRRR"] * 2 + ["RRRRRWWRRRRR"] * 2 + ["R" * 12], "Belgium": bars("K", "Y", "R"), "Luxembourg": three("R", "W", "c"), "Ireland": bars("E", "W", "O"),
    "Bulgaria": three("W", "E", "R"), "Ukraine": ["B" * 12] * 4 + ["Y" * 12] * 4, "Serbia": three("R", "B", "W"), "Moldova": bars("b", "Y", "R"), "Andorra": bars("b", "Y", "R"), "Belarus": ["WRRRRRRRRRRR"] * 5 + ["WEEEEEEEEEEE"] * 3,
    "Bosnia and Herz.": ["BBBYYYYYYBBB", "BBBWYYYYYBBB", "BBBBWYYYYBBB", "BBBBBWYYYBBB", "BBBBBBWYYBBB", "BBBBBBBWYBBB", "BBBBBBBBWBBB", "BBBBBBBBBBBB"], "Montenegro": ["Y" * 12] + ["YRRRRRRRRRRY"] * 2 + ["YRRRRYYRRRRY"] * 2 + ["YRRRRRRRRRRY"] * 2 + ["Y" * 12],
    "Albania": ["R" * 12, "RRRRKRRKRRRR", "RRRKKKKKKRRR", "RRRRKKKKRRRR", "RRRKKKKKKRRR", "RRRRRKKRRRRR", "RRRRRKKRRRRR", "R" * 12], "Macedonia": ["YRRRRYYRRRRY", "RYRRRYYRRRYR", "RRYRRRRRRYRR", "YYYRRYYRRYYY", "YYYRRYYRRYYY", "RRYRRRRRRYRR", "RYRRRYYRRRYR", "YRRRRYYRRRRY"],
    "Kosovo": ["B" * 12, "BBBWWWWWWBBB", "B" * 12, "BBBBYYYYBBBB", "BBBBYYYBBBBB", "BBBBYYYYBBBB", "B" * 12, "B" * 12], "Cyprus": ["W" * 12, "WWWWOOOOWWWW", "WWWOOOOOWWWW", "WWWWOOOWWWWW", "W" * 12, "WWWEWWWEWWWW", "WWWWEEEWWWWW", "W" * 12],
    "Morocco": ["R" * 12] * 2 + ["RRRRREERRRRR", "RRRREEEERRRR", "RRRRREERRRRR", "RRRREEEERRRR"] + ["R" * 12] * 2, "Egypt": ["R" * 12] * 3 + ["WWWWWYYWWWWW"] * 2 + ["K" * 12] * 3,
    "Algeria": ["EEEEEEWWWWWW", "EEEEERRWWWWW", "EEEERRWWWWWW", "EEEERWWRWWWW", "EEEERWWRWWWW", "EEEERRWWWWWW", "EEEEERRWWWWW", "EEEEEEWWWWWW"], "Libya": ["R" * 12] * 2 + ["KKKKKWWKKKKK", "KKKKWKKWKKKK", "KKKKWKKWKKKK", "KKKKKWWKKKKK"] + ["E" * 12] * 2,
    "Georgia": ["WWWWWRRWWWWW", "WRWWWRRWWWRW", "WWWWWRRWWWWW", "R" * 12, "R" * 12, "WWWWWRRWWWWW", "WRWWWRRWWWRW", "WWWWWRRWWWWW"], "Armenia": three("R", "B", "O"), "Russia": three("W", "B", "R"),
    "Israel": ["W" * 12, "B" * 12, "WWWWWBBWWWWW", "WWWWBWWBWWWW", "WWWWBWWBWWWW", "WWWWWBBWWWWW", "B" * 12, "W" * 12], "Jordan": ["RKKKKKKKKKKK", "RRKKKKKKKKKK", "RRRWWWWWWWWW", "RRRRWWWWWWWW", "RRRRWWWWWWWW", "RRRWWWWWWWWW", "RREEEEEEEEEE", "REEEEEEEEEEE"],
    "Qatar": ["WWWddddddddd", "WWWWdddddddd"] * 4, "Saudi Arabia": ["E" * 12] * 2 + ["EEWWWWWWWWEE", "EEEWWWWWWEEE", "E" * 12, "EEWWWWWWWEEE"] + ["E" * 12] * 2, "Oman": ["RRRWWWWWWWWW"] * 3 + ["R" * 12] * 2 + ["RRREEEEEEEEE"] * 3,
    "Monaco": ["R" * 12] * 4 + ["W" * 12] * 4, "Liechtenstein": ["B" * 12, "BBYYYBBBBBBB"] + ["B" * 12] * 2 + ["R" * 12] * 4, "San Marino": ["W" * 12] * 4 + ["c" * 12] * 4, "Vatican": ["YYYYYYWWWWWW"] * 8,
}


def flag(name):
    return Px(12, 8).rows(0, 0, FLAGS[name], F)


def flagpole(name, f):
    """a flag on a pole; the second frame has moved a little in the wind"""
    p = Px(17, 24)
    p.rect(2, 1, 1, 21, "#f4e6c8")
    cloth = flag(name).a
    for x in range(12):
        dy = round(.8 * math.sin(x * .62 + f * 3.1))
        for y in range(8):
            c = cloth[y, x, :3].astype(float) * (.86 if math.cos(x * .62 + f * 3.1) < -.35 else 1)
            p.a[3 + y + dy, 3 + x, :3] = c
            p.a[3 + y + dy, 3 + x, 3] = 255
    p.dot(2, 1, "#ffd25a")
    p.outline(INK)
    p.rect(0, 22, 5, 1, "#2f5f3a")
    return p


# ---------------------------------------------------------------- things that move
LOOKS = {  # shirt, its shade, trousers, shoes, backpack, and what else he wore on the day of each postcard
    "": ("#ffffff", "#dfe3f0", "#3f5f94", "#ffffff", "#a05a2c", ""),
    "crete-sunset": ("#c3cfea", "#8f9dc8", "#c2a57f", "#8a5a3a", None, ""), "spinalonga": ("#f2f5fd", "#b9c6e4", "#bfd2ec", "#2a2a36", "#a05a2c", "cap shorts"),
    "lasithi": ("#d92f3f", "#8a1626", "#cdb387", "#ffffff", "#a05a2c", "flowers shorts"), "amsterdam": ("#f1e3c0", "#8a4a3a", "#5b7ba8", "#ffffff", None, ""),
    "paris": ("#2b2c3a", "#12121b", "#5b7ba8", "#1b1b27", None, "coat"), "prague": ("#ffffff", "#c2c8dc", "#e2cda0", "#ffffff", "#a05a2c", "glasses shorts"),
    "stockholm": ("#ffffff", "#dfe3f0", "#3f5f94", "#ffffff", "#a05a2c", ""), "tenerife": ("#ffffff", "#c2c8dc", "#8fb0d6", "#ffffff", "#a05a2c", ""),
    "london": ("#2b2c3a", "#eef0f6", "#23243a", "#3a3c4c", None, "open"), "neuschwanstein": ("#2b2c3a", "#5d5646", "#23243a", "#ffffff", None, "open"),
    "cruise": ("#ffffff", "#2a5c9e", "#ffffff", "#8a5a3a", None, "captain stripes"),
    "tunisia-carriage": ("#f2f3f8", "#8d95ad", "#3f5fa8", "#2b2836", None, "straw shorts"), "tunisia-dolphin": ("#4f9fe6", "#2f78c0", "#23305c", "#6b5140", None, "straw shorts"),
    "tunisia-palm": ("#4fb0e6", "#2f83bf", "#2b4c9a", "#8a5a3a", None, "straw shorts"), "illusion-museum": ("#ffffff", "#c2c8dc", "#dcc8a4", "#ffffff", None, "shorts"),
    "linkoping": ("#2b2c3a", "#eef0f6", "#23243a", "#3a3c4c", None, "open party"), "portofino": ("#2f3360", "#d7cfc0", "#7fa3d0", "#ffffff", "#a05a2c", "shorts"),
    "santa-margherita": ("#2f3360", "#d7cfc0", "#7fa3d0", "#ffffff", "#a05a2c", "glasses shorts"), "photo-night": ("#d92f3f", "#8a1626", "#c93a3f", "#ffffff", None, "flowers shorts"),
    "sa-caleta": ("#9c2a40", "#5f1428", "#b7a793", "#8a5a3a", None, ""), "es-cubells": ("#9c2a40", "#5f1428", "#b7a793", "#8a5a3a", None, ""),
    "gala-night": ("#23243a", "#ffffff", "#23243a", "#0a0a12", None, "open tie"), "etihad-towers": ("#ffffff", "#c2c8dc", "#cbb48c", "#ffffff", None, ""),
    "emirates-palace": ("#ffffff", "#c2c8dc", "#cbb48c", "#ffffff", "#2b2d38", ""), "grand-mosque": ("#ffffff", "#c2c8dc", "#cbb48c", "#ffffff", None, ""),
    "burj-khalifa": ("#23243a", "#12121b", "#cbb48c", "#ffffff", None, ""), "museum-of-the-future": ("#ffffff", "#c2c8dc", "#dcc8a4", "#ffffff", None, "splash shorts"),
    "al-badayer": ("#ffffff", "#c2c8dc", "#cbb48c", "#8a5a3a", None, "scarf"), "hohe-wand": ("#6d7aa0", "#4c577c", "#23242e", "#2b2f48", None, "bucket shorts"),
    "reynisfjara": ("#2b2c38", "#8f909b", "#4b5069", "#15151d", None, "open beanie"), "bari": ("#262733", "#15151d", "#e6d6b4", "#ffffff", None, "shorts"),
    "schneeberg": ("#41609c", "#2c4474", "#262838", "#3c3a40", None, ""), "orava": ("#2b2c3a", "#b4b6c0", "#8fb0d6", "#ffffff", None, "open"),
    "krakow": ("#efe6d2", "#c2b498", "#cbb48c", "#ffffff", None, ""), "berlin": ("#2b2c38", "#14141b", "#23243a", "#2f2f3a", None, ""),
    # and at home, or where there is no postcard yet, whatever the season asks for
    "winter": ("#3d6fb0", "#2a5288", "#3f4a63", "#5a4030", "#a05a2c", "beanie shawl"), "spring": ("#8ccdb4", "#64a892", "#3f5f94", "#ffffff", "#a05a2c", ""),
    "summer": ("#ffd25a", "#e0a63a", "#5b7ba8", "#ffffff", "#a05a2c", "glasses shorts"), "autumn": ("#b5562f", "#8a3d22", "#4a5270", "#6b4a2f", "#a05a2c", "shawl"),
}


def traveller(f, look=""):
    """the traveller on the map and on the path. frames: 0 stand, 1 and 2 walk"""
    shirt, shade, legs_, shoe, pack, extra = LOOKS[look]
    legs = [["..JJJJJJ..", "..jj..jj..", "..ZZ..ZZ.."], ["..JJJJJJ..", ".jjj..jj..", ".ZZ...ZZ.."], ["..JJJJJJ..", "..jj..jjj.", "..ZZ...ZZ."]][f]
    rows = ["...hhhhh..", "..hhhhhhh.", ".hhhhhhhh.", ".hhFFFhFh.", ".hFFFFFFh.", "..FkFFkF..", "..FFFFFF..", "...FfFF...", ".pWWWWWWp.", "ppWpWWpWpp", "ppWpWWpWpp", "pFWWWWWWFp", ".FWWWWWWF.", "..WwWWwW.."] + legs
    if not pack:
        rows[8:13] = ["..WWWWWW..", ".AWWWWWWA.", ".AWWWWWWA.", ".FWWWWWWF.", ".FWWWWWWF."]
    if "open" in extra:
        rows[8:14] = ["..WwwwwW..", ".AWWwwWWA.", ".AWWwwWWA.", ".AWWwwWWA.", ".FWWwwWWF.", "..WWwwWW.."]
    if "coat" in extra:
        rows[7:14] = ["..WwffwW..", ".WWWwwWWW.", ".AWWWwWWA.", ".AWWWwWWA.", ".AWWWwWWA.", ".FWWWwWWF.", "..WWWwWW.."]
    if "stripes" in extra:
        rows[8:14] = ["..WWWWWW..", ".AwwwwwwA.", ".AWWWWWWA.", ".FwwwwwwF.", ".FWWWWWWF.", "..wwwwww.."]
    if "flowers" in extra:
        rows[9], rows[11], rows[12] = "ppWpcWpWpp", "pFWWWcWWFp", ".FcWWWWcF."
    if "cap" in extra.split():
        rows[:4] = ["...mmmmm..", "..mBBmmmm.", ".mmBBmmmm.", ".RRRRRRRRR"]
    if "captain" in extra:
        rows[:4] = ["..mmmmmm..", ".mmmYYmmm.", ".mmmmmmmm.", "..KKKKKKK."]
    if "straw" in extra:
        rows[:4] = ["...11111..", "..1111111.", "..2222222.", "1111111111"]
    if "bucket" in extra:
        rows[:4] = ["...33333..", "..3333333.", "..3333333.", "3333333333"]
    if "beanie" in extra:
        rows[:4] = ["...KmmK...", "..mmKmmm..", ".mKmmmKmm.", ".KKKKKKKK."]
    if "scarf" in extra:
        rows[:5] = ["...RmRmR..", "..RmRmRmR.", ".RmRmRmRm.", ".RRRRRRRR.", ".mFFFFFFmR"]
        rows[5:11] = ["..FkFFkF.m", "..FFFFFF.R", "...FfFF..m", "..WWWWWWRR", ".AWWWWWWmR", ".AWWWWWWAm"]
    if "shawl" in extra:
        rows[7], rows[8], rows[9] = "..RRRRRR..", rows[8][:6] + "R" + rows[8][7:], rows[9][:6] + "R" + rows[9][7:]
    if "tie" in extra:
        rows[8] = "..WKKKKW.."
    if "splash" in extra:
        rows[9], rows[10] = ".AWWRBWWA.", ".AWWYEWWA."
    if "glasses" in extra:
        rows[5] = "..KKKKKK.."
    pal = dict(C, h="#5a3825", p=pack or shirt, W=shirt, w=shade, A=shirt, J=legs_, j="#f3b98d" if "shorts" in extra else legs_, Z=shoe, c="#a6e0ea", m="#f6f1ea", **{"1": "#ecd9a4", "2": "#2c3f78", "3": "#5a5264"})
    if "party" in extra:                   # a paper cone on top of the hair
        rows = ["......m...", ".....mm...", ".....mR...", "....mmm...", "....mmRm..", "...mRmmm..", "...mmmmm.."] + ["..hmmmmhh."] + rows[2:]
    p = Px(12, len(rows) + 2).rows(1, 1, rows, pal)
    if not {"cap", "captain", "straw", "bucket", "party", "scarf", "beanie"} & set(extra.split()):
        p.dot(4, 1, "#7a4e33"); p.dot(5, 1, "#7a4e33"); p.dot(3, 2, "#7a4e33")
    return p.outline(INK)


# ---------------------------------------------------------------- pieces of the page itself
def lantern():
    """for the way home at night"""
    return Px(5, 7).rows(0, 0, [".KKK.", "K...K", ".KKK.", "KYYYK", "KYWYK", "KYYYK", ".KKK."], {"K": "#23204a", "Y": "#ffd25a", "W": "#fffbe0"})


def stop(on):
    """where a postcard lies on the path"""
    p = Px(13, 9) if on else Px(9, 7)
    if on:
        p.ellipse(6, 4, 5.4, 3.4, "#e2483d"); p.ellipse(6, 3.4, 4.2, 2.3, "#ff8a6b"); p.rect(4, 2, 3, 1, "#ffd9c4")
    else:
        p.ellipse(4, 3, 3.6, 2.4, "#fff3d6"); p.rect(2, 4, 5, 1, "#e9c08a")
    return p.outline(INK)


def sign():
    return art(["nnnnnnnn.", "nTTTTTTnn", "nTTTTTTTn", "nTTTTTTnn", "nnnnnnnn.", "...N.....", "...N.....", "...N.....", "..LNLL..."])


def passport():
    p = Px(15, 19)
    p.rect(1, 1, 13, 17, "#8a2b45"); p.rect(1, 1, 2, 17, "#5a1a2f"); p.rect(3, 1, 11, 1, "#b8506a"); p.rect(13, 2, 1, 16, "#6b1d36"); p.rect(3, 17, 11, 1, "#6b1d36")
    p.ellipse(8, 7, 3.3, 3.3, "#ffd25a"); p.ellipse(8, 7, 2.2, 2.2, "#8a2b45"); p.rect(8, 4, 1, 7, "#ffd25a"); p.rect(5, 7, 7, 1, "#ffd25a")
    p.rect(5, 13, 7, 1, "#ffd25a"); p.rect(6, 15, 5, 1, "#e5a93a")
    return p.outline(INK)


def sun():
    p = Px(17, 17)
    p.ellipse(8, 8, 4.2, 4.2, "#ffd25a"); p.ellipse(7.4, 7.4, 2.6, 2.6, "#fff0b3")
    for x, y in [(8, 1), (8, 2), (8, 14), (8, 15), (1, 8), (2, 8), (14, 8), (15, 8), (3, 3), (4, 4), (13, 3), (12, 4), (3, 13), (4, 12), (13, 13), (12, 12)]:
        p.dot(x, y, "#f2a24a")
    return p.outline(INK)


def moon():
    p = Px(15, 15)
    yy, xx = np.mgrid[0:15, 0:15]
    m = (np.hypot(xx - 7, yy - 7) <= 5.6) & (np.hypot(xx - 10, yy - 5) > 4.6)
    p.fill(m, "#f6efc9"); p.fill(m & (xx < 4), "#ffffff"); p.dot(5, 10, "#cfc592"); p.dot(7, 11, "#cfc592")
    return p.outline(INK)


def engine():
    p = art(["..GGGGGGGG.", ".EeeeeeeeeE", "yeCCeyyeyye", "yeCCeyyeyye", "ttttttttttt", "eeeeeeeeeee", ".kk.kk.kkk."])
    a = p.a
    a[(a[..., :3] == rgb(C["e"])).all(2), :3] = rgb("#1f6a74")
    a[(a[..., :3] == rgb(C["E"])).all(2), :3] = rgb("#2f8f98")
    return p


def carriage():
    p = art([".GGGGGGGG.", "EEEEEEEEEE", "eyyeyyeyye", "eyyeyyeyye", "tttttttttt", "eeeeeeeeee", ".kk....kk."])
    a = p.a
    a[(a[..., :3] == rgb(C["e"])).all(2), :3] = rgb("#1f6a74")
    a[(a[..., :3] == rgb(C["E"])).all(2), :3] = rgb("#2f8f98")
    return p


def planes():
    """eight directions, clockwise from north"""
    north = art([".....WW.....", ".....WW.....", "....WCCw....", "....WWWw....", "....WWWw....", "..WWWWWww...".replace("...", "ww.", 1)[:12], "WWWWWWWwwwww", "RR..WWWw..rr", "....WWWw....", "....WWWw....", "...RWWWwr...", "..RR.WW.rr.."])
    diag = art([".........WWW", "........WCCW", ".RR....WWCWW", ".WWW..WWWWW.", "..WWWWWWWW..", "...WWWWWW...", "....WWWWww..", "...WWWWWwww.", "R.WWWW.wwwr.", "RRWWW...wwr.", ".RRW........", "..RR........"])
    out = []
    for i in range(4):
        out += [north.turned(-i), diag.turned(-i)]
    return out


def rowboat():
    return art([".....W......", "....WW......", "...WWWR.....", "..WWWWRR....", ".WWWWWRRR...", "......N.....", "nnnnnnnnnnnn", ".NNNNNNNNNN.", "..NNNNNNNN.."])


def sail(c):
    return art(["....K.....", "...WK.....", "..WWK" + c + "....", ".WWWK" + c + c + "...", "WWWWK" + c * 3 + "..", "....K.....", "NnnnnnnnN.", ".NNNNNNN.."])


def whale(f):
    rows = [["............", "............", "............", "............", "..bbbbbb....", ".bbbbbbbb..b", "bKbbbbbbbbbb", "wwwwbbbbbb.."], ["..C..C......", ".C.CC.C.....", "...CC.......", "............", "..bbbbbb...b", ".bbbbbbbb.bb", "bKbbbbbbbbb.", "wwwwbbbbbb.."], ["............", "............", "............", "............", "............", "............", "..........b.", "......bb.bb."]][f]
    return Px(12, 8).rows(0, 0, rows, C)


def nessie(f):
    return Px(18, 9).rows(0, f, [".GG...............", "GKGG..............", ".GGG....GGG.......", "..GG...GGGGG..GG..", "..GGG.GGGGGGG.GGG."], dict(C, G="#3f7f68", K="#1c2f3a"))


def cloud(w, seed):
    h = int(w * .5)
    p = Px(w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    r = np.random.default_rng(seed)
    foot = h - 2
    m = np.zeros((h, w), bool)
    t = np.zeros((h, w))
    lumps = [(.13, .20), (.30, .34), (.52, .46), (.72, .36), (.88, .22)] if w > 40 else [(.17, .27), (.40, .41), (.66, .37), (.85, .25)]
    for cx, s in lumps if seed % 2 else [(1 - a, b) for a, b in lumps]:
        s *= h * (.92 + .2 * r.random())
        cx, cy = cx * w, foot - s * .78
        inside = np.hypot(xx - cx, yy - cy) <= s
        m |= inside
        t = np.where(inside, np.maximum(t, .62 - ((xx - cx) * .30 + (yy - cy) * .85) / s * .62), t)
    m |= (yy > foot - 3) & (yy <= foot) & (xx > w * .05) & (xx < w * .95)
    m &= yy <= foot
    p.fill(m, dither(np.clip(np.maximum(t, .1) - np.clip((yy - foot + 4) / 9, 0, .5), 0, 1), ["#a9c6e2", "#cfe2f3", "#f3f9fd", "#ffffff"], 2.6))
    return p


def pin():
    return art(["RRRRRRRRR", ".RRRRRRR.", "..RRRRR..", "...RRR...", "....R...."])


def badge():
    """little postcard that floats over places with photos: as small as it can be, the landmarks matter more"""
    return art(["WWWWWW", "WCCWRW", "WEEWWW", "WWWWWW"])


def glass():
    """the magnifying glass over our house: there is more to see"""
    return art(["..WWW....", ".WCCCW...", "WCCKCCW..", "WCKKKCW..", "WCCKCCW..", ".WCCCWN..", "..WWWNNN.", "......NNN", ".......N."])


def port():
    return art([".RRR.", "RRWRR", "RWWWR", "RRWRR", ".RRR."])


def puff(r):
    p = Px(9, 9)
    p.ellipse(4, 4, r, r, "#eef1fa")
    if r > 1.6:
        p.ellipse(3.4, 3.4, r * .55, r * .55, "#ffffff")
    return p


def all_sprites():
    s = {n: f() for n, f in dict(crete=crete, amsterdam=amsterdam, paris=paris, prague=prague, vasa=vasa, tenerife=tenerife, london=london, castle=neuschwanstein, cruise=cruise, liner=liner,
                                 tram=tram, church=church, hillcastle=hillcastle, chapel=chapel, lakechurch=lakechurch, walled=walled, bran=bran, luzzu=luzzu, camel=camel, dubai=dubai, pisa=pisa,
                                 moose=moose, caleche=caleche, crayfish=crayfish, portofino=portofino, ibiza=ibiza, mosque=mosque, hohewand=hohewand, peak=peak, basalt=basalt, bari=bari, orava=orava, krakow=krakow, brandenburg=brandenburg, engine=engine, carriage=carriage, rowboat=rowboat, pin=pin, badge=badge, glass=glass, port=port, pack=pack).items()}
    s["liner-left"] = s["liner"].flipped()
    s["engine-right"], s["rowboat-right"] = s["engine"].flipped(), s["rowboat"].flipped()
    for i, f in enumerate(planes()):
        s[f"plane{i}"] = f
    for i in range(4):
        s[f"geyser{i}"] = geyser(i)
    for i in range(3):
        s[f"traveller{i}"], s[f"whale{i}"], s[f"puff{i}"] = traveller(i), whale(i), puff(1.3 + i * .8)
    for i in range(2):
        s[f"mancha{i}"], s[f"dutchmill{i}"], s[f"home{i}"], s[f"nessie{i}"], s[f"cody{i}"] = mancha(i), dutchmill(i), home(i), nessie(i), cody(i)
    for look in LOOKS:
        for i in range(3):
            if look:
                s[f"me:{look}:{i}"] = traveller(i, look)
    s["stop"], s["stop-on"], s["sign"], s["passport"], s["sun"], s["moon"], s["lantern"] = stop(False), stop(True), sign(), passport(), sun(), moon(), lantern()
    s["sail0"], s["sail1"] = sail("R"), sail("B")
    for i, cs in enumerate([("#fff3d6", "#e2483d", "#b5353a"), ("#ffd25a", "#3da5b8", "#2a7f96"), ("#ffffff", "#f28a3c", "#c9662a")]):
        s[f"balloon{i}"] = balloon(cs)
    for i, w in enumerate((44, 32, 58)):
        s[f"cloud{i}"] = cloud(w, i + 3)
    for n in FLAGS:
        s[f"flag:{n}:0"], s[f"flag:{n}:1"] = flagpole(n, 0), flagpole(n, 1)
        s[f"cloth:{n}"] = flag(n)
    s.update(seasons.sprites(s))
    return {**s, **night.lamps(s)}


def build():
    s = all_sprites()
    x = y = shelf = 0
    width, spots = 256, {}
    for n in sorted(s, key=lambda n: (-s[n].h, n)):
        if x + s[n].w + 1 > width:
            x, y, shelf = 0, y + shelf + 1, 0
        spots[n] = (x, y)
        x += s[n].w + 1
        shelf = max(shelf, s[n].h)
    sheet = Px(width, y + shelf)
    for n, (sx, sy) in spots.items():
        sheet.paste(s[n], sx, sy)
    sheet.save_sheet(ROOT / "img" / "sprites.png")
    atlas = {n: [*spots[n], s[n].w, s[n].h] for n in s}
    js = ROOT / "js" / "sprites.js"
    kept = [l for l in js.read_text().splitlines() if l.startswith("window.STAMPS")] if js.exists() else []      # that line belongs to stamps.py
    js.write_text("\n".join(["// Made by tools/sprites.py. Do not edit by hand. name: [x, y, width, height] in img/sprites.png", "window.SPRITES = " + json.dumps(atlas, separators=(",", ":")) + ";", *kept]) + "\n")
    print("sprites", len(s), sheet.w, sheet.h)
    return s


if __name__ == "__main__":
    build()
