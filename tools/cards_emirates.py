"""Postcards from the Emirates."""
import math

import numpy as np

from pixelkit import B4, Px, dither, fractal1, noise1, noise2, rgb
from poses import OUTFITS, her, in_the_sand, leaning
from scenery import *


def dome(p, cx, foot, r, ramp, tall=1.12, ribs=0, neck=2, gold=True):
    """a white dome standing on a drum; foot is the lowest row of the dome"""
    h = r * tall
    for j in range(int(h) + 1):
        f = j / h                                    # 0 at the foot, 1 at the top
        hw = r * (1.03 * math.sqrt(max(0, 1 - max(0, f - .22) ** 2 / .61)) - (.07 if f < .10 else 0))
        y = foot - j
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            u = (x - cx) / max(1, hw)
            t = .80 - (u + .35) ** 2 * .42 - max(0, u) * .22 - (1 - f) * .10
            if ribs and (j % ribs == 0):
                t -= .10
            p.dot(x, y, pick(ramp, t, x, y))
    if gold:
        top = foot - int(h)
        s = max(3, int(r * .42))
        for j in range(s):                           # a slim spire, wider at its foot
            w = 3 if (j < 2 and r > 8) else 1
            p.rect(cx - w // 2, top - 1 - j, w, 1, "#c98e2a" if j < 2 else "#e5b04a")
        p.dot(cx, top - s, "#fff0b8")
        if r > 8:
            p.dot(cx - 1, top - 1, "#ffe08a"); p.dot(cx - 1, top - 2, "#f0bd52")


def grand_mosque():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 2.2, 1.7, 3)
    sky(p, ["#6f9fdc", "#8db5e4", "#b2cce9", "#d6dfe6", "#f1e6cf", "#fbe3b4"], 84, 1.5)
    W = ["#8f8fa6", "#b3b0bd", "#d3cbc9", "#ece1d0", "#fbf2e0", "#fffdf4"]
    # minaret and the domes, the furthest first
    for x, w, y0, y1 in [(0, 5, 0, 24), (0, 7, 24, 27), (0, 4, 27, 58)]:
        for i in range(w):
            for y in range(y0, y1):
                p.dot(x + i, y, pick(W, .72 - i / 9 + (.12 if (y + i) % 5 == 0 else 0), x + i, y))
    p.rect(0, 24, 7, 1, "#8f8fa6"); p.rect(0, 23, 7, 1, "#fbf2e0"); p.rect(0, 10, 6, 1, "#8f8fa6"); p.rect(0, 9, 6, 1, "#fbf2e0")
    for y in (13, 17, 30, 36):
        p.rect(1, y, 1, 3, "#8f8fa6"); p.rect(3, y, 1, 3, "#8f8fa6")
    dome(p, 7, 55, 5, W)
    dome(p, 17, 52, 6.6, W)
    dome(p, 30, 48, 8.8, W, ribs=4)
    dome(p, 51, 40, 11.8, W, ribs=4)
    dome(p, 88, 29, 18, W, ribs=5)
    st = Street(p, -50, 78)
    TOP, D, S0 = 57, .19, 1.035
    IN = ["#5d5a72", "#7c778b", "#a29aa3", "#c8bcb6"]

    def wall(i, n, v, h, x, y):
        k = st.k(x, 1)
        s = 1 / k
        a = (s - S0) / D
        c, f = math.floor(a), a - math.floor(a)
        u = f * 2 - 1                                # -1 at the near column, 1 at the far one
        light = .80 - (s - 1) * .10
        if h < 15:                                   # between the columns
            near = abs(u) > .74
            if near:
                side = .16 if (u > 0) else -.08
                if h > 10.4:
                    return pick(["#8a5a1c", "#c98e2a", "#f0bd52", "#ffe9a0"], .42 + side * 2 + (.3 if (int(h * 2) + x) % 3 == 0 else 0), x, y)
                if h > 9.6:
                    return "#8a5a1c"
                if h < -2.6:
                    return pick(W, .55 + side, x, y)
                if n1[y, x] > .70 and k > .55:
                    return "#8c7d92"
                return pick(W, light + side - .05, x, y)
            depth = (abs(u) < .40) and h > 2 and (c % 2 == 0)
            if h < -1.5:
                return "#d9cdbf"
            if depth:
                return "#f4e8cf" if h < 11 else "#c8bcb6"
            return pick(IN, .30 + (h + 4) / 40 + (n1[y, x] - .5) * .5, x, y)
        half = .66 if h < 18 else .82 * math.sqrt(max(0, 1 - ((h - 24.5) / 10.6) ** 2)) if h > 24.5 else .82 * math.sqrt(max(0, 1 - ((h - 24.5) / 11.5) ** 2))
        if h < 35.2 and abs(u) < half:               # the horseshoe arch, with its thickness showing on the far side
            if u > half - .26 and h > 17:
                return pick(W, .36 + (h - 15) / 60, x, y)
            if h > 31:
                return pick(IN, .10, x, y)
            lit_ = (abs(u + .12) < .26) and h < 23 and c % 2 == 0
            return "#e9dcc6" if lit_ else pick(IN, .24 + (.24 if h < 22 else 0) + (n1[y, x] - .5) * .35, x, y)
        if h < 36.8 and abs(u) < half + .16 and h > 17:
            return pick(W, light - .16, x, y)        # a carved rim around it
        if h > TOP - 2.4:
            return pick(W, .98, x, y)
        if h > TOP - 4:
            return pick(W, .30, x, y)
        stone = (int(s * 42 + h * .42) % 6 == 0) or (int(s * 42 - h * .42 + 400) % 6 == 0)
        return pick(W, light - (.17 if stone else 0) + (n1[y, x] - .5) * .14, x, y)
    st.panel(1, 1, 3.02, -4.6, TOP, wall)
    for j in range(40):                              # the row of carved merlons along the top
        s = 1.0 + j * .052
        x = st.x(s, 1)
        k = 1 / s
        y = 78 - TOP * k
        w, h = max(1, round(3.4 * k)), max(1, round(6.4 * k))
        for i in range(w):
            hh = h if abs(i - (w - 1) / 2) < .6 else max(1, h - 2)
            p.rect(x + i, y - hh + 1, 1, hh, pick(W, .92 - i * .16, int(x) + i, int(y)))
        if w >= 3:
            p.dot(x + 1, y - h // 2 + 1, "#b3b0bd")
    # the pool, with the columns upside down in it
    base = lambda x: 78 + 4.6 * st.k(x, 1)
    edge = lambda x: 86 + 24 * (x / 96) ** 1.08
    NV = ["#101d45", "#1b2f66", "#2f4c8a", "#5572a8", "#8ea3c4"]
    for x in range(96):
        b, e = base(x), edge(x)
        k = st.k(x, 1)
        a = (1 / k - S0) / D
        u = (a - math.floor(a)) * 2 - 1
        for y in range(int(round(b)), int(round(e)) + 1):
            d = (y - b) / k
            sway = .10 * math.sin(y * 1.7)
            h = d - 4
            if d < 2.2:
                c = "#fffdf4" if d < 1.2 else "#c9c0bd"
            elif abs(u + sway) > .72 and h < 15 and (y % 3 or n1[y, x] > .45):
                c = "#c98e2a" if 10 < h < 15 else pick(W, .62 - h * .012, x, y)
            elif h > 15 and h < 38 and abs(u + sway) > .9 * math.sqrt(max(0, 1 - ((h - 24) / 12) ** 2)) and y % 4 != 1:
                c = pick(W, .30 + (n1[y, x] - .5) * .3, x, y)
            else:
                c = pick(NV, .22 + (n1[y, x] - .5) * .7 + (.12 if (x + 2 * y) % 7 == 0 else 0), x, y)
            p.dot(x, y, c)
        t = 3 + 4.5 * x / 96                         # marble kerb
        for y in range(int(round(e)), int(round(e + t)) + 1):
            f = (y - e) / t
            p.dot(x, y, "#fffdf4" if f < .34 else pick(W, .62 - f * .20, x, y))
        p.dot(x, round(e + t) + 1, "#8f8fa6")
    for x in (24, 47, 71):
        p.rect(x, edge(x) + 2, 1, 2 + 4.5 * x / 96, "#b3b0bd")
    lawn = np.array([edge(x) + 3 + 4.5 * x / 96 + 2 for x in range(96)])
    m = yy >= np.round(lawn)[None, :]
    p.fill(m, dither(.36 + (noise2(128, 96, 5, 2, 6) - .5) * .9 + (noise2(128, 96, 1.4, 1.2, 8) - .5) * .5, ["#2f4a26", "#456632", "#648540", "#8fa752"], 2.4))
    p.poly([(0, 116), (13, 128), (0, 128)], "#c9bfae"); p.line(0, 116, 13, 128, "#e6dccb")
    for x, y, c in [(59, 81, "#2b2c3a"), (62, 81, "#6b5140"), (79, 82, "#c9b79a"), (76, 81, "#2b2c3a")]:       # visitors between the columns
        p.rect(x, y - 5, 2, 5, c); p.rect(x, y - 7, 2, 2, "#8a5a44")
    stand(p, lit(OUTFITS["mosque"](), "#fff1cf", -1), 31, 124, .32, 1, 4)
    return p


def etihad_towers():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 2.2, 1.7, 5)
    p.fill(yy >= 0, dither(yy / 84, ["#4f86dc", "#6f9fe8", "#98bdf2", "#c3daf6", "#e3edf6"], 1.5))

    def tower(lx, rx, top, bottom, ramp, light, floors=2, lines=0, shine=None):
        """lx and rx give the left and right edge for every height, top the slanted roof"""
        for y in range(0, bottom):
            f = y / bottom
            a, b = lx(f), rx(f)
            for x in range(int(round(a)), int(round(b)) + 1):
                if y < top(x):
                    continue
                u = (x - a) / max(1, b - a)
                t = light(u, f) + (n1[y, min(95, max(0, x))] - .5) * .16
                if y % floors == 0:
                    t += .10
                if lines and (x - int(a)) % lines == 0:
                    t -= .12
                if shine:
                    t += shine(x, y, u, f)
                p.dot(x, y, pick(ramp, t, x, y))

    GL = ["#0f2c5e", "#1f4b8f", "#3a73ba", "#6ba3d6", "#a9d0ec", "#e3f3fa"]
    STEEL = ["#26304a", "#46536f", "#74829a", "#a7b3c4", "#dfe5ec"]
    # the tower at the back left, then the pair in the middle, then the tall one
    tower(lambda f: 17 - 1.2 * math.sin(f * 2.4), lambda f: 25, lambda x: 15 + max(0, 19 - x) * .2 + max(0, x - 19) * .55, 90, GL, lambda u, f: .52 - u * .10 + .12 * math.sin(f * 5), 3)
    tower(lambda f: 24.6, lambda f: 26.6, lambda x: 19, 90, STEEL, lambda u, f: .30, 2)
    tower(lambda f: 28 + 2.0 * math.sin(f * 3.0), lambda f: 36, lambda x: 14.5 + (x - 28) * .16, 92, STEEL, lambda u, f: .20 if u < .86 else .92, 9, 0, lambda x, y, u, f: .62 if y % 2 == 0 and .12 < u < .86 else 0)
    p.line(28, 14, 30, 60, "#eef2f6")
    tower(lambda f: 37 - 1.6 * math.sin(f * 3.0), lambda f: 50, lambda x: 13 + abs(x - 43) * .34 + (2.6 if x > 45 else 0), 94, STEEL, lambda u, f: .26, 9, 0, lambda x, y, u, f: .45 if y % 2 == 0 else 0)
    tower(lambda f: 42.5 - 4.2 * math.sin(min(1, f * 1.7) * 1.55), lambda f: 47 - .6 * f, lambda x: 12.6 + abs(x - 42.5) * 1.2, 94, GL, lambda u, f: .74 - u * .30 + .10 * math.sin(f * 7), 3, 0, lambda x, y, u, f: -.42 if (.40 < f < .82 and .55 < u and noise1(200, 1.0, 4)[(x * 3) % 190] * 30 + 40 < y) else 0)
    tower(lambda f: 45 + .8 * f, lambda f: 48.6, lambda x: 13 + (x - 45) * 1.3, 94, ["#0f2c5e", "#2a4f86", "#7f9cc0", "#d3e0ec"], lambda u, f: .55 + .3 * math.sin(f * 9), 3)
    p.rect(49, 19, 2, 74, "#26304a"); p.rect(50, 19, 1, 74, "#a7b3c4")
    tower(lambda f: 54.4 - .5 * math.sin(f * 3), lambda f: 63.5 + 3.4 * math.sin(min(1, f * 1.4 + .06) * 1.9), lambda x: 3.6 + abs(x - 58.4) * (1.7 if x < 58.4 else .28), 92, GL, lambda u, f: .60 - u * .16 + .10 * math.sin(f * 5 + 1), 3, 0,
          lambda x, y, u, f: -.30 if (f > .36 and noise1(200, 1.0, 9)[(x * 5) % 190] * 46 + 34 < y and u < .55 and f < .9) else 0)
    tower(lambda f: 59.2 + 5.2 * math.sin(min(1, f * 1.5) * 1.5), lambda f: 63.5 + 3.4 * math.sin(min(1, f * 1.4 + .06) * 1.9), lambda x: 5 + (x - 59) * .1, 92, GL, lambda u, f: .24 + .08 * math.sin(f * 8), 3)
    # the round hotel and its red neighbours
    p.rect(74, 11, 1, 9, "#8a93a6")
    tower(lambda f: 72 + .4 * math.sin(f * 3), lambda f: 84, lambda x: 21 + abs(x - 78) * .10, 92, STEEL, lambda u, f: .22 + .38 * math.exp(-((u - .30) / .22) ** 2), 9, 0, lambda x, y, u, f: .34 if y % 2 == 0 else 0)
    p.rect(72, 18, 13, 1, "#dfe5ec"); p.rect(72, 22, 13, 1, "#74829a")
    for x in range(72, 85, 2):
        p.rect(x, 19, 1, 3, "#c6cedb")
    RED = ["#5d2a2a", "#8f4038", "#b85c48", "#d88466", "#f0ac86"]
    tower(lambda f: 82 + 1.4 * (1 - f) ** 2 * 6, lambda f: 96, lambda x: 30 + max(0, 88 - x) * 1.1 + max(0, 0), 92, RED, lambda u, f: .52 - u * .2, 3, 3)
    tower(lambda f: 86, lambda f: 92, lambda x: 28 + abs(x - 89) * .25, 60, RED, lambda u, f: .32 + (.25 if u < .3 else 0), 2, 2)
    p.rect(88, 43, 6, 8, "#3a5a86"); p.rect(88, 43, 6, 1, "#7fa3cc"); p.rect(88, 47, 6, 1, "#29436a")
    # green behind the parapet
    for x in range(26, 60, 3):
        bush(p, x, 78 + (x % 5) // 2, 3.4, 3, ["#2f5a30", "#5a8a3c", "#9ab84e"], x)
    # red granite: a pier with a bowl on either side, a lower wall with pointed niches between them
    GR = ["#5a2c26", "#84443a", "#ab6350", "#cd8569", "#e8a988", "#f8cba8"]
    def granite(m, base, slope=0.0):
        p.fill(m, dither(np.clip(base + (noise2(128, 96, 1.2, 1.1, 9) - .5) * .34 + (noise2(128, 96, 9, 5, 19) - .5) * .30 + slope * (xx - 48) / 96, 0, 1), GR, 2.6))
    def bowl(cx, y, r):
        for j in range(int(r * .42) + 1):
            hw = r * math.sqrt(max(0, 1 - (j / (r * .46)) ** 2))
            for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
                p.dot(x, y + j, pick(["#5d4a44", "#86695c", "#b3917b", "#dcbda0"], .78 - (x - cx + hw) / (2 * hw + .1) * .55 - j / (r * .5) * .35, x, y + j))
        p.rect(cx - r, y, 2 * r + 1, 1, "#ecd3b8"); p.rect(cx - r * .3, y + r * .42, r * .6 + 1, 2, "#86695c")
    granite((yy >= 84) & (yy < 110), .40)
    for i, x in enumerate(range(13, 68, 7)):                       # niches
        for j in range(12):
            w = 2 if j > 2 else (1 if j else 0)
            p.rect(x + 2 - w, 92 + j, 2 * w + 1, 1, "#3a1c1c"); p.dot(x + 2 + w, 92 + j, "#cd8569" if w else "#84443a"); p.dot(x + 2 - w, 92 + j, "#6b332c")
        p.rect(x, 104, 6, 1, "#e8a988")
    p.rect(10, 83, 60, 1, "#f8cba8"); p.rect(10, 84, 60, 2, "#cd8569"); p.rect(10, 86, 60, 1, "#5a2c26"); p.rect(10, 108, 60, 2, "#84443a"); p.rect(10, 108, 60, 1, "#cd8569")
    granite((xx < 26) & (yy >= 61) & (yy < 114) & (yy >= 61), .74)
    p.fill((xx < 26) & (yy >= 61) & (yy < 114) & (xx > 24), "#84443a")
    p.rect(0, 58, 29, 1, "#fbd9ba"); p.rect(0, 59, 29, 2, "#d88f70"); p.rect(0, 61, 28, 1, "#8f4a3c"); p.rect(0, 62, 27, 1, "#ab6350"); p.rect(28, 59, 1, 2, "#8f4a3c")
    p.rect(14, 63, 1, 49, "#ab6350"); p.rect(0, 87, 25, 1, "#b8705a")
    p.fill((xx < 25) & (yy >= 88) & (yy < 114) & (yy > 118 - xx * .9), dither(.36 + (noise2(128, 96, 1.2, 1.1, 9) - .5) * .3, GR, 2.6))
    bowl(4, 51, 11)
    # pier in the middle distance
    granite((xx >= 52) & (xx < 72) & (yy >= 73) & (yy < 84), .16); p.rect(50, 70, 23, 1, "#cd8569"); p.rect(50, 71, 23, 2, "#84443a"); p.rect(56, 75, 9, 8, "#cda58a"); p.rect(57, 76, 7, 6, "#a57862")
    p.rows(57, 76, ["..a.a..", ".aabaa.", "abacaba", ".baaab.", "abacaba", ".aabaa."], dict(a="#f0cdb2", b="#8f6250", c="#fbe6d2"))
    bowl(61, 64, 6)
    # the big pier on the right
    granite((xx >= 67) & (yy >= 78) & (yy < 124), .50, -.3)
    p.fill((xx >= 67) & (xx < 69) & (yy >= 78) & (yy < 124), "#e8a988")
    p.rect(61, 72, 35, 1, "#f8cba8"); p.rect(61, 73, 35, 2, "#cd8569"); p.rect(62, 75, 34, 1, "#84443a"); p.rect(64, 76, 32, 2, "#ab6350"); p.rect(65, 78, 31, 1, "#5a2c26")
    p.rect(66, 119, 30, 1, "#e8a988"); p.rect(65, 120, 31, 4, "#84443a"); p.rect(65, 120, 31, 1, "#ab6350")
    p.rect(87, 89, 9, 22, "#cda58a"); p.rect(88, 90, 8, 20, "#a57862"); p.rect(87, 89, 9, 1, "#f0cdb2"); p.rect(87, 89, 1, 22, "#f0cdb2")
    for a in np.linspace(0, 2 * math.pi, 9)[:-1] + .39:                                 # half a carved flower
        for r in range(2, 9):
            w = 1 if r in (2, 3, 8) else 2
            for q_ in range(-w, w + 1):
                x, y = 96 + math.cos(a) * r - math.sin(a) * q_ * .7, 100 + math.sin(a) * r + math.cos(a) * q_ * .7
                if 88 <= x < 96 and 91 <= y < 109:
                    p.dot(x, y, "#f0cdb2" if q_ < 1 else "#c9977c")
    p.ellipse(96, 100, 2.4, 2.4, "#fbe6d2")
    bowl(91, 63, 14)
    # floor: sun and shadow
    fl = yy >= 114
    p.fill(fl & ((yy >= 110) | True), dither(.46 + (noise2(128, 96, 4, 2, 21) - .5) * .5 - (xx - 20) / 260, ["#5c4a4a", "#7f6660", "#a98574", "#cfa68c", "#ecc8a8"], 2.2))
    p.rect(10, 110, 57, 4, "#6d5450"); p.rect(10, 110, 57, 1, "#4b3636")
    p.fill((yy >= 122) & (xx + (yy - 122) * 3 > 60), "#4b3f46")
    for a, b in [((0, 119), (36, 114)), ((12, 127), (60, 116)), ((36, 127), (74, 121)), ((8, 117), (30, 127)), ((40, 114), (62, 127))]:
        p.line(*a, *b, "#8a6b60")
    stand(p, her("shawl", "on"), 35, 122, .35, 1, 3)
    stand(p, OUTFITS["abu-dhabi"](), 53, 124, .35, 1, 5)
    return p


def emirates_palace():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 2.2, 1.7, 5)
    r = np.hypot((xx - 79) / 1.15, yy - 3)
    p.fill(yy >= 0, dither(np.clip(.30 + yy / 95 + .85 * np.exp(-(r / 26) ** 2), 0, 1), ["#7f9bc0", "#9db3cc", "#bccad4", "#dadfd9", "#f3eedb", "#fffbe9"], 1.5))
    p.fill(r < 9, "#ffffff"); p.fill((r >= 9) & (r < 13) & (B4[yy.astype(int) % 4, xx.astype(int) % 4] > (r - 8) / 6), "#ffffff")
    hz = 50
    p.fill(yy >= hz - 2, "#8fa078")
    # trees far away
    for x in range(0, 66, 4):
        bush(p, x, hz - 1 + (x * 7) % 3, 4, 3 + (x * 3) % 2, ["#56684a", "#74865a", "#97a672"], x + 2)
    PK = ["#8a6a66", "#a98379", "#c7a08e", "#dfbda6", "#f2dac2"]
    p.fill((xx >= 60) & (yy >= 45) & (yy < 54), dither(.55 + (n1 - .5) * .4, PK, 2))          # the palace: a long wing and the dome in the middle
    p.fill((xx >= 65) & (xx < 79) & (yy >= 40) & (yy < 54), dither(.66 - (xx - 65) / 26 + (n1 - .5) * .3, PK, 2))
    p.rect(64, 39, 16, 1, PK[4]); p.rect(63, 44, 33, 1, PK[4]); p.rect(63, 45, 33, 1, PK[0])
    for y in range(7):
        hw = 6 * math.sqrt(max(0, 1 - ((6.5 - y) / 7) ** 2))
        for x in range(int(round(71.5 - hw)), int(round(71.5 + hw)) + 1):
            p.dot(x, 32 + y, pick(["#7d6a72", "#9d8788", "#c0aaa2", "#dccbba"], .30 + (x - 71.5) / 11 + (.2 if x % 3 == 0 else 0), x, y))
    p.rect(71, 28, 1, 4, "#a08a7a"); p.dot(71, 27, "#fff3c8")
    for x in range(66, 78, 3):
        p.rect(x, 42, 2, 5, "#7d5f60"); p.dot(x, 41, "#7d5f60")
    for x in range(81, 96, 3):
        p.rect(x, 48, 2, 5, "#7d5f60"); p.dot(x, 47, "#7d5f60")
    # lawn and the drive
    lawn = (yy >= 53) & (xx > 56)
    p.fill(lawn, dither(.62 - (yy - 53) / 40 + (noise2(128, 96, 4, 1.5, 4) - .5) * .6, ["#4f7a34", "#6d9a40", "#92b94e", "#bcd66e"], 2.2))
    p.poly([(58, 52), (66, 52), (68, 56), (74, 59), (96, 63), (96, 72), (60, 72), (60, 60)], "#d9d0bc")
    d = np.all(p.a[..., :3] == rgb("#d9d0bc").astype(np.uint8), -1)
    p.fill(d, dither(.70 + (n1 - .5) * .7 - (yy - 60) / 60, ["#a59c8c", "#c6bca8", "#e3dac6", "#fbf5e4"], 2.2))
    G = ["#3a4a2c", "#56703a", "#7d9a4c", "#b3c46a", "#dfe59a"]
    for x, y, h, s in [(80, 56, 11, 3), (86, 57, 14, 5)]:
        palm(p, x, y, 6, h, G, s, 9, 0, 1.4)
    for x, y, h in [(62, 58, 7), (69, 59, 8), (77, 61, 10), (87, 65, 13)]:      # lamps along the drive
        p.rect(x, y - h, 1, h, "#2b3136"); p.rect(x - 1, y - h - 2, 3, 2, "#e9ecdf"); p.rect(x - 1, y - h - 3, 3, 1, "#2b3136")
    palm(p, 94, 72, 15, 28, G, 12, 11, 1, 4)
    # the red pier with its bowl
    GR = ["#3d2226", "#5d3434", "#7f4a42", "#a06455", "#c08670", "#deac92"]
    p.fill((xx >= 13) & (xx < 38) & (yy >= 44) & (yy < 66), dither(.34 + (noise2(128, 96, 1.3, 1.1, 9) - .5) * .3 + (xx - 13) / 120, GR, 2.4))
    p.rect(11, 40, 29, 1, GR[5]); p.rect(11, 41, 29, 2, GR[3]); p.rect(12, 43, 27, 1, GR[1]); p.rect(28, 48, 9, 12, GR[2]); p.rect(28, 48, 9, 1, GR[4]); p.rect(28, 48, 1, 12, GR[4])
    for j in range(5):
        hw = 7.4 * math.sqrt(1 - (j / 5.4) ** 2)
        for x in range(int(round(25 - hw)), int(round(25 + hw)) + 1):
            p.dot(x, 34 + j, pick(["#4b3536", "#6d5048", "#94715f", "#c39c80"], .25 + (x - 25) / 20 + (.4 if j == 0 else 0), x, j))
    p.rect(23, 39, 5, 1, "#4b3536")
    # the balustrade: a polished rail over carved stars
    top = lambda x: 53.5 + x * .095
    low = lambda x: 77 + x * .235
    for x in range(96):
        a, b = top(x), low(x)
        rail = 5 + x * .02
        z = 1 / (1 - x * .0042)                       # evenly spaced along the stone, closer together further away
        for y in range(int(round(a)), int(round(b)) + 5):
            if y < a + rail:
                f = (y - a) / rail
                c = pick(["#7a625c", "#b59c90", "#e2d6cc", "#ffffff"], .98 - f * .9 + (.12 if x > 60 else 0), x, y)
            elif y < a + rail + 2:
                c = GR[0]
            elif y < b - 2:
                i, j = x, int(round(y - a - rail - 2))                # carved lattice: crossing bands and a small star in every field
                d1, d2 = (i + j) % 10, (i - j) % 10
                u, w = min(d1, 10 - d1), min(d2, 10 - d2)
                star = u + w >= 9 and not (u == 5 and w == 5)
                band = d1 == 0 or d2 == 0
                shadow = d1 == 1 or d2 == 9
                c = GR[4] if band else GR[3] if star else GR[1] if shadow else pick(GR, .30 + (n1[y, x] - .5) * .14, x, y)
                if j < 1:
                    c = GR[1]
            elif y < b:
                c = GR[3] if y < b - 1 else GR[2]
            else:
                c = GR[1] if y < b + 3 else GR[0]
            p.dot(x, y, c)
    # paving in the shade
    fl = yy >= np.round(np.array([low(x) + 5 for x in range(96)]))[None, :]
    p.fill(fl, dither(.44 + (noise2(128, 96, 5, 2.4, 21) - .5) * .7 - (yy - 80) / 160, ["#26242e", "#38343c", "#4d474c", "#665d5e", "#857a76"], 2.2))
    for a, b in [((0, 94), (96, 118)), ((0, 106), (70, 127)), ((14, 84), (0, 92)), ((40, 91), (14, 110)), ((66, 98), (44, 119)), ((92, 104), (76, 122)), ((26, 113), (12, 127)), ((52, 121), (47, 127))]:
        p.line(*a, *b, "#26242e"); p.line(a[0], a[1] + 1, b[0], b[1] + 1, "#5d5556")
    stand(p, lit(her("shawl"), "#fff3d8", 1, .95), 35, 114, .35, -2, 0)
    stand(p, lit(OUTFITS["palace"](), "#fff8e6", 1, .95), 53, 122, .35, -2, 0)
    return p


