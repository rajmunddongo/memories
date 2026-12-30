"""Postcards from the cruise: Portofino, Santa Margherita, Ibiza and two evenings on board."""
import math

import numpy as np

from pixelkit import Px, dither, fractal1, noise2, rgb
from poses import OUTFITS, foot_up, her, on_the_wall
from scenery import *


def overcast(p, y1, ramp, seed, holes=.0, scale=1.0):
    """a sky full of cloud: soft layers, flatter and closer together towards the horizon"""
    yy, xx = grid(p)
    z = 1 / (1.12 - np.clip(yy / y1, 0, 1))                    # perspective of the cloud deck
    c = np.zeros((p.h, p.w))
    r = np.random.default_rng(seed)
    for k, (sx, sy, amp) in enumerate([(30, 3.2, .5), (13, 1.9, .3), (6, 1.1, .2)]):
        gx, gy = (xx - p.w / 2) * z / (sx * scale) + 40, z * 9 / sy + 7 * k
        tab = r.random((128, 128))
        xi, yi = np.floor(gx).astype(int), np.floor(gy).astype(int)
        fx, fy = gx - xi, gy - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b, e, f = tab[yi % 128, xi % 128], tab[yi % 128, (xi + 1) % 128], tab[(yi + 1) % 128, xi % 128], tab[(yi + 1) % 128, (xi + 1) % 128]
        c += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (e * (1 - fx) + f * fx) * fy)
    p.fill(yy <= y1, dither(np.clip((c - .5) * 1.9 + .5 + holes, 0, 1), ramp, 1.7))


