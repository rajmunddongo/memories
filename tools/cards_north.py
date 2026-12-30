"""Postcards from Prague, Linköping and the Hohe Wand."""
import math

import numpy as np

from pixelkit import B4, Px, dither, noise1, noise2, rgb
from poses import at_the_party, climber, kneeling
from scenery import *


def illusion():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.8, 1.5, 5)
    # a white room, seen towards one corner
    p.fill(xx < 22, dither(np.clip(.60 + (xx - 22) / 60 + (n1 - .5) * .10 - yy / 500, 0, 1), ["#b9bfc8", "#d0d5db", "#e4e7ea", "#f3f4f4"], 1.8))
    p.fill(xx >= 22, dither(np.clip(.86 - (xx - 22) / 260 + (n1 - .5) * .10 - yy / 420, 0, 1), ["#b9bfc8", "#d0d5db", "#e4e7ea", "#f6f6f4"], 1.8))
    p.rect(21, 0, 1, 98, "#c3c8d0")
    flat = lambda x: 98.5 + (x - 38) * .435 if x >= 22 else 96 + (22 - x) * .26        # where wall and floor meet
    line = np.array([flat(x) for x in range(96)])
    fl = yy >= np.round(line)[None, :]
    BR = ["#4a3020", "#6a4a30", "#866142", "#a37c56", "#bf9a70"]
    for y in range(90, 128):                                      # herringbone parquet
        k = (y - 52) / 76
        for x in range(96):
            if not fl[y, x]:
                continue
            u, v = (x - 40) / k + 240, 150 / k                    # position on the floor
            col = math.floor(u / 15)
            side = 1 if col % 2 else -1
            a = v * .62 + side * (u % 15) * .8
            plank = math.floor(a / 7.5)
            seam = (a / 7.5 - plank) < .13 / k or (u % 15) < .9
            t = .52 + side * .10 + (noise1(400, 1.0, 7)[(plank * 5 + col * 11) % 390] - .5) * .34 - (.30 if seam else 0) + (n1[y, x] - .5) * .10
            p.dot(x, y, pick(BR, t, x, y))
    for x in range(96):                                          # skirting board
        y = int(round(flat(x)))
        p.rect(x, y - 6, 1, 6, "#eef0f2" if x >= 22 else "#d9dde2"); p.dot(x, y - 6, "#ffffff"); p.dot(x, y - 5, "#c3c8d0"); p.dot(x, y - 1, "#b9bfc8")
    p.rect(6, 48, 9, 15, "#fbfbfb"); p.rect(6, 48, 9, 1, "#dfe3e8"); p.rect(14, 48, 1, 15, "#c3c8d0")                    # the label
    p.poly([(11, 50), (14, 50), (12.5, 53)], "#2b2c3a"); p.rect(7, 50, 3, 1, "#8f96a8"); p.rect(7, 52, 3, 1, "#8f96a8"); p.rect(7, 54, 6, 4, "#6b6f7c"); p.rect(10, 54, 1, 4, "#fbfbfb"); p.rect(7, 59, 6, 1, "#8f96a8"); p.rect(7, 61, 5, 1, "#8f96a8"); p.rect(7, 64, 2, 2, "#4a4c5a")
    # papered panel with a thin wooden edge
    def quad(tl, tr, br, bl, c):
        p.poly([tl, tr, br, bl], c)
    quad((24, 4), (96, -14), (96, 100), (26, 82), "#5a3a26"); quad((25, 5.5), (96, -12), (96, 97.5), (27, 80), "#f0e2cc")
    paper = np.all(p.a[..., :3] == rgb("#f0e2cc").astype(np.uint8), -1)
    p.fill(paper, dither(.62 + (n1 - .5) * .22 - (xx - 24) / 400, ["#d9c6aa", "#eadbc2", "#f7ecd8"], 2))
    for y in range(4, 98, 5):
        for x in range(26 + (y // 5 % 2) * 3, 96, 6):
            if paper[y, x]:
                p.dot(x, y, "#d9c6aa")
    # the gilded frame: four bevelled sides
    O = [(40, 13), (95.5, -1), (92.5, 88), (41, 77)]
    I = [(46, 19), (86, 9), (85, 79), (46, 71)]
    quad(*[(x - 2, y + 2) for x, y in O], "#b9a88e")
    GO = ["#5a4418", "#8a6b26", "#b8953c", "#dcbd62", "#f5e3a0"]
    for i, base in enumerate((.86, .40, .30, .62)):               # top, right, bottom, left
        a, b, c, d = O[i], O[(i + 1) % 4], I[(i + 1) % 4], I[i]
        m = Px(96, 128); m.poly([a, b, c, d], "#000000")
        inside = m.a[..., 3] > 0
        nx, ny = b[1] - a[1], a[0] - b[0]
        dist = np.abs((xx - a[0]) * nx + (yy - a[1]) * ny) / math.hypot(nx, ny)
        p.fill(inside, dither(np.clip(base + .20 * np.sin(dist * 1.5 + .4) + (n1 - .5) * .22, 0, 1), GO, 2.2))
    for a, b in zip(O, O[1:] + O[:1]):
        p.line(*a, *b, "#f5e3a0")
    m = Px(96, 128); m.poly(I, "#000000")
    pic = m.a[..., 3] > 0
    p.fill(pic, dither(np.clip(.40 + (noise2(128, 96, 3.2, 14, 8) - .5) * .9 - np.abs(xx - 60) / 90, 0, 1), ["#14070d", "#2b0d18", "#451424", "#5f1e32"], 2.2))
    p.fill(pic & (yy < 21) & (xx > 70), "#b9a58c"); p.fill(pic & (yy >= 21) & (yy < 23) & (xx > 66), "#23140f"); p.fill(pic & (xx < 50), "#0f0a10")
    p.fill(pic & (yy > 55) & (xx > 74), dither(.4 + (n1 - .5) * .8, ["#0f0a10", "#241a1c", "#3a2a26"], 2)); p.ellipse(80, 63, 4.6, 3.0, "#8a2430"); p.rect(77, 61, 5, 1, "#c4505e"); p.dot(79, 63, "#ffd25a"); p.dot(82, 64, "#ffd25a")
    # the queen
    HR = ["#7a2f16", "#a94c22", "#d9793a", "#f2a65e"]
    hair = Px(96, 128); hair.poly([(59, 31), (62, 28), (67, 28), (70, 32), (72, 40), (75, 49), (76, 57), (74, 61), (71, 58), (70, 50), (66, 42), (63, 40)], "#000000")
    p.fill(hair.a[..., 3] > 0, dither(np.clip(.62 - (xx - 66) / 30 + (noise2(128, 96, 1.6, 6, 4) - .5) * .9, 0, 1), HR, 2.2))
    DR = ["#9d8f8c", "#c9bcb0", "#ebe1d4", "#fffaf0"]
    skirt = Px(96, 128); skirt.poly([(61, 54), (70, 54), (76, 78), (74, 78), (58, 75)], "#000000")
    p.fill(skirt.a[..., 3] > 0, dither(np.clip(.62 - (xx - 66) / 34 + .30 * np.sin((xx - 65) / np.maximum(.4, (yy - 46) / 26) * 1.35), 0, 1), DR, 2.4))
    body = Px(96, 128); body.poly([(61, 41), (68, 40), (72, 43), (72, 48), (70, 55), (61, 55), (60, 47)], "#000000")
    p.fill(body.a[..., 3] > 0, dither(np.clip(.72 - (xx - 64) / 22 + (n1 - .5) * .3, 0, 1), DR, 2.4))
    p.rect(61, 54, 9, 2, "#c98e2a"); p.dot(63, 54, "#ffe9a0"); p.dot(66, 55, "#ffe9a0"); p.dot(69, 54, "#8a5a1c"); p.rect(62, 41, 6, 1, "#dcbd62"); p.dot(64, 43, "#c98e2a"); p.dot(64, 44, "#ffe08a")
    p.rows(58, 31, ["..ssss", ".sssss", "bssbbs", "ssssss", "tsssss", ".tmsss", "..ssS.", "...sS."], dict(s="#f2cdb0", t="#ffe2cc", S="#d3a184", b="#7a4a34", m="#c4505e"))
    p.rect(59, 29, 9, 2, "#dcbd62"); p.rect(59, 29, 9, 1, "#fff0b8")
    for x in (60, 63, 66):
        p.dot(x, 28, "#fff0b8")
    for i in range(16):                                          # her arm in a wide sleeve
        f = i / 15
        x, y = 64 - 11 * f, 44 + 11 * f
        w = 5 - 2.4 * f
        p.rect(round(x - w / 2), round(y - w / 2), max(2, round(w)), max(2, round(w)), DR[3] if f < .8 else DR[2]); p.dot(round(x + w / 2), round(y + w / 2), DR[1])
    p.rect(54, 52, 3, 3, "#dcbd62"); p.dot(54, 52, "#fff0b8")
    drape = Px(96, 128); drape.poly([(57, 50), (63, 46), (65, 58), (67, 72), (67, 80), (65, 88), (63, 80), (62, 64)], "#000000")      # the sleeve hangs right out of the picture
    dm = drape.a[..., 3] > 0
    p.fill(dm, dither(np.clip(.50 - (xx - 63) / 10 + (noise2(128, 96, 1.4, 8, 6) - .5) * .7, 0, 1), ["#8f7a62", "#b9a284", "#d9c6a8", "#f2e6d0"], 2.2)); p.fill(dm & ~np.pad(dm, 1)[1:-1, 2:], "#dcbd62")
    p.rect(50, 55, 4, 3, "#f2cdb0"); p.rect(50, 57, 4, 1, "#d3a184")
    # and so does the sword, down to his shoulder
    for y in range(59, 82):
        x = round(49.5 - (y - 58) * .92)
        if 62 < y < 78:
            p.rect(x - 4, y + 5, 3, 1, "#d9c9b0")                  # its shadow on the paper
    for y in range(58, 82):
        x = round(49.5 - (y - 58) * .92)
        w = 4 if y < 78 else 3 if y < 80 else 2
        for i, c in enumerate(["#ffffff", "#dfe5ee", "#aab4c4", "#6b7486"][:w]):
            p.dot(x + i - 1, y, c)
    p.line(47, 55, 53, 61, "#6b7284"); p.line(47, 54, 53, 60, "#c9d1de"); p.rect(53, 53, 2, 2, "#8a6b26"); p.dot(54, 52, "#ffe08a")
    stand(p, kneeling(), 27, 124, .35, 1, 8)
    return p


CRAYFISH = [
    ".R............R.",
    "R.R..........R.R",
    "RrR..........RrR",
    ".RrR........RrR.",
    "..Rr...aa...rR..",
    "...Rr.a..a.rR...",
    "....RrRRRRrR....",
    "..r..RlRRr..r...",
    "...rrRlRRrrr....",
    "..r..RlRRr..r...",
    ".r.rrRRRRrrr.r..",
    "....r.rllr.r....",
    "......RRRr......",
    "......rllr......",
    "......RRRr......",
    ".....RrRRrR.....",
    "....RRR..RRR....",
]


def crayfish_party():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.8, 1.5, 5)
    rng = np.random.default_rng(6)
    # the garden behind the glass, late on a summer evening
    p.fill(yy >= 0, dither(np.clip(yy / 52, 0, 1), ["#1c4f9c", "#2f74c4", "#5fa2de", "#a9d2ee", "#e2ecdf"], 1.6))
    D = ["#0b1722", "#122632", "#1c3a42", "#2c5450"]
    for cx, cy, rx, ry in [(4, 30, 10, 14), (34, 20, 15, 15), (50, 14, 13, 14), (24, 38, 12, 9), (46, 36, 13, 10), (70, 14, 12, 15), (86, 10, 13, 14), (76, 32, 12, 9), (92, 30, 10, 12)]:
        bush(p, cx, cy, rx, ry, D, cx + cy)
    for _ in range(120):                                         # sky between the leaves
        x, y = int(rng.integers(20, 96)), int(rng.integers(2, 36))
        p.dot(x, y, ["#a9d2ee", "#5fa2de", "#e9f4ff"][int(rng.integers(0, 3))])
    p.rect(19, 38, 26, 13, "#5a5a52"); p.fill((xx >= 19) & (xx < 45) & (yy >= 38) & (yy < 51), dither(.5 + (n1 - .5) * .5 - (xx - 19) / 60, ["#3a3d3c", "#5a5a52", "#7d7a68"], 2))        # a house across the lawn
    p.poly([(17, 38), (32, 32), (47, 38)], "#2b2f36"); p.rect(24, 41, 6, 6, "#ffd98a"); p.rect(27, 41, 1, 6, "#5a5a52"); p.rect(24, 44, 6, 1, "#5a5a52"); p.rect(35, 41, 5, 6, "#33424c")
    p.fill((yy >= 50) & (yy < 72), dither(np.clip(.46 + (noise2(128, 96, 9, 2, 14) - .5) * .7 - (yy - 50) / 60, 0, 1), ["#143038", "#1f4648", "#2f6058", "#46806a"], 2))
    p.rect(12, 50, 26, 1, "#4a9ad8"); p.rect(12, 51, 26, 1, "#1f5c96")                           # a trampoline
    for x in (13, 24, 36):
        p.rect(x, 51, 1, 7, "#7f94a8")
    p.fill((yy >= 70) & (yy < 82), dither(np.clip(.5 + (n1 - .5) * .4, 0, 1), ["#24446e", "#33598c", "#4a76ac"], 2))
    for x in range(-10, 96, 6):
        p.line(x + 8, 70, x, 82, "#1a3456")
    r = np.hypot(xx - 84, yy - 38)
    p.fill((r < 7) & (B4[yy.astype(int) % 4, xx.astype(int) % 4] < (7 - r) / 5), "#f28a3c"); p.fill(r < 2.6, "#ffd98a"); p.fill(r < 1.4, "#ffffff"); p.rect(84, 41, 1, 20, "#1c2a33")      # a street lamp
    # white window frames, warm from the room
    FR = ["#a89c8c", "#cfc4b0", "#ece3d0", "#fffaea"]
    def bar(x, y, w, h):
        for j in range(h):
            for i in range(w):
                u = i / max(1, w - 1) if h > w else j / max(1, h - 1)
                p.dot(x + i, y + j, pick(FR, .92 - u * .75 + (n1[min(127, y + j), min(95, x + i)] - .5) * .1, x + i, y + j))
    bar(0, 0, 10, 82); p.rect(10, 0, 1, 82, "#6b6258"); p.rect(4, 40, 2, 6, "#3a3430"); p.rect(4, 46, 1, 3, "#8a8278")
    bar(58, 0, 7, 82); p.rect(65, 0, 1, 82, "#6b6258"); p.rect(61, 0, 1, 82, "#a89c8c"); bar(93, 0, 3, 82); p.rect(60, 44, 1, 5, "#3a3430")
    bar(10, 11, 48, 4); p.rect(10, 15, 48, 1, "#6b6258"); bar(66, 11, 28, 4); p.rect(66, 15, 28, 1, "#6b6258"); p.rect(0, 0, 96, 3, "#ece3d0"); p.rect(0, 3, 96, 1, "#a89c8c")
    for y in range(16, 48, 2):                                   # the cord of the blind
        p.dot(13, y, "#ece3d0"); p.dot(56, y + 4, "#ece3d0")
    # wicker chair
    p.fill((xx < 22 + (yy - 70) * .1) & (yy > 62 + np.abs(xx - 8) * .3) & (yy < 128), dither(.4 + (((xx + yy) % 3 == 0) * .4) + (n1 - .5) * .3, ["#14161e", "#23262f", "#3a3f4c"], 2))
    man = at_the_party()
    p.paste(man, 15, 22)
    # a wooden garden table
    WD = ["#6b4f36", "#8f6d4b", "#b48f66", "#d3b083", "#ecd1a6"]
    top = 79
    for y in range(top, 128):
        k = (y - 40) / 88
        for x in range(96):
            u = (x - 52) / k
            if u < -62 - (y - top) * .1:
                continue
            plank = math.floor(u / 15 + 20)
            seam = (u / 15 + 20) % 1 < .07 / k
            t = .58 + (noise1(60, 1.0, 3)[plank % 50] - .5) * .35 + (noise2(128, 96, 1.6, 9, 24)[y, x] - .5) * .45 - (.5 if seam else 0) + (.2 if y == top else 0)
            p.dot(x, y, pick(WD, t, x, y))
    p.rect(8, top, 88, 1, "#ecd1a6"); p.rect(8, top + 1, 88, 1, "#8f6d4b")
    # a woven mat, two plates, and the guests of honour
    cx, cy = 53, 105
    m = ((xx - cx) / 30) ** 2 + ((yy - cy) / 15) ** 2
    p.fill(m <= 1.06, "#6b5638"); p.fill(m <= 1, dither(.55 + .32 * np.sin(np.sqrt(m) * 34) + (n1 - .5) * .4, ["#7d6844", "#a38b5e", "#c9b283", "#e6d4aa"], 2.4))
    for rx, ry, dy, a in [(23, 11, 0, "#b9b4ae"), (22, 10.2, -1, "#ffffff"), (18.6, 8.2, -1, "#dcd9d6"), (16.6, 7.6, -2.4, "#a8a4a4"), (16, 7.0, -3, "#ffffff"), (12.6, 5.0, -2.6, "#ebe8e4")]:
        p.fill(((xx - cx) / rx) ** 2 + ((yy - cy - dy) / ry) ** 2 <= 1, a)
    RD = dict(R="#d8322c", r="#a81f22", l="#ff7a5a", a="#7a1418")
    c1 = Px(16, 17).rows(0, 0, CRAYFISH, RD)
    for x0, y0, lean in ((36, 91, .22), (55, 92, -.22), (46, 93, 0)):
        for shade in (1, 0):                                      # first the shadow on the china
            for j in range(17):
                for i in range(16):
                    if c1.a[j, i, 3]:
                        X, Y = x0 + i + round((8 - j) * -lean) + shade, y0 + j + shade
                        if shade:
                            p.dot(X, Y, "#c4b4ae")
                        else:
                            p.a[Y, X] = c1.a[j, i]
    for x, y in [(41, 111), (44, 112), (60, 111)]:                # a sprig of dill
        p.line(x, y, x + 4, y - 3, "#4f9a3f"); p.dot(x + 2, y - 3, "#7fc24f"); p.dot(x + 4, y - 1, "#7fc24f")
    # song sheet, paper napkin, knives, a can and a bottle
    p.poly([(0, 118), (22, 109), (44, 128), (0, 128)], "#f6f4ee"); p.line(0, 118, 22, 109, "#ffffff"); p.line(22, 109, 44, 128, "#b9b4ae")
    for i in range(7):
        p.line(6 + i * 3.4, 119 + i * 1.4 - 2, 15 + i * 3.6, 115.4 + i * 1.7 - 2, "#8d95ad" if i else "#3a3f55")
    p.rect(4, 122, 3, 3, "#d8322c"); p.dot(5, 121, "#d8322c"); p.dot(8, 125, "#8d95ad")
    p.poly([(68, 82), (84, 81), (87, 90), (70, 91)], "#ffffff"); p.line(70, 91, 87, 90, "#b9b4ae")
    for x, y in [(71, 83), (77, 83), (73, 87), (80, 86)]:
        p.rows(x, y, ["r.r", ".r.", "rrr"], dict(r="#e0453a"))
    p.line(26, 97, 33, 104, "#fffaea", 2); p.line(33, 105, 38, 112, "#c9d1de", 2); p.line(21, 104, 29, 110, "#d8322c", 2); p.line(29, 111, 38, 119, "#c9d1de", 2)
    p.rect(74, 71, 8, 12, "#c98e2a"); p.fill((xx >= 74) & (xx < 82) & (yy >= 71) & (yy < 83), dither(.75 - (xx - 74) / 10, ["#8a5a1c", "#c98e2a", "#f0c55a", "#fff0b8"], 2)); p.rect(74, 70, 8, 1, "#dfe5ee"); p.rect(75, 69, 6, 1, "#aeb7c6")
    BT = ["#0f1a12", "#1c3320", "#2f5230", "#5a8a4a"]
    b = Px(96, 128); b.poly([(86, 78), (91, 78), (91, 90), (96, 100), (96, 128), (79, 128), (79, 100), (85, 91)], "#000000")
    p.fill(b.a[..., 3] > 0, dither(np.clip(.55 - (xx - 79) / 24 + (n1 - .5) * .2, 0, 1), BT, 2.2)); p.rect(82, 101, 1, 26, "#9fc78a"); p.rect(87, 79, 1, 10, "#9fc78a"); p.rect(86, 76, 5, 3, "#c98e2a"); p.rect(86, 76, 5, 1, "#ffe08a")
    p.rect(80, 108, 16, 13, "#1b1a22"); p.rect(80, 108, 16, 1, "#dcbd62"); p.rect(80, 120, 16, 1, "#dcbd62"); p.ellipse(89, 114, 4, 3.4, "#d9c84a"); p.rect(87, 112, 2, 1, "#fff6a8")
    return p


def hohe_wand():
    p = Px(96, 128)
    yy, xx = grid(p)
    rng = np.random.default_rng(6)
    p.fill(yy >= 0, dither(yy / 26, ["#2f74cc", "#4a90e0", "#7ab4ee", "#b9daf6"], 1.6))
    LIME = ["#3b3f4a", "#5c616c", "#858a92", "#adb1b4", "#d3d5d2", "#f4f4ee"]

    def crag(points, seed, base=.5, tilt=.5, ramp=LIME, light=(.9, .75), big=11, rough=1.0):
        """a rock face: facets of a random relief, lit from the upper right"""
        m = Px(96, 128); m.poly(points, "#000000")
        inside = m.a[..., 3] > 0
        u, v = xx + yy * tilt, yy - xx * tilt * .3
        def relief(sx, sy, s):
            r_ = np.random.default_rng(s).random((160, 160))
            gx, gy = u / sx + 40, v / sy + 40
            i, j = np.floor(gx).astype(int), np.floor(gy).astype(int)
            f, g = gx - i, gy - j
            return (r_[j % 160, i % 160] * (1 - f) + r_[j % 160, (i + 1) % 160] * f) * (1 - g) + (r_[(j + 1) % 160, i % 160] * (1 - f) + r_[(j + 1) % 160, (i + 1) % 160] * f) * g
        h = relief(big, big * 1.7, seed) * big * .9 + relief(big * .45, big * .8, seed + 1) * big * .42 + relief(2.4, 3.6, seed + 2) * 1.5 * rough
        gy, gx = np.gradient(h)
        t = base + (gx * light[0] - gy * light[1]) * .42
        t = np.where(np.abs(gx) + np.abs(gy) > 2.4, t - .16, t)
        p.fill(inside, dither(np.clip(t, 0, 1), ramp, 2.4))
        return inside

    crag([(56, 9), (61, 6), (68, 5), (74, 6), (78, 10), (78, 16), (56, 16)], 3, .62, .2, ["#7d8896", "#a1abb5", "#c9d0d5", "#e9ecec"])       # the summit
    FD = ("#10251c", "#1c3b2a", "#335a3a")
    for x, y, h in [(40, 14, 14), (46, 12, 13), (52, 14, 12), (57, 18, 11), (64, 18, 13), (70, 20, 15), (76, 20, 14), (82, 24, 18), (89, 24, 17), (95, 26, 20), (67, 26, 13), (74, 30, 16), (80, 34, 18), (87, 36, 19), (94, 38, 20), (84, 44, 16), (92, 48, 18)]:
        fir(p, x, y, h, FD, None, .36, x)
    bush(p, 87, 30, 6, 6, ["#3f6a26", "#6f9a34", "#a5c948", "#d9ec78"], 4); bush(p, 53, 14, 6, 4, ["#24452b", "#3f6a36", "#5f8f45"], 6)
    # the walls
    crag([(0, 40), (30, 44), (40, 52), (60, 60), (60, 128), (0, 128)], 17, .40, .3, LIME[:5])
    crag([(28, 0), (35, 2), (40, 9), (41, 24), (40, 40), (34, 50), (24, 56), (10, 60), (0, 64), (0, 40), (26, 30)], 11, .60, .3)
    crag([(50, 14), (60, 13), (65, 17), (68, 25), (76, 31), (84, 34), (90, 40), (96, 41), (96, 128), (34, 128), (34, 60), (44, 40), (48, 26)], 21, .52, .45)
    crag([(84, 34), (90, 34), (96, 38), (96, 92), (90, 70), (86, 50)], 33, .30, .7, LIME[:4])
    # the gully with its earth and a bleached root
    g = Px(96, 128); g.poly([(38, 44), (46, 42), (48, 50), (44, 60), (52, 70), (40, 76), (24, 74), (32, 58)], "#000000")
    p.fill(g.a[..., 3] > 0, dither(np.clip(.5 + (noise2(128, 96, 4, 3, 9) - .5) * .9, 0, 1), ["#4a3426", "#6f5038", "#94704e", "#b9936a"], 2.2))
    for a, b in [((47, 44), (45, 50)), ((45, 50), (42, 55)), ((42, 55), (39, 57))]:
        p.line(*a, *b, "#e9e0d0"); p.line(a[0] + 1, a[1], b[0] + 1, b[1], "#a89a88")
    bush(p, 38, 57, 6, 4, ["#1f4a22", "#3a7a2e", "#6fb03c", "#b5dc5c"], 8); bush(p, 60, 66, 2.6, 2.2, ["#3f6a26", "#6f9a34", "#a5c948"], 3); bush(p, 68, 40, 3, 2.6, ["#5a6a2c", "#8a9a3c", "#b9c45a"], 5)
    for _ in range(46):                                          # tufts in the cracks
        x, y = int(rng.integers(30, 96)), int(rng.integers(44, 122))
        p.rect(x, y, 2, 1, "#5f7f34"); p.dot(x, y - 1, "#93b84e")
    # a pine growing out of the wall
    p.line(75, 72, 76, 60, "#3a2a24", 2); p.line(76, 60, 74, 48, "#3a2a24"); p.line(77, 60, 75, 48, "#5c463a"); p.line(76, 58, 84, 52, "#3a2a24"); p.line(75, 66, 84, 68, "#3a2a24"); p.line(75, 54, 70, 51, "#3a2a24")
    for x, y, r_ in [(74, 46, 5), (80, 43, 5), (85, 51, 4), (70, 51, 4), (78, 56, 4), (84, 67, 4), (72, 61, 3)]:
        for _ in range(int(r_ * 9)):
            a, d = rng.random() * 6.28, r_ * math.sqrt(rng.random())
            X, Y = x + math.cos(a) * d * 1.3, y + math.sin(a) * d * .6
            p.line(X, Y, X + 1, Y - 2, ["#24452b", "#3f6a36", "#6a9446"][int(rng.integers(0, 3))])
    # sunlit leaves hanging in from the left
    for a, b in [((0, 20), (22, 14)), ((22, 14), (40, 26)), ((10, 17), (30, 34)), ((0, 36), (18, 30)), ((4, 60), (5, 34))]:
        p.line(*a, *b, "#3a2a20")
    LV = ["#1d3f1c", "#3a6f25", "#6fa232", "#a9cf45", "#e2f07c"]
    for cx, cy, rx, ry in [(4, 6, 12, 9), (18, 4, 11, 8), (28, 12, 10, 7), (10, 18, 13, 8), (24, 22, 11, 7), (36, 26, 8, 6), (6, 30, 11, 7), (20, 33, 9, 6), (42, 33, 5, 4), (32, 36, 5, 4)]:
        bush(p, cx, cy, rx, ry, LV, cx + cy, ["#e2f07c", "#1d3f1c"])
    for cx, cy, rx, ry in [(4, 56, 8, 8), (2, 70, 9, 8), (10, 72, 5, 5)]:
        bush(p, cx, cy, rx, ry, LV[:4], cx + cy)
    # the ledge in front
    WARM = ["#3f332c", "#69564a", "#937c69", "#bca78f", "#e0d2ba", "#f9f1de"]
    crag([(0, 80), (10, 78), (20, 84), (32, 92), (42, 104), (48, 116), (50, 128), (0, 128)], 41, .56, -.3, WARM, (.8, .9), 9, 1.2)
    crag([(32, 95), (44, 97), (56, 99), (61, 105), (76, 107), (82, 114), (87, 128), (44, 128), (38, 112)], 47, .50, .3, WARM[:5], (.8, .9), 7, 1.2)
    for x, y in [(34, 96), (30, 104), (12, 90), (44, 121), (56, 118), (20, 88)]:
        for i in range(5):
            p.line(x + i, y, x + i + int(rng.integers(-2, 3)), y - int(rng.integers(3, 7)), ["#4c7a2c", "#7fae3c", "#b9d95c"][i % 3])
    p.poly([(22, 128), (25, 118), (28, 116), (28, 128)], "#4c7a2c"); p.poly([(30, 128), (32, 119), (36, 116), (35, 128)], "#6f9a34"); p.line(26, 128, 27, 118, "#a5c948"); p.line(33, 128, 35, 118, "#c9e06a")      # leaves at the very front
    p.ellipse(9, 124, 3.4, 2.6, "#6b4a30"); p.ellipse(8, 123, 2, 1.4, "#a5784e"); p.dot(8, 122, "#d3a878")                                             # a pine cone
    man = climber()
    sh = ((xx - 50) / 15) ** 2 + ((yy - 102) / 3.4) ** 2
    p.fill((sh < 1) & (B4[yy.astype(int) % 4, xx.astype(int) % 4] < 1.7 - sh * 1.4), "#4a3a34"); p.fill((((xx - 70) / 8) ** 2 + ((yy - 107) / 1.8) ** 2) < 1, "#4a3a34")
    p.paste(man, 34, 60)
    return p