def burj_khalifa():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 2.0, 1.4, 5)
    hz = 58
    p.fill(yy < hz + 1, dither(yy / hz, ["#5a8fe0", "#7dabec", "#a6c8f4", "#cfe1f5", "#ecf0ee"], 1.5))
    for x, y, w, h in [(5, 43, 11, 2), (0, 49, 17, 2), (19, 47, 8, 1), (56, 41, 5, 2), (62, 47, 4, 1), (74, 50, 9, 1), (46, 52, 8, 1)]:
        p.rect(x, y, w, h, "#ffffff"); p.rect(x + 1, y - 1, max(1, w - 4), 1, "#ffffff"); p.rect(x, y + h, w, 1, "#dbe6f2")
    # the city below, paler the further away it is
    HAZE = rgb("#dfe6ea")
    def far(c, f, amount=.78):
        return np.clip(rgb(c) * (1 - amount * (1 - f)) + HAZE * amount * (1 - f), 0, 255)
    def tint(c, f, amount=.78):
        r_ = far(c, f, amount)
        return "#%02x%02x%02x" % tuple(int(v) for v in r_)
    rng = np.random.default_rng(7)
    for y in range(hz, 128):
        f = min(1, (y - hz) / 46)
        for x in range(96):
            p.dot(x, y, tint(["#8c8778", "#a99f8a", "#c9bda2", "#e4dac0"][int(np.clip(n1[y, x] * 4.6 - .3, 0, 3))], f))
    for _ in range(420):                                         # low houses in rows
        y = int(hz + 3 + 62 * rng.random() ** 1.5)
        f = min(1, (y - hz) / 46)
        x = int(rng.integers(-2, 96)); w = int(1 + f * 5 * rng.random()); h = max(1, int(f * 3 * rng.random() + .6))
        p.rect(x, y, w, h, tint("#fbf6ea", f)); p.rect(x, y + h, w, 1, tint("#6f7480", f)); p.dot(x + w, y + h - 1, tint("#6f7480", f))
    def road(points, w0, w1):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
            for i in range(n + 1):
                g = i / n
                x, y = x0 + (x1 - x0) * g, y0 + (y1 - y0) * g
                f = min(1, (y - hz) / 46)
                w = w0 + (w1 - w0) * f
                p.rect(round(x - w / 2), round(y), max(1, round(w)), max(1, round(w * .5)), tint("#8d949c", f, .6))
                if w > 2.5 and i % 3 == 0:
                    p.dot(round(x), round(y), tint("#fff8e0", f))
    road([(96, 70), (78, 76), (62, 86), (54, 98), (52, 112), (58, 128)], 1, 6)
    road([(96, 92), (80, 88), (60, 86), (30, 90), (0, 86)], 1, 3)
    road([(0, 72), (22, 70), (48, 66), (96, 63)], 1, 1)
    for x0, y0, x1, y1 in [(0, 92, 18, 96), (0, 96, 12, 104), (2, 104, 8, 110)]:       # the water
        p.poly([(x0, y0), (x1, y0 + 1), (x1 - 2, y1), (x0, y1)], "#6fb0c0")
    p.rect(0, 99, 11, 1, "#a9dbe0"); p.rect(2, 95, 9, 1, "#a9dbe0")
    # towers: x, foot, width, height, colour of the lit and the shaded side
    T = [(6, 72, 2, 5, 0), (12, 70, 2, 4, 1), (22, 73, 2, 6, 0), (88, 68, 3, 9, 1), (92, 69, 3, 7, 0), (84, 70, 2, 7, 2), (60, 74, 3, 8, 0), (64, 78, 3, 12, 1), (66, 80, 4, 19, 2), (71, 80, 4, 23, 2), (76, 82, 4, 10, 1), (56, 82, 4, 10, 0),
         (81, 82, 5, 14, 1), (90, 84, 4, 12, 0), (61, 88, 5, 15, 0), (67, 90, 6, 18, 3), (74, 92, 5, 21, 1), (55, 96, 6, 16, 1), (80, 95, 6, 15, 2), (88, 97, 6, 17, 0), (4, 92, 6, 12, 1), (12, 88, 5, 9, 0), (18, 96, 7, 14, 2),
         (3, 116, 9, 24, 0), (15, 118, 8, 19, 1), (64, 108, 9, 24, 0), (76, 112, 9, 25, 1), (87, 116, 10, 28, 2), (55, 120, 9, 20, 1), (68, 126, 10, 20, 0)]
    PAL = [("#fbf3e2", "#b4aa9a"), ("#dfe6ec", "#7f90a6"), ("#b9cbdc", "#5f7896"), ("#cfe3ea", "#6a93a6")]
    for x, foot, w, h, c in sorted(T, key=lambda t: t[1]):
        f = min(1, (foot - hz) / 50)
        a, b = (tint(q, f, .62) for q in PAL[c])
        win = tint("#4f6480", f, .72)
        s = max(1, round(w * .36))
        p.rect(x, foot - h, w - s, h, a); p.rect(x + w - s, foot - h, s, h, b)
        d = max(1, round(w * .30))
        p.rect(x, foot - h - d, w, d, tint("#fffaf0", f, .5)); p.rect(x + 1, foot - h - d + (1 if d > 1 else 0), max(0, w - 3), max(0, d - 2), b)
        for y in range(foot - h + 1, foot - 1, 2):
            for q in range(x + (1 if w > 4 else 0), x + w - s, 2):
                p.dot(q, y, win)
            if w > 5:
                p.dot(x + w - s + 1, y, tint("#3f526c", f, .7))
        if h > 18 and w < 6:
            p.rect(x + w // 2, foot - h - d - 4, 1, 4, b)
        if w > 7:
            p.rect(x - 1, foot, w + 2, 1, tint("#6f7480", f))
    # we are indoors: the glass reflects the lamps, and there is a floor
    for x0, y0, l, w in [(80, 24, 22, 4), (46, 34, 12, 3), (4, 20, 12, 3), (6, 38, 9, 2)]:
        for i in range(l):
            for j in range(w):
                x, y = (x0 + i * .55 + j if x0 > 60 else x0 + i * (.18 if x0 > 40 else .9) + j * (1 if x0 > 40 else .3)), (y0 - i if x0 > 60 else (y0 + i * -.95 if x0 > 40 else y0 + i * .8 + j * .8))
                if 0 <= x < 96 and 0 <= y < 128:
                    p.a[int(y), int(x), :3] = p.a[int(y), int(x), :3] * .80 + rgb("#6f8fdc") * .20
    for x, w in [(0, 2), (93, 3)]:
        p.rect(x, 0, w, 119, "#dfe8f2"); p.rect(x + w - 1, 0, 1, 119, "#8ea4c0")
    p.rect(0, 116, 96, 3, "#c6cfda"); p.rect(0, 116, 96, 1, "#f4f8fb"); p.rect(0, 118, 96, 1, "#7f8ea2")
    p.fill(yy >= 119, dither(.50 + (noise2(128, 96, 12, 1.0, 21) - .5) * .5 - (yy - 119) / 40, ["#4a3b38", "#6b544a", "#8f7260", "#b39478"], 2.2))
    for x in range(-20, 110, 13):
        p.line(48 + (x - 48) * .9, 119, x, 127, "#3a2e2c")
    stand(p, lit(OUTFITS["burj"]().flipped(), "#e8f2ff", -1), 36, 125, .35, 1, 4)
    return p


def museum_of_the_future():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 2.0, 1.6, 5)
    p.fill(yy >= 0, dither(np.clip(yy / 66 * .8 + (xx - 30) / 150, 0, 1), ["#a5bfd8", "#bfd1e0", "#d9e1e3", "#efead9", "#fbeecb"], 1.5))
    BLUE = ["#5f7288", "#7d90a4", "#9fb0bf", "#c3ced6", "#e6ebea"]

    def block(x, y, w, foot, ramp, base, floors=2, cols=0, side=2):
        for i in range(w):
            for j in range(y, foot):
                t = base + (.16 if i < w - side else -.18)
                if floors and j % floors == 0:
                    t += .16
                if cols and i % cols == 0:
                    t -= .14
                p.dot(x + i, j, pick(ramp, t + (n1[min(127, j), min(95, x + i)] - .5) * .12, x + i, j))
    # the skyline in the haze
    for x, y, w in [(74, 53, 3), (78, 50, 4), (84, 52, 3), (70, 55, 3), (88, 48, 3)]:
        block(x, y, w, 62, ["#a9b5bd", "#c0c9cc", "#d8dcd8"], .5, 2)
    p.rect(68, 34, 1, 8, "#7f8d99"); p.rect(68, 30, 1, 4, "#a5b0b8"); p.rect(67, 37, 3, 5, "#8d9aa5"); p.rect(66, 40, 5, 4, "#8d9aa5")      # the Burj Khalifa behind the Index
    block(64, 41, 8, 62, BLUE, .30, 2, 3); p.rect(65, 39, 6, 2, "#8d9aa5"); p.poly([(63, 62), (66, 50), (72, 62)], "#64788c")
    block(18, 43, 9, 62, BLUE, .24, 3, 4); p.poly([(20, 43), (20, 39), (24, 43)], "#c9b48a"); p.rect(20, 40, 2, 22, "#b09a72")
    block(27, 39, 11, 62, BLUE, .48, 2, 4); p.rect(26, 38, 13, 1, "#eef1ee"); p.rect(37, 39, 2, 23, "#dfe5e6"); p.rect(28, 40, 3, 20, "#c3ced6")
    block(39, 43, 6, 62, BLUE, .10, 2, 2); p.rect(39, 42, 6, 1, "#9fb0bf")
    for y in range(30, 62):                                      # the glass tower with its folded sides
        w = 6.4 + (y - 30) * .03
        for x in range(int(54 - (y - 30) * .02), int(54 + w) + 1):
            f = (y - 30) / 32
            u = (x - 54) / w
            fold = abs(u - (.5 + .5 * math.cos(f * 6.3)) * .9 - .05) < .09
            p.dot(x, y, pick(["#4f6a7c", "#6c8a99", "#8facb6", "#b9ced1"], .52 - u * .3 + (.4 if fold else 0) + (.12 if y % 3 == 0 else 0), x, y))
    p.rect(54, 30, 7, 1, "#d6e2e2")
    p.rect(40, 51, 18, 12, "#a5a79f"); p.rect(40, 51, 18, 1, "#dcdcd0"); p.rect(44, 56, 10, 7, "#53646c"); p.rect(49, 56, 5, 7, "#7f949b")                          # the Gate
    for x in range(40, 58, 2):
        p.dot(x, 53, "#7d8078")
    p.rect(12, 58, 86, 6, "#8d9791"); p.rect(12, 57, 34, 2, "#c4c9c1")
    for x in range(18, 40):
        p.rect(x, 59, 1, 4, "#3f5560" if x % 3 else "#8da2a8")
    for x in range(62, 80):
        p.rect(x, 57, 1, 6, "#b3a98f" if x % 4 else "#6d6a5c")
    p.rect(62, 56, 17, 1, "#e6dcc0")
    # the office tower close by on the left
    p.rect(0, 0, 14, 72, "#c9c9c2")
    p.fill((xx < 13) & (yy < 72), dither(.62 + (n1 - .5) * .24 - (xx) / 60, ["#8d9294", "#adb0ae", "#cbcbc3", "#e6e3d8"], 2))
    for y in range(0, 72, 3):
        p.rect(7, y, 6, 1, "#a9aba7")
    for x in range(8, 13, 2):
        p.rect(x, 0, 1, 72, "#b9bab4")
    p.rect(0, 0, 6, 38, "#23343d"); p.rect(0, 46, 6, 26, "#23343d"); p.rect(5, 0, 1, 72, "#5f6f76"); p.rect(0, 38, 7, 8, "#8d9294"); p.rect(0, 38, 7, 1, "#dfddd2")
    for y in range(2, 72, 4):
        if not 37 < y < 47:
            p.rect(0, y, 5, 1, "#3f5863")
    for x, y0, y1 in [(1, 4, 20), (3, 14, 30), (2, 50, 66)]:
        p.rect(x, y0, 1, y1 - y0, "#8fb0bb")
    p.rect(13, 0, 1, 72, "#7c8183")
    p.fill((yy >= 63) & (yy < 96) & (xx > 13) | (yy >= 72) & (yy < 96), dither(.4 + (n1 - .5) * .6 + (xx - 40) / 160, ["#4f5654", "#6d746f", "#8f958d", "#b3b6ab"], 2))      # the road below, cars and flags
    for x in range(12, 40, 3):
        bush(p, x, 66 + (x % 2), 2.6, 2.4, ["#3f4f35", "#5f7547", "#8a9c5c"], x)
    p.rect(42, 66, 24, 1, "#c4c9c1"); p.rect(46, 69, 16, 1, "#dfe0d6")
    p.rect(0, 80, 13, 6, "#b5836a"); p.rect(0, 80, 13, 1, "#dfb096"); p.rect(0, 84, 13, 2, "#8a5d4a")
    for x, y, c in [(12, 74, "#22262c"), (17, 76, "#e9e9e4"), (23, 74, "#22262c"), (29, 77, "#e9e9e4"), (33, 74, "#8a2f2f")]:
        p.rect(x, y, 4, 2, c); p.rect(x + 1, y - 1, 2, 1, "#9db0b8")
    for x in (8, 19, 24):
        p.rect(x, 68, 1, 9, "#e6e6e0"); p.rect(x + 1, 68, 3, 1, "#3f9a56"); p.rect(x + 1, 69, 3, 1, "#ffffff"); p.rect(x + 1, 70, 3, 1, "#23262c"); p.rect(x + 1, 68, 1, 3, "#d8392f")
    # the museum itself: a silver ring with writing cut into it
    SV = ["#5f6470", "#868b95", "#adb1b8", "#cfd1d3", "#eceae4", "#fffdf5"]
    edge = lambda y: np.interp(y, [28, 40, 50, 58, 64, 68, 72, 84], [97, 90.5, 82.5, 74, 66, 59, 54, 50])
    e = np.array([edge(y) for y in range(128)])[:, None]
    ring = (yy >= 28) & (yy < 86) & (xx >= e)
    depth = (xx - e) / 30
    p.fill(ring, dither(np.clip(.62 + .30 * np.sin(depth * 5.0 + .6) - (yy - 40) / 170 + (n1 - .5) * .08, 0, 1), SV, 2.2))
    for y in range(28, 86):                                      # joints between the panels
        for x in range(int(e[y, 0]), 96):
            if (int(y * 1.0 + (x - 96) * .62) % 9 == 0):
                p.dot(x, y, "#a3a7af")
    def stroke(points, w):                                        # writing: dark, with a bright lower edge
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
            for i in range(n + 1):
                x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
                if x >= edge(y) + 1:
                    p.rect(round(x), round(y), 1, w, "#3c4552"); p.dot(round(x), round(y) + w, "#fffdf5")
    stroke([(95, 40), (91, 45), (90, 48)], 2); stroke([(95, 50), (90, 51), (87, 54), (90, 55), (95, 53)], 1); stroke([(94, 60), (88, 59), (83, 60), (85, 62), (92, 63)], 1); stroke([(80, 58), (77, 61)], 1)
    stroke([(82, 67), (76, 65), (71, 66), (66, 68)], 1); stroke([(95, 70), (89, 68), (86, 69)], 1); stroke([(70, 71), (64, 70), (60, 72)], 1)
    # the roof terrace: brushed metal with two skylights
    p.poly([(0, 89), (28, 79), (50, 75), (96, 79), (96, 128), (0, 128)], "#d3d3cd"); p.line(0, 88, 28, 78, "#7b8086"); p.line(28, 78, 50, 74, "#7b8086")
    r = np.all(p.a[..., :3] == rgb("#d3d3cd").astype(np.uint8), -1) & (yy > 74)
    p.fill(r, dither(np.clip(.60 + (noise2(128, 96, 9, 5, 14) - .5) * .5 - (yy - 80) / 190 + (xx - 40) / 420, 0, 1), ["#8f918f", "#adafab", "#c8c9c3", "#e2e1d8", "#f7f4ea"], 2.0))
    for y in range(78, 128, 1):
        for x in range(96):
            if r[y, x] and (x + (y // 2 % 2) * 3) % 6 == 0 and y % 4 == 0:
                p.dot(x, y, "#b5b7b3")
    def light(points, rim, glass):
        p.poly(points, rim)
        cx, cy = np.mean([q[0] for q in points]), np.mean([q[1] for q in points])
        inner = [(cx + (x - cx) * .84, cy + (y - cy) * .76) for x, y in points]
        p.poly(inner, glass)
        p.line(*inner[0], *inner[1], "#54606a"); p.line(cx - 8, cy + 1, cx + 8, cy + 1.5, "#8e9aa0")
    light([(62, 81), (80, 81), (84, 84), (83, 91), (80, 93), (62, 90), (57, 88)], "#7b8086", "#b9c4c8")
    light([(33, 88), (40, 84), (52, 85), (53, 95), (46, 96), (32, 91)], "#8d9296", "#aeb9be")
    light([(-8, 92), (8, 90), (15, 96), (4, 99), (-8, 100)], "#7b8086", "#8f9ba2")
    # rail, parapet and floor
    p.poly([(0, 126), (44, 100), (50, 100), (96, 117), (96, 128), (0, 128)], "#8f8f8c")
    q = np.all(p.a[..., :3] == rgb("#8f8f8c").astype(np.uint8), -1) & (yy > 98)
    p.fill(q, dither(.42 + (n1 - .5) * .3 - (yy - 100) / 90, ["#55565a", "#74757a", "#96978f", "#b9b9b1"], 2))
    p.line(0, 125, 45, 99, "#f7f4ea"); p.line(45, 99, 96, 116, "#f7f4ea"); p.line(0, 126, 45, 100, "#5b5d62"); p.line(45, 100, 96, 117, "#5b5d62")
    p.poly([(14, 128), (47, 109), (96, 126), (96, 128)], "#a5a39e")
    fl = np.all(p.a[..., :3] == rgb("#a5a39e").astype(np.uint8), -1) & (yy > 106)
    p.fill(fl, dither(.55 + (n1 - .5) * .25 + ((xx.astype(int) + yy.astype(int)) % 2) * .10, ["#77777a", "#929291", "#adaca5", "#c9c7bd"], 2.4)); p.line(14, 127, 47, 109, "#4a4b50"); p.line(47, 109, 96, 126, "#4a4b50")
    for x, y in [(70, 113), (90, 121)]:
        p.ellipse(x, y, 1.6, 1.4, "#d8d6cc"); p.dot(x, y, "#fff3b8")
    for x0, y0, x1, y1 in [(0, 76, 40, 71), (40, 71, 96, 76)]:   # the handrail he leans on
        p.line(x0, y0, x1, y1, "#e9e9e4"); p.line(x0, y0 + 1, x1, y1 + 1, "#5b626a")
    stand(p, leaning(), 48, 119, .35, 1, 5)
    return p


def desert():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 2.0, 1.4, 5)
    hz = 24
    p.fill(yy <= hz + 2, dither(yy / (hz + 2), ["#3562b8", "#4a7ac8", "#6d99d6", "#98b7d8", "#bcc6cb", "#cfc3b4"], 1.5))
    for x, y, w in [(6, 11, 5), (13, 10, 6), (18, 8, 4), (22, 6, 3), (0, 13, 4), (1, 16, 3), (31, 17, 6), (38, 15, 8), (44, 11, 7), (14, 16, 5)]:
        p.rect(x, y, w, 1, "#dfe8f2"); p.rect(x + 1, y - 1, max(1, w - 3), 1, "#ffffff")
    ridge(p, [(0, 26), (24, 25), (30, 23), (36, 22.5), (42, 24), (50, 25), (96, 25)], hz + 3, ["#9aa5b8", "#b0b3bd", "#c6bfbc"], .6, 6, 4)       # mountains in the dust
    p.rect(48, 24, 3, 1, "#c9bdb0"); p.rect(62, 24, 2, 1, "#c9bdb0"); p.rect(73, 22, 1, 3, "#a9a5a5"); p.rect(80, 24, 5, 1, "#e6dccb")
    SD = ["#7a3519", "#9c4a21", "#bd652d", "#d67f3d", "#e89a53", "#f5b873", "#ffd596"]

    def dune(points, tone, seed, crest=.30, fall=9.0, shade=.0, base=128, wave=.30):
        """a wave of sand: a bright crest, then a slope that loses the light"""
        xs = np.arange(96)
        top = np.interp(xs, [q[0] for q in points], [q[1] for q in points])
        top = np.convolve(np.pad(top, 4, "edge"), np.ones(9) / 9, "valid") + (fractal1(96, 14, seed) - .5) * 1.4
        top = np.round(top)
        sl = np.gradient(np.convolve(np.pad(top, 5, "edge"), np.ones(11) / 11, "valid"))
        d = yy - top[None, :]
        t = tone + crest * np.exp(-np.maximum(d, 0) / 2.2) - .22 * np.exp(-((d - fall * .75) / (fall * .5)) ** 2) + .16 * np.clip((d - fall) / fall, 0, 1)
        t = t + np.clip(sl[None, :] * .75, -.26, .26) * np.exp(-np.maximum(d, 0) / (fall * 1.5)) + (noise2(128, 96, 24, 6.5, seed + 3) - .5) * wave + (n1 - .5) * .07 + shade
        p.fill((d >= 0) & (yy < base), dither(np.clip(t, 0, 1), SD, 1.9))
        return top

    dune([(0, 25), (14, 24.5), (30, 26), (52, 25), (70, 25.5), (96, 24.5)], .74, 3, .12, 3)
    dune([(0, 28), (12, 27), (26, 28.5), (40, 30), (60, 27.5), (78, 29), (96, 27)], .70, 7, .16, 4)
    for x, y in [(41, 27), (60, 26), (68, 27), (75, 27), (83, 28), (89, 27), (71, 29), (92, 30)]:
        p.rect(x, y, 2, 1, "#5d5a34"); p.dot(x, y - 1, "#7b7a45")
    dune([(0, 34), (10, 30), (22, 33), (34, 35), (52, 32), (70, 34), (84, 32), (96, 34)], .66, 11, .20, 5)
    p.rect(44, 30, 3, 1, "#f4f6fa"); p.rect(43, 31, 5, 1, "#4a5058"); p.rect(43, 32, 5, 1, "#9c4a21")           # a car a long way off
    dune([(0, 43), (12, 40), (26, 35), (36, 33.5), (46, 37), (62, 42), (80, 39), (96, 41)], .64, 17, .28, 8)
    bush(p, 55, 38, 2.8, 2.0, ["#3a4422", "#5d6a30", "#8c9648"], 3); p.rect(53, 40, 6, 1, "#7a3519")
    dune([(0, 54), (12, 47), (28, 44), (44, 47), (62, 49), (80, 46), (96, 47)], .62, 23, .30, 9)
    # the hollow, trodden and driven through
    top = dune([(0, 60), (18, 54), (38, 51), (58, 53), (78, 58), (96, 62)], .60, 29, .26, 10)
    bowl = ((xx - 70) / 24) ** 2 + ((yy - 66) / 8.0) ** 2
    inside = (bowl < 1) & (yy > 56)
    p.fill(inside, dither(np.clip(.26 + bowl * .36, 0, 1), SD, 2.0))
    rng = np.random.default_rng(4)
    for _ in range(90):                                          # a hundred feet were here before
        x, y = int(48 + rng.random() * 46), int(59 + rng.random() * 14)
        if ((x - 70) / 24) ** 2 + ((y - 66) / 8) ** 2 < 1.1:
            p.rect(x, y, 2, 1, "#7a3519"); p.rect(x, y - 1, 1, 1, "#e89a53")

    def tracks(points, gap=3.0, n=2):
        """tyre marks: parallel lines, each a dark groove with a lit edge"""
        P = np.array(points, float)
        out = []
        for i in range(len(P) - 1):
            q0, q1, q2, q3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for t in np.linspace(0, 1, 60):
                out.append(.5 * ((2 * q1) + (-q0 + q2) * t + (2 * q0 - 5 * q1 + 4 * q2 - q3) * t * t + (-q0 + 3 * q1 - 3 * q2 + q3) * t ** 3))
        for x, y in out:
            for k in range(n):
                X, Y = x + k * gap, y + k * gap * .28
                p.dot(round(X), round(Y), "#a8551f" if y > 48 else "#bd652d"); p.dot(round(X) + 1, round(Y), "#ffd596" if y > 48 else "#f5b873")
    tracks([(0, 47), (10, 49), (16, 56), (18, 64), (30, 72)], 4, 3)
    tracks([(12, 45), (24, 49), (30, 58), (44, 66), (50, 72)], 4, 2)
    tracks([(96, 56), (82, 51), (64, 48), (46, 46)], 1, 1); tracks([(96, 59), (82, 54), (62, 51), (44, 49)], 1, 1)
    tracks([(58, 41), (62, 46), (72, 49)], 3, 1); tracks([(26, 37), (38, 39), (50, 44)], 1, 1); tracks([(54, 55), (57, 61), (54, 68), (46, 73)], 3, 2)
    # the crest he sits on, rippled by the wind
    top = dune([(0, 79), (14, 74), (34, 71), (54, 72), (74, 75), (96, 80)], .66, 31, .26, 14, 0, 128, .22)
    lift = np.interp(xx, [0, 34, 60, 96], [8, 0, 2, 9])
    rip = np.sin((yy - lift) * 1.02 + noise2(128, 96, 17, 11, 41) * 8 + xx * .06)
    fore = yy >= top[None, :] + 4
    p.fill(fore & (rip > .74), dither(np.clip(.90 - (yy - 74) / 300 + (n1 - .5) * .1, 0, 1), SD, 2)); p.fill(fore & (rip < -.80), dither(np.clip(.46 + (n1 - .5) * .12, 0, 1), SD, 2))
    for cx, cy in [(92, 125), (85, 121), (84, 114), (77, 111), (76, 105), (69, 102), (67, 97), (60, 95)]:      # his footprints, up from the right
        m = ((xx - cx) / 3.4) ** 2 + ((yy - cy) / 1.5) ** 2
        p.fill((m >= 1) & (m < 2.3) & (yy >= cy), "#ffd596"); p.fill((m < 1) & (yy <= cy - .5), "#7a3519"); p.fill((m < 1) & (yy > cy - .5), "#bd652d")
    # his shadow falls to the left
    sh = (((xx - 8) / 17) ** 2 + ((yy - 104) / 5.5) ** 2 < 1) | ((yy > 104) & (yy < 109) & (xx < 44) & (yy < 108 + (xx - 20) * .05))
    p.fill(sh & (yy > 96), dither(.12 + (n1 - .5) * .25, SD, 2))
    man = in_the_sand()
    p.paste(man, 1, 65)
    p.fill((yy >= 108) & (yy < 111) & (xx > 13) & (xx < 38), dither(.60 + (n1 - .5) * .4, SD, 2))
    p.rect(14, 108, 22, 1, "#93451f")
    return p