def portofino():
    p = Px(128, 96)
    yy, xx = grid(p)
    rng = np.random.default_rng(6)
    overcast(p, 22, ["#aebacb", "#c6d0dc", "#dfe5ea", "#f6f8f8"], 3, .12, .8)
    OL = ["#1f3a2a", "#32553a", "#4c7344", "#6d9150", "#9db466"]
    hill = ridge(p, [(0, 9), (18, 6), (34, 7), (50, 6), (66, 10), (84, 14), (100, 15), (128, 14)], 46, OL[:4], 1.4, 5, 4, .2)
    for _ in range(230):                                         # olive trees in rows
        x = int(rng.integers(0, 128)); y = int(hill[x] + 2 + rng.random() * 26)
        if y < 38:
            c = int(rng.integers(1, 5))
            p.rect(x, y, 3, 1, OL[c]); p.rect(x, y + 1, 3, 1, OL[max(0, c - 2)]); p.dot(x + 1, y - 1, OL[min(4, c + 1)])
    for x, h in [(44, 7), (47, 6), (75, 6), (38, 5), (90, 5)]:                      # cypresses on the ridge
        y = int(hill[x]) + 3
        p.rect(x, y - h, 1, h, "#17301f"); p.rect(x + 1, y - h + 2, 1, h - 2, "#24452b")
    for x, y in [(33, 24), (91, 22), (85, 18)]:                                     # umbrella pines
        p.rect(x - 3, y, 7, 2, "#4c7344"); p.rect(x - 2, y - 1, 5, 1, "#7ea052"); p.rect(x, y + 2, 1, 3, "#5a4030")

    def house(x, foot, w, h, wall, roof="#c4b49a", rows=3, cols=2, shut="#2f5a46", lit=1.0):
        base = rgb(wall)
        dark = "#%02x%02x%02x" % tuple(int(v * .74) for v in base)
        p.rect(x, foot - h, w, h, wall); p.rect(x + w - 1, foot - h, 1, h, dark)
        p.rect(x - (1 if w > 5 else 0), foot - h - 1, w + (2 if w > 5 else 0), 1, roof); p.rect(x, foot - h, w, 1, dark)
        for r in range(rows):
            for c in range(cols):
                wx, wy = x + 1 + round((c + .5) * (w - 2) / cols - .5), foot - h + 2 + r * max(2, (h - 3) // rows)
                p.rect(wx, wy, 1, 2 if h / rows > 3.4 else 1, shut)
    # villas in the green
    for a in [(50, 17, 7, 4, "#f2ecd2", "#8f9aa0", 1, 3), (61, 19, 8, 4, "#e9d38a", "#b98a62", 1, 3), (72, 17, 5, 2, "#e2c47c", "#c08a62", 1, 2), (17, 24, 7, 4, "#e6c670", "#c08a62", 1, 3), (35, 26, 6, 3, "#d98a62", "#a8603f", 1, 2),
              (74, 30, 8, 6, "#e79a4e", "#b9683f", 2, 3), (6, 13, 3, 2, "#e2a58c", "#b9683f", 1, 1), (17, 15, 3, 2, "#e2a58c", "#b9683f", 1, 1), (34, 9, 4, 3, "#c96a5a", "#8f4a3f", 1, 1), (80, 25, 6, 4, "#f2f0e6", "#a5a59a", 1, 2), (96, 32, 4, 5, "#f0a842", "#c0703a", 2, 1)]:
        house(*a[:5], a[5], a[6], a[7])
    p.rect(85, 22, 3, 7, "#f4f2ea"); p.rect(87, 22, 1, 7, "#c6c8c4"); p.rect(85, 21, 3, 1, "#c6c8c4")
    p.rect(26, 21, 3, 8, "#e6ddc6"); p.rect(28, 21, 1, 8, "#b9ab8c"); p.rect(26, 23, 3, 1, "#a8957a"); p.rect(27, 19, 1, 2, "#cfc4a8"); p.rect(27, 24, 1, 2, "#6d5f50")      # the church tower
    p.rect(17, 28, 11, 3, "#c9a873"); p.rect(16, 27, 12, 1, "#8f8374")
    # the famous row along the water
    row = [(0, 7, 13, "#c9543a"), (7, 5, 10, "#e2b05a"), (12, 5, 11, "#c4452f"), (17, 6, 12, "#e09a45"), (23, 5, 11, "#d9c08a"), (28, 6, 13, "#e6a24a"), (34, 6, 14, "#d0633a"), (40, 6, 12, "#efc063"), (46, 5, 13, "#e8a03f"), (51, 6, 12, "#f0e0b4"), (57, 5, 13, "#d97a45"),
           (62, 5, 12, "#efc878"), (67, 6, 13, "#f0cdb8"), (73, 5, 11, "#eab54c"), (78, 6, 14, "#c23f30"), (84, 5, 13, "#efd078"), (89, 5, 12, "#f3ead0"), (94, 7, 14, "#eab75a")]
    for x, w, h, c in row:
        house(x, 43, w, h, c, ["#b9a78c", "#a89a86", "#c98a62"][x % 3], 3, 2 if w > 5 else 2, ["#2f5a46", "#3d6b52", "#4a3a34"][x % 3])
        p.rect(x, 41, w, 2, "#6b4a3c" if x % 2 else "#8a5f46"); p.rect(x, 40, w, 1, "#f4efe2" if (x // 5) % 2 else "#d8cdb4")      # awnings
    # harbour
    sea = (yy >= 43)
    p.fill(sea, dither(np.clip(.62 - (yy - 43) / 60 + (noise2(96, 128, 8, 1.2, 9) - .5) * .5, 0, 1), ["#2f5560", "#456f79", "#638d94", "#8db0b2", "#c2d6d2"], 2.2))
    for x in range(0, 100):                                      # the houses in the water
        c = p.a[36, min(127, x), :3].astype(float)
        for j in range(4):
            if (x + j) % 2:
                p.a[44 + j, x, :3] = c * .5 + p.a[44 + j, x, :3] * .5
    for _ in range(58):                                          # little boats, moored in lines
        x, y = int(rng.integers(12, 98)), int(44 + rng.random() * 6)
        p.rect(x, y, 3, 1, "#ffffff"); p.dot(x + 1, y - 1, ["#dfe8ea", "#4a78a8", "#e8a03f"][int(rng.integers(0, 3))]); p.rect(x, y + 1, 3, 1, "#3c626c")
    for x in (38, 45, 70, 82, 90, 59):
        p.rect(x, 38, 1, 8, "#e9eef0")
    p.poly([(0, 43), (13, 43), (17, 46), (10, 60), (0, 66)], "#c9bfae"); p.line(17, 46, 10, 60, "#efe8da"); p.line(10, 60, 0, 66, "#efe8da")                       # the quay with its crowd
    for x, y, c in [(3, 48, "#3d6fb0"), (6, 50, "#e9e4d8"), (4, 53, "#c9543a"), (8, 47, "#2b2c3a"), (10, 52, "#e9e4d8"), (2, 57, "#3a4a5a"), (7, 57, "#d98a62"), (11, 48, "#7a8aa0"), (13, 50, "#e9e4d8"), (5, 61, "#e2b05a")]:
        p.rect(x, y, 1, 2, c); p.dot(x, y - 1, "#8a5a44")
    # the yacht
    Y = Px(44, 18)
    Y.poly([(0, 14), (3, 9), (41, 7), (43, 8), (41, 13), (2, 16)], "#f7f9fa"); Y.poly([(1, 13), (42, 11), (41, 13), (2, 16)], "#cfd9de")
    Y.poly([(7, 9), (11, 5), (32, 4), (38, 7), (37, 8)], "#ffffff"); Y.poly([(13, 5), (17, 2), (28, 1), (32, 4)], "#f2f5f6"); Y.rect(19, 0, 7, 2, "#ffffff"); Y.rect(22, 0, 1, 1, "#9fb0b8")
    Y.line(12, 6, 32, 5, "#26323c"); Y.line(12, 7, 30, 6, "#26323c"); Y.line(17, 3, 28, 2, "#26323c"); Y.line(5, 10, 18, 9, "#26323c")
    for x in range(22, 40, 3):
        Y.rect(x, 9, 2, 1, "#26323c")
    Y.line(2, 16, 41, 13, "#7d929a")
    p.paste(Y, 13, 44)
    for x in range(15, 55):
        for j in range(4):
            if (x * 3 + j * 2) % 5 < 3:
                p.dot(x, 60 - (x - 15) * .07 + j, "#9fbabd" if j < 2 else "#7ba0a5")
    p.dot(98, 60, "#ffffff"); p.dot(99, 60, "#ffffff")
    # greenery below the rail, and the dark pine on the right
    G = ["#1c3a22", "#2f5a2c", "#4f8036", "#7fa846", "#b5cf63"]
    for cx, cy, rx, ry in [(6, 76, 10, 6), (19, 75, 9, 6), (32, 74, 9, 6), (45, 75, 9, 6), (57, 76, 8, 5), (84, 76, 9, 5), (97, 74, 9, 6), (110, 75, 9, 6), (122, 74, 9, 7)]:
        bush(p, cx, cy, rx, ry, G, cx, ["#c9dc7a"] if cx % 3 == 0 else None)
    bush(p, 98, 69, 5, 4, ["#5a7f2c", "#8aae3c", "#c6d94e", "#e6ee82"], 4)
    D = ["#0f1f18", "#1b3324", "#2a4a2f", "#3f6439"]
    p.rect(117, 40, 3, 40, "#3a2c26"); p.rect(117, 40, 1, 40, "#5c463a"); p.line(118, 58, 108, 66, "#3a2c26"); p.line(119, 50, 127, 44, "#3a2c26")
    for i, (cx, cy, rx, ry) in enumerate([(124, 6, 12, 8), (112, 14, 9, 6), (122, 20, 11, 8), (106, 24, 9, 5), (116, 30, 11, 7), (102, 36, 8, 5), (112, 41, 11, 6), (125, 38, 9, 8), (105, 49, 7, 4), (117, 52, 9, 5), (126, 58, 6, 6)]):
        bush(p, cx, cy, rx, ry, D, i + 3)
    for _ in range(60):
        x, y = int(rng.integers(96, 128)), int(rng.integers(2, 58))
        if tuple(p.a[y, x, :3]) in {tuple(int(v) for v in rgb(c)) for c in D}:
            p.dot(x, y, "#5b8048")
    for a, b in [((0, 6), (12, 2)), ((4, 0), (16, 6)), ((10, 0), (24, 4)), ((0, 11), (9, 7))]:       # a pine branch from above
        p.line(*a, *b, "#4a3a30")
        for f in np.linspace(.2, 1, 7):
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            p.line(x, y, x + 3, y + 2, "#2a4a2f"); p.line(x, y, x - 1, y + 3, "#1b3324"); p.line(x, y, x + 3, y - 2, "#3f6439")
    # stone wall, iron railing
    W = Px(128, 96)
    boulders(W, [(0, 80), (40, 79), (84, 79), (128, 81)], 97, ["#3f4348", "#5f6469", "#83888b", "#a8adad", "#cfd2cd"], "#2c2f33", 8, (12, 15), (-.4, -.9), 1.9)
    p.paste(W, 0, 0)
    for x in list(range(0, 50, 7)) + list(range(82, 128, 8)):
        bush(p, x, 80 + (x * 5) % 3, 3, 2, G[:4], x + 1)
    IRON, SH = "#23262c", "#6f757c"
    for y0, y1, t in [(48, 52, 2), (67, 71, 2)]:
        p.line(0, y0, 127, y1, IRON, t); p.line(0, y0, 127, y1, SH)
    for x, y0 in [(6, 47), (112, 50)]:
        p.rect(x, y0, 3, 39, IRON); p.rect(x, y0, 1, 39, SH); p.rect(x - 1, y0 - 1, 5, 2, IRON); p.rect(x - 1, y0 - 1, 4, 1, SH)
    p.rect(43, 68, 2, 18, IRON); p.rect(43, 68, 1, 18, SH)
    stand(p, OUTFITS["portofino"](), 66, 95, .35, 1, 4)
    return p


def santa_margherita():
    p = Px(96, 128)
    yy, xx = grid(p)
    vx, vy = 41, 57
    st = Street(p, vx, vy)
    n1 = noise2(128, 96, 1.9, 1.6, 5)
    p.fill(yy >= 0, dither(yy / 60, ["#86a5cf", "#a5bfdd", "#c9d8e8", "#e6ecf1"], 1.5))
    c = noise2(128, 96, 17, 6, 21) * .55 + noise2(128, 96, 7, 3, 22) * .45
    t = np.clip((c - .40) * 4.2, 0, 1)
    p.fill((t > .16) & (yy < 60), dither(np.clip(t * .8 + (n1 - .5) * .1, 0, 1), ["#a9b7ca", "#c5cfdc", "#e2e8ee", "#ffffff"], 1.8))
    # the far end: a green hill and a yellow house
    for x in range(32, 56, 3):
        bush(p, x, 47 + (x % 4), 4, 5, ["#23442a", "#3a6636", "#5f8f45", "#92b45c"], x)
    for x, h in [(35, 9), (38, 7), (52, 8)]:
        fir(p, x, 50, h, ("#17301f", "#24452b", "#3a6636"), None, .3, x)
    p.rect(32, 52, 24, 9, "#cfc8b8"); p.rect(47, 52, 6, 4, "#8fae5c"); p.rect(47, 56, 7, 1, "#a9a192")
    p.rect(36, 49, 11, 10, "#f0cf6a"); p.rect(36, 48, 11, 1, "#fbe9b0"); p.rect(45, 49, 2, 10, "#c9a040")
    for x in (38, 41, 44):
        p.rect(x, 51, 1, 2, "#4a6f5a"); p.rect(x, 55, 1, 2, "#4a6f5a")
    PLAIN = lambda ramp, base, a=.25: (lambda i, n, v, h, x, y: pick(ramp, base + (n1[y, x] - .5) * a, x, y))
    OR = ["#a3502c", "#c96d38", "#e58c48", "#f5ad63"]
    # left: the orange house further down, then the salmon one with grilles close by
    st.panel(-1, 2.55, 7.5, -70, 150, PLAIN(["#b9683f", "#dd8f56", "#efb27a"], .5)); st.panel(-1, 2.55, 7.5, -70, -14, "#d9c9ae"); st.panel(-1, 3.3, 3.8, 30, 70, "#6b4a3a"); st.panel(-1, 3.3, 3.8, 95, 130, "#6b4a3a")
    st.panel(-1, 1.95, 2.75, -70, 156, PLAIN(OR, .62)); st.panel(-1, 1.95, 2.75, 152, 158, "#7a4a34"); st.panel(-1, 1.95, 2.0, -70, 152, "#b9683f"); st.panel(-1, 2.0, 2.75, -70, -20, PLAIN(["#b9a58a", "#d9c9ae", "#efe4cc"], .5))
    for h0 in (30, 88):
        st.panel(-1, 2.18, 2.4, h0 - 3, h0 + 34, "#f7c890"); st.panel(-1, 2.21, 2.37, h0, h0 + 31, "#4a3a36")
    SAL = ["#b36a4a", "#d28a60", "#e7a67a", "#f6c79a"]
    CREAM = ["#c9a67a", "#e2c596", "#f3dfb4"]
    def left(i, n, v, h, x, y):
        z = (1 / st.k(x, -1) - 1) / .235
        if h > 136:
            return "#5d4a3c" if h > 141 else "#8a6a4a"           # eaves and gutter
        if z - math.floor(z) < .30:
            return pick(CREAM, .62 + (n1[y, x] - .5) * .4, x, y)    # painted pilasters
        return pick(SAL, .58 + (n1[y, x] - .5) * .35 + (.18 if h > 100 else 0), x, y)
    st.panel(-1, 1, 2.0, -8, 144, left)
    st.panel(-1, 1, 2.0, -70, -8, lambda i, n, v, h, x, y: pick(["#a8957c", "#cbb99c", "#e8d9bd", "#f7eedb"], .60 + (n1[y, x] - .5) * .4 - (.34 if ((h + 70) % 15) < 1.4 or (int((h + 70) // 15) * 9 + int(60 / st.k(x, -1))) % 21 == 0 else 0), x, y))
    st.panel(-1, 1, 2.0, -11, -7, "#fbf3e2")
    def grille(i, n, v, h, x, y):
        return "#6f7a84" if int(h) % 9 < 1.6 * (1 / st.k(x, -1)) or i == n // 2 else "#20262e"
    for s0, s1 in [(1.0, 1.09), (1.30, 1.46)]:
        st.panel(-1, s0, s1 + .025, -6, 92, "#fbecc8"); st.panel(-1, s0, s1, -4, 88, grille)
    st.panel(-1, 1.58, 1.88, -70, 34, "#f7eedb"); st.panel(-1, 1.62, 1.84, -70, 28, lambda i, n, v, h, x, y: "#8a5a3c" if i % 2 else "#6b432c"); st.panel(-1, 1.62, 1.80, 62, 94, "#fbecc8"); st.panel(-1, 1.65, 1.77, 65, 91, "#33302f")
    p.rect(0, 26, 11, 17, "#7a2433"); p.rect(0, 26, 11, 1, "#a8485a"); p.rect(10, 26, 1, 17, "#4a1420")                                      # the town map on its board
    for y, w in [(29, 7), (31, 8), (39, 8), (41, 6)]:
        p.rect(1, y, w, 1, "#d9a5a0")
    p.line(1, 36, 4, 34, "#f0d8c8"); p.line(4, 34, 8, 35, "#f0d8c8"); p.dot(8, 34, "#ffffff"); p.rect(2, 37, 7, 1, "#c98a8a")
    p.rect(0, 3, 16, 1, "#2b2a2f"); p.line(3, 6, 14, 3, "#2b2a2f"); p.ellipse(8, 5, 2, 1.4, "#2b2a2f"); p.rect(16, 0, 4, 4, "#2b2a2f"); p.rect(17, 1, 2, 2, "#cfe0e6")                                  # wrought iron lamp
    p.line(26, 41, 31, 39, "#2b2a2f"); p.rect(30, 40, 3, 1, "#2b2a2f"); p.rect(30, 41, 3, 3, "#fff3c8"); p.rect(30, 44, 3, 1, "#2b2a2f")
    p.rect(26, 50, 4, 3, "#e9e4da"); p.dot(27, 51, "#c23f30"); p.dot(28, 51, "#c23f30")
    # right: the ochre house with balconies, then red and cream, then a sandy ground floor close by
    st.panel(1, 2.45, 6.2, -70, 176, lambda i, n, v, h, x, y: pick(["#c07a2e", "#e09a3e", "#f3b75c", "#fbd288"] if h < 160 else ["#c98a3a", "#f0c060"], .56 + (n1[y, x] - .5) * .3, x, y))
    st.panel(1, 2.45, 6.2, 172, 182, "#8a5a34"); st.panel(1, 2.45, 6.2, -70, -20, PLAIN(["#b9925c", "#dcb77a", "#f0d49c"], .5))
    for s0, s1 in [(2.62, 2.86), (3.5, 3.95), (4.8, 5.3)]:
        for h0 in (30, 78, 126):
            st.panel(1, s0, s1, h0, h0 + 30, "#33604a")
    for h0 in (26, 74, 122):
        st.panel(1, 3.3, 4.2, h0, h0 + 3, "#fbd288"); st.panel(1, 3.3, 4.2, h0 + 3, h0 + 14, lambda i, n, v, h, x, y: "#3a2f2f" if i % 2 == 0 or v > .85 else None)
    def right(i, n, v, h, x, y):
        far = 1 / st.k(x, 1) > 1.76
        if h > 56 and far:
            f = (h - 56) % 74
            red = f < 46
            return pick(["#7a2c2c", "#a03e38", "#bb5548", "#d17560"] if red else ["#c4a273", "#e2c596", "#f3dfb4"], .54 + (n1[y, x] - .5) * .35 - (.3 if f % 23 < 1.5 and red else 0), x, y)
        if h > 56:
            return pick(["#c4a273", "#dcbd8c", "#ecd4a4"], .56 + (n1[y, x] - .5) * .35, x, y)
        if h > 48:
            return "#fbecc8" if h > 52 else "#b9955f"
        if h < -56:
            return "#3c4248" if h < -59 else "#6b7278"
        seam = (h + 56) % 21 < 2.4
        return pick(["#9a8058", "#bb9e70", "#d8bd8e", "#ecd8ae"], .58 + (n1[y, x] - .5) * .4 - (.36 if seam else 0), x, y)
    st.panel(1, 1, 2.45, -70, 260, right)
    st.panel(1, 1.76, 1.80, -56, 230, "#6b2f2f")
    st.panel(1, 1.86, 2.12, -70, 26, "#fbf3e2"); st.panel(1, 1.90, 2.08, -70, 21, "#4a332c"); st.panel(1, 2.20, 2.38, -70, 14, "#5a7068")
    for j in range(16):                                          # green shutters, high up
        p.rect(76, j - 1, 7, 1, "#2f4f48" if j % 2 else "#48706a")
    p.rect(83, 0, 1, 15, "#1f3630"); p.rect(75, 0, 1, 15, "#1f3630"); p.rect(75, 14, 9, 1, "#1f3630"); p.poly([(84, 0), (96, 0), (96, 3), (84, 11)], "#d8bd8e"); p.poly([(87, 0), (96, 0), (96, 1), (87, 6)], "#4a5a66")
    p.rect(30, 57, 5, 4, "#d9d2c2"); bush(p, 32, 55, 3, 3, ["#2f5a30", "#5a8a3c", "#9ab84e"], 3); p.rect(33, 55, 3, 3, "#d83f8a"); p.rect(35, 58, 1, 2, "#2b2a2f")      # a planter and a pink scooter
    # paving: slabs on both sides of a smooth strip
    for y in range(vy + 2, 128):
        k = (y - vy) / (127 - vy)
        for x in range(96):
            u = (x - vx) / k
            if not -vx - .5 <= u <= 54.5:
                continue
            d = 1 / k
            strip = -9 < u < 14
            if strip:
                joint = (d * 9) % 2 < .16 * (1 + d * .2) or abs(u + 9) < .8 or abs(u - 14) < .8
                t = .62
            else:
                a, b = d * 15 + u * .16, d * 15 - u * .16
                joint = (a % 3) < .22 * (1 + d * .3) or (b % 3) < .22 * (1 + d * .3)
                t = .46 + (.08 if (int(a // 3) + int(b // 3)) % 2 else 0)
            t += (n1[y, x] - .5) * .30 - (.26 if joint else 0) + (noise2(128, 96, 11, 5, 14)[y, x] - .5) * .25 if False else (n1[y, x] - .5) * .30 - (.26 if joint else 0)
            p.dot(x, y, pick(["#6d6c70", "#8b8a8b", "#a9a7a3", "#c6c3ba", "#dedace"], t, x, y))
    for cx, cy, rx in [(28, 95, 3), (27, 103, 4), (75, 91, 4), (76, 107, 6), (9, 112, 4)]:      # patches where the stone has worn
        p.ellipse(cx, cy, rx, rx * .42, "#d8d2c2"); p.ellipse(cx, cy + .6, rx * .7, rx * .22, "#bdb6a6")
    stand(p, OUTFITS["margherita"](), 49, 124, .32, 1, 3)
    return p


def photo_night():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.9, 1.6, 5)
    # ceiling of the ship's lounge
    p.fill(yy < 40, dither(.4 + (xx - 20) / 160 + yy / 60, ["#8a5f7c", "#b98aa2", "#dcb6c4", "#f3d9df"], 1.8))
    p.poly([(42, 6), (52, 2), (96, 1), (96, 6)], "#f7e8ea"); p.poly([(0, 14), (20, 15), (20, 24), (0, 21)], "#6b3050")
    for x, y in [(36, 2), (70, 4), (3, 9), (4, 14)]:
        p.rect(x, y, 5, 1, "#ffffff"); p.rect(x + 1, y + 1, 3, 1, "#ffe9c0")
    for x in range(0, 9, 2):
        p.dot(x, 21 + x % 3, "#ff9a7a")
    # the backdrop: a printed beach
    bx, by, foot = 21, 7, 84
    B = (xx >= bx) & (yy >= by) & (yy < foot)
    p.fill(B, dither(np.clip((yy - by) / 72 + .26 * np.exp(-(((xx - 68) / 13) ** 2 + ((yy - 14) / 15) ** 2)), 0, 1), ["#0c2f9a", "#1247bb", "#1e63d4", "#3f86e6", "#74b0f2"], 1.6))
    for x, y, w in [(36, 56, 6), (38, 54, 3), (72, 57, 6), (75, 55, 3), (80, 60, 5)]:
        p.rect(x, y, w, 1, "#cfe2f8"); p.rect(x + 1, y + 1, w, 1, "#8fbcf0")
    p.fill(B & (yy >= 68) & (yy < 76), dither((yy - 67) / 10 + (n1 - .5) * .3, ["#0d3f94", "#1759b4", "#2f7fd0"], 2)); p.rect(bx, 67, 96, 1, "#0a2f78")
    sand = B & (yy >= np.interp(xx, [21, 40, 60, 96], [71, 73, 73, 77]))
    p.fill(sand, dither(.72 + (noise2(128, 96, 9, 2, 7) - .5) * .6, ["#c9ad92", "#e8d3b8", "#fbf0dc"], 2.2))
    for x in range(21, 96):
        y = int(np.interp(x, [21, 40, 60, 96], [71, 73, 73, 77]))
        if (x * 7) % 5 < 3:
            p.dot(x, y, "#ffffff")
    P1, P2 = ["#0f3a2c", "#24603a", "#4a8a3f", "#8fb44a", "#e6d466"], ["#5a2a1c", "#a34a24", "#e0702f", "#ffa552", "#ffd98a"]
    print_ = Px(96, 128)                                         # printed on the cloth, so nothing sticks out above it
    palm(print_, 27, 82, 17, 57, P1, 3, 13, 5, 3)
    palm(print_, 57, 84, 14, 38, P2, 5, 13, 13, 3)
    palm(print_, 54, 80, 21, 60, P1, 9, 15, 12, 3)
    print_.a[~B] = 0
    p.paste(print_, 0, 0)
    p.rect(12, 5, 84, 2, "#8a8792"); p.rect(12, 5, 84, 1, "#cfcdd6"); p.rect(26, 3, 4, 2, "#5a4a5a"); p.rect(20, 7, 1, 78, "#d9d4dc")
    # pink carpet, half of it patterned
    fl = yy >= np.interp(xx, [0, 21, 96], [80, 81, 83.5])
    p.fill(fl, dither(.55 + (n1 - .5) * .25 - (yy - 80) / 150 + (xx - 40) / 300, ["#a24f80", "#c56e9c", "#e08fb8", "#f3b4d0"], 2))
    M = fl & (yy > np.interp(xx, [0, 24, 42, 74, 96], [82, 84, 93, 97, 128])) & (xx < np.interp(yy, [84, 97, 128], [26, 74, 88]))
    for y in range(80, 128):
        for x in range(96):
            if not M[y, x]:
                continue
            k = .55 + (y - 80) / 62
            u, v = x / k * .34 + (y - 80) * .05, (y - 80) / k * .42
            w = math.sin(u * 1.35 + math.sin(v * 1.9) * 1.5) + math.sin(v * 2.4 + u * .5)
            p.dot(x, y, "#23204a" if .05 < w < .38 else "#ffffff" if -.22 < w <= -.06 else "#8a1f3c" if w > .95 else "#4a3fa8" if .62 < w <= .82 else "#f3b4d0" if w < -.9 else "#d87fac")
    # suitcase, and him on top of the world
    S = (43, 73)
    man = foot_up()
    p.paste(man, 34, 27)
    p.rect(S[0], S[1], 15, 23, "#6b3a22"); p.fill((xx >= S[0]) & (xx < S[0] + 15) & (yy >= S[1]) & (yy < S[1] + 23), dither(.62 - (xx - S[0]) / 34 + (n1 - .5) * .5, ["#3a1c12", "#5c301c", "#7f4526", "#a5633a"], 2))
    p.rect(S[0], S[1], 15, 1, "#c98a58"); p.rect(S[0], S[1], 1, 23, "#a5633a"); p.rect(S[0] + 13, S[1], 2, 23, "#3a1c12"); p.rect(S[0], S[1] + 22, 15, 1, "#2a120c")
    for y in (S[1] + 3, S[1] + 18):
        p.rect(S[0], y, 15, 1, "#3a1c12"); p.dot(S[0] + 13, y, "#ffe08a"); p.dot(S[0] + 1, y, "#ffe08a")
    p.rect(S[0] - 1, S[1] + 8, 1, 6, "#3a1c12")
    for j in range(4):
        for i in range(32):
            if man.a[44 + j, i, 3] and i > 12 and tuple(man.a[44 + j, i, :3]) in {(255, 255, 255), (180, 186, 206), (95, 174, 74)}:
                p.a[70 + j, 34 + i] = man.a[44 + j, i]
    # studio lamp on a stand
    p.poly([(67, 24), (86, 20), (91, 26), (89, 41), (78, 46)], "#15151c"); p.poly([(68, 25), (86, 21), (88, 24)], "#5a5f70"); p.line(67, 24, 78, 46, "#c23f30"); p.poly([(86, 21), (91, 26), (89, 41), (87, 40)], "#e9f4ff")
    p.ellipse(77, 33, 3, 2.6, "#4a4f60"); p.ellipse(77, 33, 1.8, 1.5, "#15151c")
    p.rect(90, 25, 4, 4, "#23232c"); p.rect(92, 26, 2, 2, "#4fe08a")
    p.rect(91, 29, 2, 82, "#15151c"); p.rect(91, 29, 1, 82, "#4a4f60"); p.rect(88, 52, 6, 7, "#15151c"); p.dot(89, 54, "#ff5a4a")
    for x1, y1 in [(70, 109), (95, 107)]:
        p.line(91, 87, x1, y1, "#15151c", 2)
    p.line(75, 105, 71, 109, "#ffd23f", 2); p.line(91, 109, 80, 100, "#15151c")
    # the photographer, from behind
    SU = ["#0c0c13", "#181822", "#272734", "#3c3c4d"]
    body = Px(96, 128)
    body.poly([(-2, 36), (6, 32), (18, 32), (24, 36), (27, 52), (26, 70), (27, 90), (-2, 92)], SU[1])
    body.poly([(-2, 88), (24, 88), (22, 110), (18, 128), (6, 128), (8, 104), (4, 128), (-2, 128)], SU[0])
    body.poly([(17, 34), (30, 38), (39, 33), (43, 38), (32, 48), (22, 50)], SU[1])
    m = body.a[..., 3] > 0
    p.paste(body, 0, 0)
    p.fill(m & (yy < 92), dither(.42 + (noise2(128, 96, 5, 8, 14) - .5) * .8 - (yy - 34) / 260, SU, 2)); p.fill(m & (yy >= 92), dither(.26 + (noise2(128, 96, 4, 9, 15) - .5) * .7, SU, 2))
    p.line(12, 36, 12, 90, SU[0]); p.line(17, 36, 20, 46, SU[0]); p.rect(20, 70, 5, 1, SU[3]); p.line(24, 37, 38, 34, SU[3]); p.rect(4, 31, 13, 3, SU[2]); p.rect(4, 31, 13, 1, SU[3])
    BR = ["#6b3d2c", "#8f5740", "#b0704f", "#cf9068", "#ecb48c"]
    head = ((xx - 13) / 7.4) ** 2 + ((yy - 23.5) / 8.6) ** 2 <= 1
    p.fill(head, dither(np.clip(.80 - (yy - 15) / 24 - np.abs(xx - 11) / 26, 0, 1), BR, 2)); p.rect(9, 30, 9, 2, BR[1]); p.rect(20, 23, 1, 4, BR[3]); p.rect(6, 23, 1, 4, BR[1])
    p.rect(20, 21, 4, 1, "#23232c")
    p.rect(27, 28, 9, 7, "#101016"); p.rect(29, 26, 5, 2, "#23232c"); p.rect(35, 29, 4, 5, "#23232c"); p.rect(38, 30, 1, 3, "#7f9cc0"); p.rect(27, 28, 9, 1, "#3c3c4d"); p.rect(28, 25, 2, 2, "#23232c")      # the camera
    p.rect(33, 32, 5, 5, BR[3]); p.rect(33, 32, 5, 1, BR[4]); p.rect(37, 34, 1, 3, BR[1]); p.rect(38, 35, 2, 3, "#f2f2f6")
    return p


def sa_caleta():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.8, 1.5, 5)
    rng = np.random.default_rng(3)
    hz = 48
    overcast(p, hz, ["#7f8ea8", "#9dabc0", "#bcc8d6", "#d8e0e8", "#f3f5f6"], 11, .06)
    p.fill((yy > hz - 5) & (yy <= hz), dither((yy - hz + 5) / 6, ["#d8e0e8", "#eef2f4"], 2))
    ridge(p, [(0, 42), (3, 41), (9, 43), (13, 42.5), (16, 43), (18, 47), (19, 50), (96, 60)], hz + 1, ["#7f879b", "#949bab", "#aab0bc"], .5, 4, 3)
    sea = (yy >= hz) & (yy < 82)
    ripples(p, sea, ["#4d6480", "#647c96", "#8197ad", "#a5b7c6", "#d3dee4"], 6, 7, 1.0, .08, .30)
    p.rect(0, hz, 96, 1, "#a5b7c6")
    glitter(p, 60, 24, hz + 2, 70, ["#eef3f5", "#c9d6de"], 60, 5, .3, .06)
    p.rect(91, 45, 1, 8, "#f6f8f9"); p.rect(89, 53, 5, 1, "#ffffff"); p.dot(92, 48, "#e4eaee"); p.dot(92, 50, "#e4eaee"); p.rect(89, 54, 5, 1, "#5f7690")      # a sailing boat
    # the edge of the cliff
    ROCK = ["#6b4a35", "#96694a", "#bd8c62", "#dbb185", "#f0d3a8", "#fae8c8"]
    edge = [(0, 68), (8, 66), (20, 68), (34, 67), (44, 70), (52, 72), (64, 71), (78, 69), (88, 67), (96, 68)]
    boulders(p, edge, [(0, 82), (30, 80), (50, 77), (70, 78), (96, 79)], ROCK, "#5a3a2a", 7, (9, 13), (-.5, -.8), 1.9)
    e = np.interp(np.arange(96), *zip(*edge)) + (fractal1(96, 5, 8) - .5) * 3
    for x in range(96):
        p.dot(x, round(e[x]), ROCK[5] if x % 3 else ROCK[4])
    ground = yy >= np.interp(xx, [0, 12, 30, 50, 70, 96], [80, 79, 77, 75, 76, 77])
    p.fill(ground, dither(np.clip(.52 + (noise2(128, 96, 9, 4, 14) - .5) * .7 + (n1 - .5) * .35 - (yy - 80) / 330, 0, 1), ["#8a5230", "#aa6b3e", "#c78650", "#dfa66d", "#efc492"], 2.0))
    for _ in range(330):                                         # pebbles, larger towards us
        y = int(80 + 48 * rng.random() ** .8); x = int(rng.integers(0, 96))
        f = (y - 78) / 50
        s = 1 + (1 if rng.random() < f * .7 else 0)
        p.rect(x, y, s, 1, ["#f3d9b2", "#e6bd8c", "#fbe9cc"][int(rng.integers(0, 3))])
        if y < 127:
            p.rect(x, y + 1, s, 1, "#8a5230")
    for cx, cy, rx, ry in [(81, 83, 6, 2.2), (5, 124, 6, 4), (36, 114, 3, 2), (92, 98, 3, 1.4), (71, 125, 4, 2.4), (0, 115, 4, 3)]:       # a few real stones
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        p.fill((m < 1.5) & (yy > cy), "#7a4a2c"); p.fill(m < 1, dither(.9 - (xx - cx + rx) / (3.2 * rx) - (yy - cy + ry) / (4 * ry), ROCK[1:], 2.2))
    girl, me = her("summer", "up", True), OUTFITS["ibiza"]()
    stand(p, girl, 60, 106, .28, -1, 2)
    stand(p, me, 41, 106, .28, -1, 2)
    return p


def es_cubells():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.8, 1.5, 5)
    rng = np.random.default_rng(9)
    hz = 17
    overcast(p, hz + 1, ["#b3bfcc", "#c9d3dc", "#dfe5ea", "#f2f5f6"], 5, .10, .8)
    sea = (yy >= hz) & (yy < 70)
    ripples(p, sea, ["#4f6f8a", "#6a8aa2", "#8ba6b8", "#aec2cd", "#d5e0e5"], 6, 9, 1.0, .10, .34)
    p.rect(0, hz, 96, 1, "#d5e0e5")
    # cliffs one behind the other
    CL = ["#3f5a50", "#5a7560", "#7d9270", "#a8a888", "#d3c4a2"]
    ridge(p, [(0, 60), (33, 23), (36, 19), (41, 14), (47, 14), (56, 15), (66, 14), (74, 8), (82, 5), (90, 7), (96, 6)], 42, ["#5f7880", "#768d8f", "#91a39c", "#b0b8a8"], 1.0, 5, 3, .4)
    p.fill((yy > np.interp(xx, [30, 34, 60, 96], [40, 23, 27, 40])) & (yy < 45) & (xx > 33) & (np.abs(p.a[..., 0].astype(int) - 0) >= 0) & (xx < 34), "#91a39c")
    top = ridge(p, [(0, 80), (47, 24), (52, 22), (60, 18), (68, 14), (75, 8), (82, 5), (90, 6), (96, 5)], 66, CL, 1.4, 5, 8, .5)
    shore = lambda y: np.interp(y, [18, 23, 27, 31, 35, 40, 46, 52], [34, 40, 50, 57, 61, 72, 79, 90])
    s = np.array([shore(y) for y in range(128)])[:, None]
    p.fill((yy >= hz) & (yy < 66) & (xx < s) & (yy >= 22), dither(np.clip(.44 + (noise2(128, 96, 8, 1.1, 12) - .5) * .7 - (yy - 22) / 90, 0, 1), ["#4f6f8a", "#6a8aa2", "#8ba6b8", "#aec2cd"], 2))
    for y in range(24, 54):                                      # pale beach and surf along the foot
        x = int(s[y, 0])
        p.rect(x - 1, y, 2, 1, "#f0ece0"); p.rect(x + 1, y, 2, 1, "#d9c49c"); p.dot(x + 3, y, "#b99a70")
    for pts, c in [([(66, 24), (72, 28), (78, 30), (84, 29), (92, 30)], "#ecd9b4"), ([(60, 29), (66, 32), (73, 35), (80, 38)], "#d3b88a"), ([(72, 14), (78, 12), (84, 13)], "#e2b48a"), ([(82, 11), (88, 13), (95, 12)], "#d99a70")]:       # tracks and bare rock
        for a, b in zip(pts, pts[1:]):
            p.line(*a, *b, c, 2)
    for _ in range(150):
        x = int(rng.integers(40, 96)); y = int(np.interp(x, [40, 60, 75, 96], [24, 20, 10, 8]) + rng.random() * 34)
        if x > s[min(127, y), 0] + 4 and y < 52:
            p.rect(x, y, 2, 1, ["#2f4a40", "#466350", "#5a7560"][int(rng.integers(0, 3))])
    for x, y in [(70, 37), (73, 39), (76, 40), (62, 26), (66, 27)]:
        p.rect(x, y, 2, 1, "#ffffff"); p.dot(x, y + 1, "#c98a62")
    for x, y, w in [(43, 34, 3), (48, 34, 3), (50, 37, 2), (30, 22, 4)]:                 # boats in the bay
        p.rect(x, y, w, 1, "#ffffff"); p.rect(x, y + 1, w, 1, "#43627c")
    # shrubs on both sides, dry grass behind the wall
    p.fill(yy >= 62, dither(.5 + (noise2(128, 96, 5, 2.2, 16) - .5) * .8 + (n1 - .5) * .4, ["#3d4a2c", "#5f6a3c", "#8a8a54", "#b5ab6e"], 2))
    G = ["#1c3322", "#2f5030", "#4c7240", "#7a9a52", "#a9bf6c"]
    for cx, cy, rx, ry in [(3, 50, 9, 12), (14, 58, 10, 12), (26, 60, 9, 13), (6, 72, 12, 12), (22, 76, 12, 9), (38, 66, 8, 12), (52, 64, 9, 10), (64, 62, 9, 10), (76, 60, 10, 11), (88, 56, 10, 13), (94, 44, 8, 13), (80, 70, 12, 9), (92, 70, 9, 9), (64, 74, 12, 8), (46, 78, 11, 8)]:
        bush(p, cx, cy, rx, ry, G, cx * 3 + cy)
    for a, b in [((24, 50), (21, 40)), ((21, 40), (17, 36)), ((21, 40), (24, 35)), ((38, 56), (39, 24)), ((39, 30), (42, 26)), ((47, 58), (49, 44)), ((12, 48), (8, 38)), ((30, 52), (32, 40))]:
        p.line(*a, *b, "#6d5a4a")
    for cx, cy in [(8, 92), (18, 90), (28, 84), (4, 84)]:         # dry grass
        for _ in range(26):
            x, y = cx + rng.normal() * 6, cy + rng.normal() * 4
            p.line(x, y, x + rng.normal() * 2, y - 3, ["#a89a66", "#c9bb84", "#7d7a4a"][int(rng.integers(0, 3))])
    # rail, wall and road
    rail = lambda x: 90 - x * .27
    for x in range(96):
        p.rect(x, rail(x), 1, 3, "#59595f"); p.dot(x, rail(x), "#a5a5ab")
    wt, wb = (lambda x: 103 - x * .27), (lambda x: 123 - x * .32)
    STN = ["#7a4f30", "#a87040", "#cf955a", "#e6b880", "#f3d9ac"]
    W = Px(96, 128)
    boulders(W, np.array([wt(x) + 6 for x in range(96)]), [(0, wb(0) + 1), (95, wb(95) + 1)], STN, "#8a7a68", 11, (8, 11), (-.4, -.8), 1.7)
    p.paste(W, 0, 0)
    for x in range(96):
        a = wt(x)
        for y in range(int(round(a)), int(round(a + 7))):
            f = (y - a) / 7
            p.dot(x, y, pick(["#a5805a", "#cda47a", "#e6c8a0", "#f7e6c8"], .86 - f * .55 + (n1[y, x] - .5) * .5, x, y))
        p.dot(x, round(a + 7), "#8a5f3e")
    road = yy > np.array([wb(x) for x in range(96)])[None, :]
    p.fill(road, dither(.45 + (n1 - .5) * .7 + (noise2(128, 96, 9, 4, 24) - .5) * .4, ["#565c50", "#6d7364", "#878c7a", "#a5a892"], 2.0))
    for x in range(96):
        p.dot(x, round(wb(x)) + 1, "#4a4a40")
    girl, me = her("summer", "up"), on_the_wall()
    stand(p, girl, 61, 121, .30, -1, 3)
    p.paste(me, 22, 71)
    for i in range(8):
        for j in range(2):
            x, y = 40 + i + j, 125 - j
            p.a[y, x, :3] = p.a[y, x, :3] * .72
    p.paste(me, 22, 71)
    return p


def gala_night():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.8, 1.5, 5)
    rng = np.random.default_rng(8)
    hz = 54
    glow = np.exp(-(((xx - 20) / 60) ** 2 + ((yy - hz) / 16) ** 2))
    p.fill(yy <= hz, dither(np.clip(yy / hz * .62 + glow * .42, 0, 1), ["#232a5c", "#38427c", "#545f9a", "#7b82b4", "#a99fc4", "#d9b4bd", "#f3cdb0"], 1.6))
    for _ in range(26):
        x, y = int(rng.integers(0, 96)), int(34 * rng.random() ** 1.4)
        p.dot(x, y, ["#ffffff", "#c9cdf0"][int(rng.integers(0, 2))])
    m = (np.hypot(xx - 77, yy - 15) <= 5.0) & (np.hypot(xx - 80, yy - 13) > 4.4)       # a young moon
    p.fill(m, "#fff6d6")
    for x, y, w, c in [(4, 41, 26, "#8a7fb0"), (30, 44, 30, "#a58fb8"), (64, 38, 24, "#6d6fa8"), (0, 47, 18, "#c9a0b4"), (58, 49, 30, "#a58fb8")]:
        p.rect(x, y, w, 1, c)
    sea = (yy > hz) & (yy < 112)
    ripples(p, sea, ["#0f1a40", "#1a2856", "#2a3b70", "#43558c", "#6d78a6"], 6, 9, 1.0, .10, .44)
    p.rect(0, hz + 1, 96, 1, "#8a86b0")
    glitter(p, 77, 2.4, hz + 2, 84, ["#fff6d6", "#c9cdf0", "#8a93c4"], 60, 4, .16, .06)
    glitter(p, 14, 9, hz + 2, 74, ["#f3cdb0", "#a99fc4"], 50, 7, .5, .10)
    p.rect(35, hz - 1, 5, 1, "#1a2856"); p.rect(36, hz - 2, 3, 1, "#1a2856"); p.dot(37, hz - 3, "#ffd97a"); p.dot(39, hz - 1, "#ffd97a")      # another ship, far away
    # the ship's rail: glass, white metal and a varnished handrail
    top = lambda x: 74 + x * .16
    GL = ["#141d3e", "#1f2b54", "#33406e", "#56608a"]
    for x in range(96):
        a = top(x)
        for y in range(int(round(a)) + 5, int(round(a)) + 37):
            f = (y - a - 5) / 32
            t = .34 + (noise2(128, 96, 14, 9, 33)[y, x] - .5) * .5 + (.30 if (x + y) % 46 < 5 else 0) - f * .1 if False else .34 + (n1[y, x] - .5) * .16 + (.34 if (x * .8 + y) % 44 < 6 else 0) - f * .12
            p.dot(x, y, pick(GL, t, x, y))
    for x in range(96):
        a = top(x)
        for j, c in enumerate(["#e6a066", "#b9683a", "#8a4526", "#5a2a1c"]):
            p.dot(x, round(a) + j, c)
        for j, c in enumerate(["#fff3dc", "#f0dcc0", "#b9a592"]):
            p.dot(x, round(a) + 4 + j, c)
        for j, c in enumerate(["#fff3dc", "#e2cdb4", "#a8948a"]):
            p.dot(x, round(a) + 37 + j, c)
        for y in range(int(round(a)) + 40, 128):
            p.dot(x, y, pick(["#0f1a40", "#1a2856"], n1[y, x], x, y))
    for x in (9, 84):
        a = round(top(x))
        p.rect(x, a + 4, 3, 44, "#f0dcc0"); p.rect(x, a + 4, 1, 44, "#fff8ea"); p.rect(x + 2, a + 4, 1, 44, "#a8948a")
    for _ in range(26):                                          # wake seen through the glass
        x, y = int(18 + rng.random() * 66), int(102 + rng.random() * 8)
        p.rect(x, y, 2, 1, "#8a93c4")
    # deck under a warm lamp
    dk = yy >= np.array([116 + x * .05 for x in range(96)])[None, :]
    lamp = np.exp(-(((xx - 48) / 30) ** 2 + ((yy - 124) / 9) ** 2))
    p.fill(dk, dither(np.clip(.22 + lamp * .55 + (n1 - .5) * .2, 0, 1), ["#4a2a28", "#7a4632", "#ab6b44", "#d99a60", "#f7c98a"], 2.0))
    for y in (119, 123, 127):
        for x in range(96):
            if dk[y, x]:
                p.dot(x, y, "#4a2a28")
    p.rect(0, 116, 96, 1, "#fff3dc")
    stand(p, lit(OUTFITS["gala"](), "#ffd9a0", -1, 1.0, ("#ffb870", .06)), 47, 125, .45, 1, 4)
    return p
