"""Postcards from Crete, Amsterdam and Paris."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter

from hero import WARDROBE
from pixelkit import B4, Px, dither, fractal1, noise1, noise2, rgb
from scenery import *


def crete_sunset():
    p = Px(128, 96)
    yy, xx = grid(p)
    hz, sx, sy = 53, 86, 45
    sky(p, ["#4c7bb2", "#7ea5c6", "#b9c6bf", "#ecd6a0", "#ffcf76", "#ffb052", "#ff9447"], hz, 1.5, glow=(sx, sy + 4, 46, 20, .34))
    for x, y, w, c in [(8, 21, 22, "#dcae9a"), (13, 22, 26, "#f0c09a"), (40, 28, 14, "#f6cf9c"), (100, 17, 20, "#cdbcae"), (106, 18, 18, "#e6cda8")]:
        p.rect(x, y, w, 1, c)
    r = np.hypot(xx - sx, yy - sy)
    p.fill((r < 12) & (B4[yy.astype(int) % 4, xx.astype(int) % 4] < (12 - r) / 7), "#ffd987")
    p.fill(r < 6.6, "#ffe9a0"); p.fill(r < 5.2, "#fff8d6")
    ridge(p, [(0, 41), (10, 40), (22, 44), (36, 49), (48, 53), (128, 60)], hz, ["#a9748a", "#c58a86", "#dba287"], 1.0, 8, 3)
    p.rect(0, hz - 2, 15, 2, "#6f5668"); p.rect(12, hz - 5, 2, 3, "#f3e3d0"); p.dot(12, hz - 6, "#d8453a"); p.dot(13, hz - 6, "#d8453a")
    sea = (yy >= hz)
    ripples(p, sea, ["#1f3560", "#2c4b7a", "#406491", "#6582a6", "#a39aa8"], 4, 9, 1.1, .16, .42)
    p.rect(0, hz, 128, 1, "#c3a29a")
    glitter(p, sx, 3, hz, 86, ["#fff3c0", "#ffd27a", "#ffab58", "#d9835c"], 330, 3, .42, .12)
    shore = [(0, 57), (9, 56), (19, 60), (30, 62), (40, 68), (50, 75), (60, 80), (74, 83), (90, 82), (102, 78), (112, 73), (120, 71), (128, 67)]
    top = np.interp(np.arange(128), *zip(*shore)) + (fractal1(128, 5, 9) - .5) * 5
    rng = np.random.default_rng(2)
    for x in range(128):                                  # surf
        for k in range(5):
            if rng.random() < .72 - k * .15:
                p.dot(x + int(rng.integers(-1, 2)), top[x] - 1 - k, ["#fff2dc", "#e9d5cf", "#b9bcd0"][min(2, k // 2 + int(rng.integers(0, 2)))])
    boulders(p, top, 97, ["#2b2338", "#453649", "#6b5158", "#97706a", "#c89678", "#f2c18e"], "#1d1829", 5, (5, 15), (.55, -.85), 1.7)
    for cx, cy, rx, ry in [(108, 90, 7, 4), (117, 86, 5, 4), (97, 93, 6, 3), (4, 93, 6, 4)]:
        bush(p, cx, cy, rx, ry, ["#4a2c2c", "#8a4a2a", "#c9772e", "#f0a848"], cx)
    p.ellipse(72, 92, 9, 2.2, "#3a4a78"); p.ellipse(73, 92, 6, 1.2, "#ffb45c"); p.rect(70, 92, 5, 1, "#ffe9a0")
    stand(p, lit(WARDROBE["sunset"](), "#ffc37a", 1, .92, ("#5a4a78", .10)), 42, 89, .45, -1, 0)
    for x, y in [(56, 17), (63, 14), (68, 20)]:
        bird(p, x, y, "#5b5a78")
    return p


def spinalonga():
    p = Px(96, 128)
    yy, xx = grid(p)
    rng = np.random.default_rng(3)
    Y, YL, YS, YD = "#f6c62c", "#ffe15e", "#d9a01f", "#a06a18"
    # plaster under the eaves
    p.fill(yy < 128, dither(.55 + (noise2(128, 96, 7, 4, 4) - .5) * .9 - yy / 26 * .25, ["#c98f4a", "#e2ad62", "#f0c47c", "#fadb9c"], 2.2))
    for x, y in [(12, 11), (13, 12), (13, 13), (14, 14), (70, 12), (71, 13), (71, 14), (72, 15), (72, 16)]:
        p.dot(x, y, "#a8703a")
    p.rect(0, 0, 96, 6, "#6b4128")
    for x in range(0, 96, 7):
        p.rect(x, 0, 1, 6, "#4e2d1d"); p.rect(x + 1, 0, 6, 1, "#8a5836")
    p.rect(0, 6, 96, 1, "#3a2118")
    for x in range(0, 96, 2):                                   # sun through the slats
        if rng.random() < .7:
            p.rect(x, 7, 2, 1 + int(rng.integers(0, 3)), "#fff0b8")
    for x in (11, 47, 82):
        p.rect(x, 0, 7, 11, "#553120"); p.rect(x, 0, 2, 11, "#7d4c2e"); p.rect(x + 6, 0, 1, 11, "#3a2118"); p.rect(x, 11, 7, 1, "#8a5836"); p.rect(x + 1, 12, 7, 1, "#b98246")
    # woodwork
    p.rect(0, 20, 96, 86, Y); p.rect(0, 20, 96, 1, YL); p.rect(0, 21, 96, 1, Y); p.rect(0, 23, 96, 1, YS); p.rect(0, 24, 96, 1, YD)
    # inside
    ix, iy, iw, ih = 29, 28, 42, 78
    p.fill((xx >= ix) & (xx < ix + iw) & (yy >= iy) & (yy < iy + ih), "#2a1d18")
    wall = Px(iw, 56)
    boulders(wall, np.zeros(iw), 56, ["#33241c", "#443025", "#5a4132", "#715540"], "#241812", 8, (6, 8), (-.5, -.7), 1.5)
    p.paste(wall, ix, iy + 6)
    p.rect(ix, iy, iw, 7, "#241812")
    for x in range(ix + 3, ix + iw, 9):
        p.rect(x, iy + 1, 3, 5, "#3d2a1f")
    for x, y, w, h in [(33, 42, 8, 7), (60, 41, 8, 7), (60, 51, 8, 6)]:
        p.rect(x, y, w, h, "#8a6a4a"); p.rect(x + 1, y + 1, w - 2, h - 2, "#c4a878"); p.rect(x + 2, y + 2, w - 5, 1, "#7d5e40"); p.rect(x + 2, y + 4, w - 4, 1, "#7d5e40")
    p.rect(ix, iy + 62, iw, 16, "#3a2a20")
    p.fill((xx >= ix) & (xx < ix + iw) & (yy >= iy + 62) & (yy < iy + ih), dither(.2 + (yy - iy - 62) / 16 * .8 + (noise2(128, 96, 4, 2, 6) - .5) * .5, ["#30231b", "#45342a", "#5f4b3c", "#7d6650"], 2))
    p.rect(59, 82, 9, 9, "#7a4a28"); p.rect(59, 82, 9, 1, "#a8703c"); p.rect(66, 82, 2, 9, "#5a341c")
    # frame of the doorway
    for x, w in ((ix - 4, 4), (ix + iw, 4)):
        p.rect(x, 24, w, 82, Y); p.rect(x, 24, 1, 82, YL); p.rect(x + w - 1, 24, 1, 82, YD)
    p.rect(ix - 4, 24, iw + 8, 4, Y); p.rect(ix - 4, 24, iw + 8, 1, YL); p.rect(ix, 28, iw, 1, "#7a4d14")
    p.rect(ix, 29, 1, 77, "#1d130f")

    def window(x, y, w, h):
        p.rect(x - 2, y - 2, w + 4, h + 4, YS); p.rect(x - 2, y - 2, w + 4, 1, YD); p.rect(x - 2, y + h + 1, w + 4, 1, YL)
        p.rect(x, y, w, h, "#fbf3df")
        for i in range(w):                                      # lace curtain
            f = math.sin((x + i) * 1.05)
            for j in range(h):
                c = "#fffaf0" if f > .3 else ("#efe2c8" if f > -.5 else "#d6c4a6")
                if j > h - 6 and (i + j) % 3 == 0:
                    c = "#b9a486"
                p.dot(x + i, y + j, c)
        for i in range(0, w, 3):
            p.dot(x + i, y + h - 1, "#5a4a3a"); p.dot(x + i + 1, y + h - 1, "#5a4a3a")
        p.rect(x + w // 2 - 1, y, 2, h, Y); p.rect(x + w // 2, y, 1, h, YS); p.rect(x, y + h // 3, w, 1, YS); p.rect(x, y + 2 * h // 3, w, 1, YS)
        for i in range(2, w, 6):                                # iron bars
            p.rect(x + i, y - 2, 1, h + 4, "#33303a"); p.dot(x + i, y - 2, "#6b6674")
        for j in range(4, h, 10):
            p.rect(x - 1, y + j, w + 2, 1, "#33303a")
    window(3, 31, 19, 36)
    window(80, 31, 19, 36)
    for x, w in ((0, 25), (76, 20)):                            # boards
        p.rect(x, 72, w, 1, YD); p.rect(x, 73, w, 1, YL)
        for y in (81, 89, 97):
            p.rect(x, y, w, 1, YS); p.rect(x, y + 1, w, 1, YL)
        p.rect(x, 104, w, 2, YS)
    p.rect(24, 24, 1, 82, YD); p.rect(75, 24, 1, 82, YD)
    for _ in range(46):
        x, y = int(rng.integers(0, 96)), int(rng.integers(72, 104))
        if not ix - 4 <= x < ix + iw + 4 and rng.random() < .5:
            p.rect(x, y, int(rng.integers(1, 4)), 1, YS)
    # step and yard in broken sunlight
    p.rect(0, 106, 96, 22, "#8f8578")
    for x in range(0, 96, 1):
        p.dot(x, 106, "#efe2c6"); p.dot(x, 107, "#cfbf9f")
    for x, w in [(0, 15), (16, 11), (28, 15), (44, 12), (57, 14), (72, 11), (84, 12)]:
        p.rect(x, 107, w, 3, "#cbbb9c"); p.rect(x, 107, w, 1, "#f0e4c8"); p.rect(x + w, 107, 1, 4, "#6f6455")
    p.rect(0, 110, 96, 1, "#6f6455")
    n = noise2(128, 96, 5, 2.4, 21) * .6 + noise2(128, 96, 2.3, 1.4, 22) * .4
    ground = yy >= 111
    p.fill(ground, dither(np.clip((n - .36) * 2.6, 0, 1), ["#7b7268", "#978c7e", "#d8caa8", "#fff2cc"], 3))
    stand(p, WARDROBE["doorway"](), 50, 120, .35, 1, 3)
    return p


def lasithi():
    p = Px(128, 96)
    yy, xx = grid(p)
    sky(p, ["#2263bf", "#3f86d9", "#6eaeea", "#a8d3f0", "#d9eef2"], 46, 1.5)
    CL = ["#a6cbea", "#e2eff8", "#ffffff"]
    cumulus(p, 17, 14, 22, 3, CL, 1.25); cumulus(p, 62, 11, 7, 8, CL); cumulus(p, 101, 21, 13, 5, CL, 1.1); cumulus(p, 78, 27, 6, 6, CL)
    p.rect(0, 41, 128, 3, "#8db8d6")
    ridge(p, [(0, 41), (30, 40), (52, 36), (70, 38), (90, 41), (108, 38), (128, 40)], 70, ["#6f96b6", "#86a9c2", "#a3c0d0"], 1.5, 9, 3, .4)
    ridge(p, [(0, 44), (34, 45), (56, 42), (74, 45), (96, 47), (116, 43), (128, 44)], 72, ["#5d8a93", "#739f9c", "#92b8a6"], 1.6, 8, 6, .5)
    ridge(p, [(0, 47), (40, 51), (60, 49), (84, 53), (104, 51), (128, 48)], 78, ["#4b7f68", "#5f9668", "#82ae6c", "#a8c47a"], 1.6, 7, 11, .5)
    # the reservoir with its pale rim
    rim = [(58, 57), (66, 54), (76, 53), (80, 51), (92, 51), (95, 53), (88, 55), (86, 58), (76, 61), (66, 62), (59, 60)]
    p.poly(rim, "#e6dcb2")
    p.poly([(60, 57.5), (67, 55), (77, 54), (81, 52), (91, 52), (93, 53), (86, 54.5), (84, 57), (75, 60), (66, 61), (61, 59)], "#3b94c4")
    p.rect(66, 56, 9, 1, "#7fc6e2"); p.rect(80, 53, 8, 1, "#7fc6e2"); p.rect(70, 59, 6, 1, "#2a74a8"); p.rect(64, 58, 5, 1, "#2a74a8")
    p.rect(91, 50, 9, 1, "#f6f0dc"); p.rect(91, 51, 9, 1, "#b9b49c")
    rng = np.random.default_rng(9)
    for cx, cy, n in [(112, 50, 13), (100, 57, 6), (47, 54, 5)]:           # white villages
        for _ in range(n):
            x, y = int(cx + rng.normal() * 5), int(cy + rng.normal() * 1.4)
            p.rect(x, y, 2, 1, "#ffffff"); p.dot(x, y + 1, "#d9c9b4")
    ridge(p, [(0, 56), (24, 60), (48, 62), (66, 66), (90, 64), (110, 61), (128, 57)], 90, ["#1f4a3a", "#2c6143", "#3f7a48", "#5a9650"], 2.2, 8, 21, .5)
    for _ in range(120):
        x, y = int(rng.integers(0, 128)), int(rng.integers(63, 80))
        p.dot(x, y, "#1b4035"); p.dot(x, y - 1, "#4f8c4c")
    road = [(128, 66), (112, 69), (100, 69), (92, 71), (99, 74), (110, 75)]
    for a, b in zip(road, road[1:]):
        p.line(*a, *b, "#d9c9a0")
    # limestone slope with thorny shrubs
    slope = [(0, 73), (20, 75), (44, 80), (70, 81), (96, 78), (128, 71)]
    top = np.interp(np.arange(128), *zip(*slope)) + (fractal1(128, 6, 31) - .5) * 3
    m = yy >= np.round(top)[None, :]
    p.fill(m, dither(.35 + (noise2(96, 128, 6, 3, 14) - .5) * 1.2 + (yy - 72) / 60, ["#7d8a45", "#9aa552", "#bcbd6a", "#dcd48c"], 2.2))
    for _ in range(26):
        x, y = int(rng.integers(0, 128)), int(rng.integers(76, 96))
        if m[min(95, y), x]:
            w, h = int(rng.integers(3, 8)), int(rng.integers(2, 5))
            p.ellipse(x, y, w * .6, h * .6, "#a7a5a8"); p.ellipse(x - .6, y - .8, w * .45, h * .4, "#f1efe6"); p.rect(x - w // 2, y + h // 2, w, 1, "#5f6550")
    for cx, cy, rx, ry in [(66, 86, 6, 4), (86, 90, 7, 5), (108, 84, 6, 4), (120, 91, 8, 6), (52, 92, 5, 4), (98, 81, 4, 3), (76, 80, 4, 3)]:
        bush(p, cx, cy, rx, ry, ["#2f5a36", "#4c7f3f", "#7da44c", "#b4c766"], cx, ["#f2e27a", "#ffffff"] if cx % 4 == 0 else None)
    # the branch reaching in from the left
    for a, b in [((0, 62), (7, 44)), ((7, 44), (12, 30)), ((5, 50), (15, 41)), ((9, 38), (3, 27)), ((3, 56), (13, 53))]:
        p.line(*a, *b, "#6a4630")
    for cx, cy, r in [(12, 30, 5), (4, 27, 4), (15, 41, 4), (6, 38, 5), (12, 53, 4), (2, 47, 5), (3, 61, 5), (9, 23, 3)]:
        bush(p, cx, cy, r, r * .8, ["#1d4a2c", "#2f6b38", "#4c8f42", "#86b854"], int(cx * 7 + cy), ["#c9d86a"])
    stand(p, WARDROBE["lasithi"](), 40, 93, .35, 1, 2)
    return p


def amsterdam():
    p = Px(96, 128)
    yy, xx = grid(p)
    vx, vy = 45, 74
    st = Street(p, vx, vy)
    n1 = noise2(128, 96, 3, 2, 5)
    p.fill(yy >= 0, dither(yy / 70, ["#0b2587", "#123bb8", "#1d55df", "#3f7bf2", "#7aa3f5"], 1.5))
    for x, y in [(41, 5), (52, 11), (46, 20), (55, 3), (43, 33)]:
        p.dot(x, y, "#c9dcff")
    # the end of the street
    p.poly([(36, 74), (36, 57), (40, 57), (40, 52), (42, 48), (45, 45), (48, 48), (50, 52), (50, 57), (55, 57), (55, 74)], "#3b1f33")
    p.rect(40, 57, 10, 17, "#6d2f3f"); p.rect(40, 57, 10, 1, "#a8525a")
    for y in (60, 64, 68):
        for x in (41, 44, 47):
            p.rect(x, y, 2, 2, "#ffc98a" if (x + y) % 3 else "#e88aa0")
    bush(p, 40, 72, 4, 4, ["#16261f", "#24402a", "#3d6a38"], 3)
    # houses in the dark, further down
    OUT = ["#0f0d18", "#17121f", "#201825", "#2c2029", "#3b2a2c"]
    def far(side, s0, s1, h1, base):
        def paint(i, n, v, h, x, y):
            if h > 25 and (i % 3 == 1) and int(h / 34) % 2 == 0 and n1[y, x] > .52:
                return "#d99a4a" if n1[y, x] > .66 else "#2c3f7c"
            return pick(OUT, base + (n1[y, x] - .5) * .5 - v * .25, x, y)
        st.panel(side, s0, s1, -55, h1, paint)
    far(-1, 5.6, 11, 260, .5); far(-1, 4.2, 5.6, 330, .35); far(-1, 3.1, 4.2, 372, .5); far(-1, 2.35, 3.1, 390, .3)
    far(1, 5.5, 11, 250, .55); far(1, 3.9, 5.5, 262, .35); far(1, 2.9, 3.9, 288, .5)
    for x, y, d in [(36, 6, 1), (38, 21, 1), (40, 38, 1), (55, 14, -1), (52, 33, -1), (50, 46, -1)]:          # hoisting beams
        p.rect(x if d > 0 else x - 4, y, 5, 2, "#17121f"); p.dot(x + 4 * d, y + 2, "#17121f")
    # left: tall lit windows over brick
    FR = ["#5f4630", "#8a6a45", "#bd9763", "#ecc98e"]
    def brick(ramp, tone, hot=0.0):
        def paint(i, n, v, h, x, y):
            row = math.floor(h / 3.4)
            seam = (h / 3.4 - row) < .26 or ((x + row * 3) % 6 == 0 and n > 12)
            t = tone + (n1[y, x] - .5) * .8 - (.22 if seam else 0) + hot * v
            return pick(ramp, t, x, y)
        return paint
    BR = ["#24161a", "#3d2522", "#5e382a", "#855036", "#a96f48"]
    st.panel(-1, 1, 2.35, -58, 420, brick(["#1d1519", "#33241f", "#4d3728", "#6b4d34"], .45))
    st.panel(-1, 1, 2.35, -58, -4, brick(BR, .56))
    def glass(seed, bright):
        lamp = noise1(200, 1.0, seed)
        def paint(i, n, v, h, x, y):
            cols = max(1, (n - 1) // 3)
            step = (n - 1) / cols
            c = min(cols - 1, int(i / step))
            r = v * 7
            row = math.floor(r)
            if i == n - 1 or i - round(c * step) == 0 or r - row < .2 or v > .97:
                return pick(FR, .62 + .38 * bright - v * .3, x, y)
            g = lamp[(row * 5 + c * 2) % 190]
            if g < bright * .62:
                return "#ffe08c" if v < .45 else "#f0ad50"
            return "#2747a0" if g > .86 else ("#4a3030" if v < .5 else "#33232c")
        return paint
    for s0, s1, sd, b in [(1.02, 1.30, 3, .85), (1.36, 1.62, 5, .7), (1.98, 2.24, 9, .6)]:
        st.panel(-1, s0 - .03, s1 + .03, 1, 47, "#c9a06a"); st.panel(-1, s0, s1, 3, 45, glass(sd, b))
    for s0, s1, sd, b in [(1.02, 1.26, 13, .6), (1.32, 1.56, 15, .5), (1.62, 1.88, 17, .55), (1.98, 2.24, 19, .4)]:
        st.panel(-1, s0 - .03, s1 + .03, 58, 128, "#9c7a50"); st.panel(-1, s0, s1, 60, 126, glass(sd, b))
        st.panel(-1, s0, s1, 142, 206, glass(sd + 30, .35)); st.panel(-1, s0, s1, 222, 290, glass(sd + 50, .25))
    st.panel(-1, 1, 2.35, -5, 0, lambda i, n, v, h, x, y: pick(["#8a6a45", "#c9a06a", "#f3d79c"], .3 + v * .8, x, y))
    st.panel(-1, 1, 2.35, 50, 55, lambda i, n, v, h, x, y: pick(["#5f4630", "#8a6a45", "#c9a06a"], .3 + v * .8, x, y))
    st.panel(-1, 1.68, 1.92, -56, 47, "#c9a06a"); st.panel(-1, 1.71, 1.89, -56, 44, lambda i, n, v, h, x, y: "#0f0d14" if i % 4 else "#2c2a35")
    p.rect(19, 101, 2, 1, "#ffd27a")
    # right: a long brick wall under the lamp
    def wall(i, n, v, h, x, y):
        k = st.k(x, 1)
        lampish = math.exp(-((k - .40) / .34) ** 2)
        if h < 30:
            row = math.floor(h / 4.2)
            seam = (h / 4.2 - row) < .24 or (x + row * 4) % 7 == 0
            return pick(["#2f1f1c", "#543829", "#80583a", "#ad8152", "#d8b079"], .30 + lampish * .52 + (n1[y, x] - .5) * .75 - (.24 if seam else 0), x, y)
        row = math.floor(h / 3)
        seam = (h / 3 - row) < .3
        return pick(["#4a1f1a", "#7d3622", "#ad5229", "#d97534", "#f59a4a"], .34 + lampish * .55 - (h - 30) / 420 - (.12 if seam else 0) + (n1[y, x] - .5) * .28, x, y)
    st.panel(1, 1, 2.9, -58, 300, wall)
    st.panel(1, 1, 2.9, 29, 33, "#5a2a1c")
    st.panel(1, 1.95, 2.75, -56, 12, "#17121f"); st.panel(1, 2.02, 2.34, -54, 9, lambda i, n, v, h, x, y: "#26424a" if (i + int(v * 9)) % 5 else "#6fa0a0"); st.panel(1, 2.42, 2.7, -54, 9, "#22363f")
    # paving
    p.rect(41, vy, 9, 4, "#866237")
    for y in range(vy + 2, 128):
        k = (y - vy) / (127 - vy)
        for x in range(96):
            u = (x - vx) / k
            if not -vx - .5 <= u <= 50.5:
                continue
            row = math.floor(26 / (k + .12))
            joint = (math.floor(26 / (k + .12)) != math.floor(26 / ((y + 1 - vy) / (127 - vy) + .12))) or int(u + 200 + (row % 2) * 4) % 8 == 0
            t = .36 + .5 * math.exp(-((u - 6) / 22) ** 2) * (1 - k * .55) + (n1[y, x] - .5) * .45 - (.2 if joint else 0)
            if u < -vx + 5 or u > 45:
                t -= .18
            p.dot(x, y, pick(["#1f1618", "#38271f", "#5a4029", "#866237", "#c08d4c", "#f0c274"], t, x, y))
    for x in range(8, 24):                                       # stoop
        k = (45 - x) / 45
        p.rect(x, int(74 + 50 * k), 1, max(1, int(7 * k)), "#7d6a56"); p.dot(x, int(74 + 50 * k), "#b9a384")
    p.rect(43, 114, 6, 3, "#1a1316"); p.rect(43, 114, 6, 1, "#6b5238"); p.rect(44, 116, 1, 1, "#6b5238"); p.rect(46, 116, 1, 1, "#6b5238")
    # the street lamp
    lx, ly = 50, 60
    r = np.hypot(xx - lx, (yy - ly) * 1.05)
    glow = np.clip(1 - r / 15, 0, 1)
    b = B4[yy.astype(int) % 4, xx.astype(int) % 4]
    for th, c in [(.95, "#7a4a3a"), (1.35, "#d98a45"), (1.72, "#ffd27a")]:
        p.fill((glow * 1.9 + b * .55 > th + .02) & (r < 14), c)
    p.fill(r < 3.4, "#ffe9a8"); p.fill(r < 2.2, "#ffffff")
    p.rect(50, 63, 1, 12, "#2c2029")
    stand(p, lit(WARDROBE["amsterdam"](), "#ffcf8a", -1, .93, ("#7a3f1f", .12)), 60, 124, .5, -1, 2)
    return p


def paris():
    p = Px(96, 128)
    yy, xx = grid(p)
    vx, vy = 41, 82
    st = Street(p, vx, vy)
    n1 = noise2(128, 96, 3, 2, 8)
    sky(p, ["#7fa3d8", "#9dbbe4", "#bdd2ee", "#d9e5f3", "#e9edf2"], 78, 1.4)
    for cx, cy, w, s in [(46, 13, 15, 3), (70, 22, 13, 6), (36, 24, 9, 9)]:
        cumulus(p, cx, cy, w, s, ["#a9c0df", "#c6d6ec", "#dde7f3"], .7)
    # the Pantheon
    A, B, C, D, E = "#eef0f2", "#d3d9e2", "#b2bccc", "#8b97ad", "#6a768f"
    cx = 42
    p.rect(cx, 19, 1, 3, E); p.rect(cx - 1, 22, 3, 2, D); p.rect(cx - 2, 24, 5, 5, C); p.rect(cx - 2, 24, 2, 5, A); p.rect(cx, 25, 1, 4, E); p.rect(cx - 3, 29, 7, 1, D)
    for y in range(30, 42):                                        # dome
        hw = 11.4 * math.sqrt(max(0, 1 - ((42 - y) / 12.6) ** 2))
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            f = (x - cx) / max(1, hw)
            rib = abs(f * 5 - round(f * 5)) < .16 and y > 31
            p.dot(x, y, pick(["#4e6088", "#647aa4", "#8197bd", "#a9bcd8"], .72 - f * .55 - (.18 if rib else 0), x, y))
    p.rect(cx - 12, 42, 25, 1, A); p.rect(cx - 12, 43, 25, 2, B)
    for x in range(cx - 11, cx + 12, 3):
        p.rect(x, 43, 1, 2, D)
    p.rect(cx - 14, 45, 29, 1, A); p.rect(cx - 14, 46, 29, 1, C)
    p.rect(cx - 13, 47, 27, 9, E)
    for i, x in enumerate(range(cx - 13, cx + 14, 3)):              # colonnade
        p.rect(x, 47, 2, 9, A if i < 5 else B); p.rect(x + 1, 47, 1, 9, B if i < 5 else C)
    p.rect(cx - 15, 56, 31, 1, A); p.rect(cx - 15, 57, 31, 1, C)
    p.rect(cx - 13, 58, 27, 24, B)
    for r in range(6):                                             # pediment
        p.rect(cx - 12 + 2 * (5 - r), 58 + r, 25 - 4 * (5 - r), 1, A); p.rect(cx - 9 + 2 * (5 - r), 58 + r, max(0, 19 - 4 * (5 - r)), 1, C)
    p.rect(cx - 14, 64, 29, 1, A); p.rect(cx - 14, 65, 29, 1, D)
    for x in range(cx - 12, cx + 13, 5):
        p.rect(x, 67, 3, 1, C); p.dot(x + 1, 68, C)
    p.rect(cx - 13, 70, 27, 1, A)
    for y in range(72, 82, 3):
        p.rect(cx - 13, y, 27, 1, C)
    p.rect(cx - 2, 73, 5, 9, D); p.rect(cx - 1, 74, 3, 8, E)
    # houses down the left
    def facade(ramp, tone, rows, cols, lit_=0.0, seed=1, ledge=True):
        def paint(i, n, v, h, x, y):
            c = i * cols // n
            u = i * cols / n - c
            r = v * rows
            f = r - math.floor(r)
            if .28 < f < .80 and .22 < u < .80 and n / cols > 1.4:
                q = noise1(97, 1.0, seed)[int(math.floor(r) * 7 + c * 3) % 97]
                return "#ffe08a" if q < lit_ else ("#5d6f92" if u < .5 else "#46567a")
            if ledge and f < .10:
                return pick(ramp, tone + .35, x, y)
            return pick(ramp, tone + (n1[y, x] - .5) * .22, x, y)
        return paint
    COOL = ["#5f6d8d", "#7a88a5", "#96a3bb", "#b4bfd0"]
    st.panel(-1, 5, 14, -46, 200, facade(COOL, .72, 6, 2, .0, 4)); st.panel(-1, 3.4, 5, -46, 238, facade(COOL, .46, 5, 2, .25, 5))
    WARM = ["#6d5f62", "#94857d", "#bcab98", "#dccdb4", "#f2e8d2"]
    def ashlar(tone):
        def paint(i, n, v, h, x, y):
            row = math.floor(h / 9)
            seam = (h / 9 - row) < .13 or (x + row * 5) % 11 == 0
            return pick(WARM, tone + (n1[y, x] - .5) * .42 - (.26 if seam else 0), x, y)
        return paint
    st.panel(-1, 2.0, 3.4, -46, 420, facade(["#4a5674", "#5d6a89", "#75829f", "#929eb6"], .50, 8, 3, .16, 6))
    st.panel(-1, 1.30, 2.0, -47, 420, ashlar(.62))
    st.panel(-1, 1.36, 1.44, -47, 420, ashlar(.88)); st.panel(-1, 1.55, 1.85, -20, 62, "#4b4f66"); st.panel(-1, 1.60, 1.80, -18, 58, "#6f83a6")
    st.panel(-1, 1.52, 1.88, 62, 66, "#f2e8d2")
    # the dark red door
    st.panel(-1, 1, 1.30, -48, 420, "#3a1423")
    def door(i, n, v, h, x, y):
        a, b_ = i / n, (h + 48) / 26
        f = b_ - math.floor(b_)
        if .22 < a < .82 and .14 < f < .86:
            return pick(["#4a1428", "#6b1d36", "#8a2b45"], .35 + a * .6 + (.25 if f > .8 else 0), x, y)
        return pick(["#5a1a2f", "#7d2640", "#a83c55"], .30 + a * .7, x, y)
    st.panel(-1, 1, 1.24, -46, 66, door); st.panel(-1, 1, 1.30, 66, 73, "#8a2b45"); st.panel(-1, 1, 1.24, 78, 160, door)
    p.rect(13, 84, 2, 5, "#c99a3c"); p.dot(13, 85, "#ffe9a8"); p.dot(13, 87, "#ffe9a8")
    # houses on the right
    st.panel(1, 5, 14, -46, 190, facade(COOL, .60, 6, 2, .0, 7)); st.panel(1, 2.75, 5, -46, 150, facade(COOL, .86, 5, 4, .12, 8)); st.panel(1, 2.75, 5, 146, 160, "#6d7893")
    BK = ["#5c3b46", "#7d5254", "#a07468", "#c49c86"]
    def grand(i, n, v, h, x, y):
        cols, rows = 6, 4
        c = i * cols // n
        u = i * cols / n - c
        r = v * rows
        f = r - math.floor(r)
        if .16 < f < .80 and .24 < u < .78:
            if u < .36 or u > .68 or f > .73 or f < .22:
                return "#f0ebe2"
            return "#7f97c0" if (u < .5) ^ (f > .5) else "#536a98"
        if f < .07 or u < .07:
            return pick(["#d9cfc4", "#efe8dc"], n1[y, x], x, y)
        return pick(BK, .46 + (n1[y, x] - .5) * .34 - v * .12, x, y)
    st.panel(1, 1, 2.75, 14, 168, grand)
    st.panel(1, 1, 2.75, 168, 176, "#4c5a78"); st.panel(1, 1, 2.75, 176, 186, lambda i, n, v, h, x, y: "#6d7b9a" if v < .5 else ("#8d9bb8" if (i // 3) % 3 == 0 else None))
    def base(i, n, v, h, x, y):
        row = math.floor(h / 4)
        seam = (h / 4 - row) < .24 or (x + row * 3) % 6 == 0
        return pick(["#4a2d38", "#6b414a", "#8c5a59", "#ab7a70"], .52 + (n1[y, x] - .5) * .25 - (.30 if seam else 0), x, y)
    st.panel(1, 1, 2.75, -40, 14, base); st.panel(1, 1, 2.75, 11, 15, "#e3d8cb")
    st.panel(1, 1.7, 1.95, -40, 4, "#2f2433"); st.panel(1, 1.22, 1.36, -18, 0, "#f0ebe2"); st.panel(1, 1.24, 1.33, -16, -2, "#536a98")
    # wet street: plain asphalt, and puddles that mirror what stands above them
    p.rect(27, vy, 34, 2, "#7a88a5")
    src = p.a.copy()
    PUD = np.array([rgb(q) for q in ["#d3dcea", "#b4c4de", "#93a6c8", "#7486a8", "#566584", "#434f6c", "#8e6a74", "#6d4c5c", "#b09a98", "#7c2f48", "#c9b9a4"]])
    soft = np.stack([gaussian_filter(src[..., i].astype(float), (2.6, 1.3)) for i in range(3)], -1)
    blot = noise2(128, 96, 24, 5.5, 41) * .74 + noise2(128, 96, 8, 2.4, 34) * .26
    for y in range(vy + 1, 128):
        d = y - vy
        k = d / (127 - vy)
        for x in range(96):
            u = (x - vx) / k
            walk = u < 9
            t = .50 + .30 * math.exp(-((x - 40) / 20) ** 2) - k * .20 + (blot[y, x] - .5) * .55
            if walk and (int(30 / (k + .15)) != int(30 / ((d + 1) / (127 - vy) + .15)) or int(u + 100) % 11 == 0):
                t -= .22
            c = rgb(pick(["#3a4660", "#4d5b78", "#667694", "#8595b2"] if walk else ["#2a3247", "#384259", "#4a566f", "#66748f"], t, x, y))
            edge = blot[y, x] - (.50 if walk else .56)
            if edge > 0:
                sway = int(round(1.1 * math.sin(d * 1.45)))
                m = soft[max(0, int(vy - d * 1.35)), min(95, max(0, x + sway))]
                m = m * .74 + rgb("#4d5b78") * .26 + (B4[y % 4, x % 4] - .5) * 26
                c = PUD[((PUD - m) ** 2).sum(1).argmin()]
                if edge < .018:
                    c = rgb("#a9b8d2")
            p.a[y, x, :3] = np.clip(c, 0, 255)
    p.a[..., 3] = 255
    for y in range(vy + 3, 128):                                  # kerb
        k = (y - vy) / (127 - vy)
        x = int(vx + 9 * k)
        p.rect(x, y, max(1, int(2 * k)), 1, "#aeb9cc"); p.rect(x + max(1, int(2 * k)), y, 1, 1, "#2f384e")
    # cars with their lights on
    def car(x, y, s, body, dark):
        w = int(15 * s)
        p.rect(x + int(2 * s), y - int(8 * s), w - int(4 * s), int(4 * s), dark); p.rect(x + int(3 * s), y - int(7 * s), w - int(6 * s), max(1, int(2 * s)), "#9fb4d4")
        p.rect(x, y - int(4 * s), w, int(4 * s), body); p.rect(x, y - int(4 * s), w, 1, "#6f7f9f"); p.rect(x + 1, y, 2, 1, "#14161f"); p.rect(x + w - 3, y, 2, 1, "#14161f")
        for i in (1, w - 3):
            p.rect(x + i, y - int(3 * s), 2, 2, "#fff3b8")
        for j in range(int(9 * s)):
            for i in (1, w - 3):
                if (j + i) % 3:
                    p.dot(x + i + (j % 2), y + 2 + j, "#ffd97a" if j < 4 * s else "#c9a86a")
    car(48, 87, .55, "#8d99b0", "#4b5872"); car(57, 89, .7, "#a9b3c6", "#5d6b85"); 
    p.rows(67, 84, ["....kkkkkkkkk....", "...kLggggggggk...", "..kLggggggggggk..", ".kkkkkkkkkkkkkkk.", "kllllllllllllllBk", "kyyBBBBBBBBBBByyk", "kyyBBkkkkkkkBByyk", "kBBBBkwwwwwkBBBBk", "kkkkkkkkkkkkkkkkk", ".tt...........tt."],
           dict(k="#10121c", g="#7f97bd", L="#c9d8ee", B="#38425c", l="#8595b2", y="#fff3b8", w="#e8edf5", t="#10121c"))
    for j in range(12):
        for x in (68, 81):
            if (j + x) % 3:
                p.rect(x + (j // 2) % 2, 95 + j, 2 if j < 5 else 1, 1, "#ffd97a" if j < 5 else "#b9985e")
    p.ellipse(61, 78, 2.2, 2.2, "#d8392f"); p.rect(60, 78, 3, 1, "#ffffff"); p.rect(61, 81, 1, 6, "#46567a")
    for x, y, c in [(91, 88, "#e8edf5"), (94, 88, "#7fa3d8")]:       # two people in the rain
        p.rect(x - 1, y, 3, 5, c); p.rect(x - 1, y - 2, 2, 2, "#cf8a69"); p.rect(x - 1, y + 5, 1, 4, "#2f384e"); p.rect(x + 1, y + 5, 1, 4, "#2f384e")
    for i, (x, h) in enumerate([(50, 8), (54, 10), (59, 13), (65, 17)]):   # iron barriers
        y = 91 + i * 4
        p.rect(x, y - h // 2, 1, h, "#1b1e2b")
        if i < 3:
            nx, nh = [(54, 10), (59, 13), (65, 17)][i]
            p.line(x, y - h // 2, nx, y + 4 - nh // 2, "#1b1e2b"); p.line(x, y + h // 4, nx, y + 4 + nh // 4, "#1b1e2b"); p.line(x, y - h // 2, nx, y + 4 + nh // 4, "#2f384e")
    rng = np.random.default_rng(4)
    for _ in range(70):                                            # rain
        x, y = int(rng.integers(0, 96)), int(rng.integers(0, 120))
        l = int(rng.integers(2, 5))
        for j in range(l):
            if 0 <= x - j // 2 < 96 and y + j < 128:
                p.a[y + j, x - j // 2, :3] = p.a[y + j, x - j // 2, :3] * .62 + 255 * .38 * np.array([.93, .97, 1])
    stand(p, WARDROBE["paris"](), 28, 124, .4, 0, 2)
    return p
