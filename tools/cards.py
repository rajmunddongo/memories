"""The postcard pictures, drawn after the photos. Landscape 128 x 96, upright 96 x 128."""
import math
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

from hero import WARDROBE
from pixelkit import B4, B8, Px, dither, fractal1, noise1, noise2, rgb
from scenery import *

ROOT = Path(__file__).resolve().parent.parent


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


def prague():
    p = Px(96, 128)
    yy, xx = grid(p)
    rng = np.random.default_rng(6)
    sky(p, ["#1450b0", "#2470d2", "#4796ea", "#84bff4", "#c0e1f6"], 58, 1.5)
    CL = ["#a9cbe8", "#e4eff7", "#ffffff"]
    for cx, cy, w, s in [(10, 45, 12, 3), (33, 44, 13, 5), (54, 47, 9, 7), (6, 53, 9, 9), (27, 53, 11, 11), (47, 54, 8, 2), (78, 30, 6, 4), (66, 13, 5, 8)]:
        cumulus(p, cx, cy, w, s, CL, 1.05)
    hz = 66
    # the far bank: palaces, domes, trees
    p.rect(0, hz - 8, 62, 5, "#d5ecf6"); p.rect(0, hz - 5, 62, 2, "#b9a98a"); p.rect(0, hz - 4, 62, 4, "#7fae4e"); p.rect(0, hz - 5, 40, 1, "#a6cc66"); p.rect(0, hz - 1, 62, 1, "#b9a98a")
    def house(x, w, h, wall, roof, rh, y=hz - 5):
        p.rect(x, y - h, w, h, wall); p.rect(x + w - 1, y - h, 1, h, "#d3b48c")
        for r in range(rh):
            p.rect(x - 1 + min(r, 3) * 0 + (rh - 1 - r) // 2, y - h - rh + r, w + 2 - 2 * ((rh - 1 - r) // 2), 1, roof if r else "#f09a62")
        for wy in range(y - h + 2, y - 1, 3):
            for wx in range(x + 1, x + w - 1, 2):
                p.dot(wx, wy, "#6d7f9c")
    house(0, 11, 5, "#e9e3da", "#5a6a86", 4); house(11, 13, 6, "#f6e3b8", "#d8663a", 4); house(23, 9, 7, "#f2cfa0", "#cf5733", 4)
    p.rect(26, hz - 21, 2, 6, "#f2e2c0"); p.rect(25, hz - 22, 4, 2, "#5fae94"); p.dot(26, hz - 23, "#5fae94")
    p.rect(40, hz - 14, 15, 9, "#f6ecd4"); p.rect(54, hz - 14, 1, 9, "#d9c49c")          # church of St Francis
    for x in range(41, 54, 3):
        p.rect(x, hz - 12, 1, 3, "#7d8aa3"); p.rect(x, hz - 8, 1, 2, "#7d8aa3")
    for y in range(7):
        hw = 6.2 * math.sqrt(max(0, 1 - ((6.5 - y) / 7) ** 2))
        for x in range(int(round(47 - hw)), int(round(47 + hw)) + 1):
            p.dot(x, hz - 21 + y, pick(["#3f8a78", "#62b398", "#98dcb8"], .75 - (x - 47) / 9, x, y))
    p.rect(46, hz - 24, 3, 3, "#f6ecd4"); p.rect(46, hz - 25, 3, 1, "#62b398"); p.dot(47, hz - 27, "#ffd25a"); p.dot(47, hz - 26, "#ffd25a")
    bush(p, 34, hz - 7, 8, 6, ["#2f6b34", "#4c8f3c", "#7fb84a", "#b7d962"], 4); bush(p, 14, hz - 5, 3, 3, ["#2f6b34", "#4c8f3c", "#7fb84a"], 6); bush(p, 44, hz - 5, 4, 3, ["#2f6b34", "#4c8f3c", "#7fb84a"], 8)
    # river
    river = (yy >= hz)
    ripples(p, river, ["#1a3f7c", "#24569c", "#3672ba", "#5b98d4", "#93c4ea"], 5, 7, 1.05, .02, .30)
    for x in range(0, 60):
        if rng.random() < .55:
            p.dot(x, hz + 1 + int(rng.integers(0, 3)), ["#e8c79a", "#b9d48a", "#d98a62"][int(rng.integers(0, 3))])
    glitter(p, 24, 14, hz + 4, 104, ["#ffffff", "#cfe8fb", "#93c4ea"], 90, 4, .2, .05)
    p.rect(11, hz + 5, 10, 2, "#2f2a30"); p.rect(12, hz + 4, 8, 1, "#c9a05a"); p.rect(12, hz + 1, 7, 1, "#e9e3da"); p.rect(12, hz + 2, 1, 2, "#6b5a4a"); p.rect(18, hz + 2, 1, 2, "#6b5a4a"); p.rect(10, hz + 7, 12, 1, "#cfe8fb")
    # the bridge tower and Charles Bridge
    T = ["#2f2b33", "#4a4248", "#6b5f5a", "#93836f", "#bba888"]
    n1 = noise2(128, 96, 2.4, 1.7, 12)
    def stone(tone):
        return dither(np.clip(tone + (n1 - .5) * .9, 0, 1), T, 2.4)
    def part(mask, tone):
        p.fill(mask, stone(tone))
    part((xx >= 56) & (xx < 62) & (yy >= hz - 20) & (yy < hz), .62)
    part((xx >= 60) & (xx < 62) & (yy >= hz - 20) & (yy < hz), .35)
    for r in range(8):
        p.rect(56 + r // 3, hz - 28 + 7 - r + 0, 6 - 2 * (r // 3), 1, "#3a4258" if r % 2 else "#4a5470")
    for x in (56, 61):
        p.rect(x, hz - 25, 1, 5, "#2f2b33")
    p.rect(58, hz - 14, 2, 3, "#2a2430")
    top = lambda x: hz - 8 - (x - 62) * .74
    deck = (xx >= 62) & (yy >= np.round(top(xx))) & (yy < hz + 22 + (xx - 62) * .30)
    part(deck, .52)
    for x in range(62, 96):
        y = int(round(top(x)))
        p.dot(x, y, "#e3d2ac"); p.dot(x, y + 1, "#bba888"); p.dot(x, y + 4 + (x - 62) // 12, "#4a4248")
    def arch(cx, base, rx, ry):
        m = (((xx - cx) / rx) ** 2 + ((yy - base) / ry) ** 2 <= 1) & (yy <= base) | (np.abs(xx - cx) <= rx) & (yy > base) & (yy < hz + 24)
        rimm = (((xx - cx) / (rx + 1.6)) ** 2 + ((yy - base) / (ry + 1.8)) ** 2 <= 1) & (yy <= base) & ~m & deck
        p.fill(rimm, "#d3bf98")
        p.fill(m & deck, dither(.2 + (yy - base + ry) / (ry * 3.2), ["#1d1a26", "#2c2a3a", "#29406b", "#2f5a94"], 1.8))
    arch(69, hz + 3, 3.4, 5); arch(83, hz + 0, 6.6, 12)
    p.poly([(91, hz + 26), (91, hz - 10), (96, hz - 14), (96, hz + 28)], "#93836f"); part((xx >= 91) & (yy >= hz - 11) & (yy < hz + 27), .80)
    p.rect(91, hz - 11, 1, 38, "#4a4248")
    for x, h in [(65, 7), (73, 9), (84, 11)]:                     # statues and lamps
        y = int(round(top(x)))
        p.rect(x - 1, y - 3, 4, 3, "#6b5f5a"); p.rect(x - 1, y - 3, 4, 1, "#93836f"); p.rect(x, y - h, 2, h - 3, "#2f2b33"); p.dot(x, y - h - 1, "#2f2b33"); p.dot(x + 2, y - h + 1, "#2f2b33"); p.dot(x, y - h + 1, "#4a4248")
    p.rect(79, int(top(79)) - 9, 1, 9, "#2f2b33"); p.rect(78, int(top(79)) - 11, 3, 3, "#ffe9a8")
    for x in (70, 71, 88, 90, 92):
        y = int(round(top(x)))
        p.rect(x, y - 2, 1, 2, ["#d8453a", "#f2e2c0", "#3f6fb4"][x % 3])
    # brick ledge, railing, cobbles
    p.rect(0, 96, 96, 9, "#a85f42")
    for y in range(96, 105):
        for x in range(96):
            row = (y - 96) // 3
            seam = (y - 96) % 3 == 2 or (x + row * 3) % 7 == 0
            p.dot(x, y, "#7d4433" if seam else pick(["#a85f42", "#c97a52", "#e39a68"], n1[y, x], x, y))
    bush(p, 58, 103, 5, 3, ["#2f6b34", "#4c8f3c", "#7fb84a"], 9); bush(p, 7, 105, 4, 2, ["#2f6b34", "#4c8f3c", "#7fb84a"], 3)
    IR, IL = "#2b3240", "#586478"
    p.rect(0, 75, 96, 1, IL); p.rect(0, 76, 96, 1, IR); p.rect(0, 107, 96, 1, IR)
    for x in range(2, 96, 5):
        p.rect(x, 77, 1, 31, IR)
    for i, x in enumerate(range(2, 96, 10)):                      # pointed arches in the railing
        for d in range(6):
            p.dot(x + d * .85, 82 - [0, 2, 3, 4, 5, 5][d], IR); p.dot(x + 10 - d * .85, 82 - [0, 2, 3, 4, 5, 5][d], IR)
    p.rect(0, 84, 96, 1, IR)
    ground = yy >= 109
    p.fill(ground, "#c9c2b6")
    for y in range(109, 128):
        rowh = 3
        row = (y - 109) // rowh
        for x in range(96):
            seam = (y - 109) % rowh == rowh - 1 or (x + row * 2) % 5 == 0
            p.dot(x, y, "#9a9186" if seam else pick(["#b9b0a2", "#d3ccbe", "#ece6d9"], n1[y, x] * .8 + .1, x, y))
    for x in range(96):
        if rng.random() < .35:
            p.dot(x, 108 + int(rng.integers(0, 2)), ["#6f9b45", "#4c7f3f", "#a6cc66"][int(rng.integers(0, 3))])
    stand(p, WARDROBE["prague"](), 60, 123, .32, 1, 7)
    return p


OAK = ["#0c090c", "#1b1215", "#33211a", "#543723", "#7f5530", "#b07f47", "#dcae6a", "#f8dfa6"]
OAKS = dict(K=OAK[0], a=OAK[1], b=OAK[2], c=OAK[3], d=OAK[4], e=OAK[5], f=OAK[6], g=OAK[7])
LION = [
    "....ffff.....",
    "..effggff....",
    ".deeffKfgg...",
    ".ddeeffffK...",
    "cddeeefgf....",
    ".cddeefff..g.",
    "..cdeeeff.gf.",
    ".cddeeefffe..",
    ".cddeeeffd...",
    ".cddeeefd.gg.",
    "..cddeefffe..",
    "f.ccddeee....",
    "ef.cddeef....",
    ".ef.cddeef...",
    "..edccdeeff..",
    "...ccd.cdeef.",
    "..cdd...cdef.",
    "..cde...cdde.",
    ".ddef..cddeff",
]
ARMS = [
    "......g......",
    "...g.gfg.g...",
    "...fgfffgf...",
    "...efffffe...",
    "..gggggggggd.",
    "..dcccccccd..",
    ".fffffafffff.",
    ".fgeefaegeef.",
    ".feggeaeggef.",
    ".fgeefaegeef.",
    ".fddddgddddf.",
    ".aaaaagaaaaa.",
    ".fddddgddddf.",
    ".fgeefaegeef.",
    ".feggeaeggef.",
    "..feefaeeef..",
    "...feeaeef...",
    "....ffaff....",
    "......f......",
]


def stockholm():
    p = Px(96, 128)
    yy, xx = grid(p)
    cx = 49
    n1 = noise2(128, 96, 2.2, 1.7, 3)
    # the dark hall
    p.fill(yy >= 0, dither(.62 - yy / 300 + (noise2(128, 96, 16, 11, 5) - .5) * .5 - np.abs(xx - 30) / 190, ["#090b12", "#10141f", "#19202e", "#26303f"], 1.7))
    for i in range(6):                                              # roof beams
        for t in range(2):
            p.line(-8, 8 + i * 13 + t, 44, -30 + i * 13 + t, "#2b3646" if t else "#0b0e16")
            p.line(104, 4 + i * 13 + t, 62, -28 + i * 13 + t, "#222b3a" if t else "#0b0e16")
    p.rect(0, 46, 22, 3, "#3a4556"); p.rect(0, 46, 22, 1, "#61708a"); p.rect(0, 40, 22, 1, "#4a576c")          # balcony
    for x in range(1, 22, 4):
        p.rect(x, 40, 1, 6, "#3a4556")
    for x, c in [(4, "#2a3040"), (9, "#39313c"), (15, "#2a3040")]:
        p.rect(x, 41, 3, 5, c); p.rect(x, 39, 2, 2, "#7a5a4a")
    for x, y in [(5, 33), (12, 30), (19, 27), (86, 22), (91, 26)]:          # spotlights
        p.rect(x - 1, y - 1, 3, 1, "#5b6880"); p.rect(x, y, 2, 1, "#ffffff"); p.dot(x, y + 1, "#ffe9b0"); p.dot(x + 1, y + 1, "#ffe9b0")
    b4 = B4[yy.astype(int) % 4, xx.astype(int) % 4]
    for sx, sy, tx, w in [(12, 31, 42, .23), (88, 24, 60, .22)]:
        d = np.clip((yy - sy) / 90, 0, 1)
        mid = sx + (tx - sx) * d * 1.3
        beam = (yy > sy) & (np.abs(xx - mid) < 1 + (yy - sy) * w) & (b4 < .20 * (1 - d))
        p.a[beam, :3] = (p.a[beam, :3] * .72 + rgb("#ffe2a0") * .28)

    def half(y):                                                    # outline of the stern
        ys = [10, 13, 17, 24, 44, 46, 78, 82, 106, 112, 128]
        hw = [5, 10, 14, 16, 19, 21, 26, 28.5, 29.5, 27, 21]
        return np.interp(y, ys, hw)
    H = half(yy)
    u = (xx - cx) / H
    body = (np.abs(u) <= 1) & (yy >= 10)
    light = .66 - .20 * np.abs(u) - np.clip((yy - 74) / 120, 0, .4) + .20 * np.exp(-((yy - 40) / 34) ** 2) - (u > 0) * .06
    p.fill(body, dither(np.clip(light * .62 + (n1 - .5) * .22, 0, 1), OAK[:6], 2.2))

    def mir(x, y, c):
        p.dot(cx - x, y, c); p.dot(cx + x, y, c if c != OAK[7] else OAK[6])
    # carved ornament: one half drawn, the other mirrored
    q = np.random.default_rng(12)
    carve = noise2(128, 40, 2.1, 2.0, 77) * .6 + noise2(128, 40, 1.2, 1.2, 78) * .4
    for y in range(14, 45):
        for x in range(0, 20):
            if x < half(y) - 2:
                t = carve[y, x]
                l = .70 - x / 60
                mir(x, y, pick(OAK[1:], np.clip((t - .30) * 2.3, 0, 1) * l + .10, x, y, 3))
    for y in (16, 17, 27, 28, 43, 44, 45):                          # mouldings
        for x in range(int(half(y)) + 1):
            bow = int(round((1 - (x / half(y)) ** 2) * -2.0))
            mir(x, y + bow, {16: OAK[6], 27: OAK[6], 43: OAK[6], 17: OAK[2], 28: OAK[2], 44: OAK[4], 45: OAK[1]}[y])
    for x in range(0, 13):                                          # the arched top
        y = 9 + int(round((x / 12) ** 2 * 6))
        mir(x, y, OAK[7]); mir(x, y + 1, OAK[5]); mir(x, y + 2, OAK[2])
    p.rows(cx - 6, 18, ["..gg.....gg..", ".gffgg.ggffg.", "gfKeffgffeKfg", "fedeeffgeedef", ".dcdeefeedcd.", "..ccdeeedcc..", "....cdedc...."], OAKS)       # two heads and a garland
    for x in (3, 8, 13):                                            # a row of little emperors
        for s_ in (-1, 1):
            X = cx + s_ * x - 1
            p.rect(X - 1, 31, 5, 10, OAK[1]); p.rect(X, 31, 3, 2, OAK[7]); p.rect(X, 33, 3, 1, OAK[5]); p.rect(X - 1, 34, 5, 4, OAK[5]); p.rect(X, 34, 2, 4, OAK[6]); p.rect(X, 38, 3, 3, OAK[4])
    p.rect(cx - 1, 30, 3, 11, OAK[2]); p.rect(cx, 31, 1, 9, OAK[5])
    # lions holding the royal arms
    for y in range(47, 78):
        for x in range(int(half(y)) - 1):
            mir(x, y, pick(OAK[1:4], .25 + (carve[y, x] - .5) * .9 + .3 * math.exp(-((y - 60) / 12) ** 2), x, y))
    shield = Px(13, 19).rows(0, 0, ARMS, OAKS)
    lion = Px(13, 19).rows(0, 0, LION, OAKS)
    lion.outline(OAK[0]); shield.outline(OAK[0])
    big = Px(17, 25)
    for y in range(25):
        for x in range(17):
            big.a[y, x] = shield.a[min(18, y * 19 // 25), min(12, x * 13 // 17)]
    L = Px(15, 25)
    for y in range(25):
        for x in range(15):
            L.a[y, x] = lion.a[min(18, y * 19 // 25), min(12, x * 13 // 15)]
    p.paste(L, cx - 24, 51); p.paste(L.flipped(), cx + 10, 51); p.paste(big, cx - 8, 49)
    for x in range(0, 24):                                          # the draped cloth above
        y = 47 + int(2.2 * abs(math.sin(x * .55)))
        mir(x, y, "#a4452f"); mir(x, y + 1, "#6d2a24")
    # the long curved rail and the gallery under it
    for x in range(0, 29):
        bow = int(round((x / 28) ** 2 * 3))
        for j, c in enumerate([OAK[7], OAK[5], OAK[4], OAK[2], OAK[0]]):
            mir(x, 77 + bow + j, c)
    for y in range(83, 104):
        for x in range(int(half(y))):
            bow = int(round((x / 28) ** 2 * 3))
            if y > 81 + bow:
                mir(x, y, OAK[1])
    for x in (4, 13, 22):
        for s_ in (-1, 1):
            X, Y = cx + s_ * x, 84 + int(round((x / 28) ** 2 * 3))
            p.rect(X - 1, Y, 3, 3, OAK[6]); p.dot(X - 1, Y, OAK[7]); p.dot(X, Y + 1, OAK[2]); p.rect(X - 2, Y + 3, 5, 4, OAK[4]); p.rect(X - 1, Y + 3, 2, 4, OAK[6]); p.rect(X - 1, Y + 7, 3, 7, OAK[3]); p.rect(X - 1, Y + 7, 1, 7, OAK[5]); p.rect(X - 2, Y + 14, 5, 2, OAK[5])
    for x in (0, 9, 18):                                            # windows
        for s_ in ((-1, 1) if x else (1,)):
            X, Y = cx + s_ * x, 86 + int(round((x / 28) ** 2 * 3))
            p.rect(X - 2, Y + 1, 5, 11, "#0a0b12"); p.rect(X - 1, Y, 3, 1, "#0a0b12"); p.rect(X, Y, 1, 12, OAK[3]); p.rect(X - 2, Y + 5, 5, 1, OAK[3]); p.dot(X - 2, Y + 2, "#3c4a66"); p.dot(X + 1, Y + 2, "#3c4a66")
    for x in range(0, 30):
        bow = int(round((x / 29) ** 2 * 3))
        for j, c in enumerate([OAK[6], OAK[4], OAK[2], OAK[0]]):
            mir(x, 101 + bow + j, c)
    for y in range(106, 118):                                       # planks
        for x in range(int(half(y))):
            bow = int(round((x / 29) ** 2 * 3))
            if y > 104 + bow:
                mir(x, y, OAK[1] if (y - bow) % 4 == 0 else pick(OAK[1:5], .52 - (y - 106) / 26 - x / 90 + (n1[y, x] - .5) * .5, x, y))
    p.rect(cx - 2, 104, 5, 16, OAK[2]); p.rect(cx - 2, 104, 1, 16, OAK[4]); p.rect(cx + 2, 104, 1, 16, OAK[0])
    # carved posts at both corners
    for s_ in (-1, 1):
        for y in range(8, 106):
            e = half(max(y, 14)) + (0 if y > 14 else 0)
            X = int(round(cx + s_ * (e + .5)))
            knob = [2, 3, 3, 2, 1, 2, 3, 3, 2, 2][(y // 2) % 10]
            for i in range(-1, knob):
                c = OAK[7] if (i == -1 and s_ < 0) else pick(OAK[2:7], .75 - (i + 1) / 5 - (.18 if s_ > 0 else 0) + (n1[y, 40 + i] - .5) * .7, i, y, 3)
                p.dot(X + s_ * i, y, c)
        X = int(round(cx + s_ * 15))
        p.rows(X - 3, 2, ["..ggg..", ".gfffe.", ".fKfKe.", ".fffed.", "..fed..", ".gffed.", "gfeeddc"], OAKS, flip=s_ > 0)
    p.rect(cx - 9, 2, 3, 10, OAK[4]); p.rect(cx - 9, 2, 1, 10, OAK[6]); p.rect(cx - 11, 0, 7, 3, OAK[5]); p.rect(cx - 11, 0, 7, 1, OAK[7]); p.rect(cx - 11, 2, 7, 1, OAK[2])
    # visitors, very small next to it
    p.rect(0, 119, 96, 9, "#0d1018"); p.rect(0, 118, 96, 1, "#4a576c"); p.rect(0, 119, 96, 1, "#1b2230")
    def person(x, y, coat, hair, pack=None, up=0):
        p.rect(x, y - 13, 4, 4, hair); p.dot(x, y - 10, "#cf8a69"); p.dot(x + 3, y - 10, "#cf8a69"); p.rect(x - 1, y - 9, 6, 6, coat); p.rect(x - 1, y - 9, 1, 6, "#8d99b0"); p.rect(x, y - 3, 4, 4, "#23283a"); p.rect(x, y - 13, 4, 1, "#8a6a4a")
        if pack:
            p.rect(x, y - 8, 4, 5, pack); p.rect(x, y - 8, 4, 1, "#c98a58")
    person(12, 127, "#e9edf5", "#2e1d1e", "#8d5433"); person(74, 127, "#7a2f3a", "#6b4a3a"); person(81, 127, "#3d5a86", "#d9b070"); person(28, 127, "#4b5a4a", "#3a2a26")
    return p


def palm(p, x, y, r, trunk, ramp, seed=1, n=17, lean=0, thick=4):
    """a date palm: y is the foot, trunk its height, r the reach of its leaves"""
    q = np.random.default_rng(seed)
    cx, cy = x + lean, y - trunk
    for j in range(trunk + 1):
        f = j / max(1, trunk)
        w = thick * (1.15 - .25 * f) + (1 if j < 3 else 0)
        X = x + lean * f
        for i in range(int(round(-w / 2)), int(round(w / 2)) + 1):
            t = .5 - i / (w * 1.3) + (.28 if (j + abs(i)) % 3 == 0 else -.12)
            p.dot(X + i, y - j, pick(["#3a2620", "#5f4030", "#8a6242", "#b98c5c"], t, i, j, 3))

    def leaf(angle, length, tone, fall):
        px_, py = float(cx), float(cy)
        dx, dy = math.cos(angle), -math.sin(angle)
        steps = max(4, int(length))
        path = []
        for k in range(steps):
            path.append((px_, py, dx, dy, k / steps))
            px_, py = px_ + dx, py + dy
            dy += fall / steps * 1.9
            z = math.hypot(dx, dy)
            dx, dy = dx / z, dy / z
        for k, (a, b, ux, uy, f) in enumerate(path):               # blades, slanting towards the tip
            size = r * .20 * math.sin(math.pi * min(1, f * .86 + .16)) ** .7
            if k % 2 == 0 and f > .06:
                for side in (-1, 1):
                    nx, ny = -uy * side, ux * side
                    vx, vy = nx * .72 + ux * .70, ny * .72 + uy * .70
                    up = ny < 0
                    for d in range(1, int(size) + 1):
                        p.dot(round(a + vx * d), round(b + vy * d), pick(ramp, tone + (.20 if up else -.16) - d / size * .10, k, d, 3))
        for a, b, ux, uy, f in path:
            p.dot(round(a), round(b), pick(ramp, tone + .34 - f * .1, a, b, 3))

    for i in range(n // 2 + 1):                                    # old leaves hanging behind
        leaf(math.pi * (1.08 + .84 * i / (n // 2)), r * (.52 + .14 * q.random()), .10, .55)
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in order:                                                # the crown, from the sides to the top
        a = math.pi * (1.05 - 1.10 * i / (n - 1))
        leaf(a, r * (1.02 + .16 * q.random()), .40 + .22 * math.sin(a) - (.10 if math.cos(a) > 0 else 0), .92 if abs(math.cos(a)) > .5 else .74)
    for i in range(max(3, n // 4)):                                # a few short ones in front
        leaf(math.pi * (.95 - .9 * i / max(1, n // 4 - 1) + (q.random() - .5) * .1) if n >= 8 else 1.5, r * .55, .62, 1.6)
    p.ellipse(cx, cy + 1, max(1.5, r * .08), max(1.5, r * .07), "#7a522c"); p.dot(cx - 1, cy + 1, "#e0a040"); p.dot(cx + 1, cy + 2, "#e0a040")


def tenerife():
    p = Px(128, 96)
    yy, xx = grid(p)
    rng = np.random.default_rng(11)
    p.fill(yy >= 0, dither(yy / 58, ["#2f6fc9", "#4a8bdc", "#74abe8", "#a9cdf0", "#d3e6f5"], 1.5))
    c = noise2(96, 128, 15, 5, 21) * .50 + noise2(96, 128, 6, 2.4, 22) * .32 + noise2(96, 128, 2.6, 1.5, 23) * .18      # dappled cloud
    t = np.clip((c - .43 - np.exp(-(((xx - 46) / 26) ** 2 + ((yy - 12) / 13) ** 2)) * .16) * 5.2, 0, 1)
    b4 = B4[yy.astype(int) % 4, xx.astype(int) % 4]
    p.fill((t > .18 + b4 * .30) & (yy < 50), "#c5dbf1"); p.fill((t > .50 + b4 * .35) & (yy < 48), "#ffffff"); p.fill((t > .50 + b4 * .35) & (yy < 48) & (np.roll(t, -2, 0) < .55), "#e3edf8")
    p.rect(0, 52, 128, 1, "#dcebf5"); p.fill((yy >= 53) & (yy < 72), dither((yy - 53) / 12, ["#8db9d8", "#79abd0", "#659cc6"], 1.8))      # the sea in the haze
    # things beyond the bend
    ridge(p, [(0, 60), (40, 62), (58, 66), (80, 66), (128, 64)], 78, ["#2f6b34", "#4c8f3c", "#7fb84a", "#a6cc66"], 1.8, 5, 3)
    p.rect(66, 62, 12, 5, "#f2ead8"); p.rect(66, 62, 12, 1, "#ffffff"); p.rect(68, 64, 2, 2, "#8aa0bd"); p.rect(73, 64, 2, 2, "#8aa0bd"); p.rect(58, 64, 7, 4, "#d9a07a"); p.rect(58, 63, 7, 1, "#c0603f")
    G = ["#173f26", "#2a6533", "#4a8b3b", "#7db04a", "#b8d163"]
    palm(p, 60, 74, 11, 13, G, 5, 9, 0, 2); palm(p, 72, 77, 13, 17, G, 8, 11, 1, 3)
    # road
    road = [(30, 96), (41, 84), (47, 77), (54, 73), (62, 71.5), (68, 71.5), (66, 73.5), (64, 76), (70, 80), (90, 87), (128, 95), (128, 96)]
    p.poly([(26, 96), (38, 84), (45, 76), (53, 72), (62, 70), (76, 70), (84, 78), (128, 88), (128, 96)], "#b9a98c")
    p.poly(road, "#59606f")
    m = np.all(p.a[..., :3] == rgb("#59606f").astype(np.uint8), -1)
    p.fill(m, dither(.55 - (yy - 70) / 60 + (noise2(96, 128, 7, 2, 9) - .5) * .5, ["#434957", "#565d6c", "#6c7484", "#858d9c"], 2))
    for a, b in zip([(32, 96), (43, 84), (49, 77), (55, 73.5), (62, 72)], [(43, 84), (49, 77), (55, 73.5), (62, 72)]):
        p.line(*a, *b, "#f2f0e6")
    for a, b in zip([(66, 74), (65, 76), (71, 80), (91, 87)], [(65, 76), (71, 80), (91, 87), (127, 94)]):
        p.line(*a, *b, "#f2f0e6")
    for x, y, w in [(79, 93, 8), (67, 88, 6), (59, 84, 4), (55, 80, 3), (55, 77, 2), (58, 75, 2)]:
        p.line(x, y, x + w, y + w * .42, "#ffffff")
    # wall on the right
    top = lambda x: 70 - (x - 76) * .13
    W = Px(128, 96)
    boulders(W, [(0, 60), (76, 70), (128, 63)], [(0, 60), (76, 77), (128, 87)], ["#3f3a3c", "#5d5450", "#7f7364", "#a39479", "#c9b994"], "#2c282c", 14, (5, 7), (-.4, -.9), 1.7)
    W.a[:, :76] = 0
    p.paste(W, 0, 0)
    for x in range(76, 128):
        y = int(round(top(x)))
        p.rect(x, y - 3, 1, 3, "#b9b2a6" if x % 9 else "#8d867c"); p.dot(x, y - 3, "#e6e0d2")
        if x % 7 == 0:
            p.rect(x, y - 14, 1, 11, "#7f8b96")
        if (x + 0) % 2 == 0:
            p.dot(x, y - 13 + (x // 2) % 5 * 2, "#a9b6bf")
    for x, h in [(80, 6), (84, 9), (87, 7), (118, 8), (122, 6)]:       # cactus behind the wall
        y = int(top(x)) - 4
        p.rect(x, y - h, 2, h, "#3f7a3c"); p.rect(x, y - h, 1, h, "#7db04a")
    for x in (82, 91, 116):
        y = int(np.interp(x, [76, 128], [77, 87]))
        p.rect(x, y - 1, 2, 5, "#e9e3d5"); p.rect(x + 1, y - 1, 1, 5, "#a8a093")
    palm(p, 101, 85, 30, 37, G, 3, 15, 0, 6)
    # wall and poinsettia on the left
    W = Px(128, 96)
    boulders(W, [(0, 47), (30, 58), (46, 66), (128, 66)], [(0, 97), (22, 97), (40, 80), (47, 73), (48, 60), (128, 60)], ["#2f2c33", "#474148", "#635a58", "#83776a", "#a5967c"], "#201d24", 9, (5, 10), (-.4, -.9), 1.6)
    p.paste(W, 0, 0)
    bush(p, 44, 66, 6, 6, ["#173f26", "#2a6533", "#4a8b3b", "#7db04a"], 3); bush(p, 50, 69, 5, 4, ["#5a2468", "#8a3a94", "#bf5cc0", "#e88ae0"], 5)
    bush(p, 12, 93, 11, 5, G[:4], 7); bush(p, 27, 95, 5, 3, G[:4], 9)
    BR = "#7a5a44"
    for a, b in [((0, 76), (9, 52)), ((9, 52), (17, 30)), ((17, 30), (15, 12)), ((17, 30), (28, 14)), ((9, 52), (3, 34)), ((3, 34), (6, 16)), ((9, 52), (26, 40)), ((26, 40), (36, 24)), ((26, 40), (38, 38)), ((4, 62), (20, 56)), ((20, 56), (34, 50)), ((0, 48), (3, 34)), ((28, 14), (31, 5))]:
        p.line(*a, *b, BR); p.line(a[0] + 1, a[1], b[0] + 1, b[1], "#4f3a30")
    for _ in range(64):
        a = [(9, 52), (17, 30), (28, 14), (3, 34), (26, 40), (36, 26), (20, 56), (33, 49), (8, 20)][int(rng.integers(0, 9))]
        x, y = int(a[0] + rng.normal() * 5), int(a[1] + rng.normal() * 4.5)
        p.rect(x, y, 3, 1, G[int(rng.integers(1, 4))]); p.rect(x + 1, y + 1, 2, 1, G[int(rng.integers(0, 3))])
    def star(x, y, s):
        R, D, l = "#e02a34", "#a3172a", "#ff6a5e"
        for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)]:
            for k in range(1, s + (0 if dx and dy else 1)):
                p.dot(x + dx * k, y + dy * k, l if dy < 0 and k == 1 else (D if dy > 0 else R))
        p.dot(x, y, "#ffd25a")
    for x, y, s in [(15, 11, 3), (29, 13, 3), (31, 4, 3), (5, 15, 3), (37, 23, 3), (18, 27, 3), (4, 32, 3), (27, 34, 3), (39, 37, 3), (10, 42, 3), (21, 45, 3), (34, 48, 3), (3, 49, 3), (14, 55, 3), (26, 56, 2), (39, 46, 2), (22, 19, 2), (10, 25, 2), (32, 28, 2), (1, 22, 2), (30, 42, 2)]:
        star(x, y, s)
    stand(p, WARDROBE["tenerife"](), 34, 94, .35, 1, 4)
    return p


BUS = [
    "...RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR.",
    "..RrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrRD",
    ".RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD",
    ".RGGGGgRGGGGgRGGGGgRGGGGgRGGGGgRGGGGgRGGGgRD",
    ".RGLLggRGLLggRGLLggRGLLggRGLLggRGLLggRGLggRD",
    ".RGLgggRGLgggRGLgggRGLgggRGLgggRGLgggRGgggRD",
    ".RGggggRGggggRGggggRGggggRGggggRGggggRGgggRD",
    ".RgggggRgggggRgggggRgggggRgggggRgggggRggggRD",
    ".RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD",
    ".RDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDRD",
    ".RWWWWWWWWWWWWWWWWWWWWWWWWWWWRRRKKKKKKKKKKRD",
    ".RbbbbbbWyyyyyyyWbbbbbbbbWccWRRRKyKyyKKKKKRD",
    ".RbbbbbbWyyyyyyyWbbbbbbbbWccWRRRKyyKKyyKKKRD",
    ".RWWWWWWWWWWWWWWWWWWWWWWWWWWWRRRKKKKKKKKKKRD",
    ".RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD",
    ".RGGGGgRGGGGgRGGGGgRGGGGgRGGGGgRRGGgGGgRGgRD",
    ".RGLLggRGLLggRGLLggRGLLggRGLLggRRGLgGLgRGgRD",
    ".RGLgggRGLgggRGLgggRGLgggRGLgggRRGLgGLgRGgRD",
    ".RGggggRGggggRGggggRGggggRGggggRRGggGggRGgRD",
    ".RgggggRgggggRgggggRgggggRgggggRRGggGggRggRD",
    ".RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRGggGggRRRRD",
    ".RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRGggGggRRYYD",
    ".RRRRRRKKKKKKRRRRRRRRRRRRRRRRRRRRRRRRRRRRYYD",
    ".DDDDDKKkkkkKKDDDDDDDDDDDDDDDDDKKKKKKDDDDDDD",
    "..DDDDKkkWWkkKDDDDDDDDDDDDDDDDKKkkkkKKDDDDD.",
    "......KkkWWkkK...............KkkWWkkK.......",
    "......KKkkkkKK...............KKkkkkKK.......",
    ".......KKKKKK.................KKKKKK........",
]


def london():
    p = Px(128, 96)
    yy, xx = grid(p)
    n1 = noise2(96, 128, 2.2, 1.7, 3)
    sky(p, ["#aebfd6", "#c3d1e3", "#d8e2ee", "#ebf0f5"], 70, 1.4)
    for cx, cy, w, s in [(60, 12, 13, 2), (84, 26, 10, 4)]:
        cumulus(p, cx, cy, w, s, ["#c9d5e4", "#e0e8f1", "#f5f8fb"], .7)
    # far tower, pale in the haze
    p.rect(76, 0, 17, 72, "#a9c3dc")
    for y in range(0, 72, 3):
        p.rect(76, y, 17, 1, "#c5d8ea")
    for x in range(76, 93, 4):
        p.rect(x, 0, 1, 72, "#8fadcb")
    p.fill((xx >= 76) & (xx < 93) & (yy >= 20) & (yy < 38) & (yy % 3 == 1), "#7f9fc2")
    # dark glass tower with white floors
    p.rect(53, 0, 21, 74, "#2f4a68")
    for y in range(0, 74, 4):
        p.rect(53, y, 21, 1, "#e3e9ef"); p.rect(53, y + 1, 21, 1, "#6d8aa8")
        for x in range(54, 74, 5):
            if n1[y % 96, x] > .5:
                p.rect(x, y + 2, 3, 2, "#4f7391")
    p.rect(66, 0, 8, 74, "#dfe5ec")
    for y in range(0, 74, 2):
        for x in range(67, 74, 2):
            p.dot(x, y, "#9db0c4")
    p.rect(53, 0, 1, 74, "#1f3148")
    # the tower with the big diagonals
    p.rect(12, 0, 40, 76, "#8fb2cf")
    p.fill((xx >= 12) & (xx < 41) & (yy < 76), dither(.4 + (noise2(96, 128, 6, 9, 5) - .5) * 1.1, ["#6f94b6", "#8fb2cf", "#b4cfe3"], 1.8))
    for y in range(2, 76, 4):
        p.rect(12, y, 29, 1, "#e6ecf1")
    for x in (12, 21, 30, 40):
        p.rect(x, 0, 2 if x in (12, 40) else 1, 76, "#f5f7f9"); p.rect(x + (2 if x in (12, 40) else 1), 0, 1, 76, "#7f9cb8")
    for k in range(-1, 4):                                        # zigzag bracing
        y0 = k * 26 - 4
        for i in range(0, 27):
            for t in range(3):
                p.dot(13 + i if k % 2 else 39 - i, y0 + 26 - i * .95 + t, "#ffffff" if t < 2 else "#8aa2ba")
    p.rect(42, 0, 10, 76, "#c9dbe8")
    for y in range(0, 76, 4):
        p.rect(43, y, 9, 1, "#f2f6f9")
    for x in (45, 48, 51):
        p.rect(x, 0, 1, 76, "#a5bfd4")
    # old cream corner house
    p.rect(0, 30, 16, 48, "#ece2c8"); p.rect(15, 30, 1, 48, "#b9a988"); p.rect(0, 29, 17, 2, "#fbf4e0"); p.rect(0, 31, 16, 1, "#b9a988"); p.rect(0, 24, 14, 5, "#7d8796"); p.rect(0, 24, 14, 1, "#a5b0be"); p.rect(4, 21, 5, 4, "#5d6776")
    for y in (35, 46, 57):
        for x in (2, 7, 12):
            p.rect(x, y, 2, 6, "#6b7688"); p.rect(x - 1 if x > 0 else x, y - 1, 4 if x < 12 else 3, 1, "#fffaf0")
        p.rect(0, y + 8, 16, 1, "#cdbf9f")
    # red brick and stone on the right
    BK = ["#5e2a26", "#86403a", "#aa5a48", "#c87d60"]
    p.fill((xx >= 94) & (yy < 82), dither(.5 + (n1 - .5) * .6 - (xx - 94) / 130, BK, 2.2))
    for y in range(0, 50, 2):
        for x in range(94, 128):
            if (x + (y // 2 % 2) * 2) % 5 == 0:
                p.dot(x, y, "#74352f")
    ST, SL, SD = "#c2a583", "#e6d0ac", "#8a6d54"
    for y in (0, 20, 41):
        p.rect(93, y, 35, 3, ST); p.rect(92, y, 36, 1, SL); p.rect(93, y + 3, 35, 1, "#4a2220")
    for y, h in ((5, 13), (25, 14)):
        for x in (97, 106, 115, 124):
            p.rect(x - 1, y - 1, 6, h + 2, ST); p.rect(x - 1, y - 1, 6, 1, SL); p.rect(x, y, 4, h, "#4a5b78"); p.rect(x, y, 1, h, "#7f97b8"); p.rect(x + 2, y, 1, h, "#e8e0d2"); p.rect(x, y + h // 2, 4, 1, "#e8e0d2")
    p.rect(93, 45, 35, 37, ST)
    for y in range(45, 82, 5):
        p.rect(93, y, 35, 1, SD); p.rect(93, y + 1, 35, 1, SL)
        for x in range(93 + (y // 5 % 2) * 4, 128, 9):
            p.rect(x, y, 1, 5, SD)
    m = (((xx - 114) / 9) ** 2 + ((yy - 60) / 10) ** 2 <= 1) & (yy <= 60) | (np.abs(xx - 114) <= 9) & (yy > 60) & (yy < 82)
    r = (((xx - 114) / 12) ** 2 + ((yy - 60) / 13) ** 2 <= 1) & (yy <= 60) | (np.abs(xx - 114) <= 12) & (yy > 60) & (yy < 82)
    p.fill(r, SL); p.fill(r & (xx.astype(int) % 4 == 0) & (yy < 60), SD); p.fill(m, "#2f2a33"); p.fill(m & (np.abs(xx - 114) <= 7) & (yy > 56), "#3f4f6a")
    p.rect(114, 53, 1, 29, SL); p.rect(106, 63, 17, 1, SL)
    p.rect(108, 66, 5, 16, "#5c6f8d"); p.rect(116, 66, 5, 16, "#5c6f8d")
    p.rect(16, 68, 77, 10, "#33455f"); p.rect(16, 68, 77, 1, "#e3e9ef"); p.rect(16, 69, 77, 1, "#8aa2ba")      # lobbies
    for x in range(17, 93, 6):
        p.rect(x, 70, 5, 8, "#5f7fa2" if x % 4 else "#ffe2a0"); p.rect(x, 70, 1, 8, "#dfe8f0"); p.rect(x + 3, 74, 2, 4, "#3d5474" if x % 4 else "#d9a85c")
    # street
    p.rect(0, 78, 128, 18, "#5b6270")
    p.fill(yy >= 78, dither(.6 - (yy - 78) / 34 + (noise2(96, 128, 9, 2, 12) - .5) * .5, ["#434a58", "#555d6b", "#6a7280", "#828a97"], 2))
    p.rect(0, 77, 128, 1, "#b9bec6")
    p.rect(0, 88, 82, 1, "#e2483d"); p.rect(0, 90, 80, 1, "#e2483d")
    for x in range(48, 92, 9):
        p.rect(x, 81, 5, 1, "#f0ead8")
    p.poly([(82, 82), (128, 82), (128, 96), (74, 96)], "#b3aca2"); p.line(82, 82, 74, 95, "#e6e0d4")
    for x, y in [(90, 86), (100, 89), (112, 86), (120, 92), (84, 93), (106, 94)]:
        p.rect(x, y, 9, 1, "#968f86")
    p.rect(82, 82, 46, 1, "#e6e0d4")
    p.rows(3, 54, BUS, dict(R="#d8242c", r="#f0525a", D="#94141f", G="#dbe9f3", L="#ffffff", g="#6f8daa", W="#f5f1e6", K="#1b1a22", k="#4a4a58", b="#2f6fc9", y="#ffd25a", c="#e2483d", Y="#fff3b8"))
    p.rect(9, 82, 6, 0, "#000000")
    for x in range(4, 46):
        p.dot(x, 82, "#3a404d")
    # taxi and lights
    p.rows(52, 73, ["....KKKKKKK.....", "...KGLgKGLgK....", "..KKGggKGggKK...", ".KKKKKKKKKKKKKK.", "KKKKKKKKKKKKKKYK", "KKKKKKKKKKKKKKKK", ".KkWkKKKKKkWkKK.", "..kkk.....kkk..."], dict(K="#1b1c26", G="#cfdfee", L="#ffffff", g="#6f8daa", k="#0d0e14", W="#8d96a5", Y="#fff3b8"))
    p.rect(58, 72, 3, 1, "#ffb03c")
    p.rect(77, 60, 1, 24, "#2b2f3a"); p.rect(75, 54, 5, 11, "#14161e"); p.rect(76, 55, 3, 2, "#5a2a2a"); p.rect(76, 58, 3, 2, "#5a4a22"); p.rect(76, 61, 3, 3, "#36e08a"); p.dot(77, 62, "#d6ffe8")
    stand(p, WARDROBE["london"](), 92, 94, .35, 1, 4)
    return p


def neuschwanstein():
    p = Px(96, 128)
    yy, xx = grid(p)
    rng = np.random.default_rng(8)
    sky(p, ["#2f74cc", "#4f93e0", "#82b7ee", "#b5d6f4"], 74, 1.5)
    for cx, cy, w, s, t in [(14, 14, 20, 3, 1.1), (54, 9, 17, 5, 1.0), (88, 20, 18, 9, 1.2), (34, 32, 18, 2, 1.0), (74, 44, 22, 7, .9), (6, 46, 16, 4, 1.0)]:
        cumulus(p, cx, cy, w, s, ["#aebfd8", "#d8e2ee", "#ffffff"], t)
    FD = ("#12241f", "#1f3a30", "#345a45")
    SNOW = ("#ffffff", "#c3d6ee")
    # mountainside behind the castle
    ridge(p, [(0, 66), (24, 62), (44, 56), (60, 50), (78, 50), (96, 54)], 90, ["#2a4350", "#3d5c62", "#5a7d7a", "#8fb0ac"], 1.6, 5, 4)
    for _ in range(90):
        x = int(rng.integers(0, 96)); y = int(np.interp(x, [0, 24, 44, 60, 78, 96], [66, 62, 56, 50, 50, 54]) + 3 + rng.random() * 22)
        fir(p, x, y, int(5 + rng.random() * 5), ("#1c3338", "#2b4a4a", "#4b7068"), ("#e9f1fa", "#a9c0da"), .36, int(rng.integers(0, 999)))
    # the castle
    A, B, C, D = "#fffaf0", "#e6e1da", "#bfc0cd", "#8f93a8"
    R1, R2, R3 = "#6f86ad", "#4f6690", "#364a70"
    def block(x, y0, w, y1, shade=2):
        p.rect(x, y0, w, y1 - y0, A); p.rect(x + w - shade, y0, shade, y1 - y0, C); p.rect(x + w - shade - 1, y0, 1, y1 - y0, B)
    def cone(cx, y0, h, w):
        for r in range(h):
            hw = (r + 1) / h * w
            for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
                p.dot(x, y0 + r, R1 if x < cx else (R2 if x == cx else R3))
        p.dot(cx, y0 - 1, "#ffd25a")
    def win(x, y, h=2):
        p.rect(x, y, 1, h, "#4a5476")
    block(57, 21, 5, 50); cone(59, 7, 13, 3.2); p.rect(56, 20, 7, 1, B); p.rect(56, 19, 7, 1, D); p.rect(56, 27, 7, 1, C); win(58, 23); win(60, 23); win(58, 31); win(60, 36)      # tall tower
    block(62, 34, 21, 56, 6)                                                         # great hall
    for r in range(11):                                                              # its steep roof
        p.rect(62 + r * 0, 34 - r, 21 - r, 1, R2 if r % 3 else R1)
    for r in range(9):
        p.rect(62, 34 - r, max(0, 9 - r), 1, A if r < 8 else B)
    p.line(62, 25, 71, 34, "#8f93a8")
    for y in (37, 42, 47):
        for x in range(64, 82, 3):
            win(x, y, 3 if y == 42 else 2)
    p.rect(62, 40, 21, 1, C); p.rect(62, 45, 21, 1, C)
    block(82, 28, 5, 56); cone(84, 17, 11, 3.2); p.rect(81, 28, 7, 1, B); win(83, 31); win(85, 31); win(84, 40)
    block(48, 42, 10, 56, 2); p.rect(47, 41, 12, 1, B)                                   # gatehouse
    for x in range(47, 59, 2):
        p.dot(x, 40, A)
    p.rect(51, 48, 3, 8, "#7a4a3a"); win(50, 44); win(55, 44)
    block(44, 36, 4, 56, 1); cone(45, 29, 7, 2.4); win(45, 40)
    p.poly([(40, 58), (46, 54), (88, 54), (94, 60), (94, 66), (40, 66)], "#6f7488")          # rock under it
    p.fill((yy >= 54) & (yy < 66) & (xx > 40) & (xx < 94) & (np.all(p.a[..., :3] == rgb("#6f7488").astype(np.uint8), -1)), dither(.5 + (noise2(128, 96, 3, 2, 5) - .5) * 1.4, ["#454a60", "#6f7488", "#9aa0b4", "#e9f1fa"], 2.6))
    for x in range(38, 96, 3):
        fir(p, x + int(rng.integers(-1, 2)), 66 + int(rng.integers(0, 5)), int(7 + rng.random() * 6), FD, SNOW, .36, x)
    # snowy valley and path
    ground = [(0, 84), (20, 80), (38, 76), (52, 75), (70, 78), (96, 72)]
    top = np.interp(np.arange(96), *zip(*ground))
    m = yy >= top[None, :]
    p.fill(m, dither(.80 - (yy - 74) / 190 + (noise2(128, 96, 10, 3, 15) - .5) * .7, ["#8fb0dc", "#b9d0ec", "#dde9f7", "#ffffff"], 2.2))
    for x in range(0, 44, 3):                                                         # bare trees behind the railing
        h = int(8 + rng.random() * 9)
        y = int(top[x])
        p.rect(x, y - h, 1, h, "#4a3d44")
        for k in range(3):
            a = int(rng.integers(1, 5)); yk = y - h + 2 + k * 3
            p.line(x, yk + 2, x + a, yk, "#6b5a60"); p.line(x, yk + 2, x - a, yk, "#6b5a60"); p.dot(x + a, yk - 1, "#ffffff")
    fir(p, 9, 88, 44, FD, SNOW, .30, 4)
    fir(p, 22, 85, 62, FD, SNOW, .27, 7)
    fir(p, 39, 78, 25, FD, SNOW, .30, 9)
    # slope with fence on the right
    slope = [(66, 128), (72, 100), (80, 82), (88, 66), (96, 52), (96, 128)]
    p.poly(slope, "#dde9f7")
    s_ = np.all(p.a[..., :3] == rgb("#dde9f7").astype(np.uint8), -1) & (xx > 64) & (yy > 50)
    line = np.interp(yy, [52, 66, 82, 100, 128], [96, 88, 80, 72, 66])
    s_ = (xx >= line) & (yy >= 52)
    p.fill(s_, dither(.86 - (xx - line) / 40 + (noise2(128, 96, 5, 4, 25) - .5) * .8, ["#7f9fd0", "#a9c3e6", "#d3e2f4", "#ffffff"], 2.2))
    for _ in range(34):
        y = int(rng.integers(60, 122)); x = int(np.interp(y, [52, 66, 82, 100, 128], [96, 88, 80, 72, 66]) + 2 + rng.random() * 24)
        p.rect(x, y, int(rng.integers(2, 5)), 1, "#5a4a42"); p.rect(x, y - 1, 2, 1, "#8a6f5a")
    for x, y, h in [(90, 66, 40), (95, 78, 52), (84, 76, 22)]:
        fir(p, x, y, h, FD, SNOW, .30, x)
    for i in range(7):                                                                # wire fence
        y = 82 + i * 7
        x = int(np.interp(y, [52, 66, 82, 100, 128], [96, 88, 80, 72, 66])) - 1
        p.rect(x, y - 5 - i, 1, 7 + i, "#6b7488")
    for y in range(80, 128):
        x = np.interp(y, [52, 66, 82, 100, 128], [96, 88, 80, 72, 66]) - 1
        if y % 2 == 0:
            p.dot(int(x), y - 4 - (y - 80) // 9, "#8d99b0")
        if y % 3 == 0:
            p.dot(int(x) + 1, y - 1, "#8d99b0")
    for j in (0, 4):                                                                  # railing on the left
        p.line(0, 86 + j, 42, 77 + j * .6, "#3a4258")
    for x in range(0, 43, 6):
        p.rect(x, int(86 - x * .214), 1, 9 - x // 9, "#3a4258")
    for _ in range(60):                                                               # footprints
        y = int(rng.integers(90, 127)); k = (y - 76) / 52
        x = int(46 + (rng.random() - .5) * 74 * k)
        if x < np.interp(y, [52, 66, 82, 100, 128], [96, 88, 80, 72, 66]) - 3 and x > 2:
            p.rect(x, y, 2, 1, "#9db9e0"); p.dot(x, y + 1, "#ffffff")
    for _ in range(26):                                                               # a few flakes
        p.dot(int(rng.integers(0, 96)), int(rng.integers(0, 74)), "#ffffff")
    friend, me = WARDROBE["friend"](), WARDROBE["castle"]()
    stand(p, friend, 34, 121, .22, 1, 4)
    stand(p, me, 54, 122, .22, 1, 4)
    p.rect(40, 94, 8, 3, "#5d6a84"); p.rect(40, 94, 8, 1, "#8f9cb6"); p.rect(38, 95, 4, 3, "#6d7a94")          # his arm around me
    p.rect(59, 93, 4, 3, "#f2b78f"); p.rect(59, 93, 4, 1, "#ffd6b2"); p.rect(60, 95, 3, 1, "#cf8a69")
    return p


def cruise():
    w, h, hz = 128, 96, 58
    p = Px(w, h)
    yy, xx = grid(p)
    rng = np.random.default_rng(7)
    sx = 24
    glow = np.exp(-(((xx - sx) / 48) ** 2 + ((yy - hz) / 28) ** 2))
    p.fill(yy >= 0, dither((yy / hz) ** 1.15 * .84 + glow * .30, ["#23235a", "#4a2f72", "#8a4583", "#cc5b7c", "#f2866b", "#ffb673", "#ffdc98"], 1.5))
    for _ in range(22):
        p.dot(rng.integers(0, w), int(26 * rng.random() ** 1.5), ["#fff3d6", "#b9a5e0"][int(rng.integers(0, 2))])
    sun = np.hypot(xx - sx, yy - (hz - 5))
    p.fill(sun <= 8.4, dither(1 - sun / 12, ["#ffc070", "#ffe39a", "#fff7d8"], 2))
    for cx, cy, l, c1, c2 in [(96, 17, 21, "#e2708a", "#a04f88"), (58, 26, 15, "#f58f7a", "#c75a80"), (112, 34, 17, "#ffb98a", "#e2708a"), (14, 38, 14, "#ffd9a0", "#ff9d7c")]:
        p.rect(cx - l, cy, 2 * l, 1, c1); p.rect(cx - l * .6, cy - 1, l * 1.3, 1, c1); p.rect(cx - l * .8, cy + 1, l * 1.5, 1, c2)
    ridge(p, [(0, 60), (44, 58), (70, 52), (96, 47), (128, 46)], hz, ["#5f3d78", "#774b88", "#8d5a94"], 1.6, 9, 5)
    ridge(p, [(0, 62), (84, 60), (100, 52), (116, 46), (128, 44)], hz, ["#33285a", "#46326a", "#5b3f78"], 1.6, 8, 19)
    for x in range(100, 128, 3):
        y = int(np.interp(x, [84, 100, 116, 128], [60, 52, 46, 44])) + 4 + int(rng.integers(0, 6))
        p.rect(x, y, 2, 2, "#8d6590"); p.dot(x + int(rng.integers(0, 2)), y + 1, "#ffd97a")
    d = (yy - hz) / (h - hz)
    p.fill(yy >= hz, dither(np.clip(.95 - d * 1.05 + glow * .35 + (noise2(h, w, 13, 1.6, 3) - .5) * .4, 0, 1), ["#1d2454", "#2f3470", "#57427f", "#94517f", "#d8707a", "#ffae78"], 1.7))
    glitter(p, sx, 5, hz + 1, h, ["#fff0c0", "#ffd98a", "#f0a070", "#b56a86"], 120, 5, .5, .14)
    X, Y = 24, 74
    ship = Px(w, h)
    W1, W2, W3 = "#fff6ea", "#e6d4dc", "#b9a5c4"
    ship.poly([(X, Y - 11), (X + 88, Y - 12), (X + 96, Y - 15), (X + 86, Y), (X + 4, Y)], W1)
    ship.poly([(X + 1, Y - 5), (X + 90, Y - 5), (X + 86, Y), (X + 4, Y)], W2)
    ship.rect(X + 3, Y - 1, 85, 2, "#2c3f78"); ship.rect(X + 1, Y - 8, 91, 1, "#3d6fb4")
    for x in range(X + 5, X + 88, 4):
        ship.dot(x, Y - 4, "#ffd97a" if (x * 7) % 5 else "#6a5a8c"); ship.dot(x + 1, Y - 6, "#ffe9ae" if (x * 3) % 4 else "#6a5a8c")
    for i, (a, b, up) in enumerate([(2, 78, 14), (4, 77, 17), (7, 74, 20), (10, 70, 23), (13, 65, 26)]):
        ship.rect(X + a, Y - up, b - a, 3, W1); ship.rect(X + a, Y - up + 2, b - a, 1, W2 if i % 2 else W3)
        for x in range(X + a + 2, X + b - 2, 3):
            ship.rect(x, Y - up, 2, 2, "#ffd27a" if (x * 13 + i * 7) % 7 < 5 else "#7a6a9c")
    for x in range(X + 11, X + 70, 8):
        ship.rect(x, Y - 14, 5, 2, "#f0853f"); ship.rect(x, Y - 12, 5, 1, "#a84f34")
    ship.poly([(X + 78, Y - 13), (X + 85, Y - 13), (X + 80, Y - 20), (X + 73, Y - 20)], W1); ship.rect(X + 74, Y - 18, 6, 2, "#8fd0e8")
    ship.rect(X + 16, Y - 29, 39, 3, W1); ship.rect(X + 16, Y - 27, 39, 1, W3); ship.rect(X + 56, Y - 29, 7, 3, W1); ship.rect(X + 56, Y - 28, 8, 1, "#8fd0e8")
    ship.poly([(X + 21, Y - 29), (X + 24, Y - 39), (X + 35, Y - 39), (X + 34, Y - 29)], "#f0b73f"); ship.rect(X + 23, Y - 35, 12, 2, "#2c4f94"); ship.rect(X + 32, Y - 39, 3, 10, "#c98e2a"); ship.rect(X + 24, Y - 40, 11, 1, "#33285a")
    ship.rect(X + 60, Y - 36, 1, 7, "#6a5a8c"); ship.rect(X + 58, Y - 34, 5, 1, "#6a5a8c"); ship.ellipse(X + 47, Y - 30, 2, 2, W1)
    for x in range(X + 38, X + 55, 4):
        ship.dot(x, Y - 30, "#ffe08a")
    m = ship.a[..., 3] > 0
    a = ship.a[..., :3].astype(float)
    t = np.clip((xx - X) / 96, 0, 1)[..., None]
    ship.a[..., :3] = np.clip(a * (1.02 - .26 * t) + np.array([12, -4, -14]) * (1 - t), 0, 255)
    for j in range(20):
        y, src = Y + 1 + j, Y - 1 - int(j * 1.45)
        for x in range(w):
            q = x + round(1.3 * math.sin(j * 1.3 + x * .09))
            if y < h and 0 <= q < w and m[src, q] and (j % 3 or (x + j) % 2) and B8[y % 8, x % 8] > j / 32:
                p.a[y, x, :3] = p.a[y, x, :3] * .45 + ship.a[src, q, :3] * .42 + rgb("#33285a") * .13
    p.paste(ship, 0, 0)
    for x in range(X - 12, X + 93):
        if rng.random() < .75:
            p.dot(x, Y, "#ffe6c4")
        if rng.random() < .4:
            p.dot(x, Y + 1, "#c98a9a")
    for x, y in ((12, 20), (18, 16), (23, 21)):
        bird(p, x, y, "#2f2558")
    return p


PICTURES = {"crete-sunset": crete_sunset, "spinalonga": spinalonga, "lasithi": lasithi, "amsterdam": amsterdam, "paris": paris, "prague": prague,
            "stockholm": stockholm, "tenerife": tenerife, "london": london, "cruise": cruise, "neuschwanstein": neuschwanstein}


def build(names=None):
    for n in names or PICTURES:
        p = PICTURES[n]()
        assert (p.w, p.h) in ((128, 96), (96, 128)) and (p.a[..., 3] == 255).all(), f"{n}: wrong size, or part of the picture is empty"
        p.save(ROOT / "img" / "postcards" / f"{n}.png")
    print("postcards", *(names or PICTURES))


if __name__ == "__main__":
    import sys
    build(sys.argv[1:])
