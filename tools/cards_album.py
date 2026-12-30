"""Postcards after old prints from the family album: Tunisia."""
import math

import numpy as np

from pixelkit import B4, Px, dither, noise2, rgb
from poses import boy_with_hat, in_the_back, little_sister, on_the_box, ta_da
from scenery import *


def wheel(p, cx, cy, r, rim, spoke, hub, tyre="#2b2430", n=12, turn=.2):
    yy, xx = grid(p)
    d = np.hypot(xx - cx, yy - cy)
    p.fill((d <= r + .4) & (d > r - 1.2), tyre)
    p.fill((d <= r - 1.0) & (d > r - 2.6), rim)
    for k in range(n):
        a = 2 * math.pi * k / n + turn
        p.line(cx + math.cos(a) * 1.5, cy + math.sin(a) * 1.5, cx + math.cos(a) * (r - 2.4), cy + math.sin(a) * (r - 2.4), spoke)
    p.ellipse(cx, cy, 2.2, 2.2, hub); p.dot(cx, cy, "#ffe08a"); p.dot(cx - 1, cy - 1, "#ffffff")


def bunch(p, cx, cy, r, ramp, seed):
    """a bunch of paper flowers"""
    q = np.random.default_rng(seed)
    for _ in range(int(r * r * 2.2)):
        a, d = q.random() * 6.28, r * math.sqrt(q.random())
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .85
        t = .55 - (y - cy) / (2.4 * r) - (x - cx) / (5 * r) + (q.random() - .5) * .5
        p.dot(x, y, ramp[int(np.clip(t * len(ramp), 0, len(ramp) - 1))])
    for x, y in [(cx - r * .4, cy + r), (cx + r * .3, cy + r * .9), (cx, cy + r)]:
        p.dot(x, y, "#4a8a3f"); p.dot(x + 1, y + 1, "#2f6b34")


def horse(p, X, Y):
    """a dapple grey between the shafts, facing right; X, Y is the hoof of its near hind leg"""
    q = Px(56, 60)
    yy, xx = grid(q)
    n = noise2(60, 56, 2.2, 2.0, 7)
    GR = ["#4c5162", "#6b7184", "#8d94a6", "#b3b9c7", "#d9dde5"]
    def part(m, t):
        q.fill(m, dither(np.clip(t + (n - .5) * .30, 0, 1), GR, 2.2))
    def leg(points, w, tone):
        for (x0, y0, w0), (x1, y1, w1) in zip(points, points[1:]):
            k = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
            for i in range(k + 1):
                f = i / k
                x, y, ww = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, w0 + (w1 - w0) * f
                for j in range(int(round(ww))):
                    q.dot(round(x - ww / 2) + j, round(y), pick(GR, tone - j / max(1, ww) * .35, round(x) + j, round(y)))
    leg([(17, 34, 6), (18, 44, 3), (15, 52, 3), (15, 57, 3)], 3, .34); leg([(36, 34, 5), (37, 45, 3), (38, 52, 3), (38, 57, 3)], 3, .34)      # the far legs
    q.rect(13, 57, 4, 2, "#23232c"); q.rect(37, 57, 4, 2, "#23232c")
    body = ((xx - 24) / 15) ** 2 + ((yy - 27) / 8.8) ** 2 <= 1
    rump = ((xx - 13.5) / 8.4) ** 2 + ((yy - 26) / 9.4) ** 2 <= 1
    chest = ((xx - 34) / 7.4) ** 2 + ((yy - 27) / 9.0) ** 2 <= 1
    part(body | rump | chest, .86 - (yy - 17) / 22 - np.abs(xx - 22) / 120)
    neck = Px(56, 60); neck.poly([(29, 21), (33, 9), (37, 4), (41, 9), (41, 19), (41, 30), (32, 30)], "#000000")
    part(neck.a[..., 3] > 0, .86 - (xx - 29) / 26 - (yy - 5) / 60)
    head = Px(56, 60); head.poly([(34, 4), (38, 2), (42, 5), (48, 14), (48, 18), (44, 19), (39, 14), (35, 11)], "#000000")
    part(head.a[..., 3] > 0, .82 - (yy - 2) / 26)
    leg([(11, 30, 8), (9, 41, 4), (6, 49, 3), (7, 57, 3)], 4, .74); leg([(33, 32, 6), (33, 44, 4), (32, 52, 3), (32, 57, 3)], 4, .74)            # the near legs
    q.rect(5, 57, 4, 2, "#23232c"); q.rect(31, 57, 4, 2, "#23232c")
    for y in range(4, 26):                                       # mane and tail
        x = int(np.interp(y, [4, 12, 20, 26], [35, 31, 28, 26]))
        q.rect(x - 1, y, 3 if y % 3 else 4, 1, "#2b2a36" if y % 4 else "#4c4a5c")
    q.rect(36, 0, 2, 4, "#8d94a6"); q.dot(36, 0, "#b3b9c7"); q.rect(39, 2, 3, 2, "#2b2a36")
    for y in range(20, 50):
        x = np.interp(y, [20, 24, 34, 50], [6, 2.5, 1.5, 3])
        w = np.interp(y, [20, 26, 40, 50], [2, 4, 5, 1])
        for i in range(int(round(w))):
            q.dot(round(x) + i, y, "#15151c" if (i + y) % 3 else "#3a3a48")
    LE, LL = "#5c2f1e", "#a05a34"                                  # harness, with a few red tassels
    for y in range(18, 36):
        q.rect(26 + (y - 18) * .10, y, 2, 1, LE); q.dot(26 + (y - 18) * .10, y, LL)
    q.line(8, 21, 33, 21, LE); q.line(4, 30, 39, 28, LE, 2); q.line(4, 30, 39, 28, LL)
    for y in range(13, 32):
        x = np.interp(y, [13, 20, 32], [38, 35, 38]); q.rect(x, y, 2, 1, "#a92f3f" if y % 4 < 2 else "#e2483d")
    q.line(37, 5, 43, 16, LE); q.line(40, 12, 47, 12, LE); q.rect(39, 6, 3, 4, "#23232c"); q.dot(46, 15, "#23232c"); q.rect(44, 17, 3, 1, "#4c5162")
    for x, y in [(37, 12), (27, 36), (39, 32)]:
        q.rect(x, y, 2, 3, "#e2483d"); q.dot(x, y, "#ffd25a")
    p.paste(q, X - 6, Y - 58)


def carriage_ride():
    p = Px(128, 96)
    yy, xx = grid(p)
    n1 = noise2(96, 128, 1.8, 1.5, 5)
    p.fill(yy >= 0, dither(np.clip(yy / 60 + .12, 0, 1), ["#a9cbe0", "#c5dce6", "#dde8e6", "#f1eeda", "#fbf0d2"], 1.6))
    # the hotel
    WALL, RAIL = ["#c9a35a", "#e2bf74", "#f3d894", "#fbe9b8"], ["#d3c39c", "#efe4c4", "#fffaea"]
    B = xx >= 54 + (yy < 3) * 2
    p.fill(B & (yy < 54), dither(.60 + (n1 - .5) * .25 - (xx - 54) / 300, WALL, 2))
    p.fill((xx >= 72) & (xx < 75) & (yy < 54), "#fbe9b8"); p.fill((xx >= 75) & (xx < 77) & (yy < 54), "#c9a35a")
    for k, y in enumerate((-3, 6, 15, 24, 33, 42)):
        for x0, x1 in [(55, 72), (77, 101), (103, 128)]:
            p.rect(x0, y, x1 - x0, 4, "#8f9bb0")
            for x in range(x0, x1, 6):
                p.rect(x, y, 3, 4, "#5f7490" if (x + k) % 4 else "#a9bdd0"); p.rect(x + 3, y, 1, 4, "#e2bf74")
            p.rect(x0 - 1, y + 4, x1 - x0 + 1, 3, RAIL[1]); p.rect(x0 - 1, y + 4, x1 - x0 + 1, 1, RAIL[2]); p.rect(x0 - 1, y + 7, x1 - x0 + 1, 1, "#b08a4a")
            for x in range(x0 + 3 + k * 5 % 7, x1 - 2, 9):       # plants on the balconies
                p.rect(x, y + 3, 2, 1, "#6f9a45"); p.dot(x + 1, y + 4, "#4f7a36")
    # a low arcade on the left, a lamp
    p.rect(30, 40, 30, 14, "#f1e3c0"); p.rect(29, 39, 31, 2, "#fffaea"); p.rect(29, 41, 31, 1, "#c9b48a")
    for x in range(33, 58, 6):
        p.rect(x, 45, 4, 9, "#6f6a72"); p.rect(x + 1, 44, 2, 1, "#6f6a72")
    p.rect(0, 46, 30, 8, "#e9dfc6"); p.rect(0, 46, 30, 1, "#fffaea")
    # palms and hedge
    G = ["#1c3a22", "#2f5f2c", "#4f8a36", "#86b14a", "#c6d56e"]
    palm(p, 62, 40, 11, 24, G, 5, 11, 0, 2)
    palm(p, 107, 54, 15, 42, G, 3, 13, -2, 4)
    for x in range(74, 128, 6):
        bush(p, x, 51 + x % 3, 5, 5, G[:4], x)
    palm(p, 86, 56, 13, 17, G, 8, 13, 0, 4); palm(p, 122, 56, 12, 16, G, 12, 11, 0, 4)
    p.rect(54, 55, 74, 2, "#fffaea"); p.rect(54, 57, 74, 3, "#d9c9a4"); p.rect(54, 59, 74, 1, "#a89672")
    # paving
    fl = yy >= 58
    p.fill(fl, dither(np.clip(.62 + (noise2(96, 128, 11, 3, 14) - .5) * .5 - (yy - 58) / 150, 0, 1), ["#a98a68", "#c9aa84", "#e2c7a0", "#f5e2c0"], 2.0))
    for y in range(58, 96):
        k = .45 + (y - 58) / 50
        row = int((y - 58) / (3 * k) * 1.0)
        for x in range(128):
            if (y - 58) % max(2, round(3 * k)) == 0 or int(x / k + row * 4) % 8 == 0:
                p.dot(x, y, "#c09a74" if (x + y) % 3 else "#b08a66")
    # the shade under the carriage
    for cx, cy, rx, ry in [(38, 87, 40, 4.5), (100, 88, 24, 3.5)]:
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        p.fill((m < 1) & (B4[yy.astype(int) % 4, xx.astype(int) % 4] < 1.7 - m * 1.5), "#8a6a58")
    # carriage: far wheels first, then the red body with its white scrolls
    street, p = p, Px(128, 96)
    R, RD, RL, VE, WH, WS = "#c4202c", "#8a1420", "#ea4a44", "#a01a28", "#ffffff", "#d5dae6"
    wheel(p, 28, 74, 11, "#d9d2d6", "#8a1420", "#8a1420", n=10, turn=.5); wheel(p, 72, 77, 8, "#d9d2d6", "#8a1420", "#8a1420", n=10, turn=.1)
    p.line(20, 73, 76, 75, "#3a1c1c", 2); p.line(58, 70, 80, 72, "#6b141c", 2)
    p.poly([(1, 38), (8, 35), (13, 40), (15, 60), (8, 64), (2, 58)], "#2c3a34"); p.poly([(1, 40), (7, 37), (9, 58), (5, 61)], "#445a4e"); p.line(3, 44, 9, 42, "#6f8a78"); p.line(3, 50, 10, 48, "#6f8a78")      # the folded hood
    p.poly([(9, 38), (40, 40), (44, 62), (34, 69), (15, 66), (9, 56)], VE)                         # the back seat
    for y in range(42, 66, 4):
        for x in range(12 + (y // 4 % 2) * 2, 40, 4):
            if tuple(p.a[y, x, :3]) == (160, 26, 40):
                p.dot(x, y, "#ffd9a0"); p.dot(x, y + 1, "#7a1420")
    p.rect(12, 57, 30, 4, "#8a1420"); p.rect(12, 57, 30, 1, "#c4303c")
    p.poly([(17, 37), (6, 34), (3, 30)], "#5a4a3a")
    p.rect(8, 26, 1, 14, "#5a4634"); p.rect(46, 27, 1, 20, "#5a4634")
    # canopy with a fringe
    p.poly([(-1, 31), (4, 24), (12, 21), (30, 18), (44, 19), (53, 22), (51, 28), (44, 27), (30, 29), (14, 33), (4, 37)], "#e9ddc2")
    can = np.all(p.a[..., :3] == rgb("#e9ddc2").astype(np.uint8), -1) & (yy < 38) & (xx < 56)
    p.fill(can, dither(np.clip(.84 - (yy - 18) / 26 - (xx % 13) / 40 + (n1 - .5) * .25, 0, 1), ["#b98a4a", "#dcb878", "#efe0bc", "#fffaea"], 2))
    p.poly([(5, 36), (14, 33), (30, 29), (44, 27), (50, 28), (44, 31), (30, 33), (16, 37), (8, 39)], "#c97f2e"); p.line(8, 38, 44, 29, "#e9a04a")
    for x in range(0, 52, 2):
        y = int(np.interp(x, [0, 4, 14, 30, 44, 51], [32, 36, 33, 29, 27, 28]))
        p.rect(x, y, 1, 3, "#fffaea"); p.dot(x, y + 3, "#e2483d" if x % 4 == 0 else "#efe0bc")
    p.rect(28, 17, 3, 2, "#e2483d"); p.dot(29, 16, "#ffffff")
    p.paste(in_the_back(), 14, 36)
    # the side of the carriage
    p.poly([(6, 58), (13, 60), (18, 66), (30, 68), (40, 65), (45, 56), (47, 48), (66, 46), (69, 52), (70, 60), (82, 59), (84, 64), (68, 70), (50, 73), (24, 75), (12, 70)], R)
    side = np.all(p.a[..., :3] == rgb(R).astype(np.uint8), -1)
    p.fill(side, dither(np.clip(.74 - (yy - 46) / 40 + (n1 - .5) * .2 - (xx > 64) * .18, 0, 1), [RD, "#a81a26", R, RL], 2))
    p.poly([(49, 47), (66, 45), (70, 48), (69, 51), (50, 52)], RD); p.rect(50, 46, 17, 2, RL)
    p.rect(49, 48, 18, 3, WH); p.rect(49, 50, 18, 1, WS); p.line(66, 44, 66, 48, WH); p.line(50, 45, 66, 44, WH)
    def scroll(points, w=1):
        for a, b in zip(points, points[1:]):
            p.line(*a, *b, WH, w)
    scroll([(6, 59), (13, 61), (18, 67), (30, 69), (40, 66), (45, 57), (47, 49)]); scroll([(12, 71), (24, 76), (50, 74), (68, 71), (84, 65)]); scroll([(49, 66), (52, 60), (57, 58), (61, 62), (63, 67), (70, 69)]); scroll([(47, 57), (50, 55), (51, 58), (49, 60)])
    scroll([(70, 53), (72, 60), (82, 60)])
    wheel(p, 17, 74, 13, "#ffffff", R, R, n=12); wheel(p, 63, 78, 9, "#ffffff", R, R, n=10, turn=.3)
    for x in range(3, 36):                                       # mudguards
        y = 74 - math.sqrt(max(0, 15.5 ** 2 - (x - 17) ** 2)) if x < 31 else 67 + (x - 31) * 1.7
        p.rect(x, y, 1, 3, WH); p.dot(x, y + 2, WS)
    p.rect(32, 76, 8, 2, "#5a4634"); p.rect(32, 76, 8, 1, WH)
    for x in range(52, 75):
        y = 78 - math.sqrt(max(0, 11.5 ** 2 - (x - 63) ** 2))
        p.rect(x, y, 1, 2, WH); p.dot(x, y + 1, WS)
    p.rect(72, 47, 1, 14, R); p.rect(83, 48, 1, 13, R); p.rect(73, 50, 10, 9, "#eef1f6"); p.rect(73, 50, 10, 1, WH); p.rect(73, 58, 10, 1, WS)      # the splashboard
    street.paste(p, -3, 0); p = street
    horse(p, 85, 88)
    p.line(79, 63, 109, 60, "#e9e4da"); p.line(79, 64, 109, 61, "#8a7a68")                         # shaft
    boy = on_the_box()
    p.paste(boy, 45, 24)
    p.line(63, 50, 86, 48, "#5c2f1e"); p.line(86, 48, 119, 42, "#5c2f1e")                                        # the reins
    PK, YE = ["#b01a4a", "#e0306a", "#ff6a98", "#ffb0c8"], ["#c98a1a", "#f2b82a", "#ffdc5a", "#fff2a0"]
    bunch(p, 70, 44, 5, PK, 3); bunch(p, 80, 46, 3.6, PK, 5); bunch(p, 8, 52, 4, ["#d9688a", "#f29ab4", "#ffc8d6", "#ffe9f0"], 7); bunch(p, 38, 61, 3.4, YE, 9)
    p.rect(44, 60, 1, 5, "#e2483d"); p.rect(45, 60, 1, 6, WH)
    return p


def dolphin_statue():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.8, 1.5, 5)
    rng = np.random.default_rng(6)
    p.fill(yy >= 0, "#cfdfe6")
    # an arena with benches of logs, a white stair between them
    def logs(x0, x1, y0, y1, seed):
        q = np.random.default_rng(seed)
        y = y0
        while y < y1:
            p.rect(x0, y, x1 - x0, 2, "#efe6cf"); p.rect(x0, y + 1, x1 - x0, 1, "#c4b592")
            x = x0
            while x < x1:
                w = int(q.integers(2, 4)); c = ["#7a5f45", "#93755a", "#a98a6a"][int(q.integers(0, 3))]
                p.rect(x, y + 2, min(w, x1 - x), 5, c); p.rect(x, y + 2, 1, 5, "#5a4432")
                x += w
            y += 7
    p.rect(0, 40, 96, 12, "#e6dcc4"); logs(0, 62, 9, 44, 3); logs(72, 96, 8, 50, 5)
    for y in range(9, 48, 3):
        k = (y - 9) / 39
        p.rect(58 - k * 6, y, 18 + k * 4, 2, "#fffaea"); p.rect(58 - k * 6, y + 2, 18 + k * 4, 1, "#b9aa8a")
    for y in (3, 7):                                             # a rail against the sky
        p.rect(0, y, 96, 1, "#a98a6a")
    for x in (26, 54, 80):
        p.rect(x, 0, 2, 9, "#7a5f45")
    bush(p, 88, 4, 9, 5, ["#2f5030", "#4c7240", "#7a9a52"], 4)
    p.rect(88, 5, 3, 4, "#f7efdc")
    # wooden posts and beams on the left
    p.poly([(20, 0), (32, 0), (30, 46), (17, 46)], "#7a5a40"); post = np.all(p.a[..., :3] == rgb("#7a5a40").astype(np.uint8), -1)
    p.fill(post, dither(np.clip(.6 - (xx - 18) / 26 + (noise2(128, 96, 1.4, 7, 9) - .5) * .8, 0, 1), ["#4a3324", "#6b4c34", "#8d6a4a", "#b08a64"], 2))
    p.rect(0, 0, 7, 50, "#8d7a68"); p.rect(0, 0, 2, 50, "#b0a08c"); p.rect(6, 0, 1, 50, "#5a4a3c"); p.poly([(8, 0), (30, 5), (40, 11), (38, 15), (24, 11), (4, 4)], "#a07a54"); p.line(8, 0, 40, 11, "#cba67c"); p.ellipse(38, 13, 2.4, 2.4, "#c9a47a")
    p.rect(6, 27, 34, 4, "#a5703f"); p.rect(6, 27, 34, 1, "#d09a62"); p.rect(6, 30, 34, 1, "#6b4426"); p.poly([(21, 1), (30, 3), (31, 13), (22, 11)], "#dfeaf2"); p.rect(24, 4, 4, 6, "#3d6fb0"); p.rect(25, 4, 2, 2, "#e9aa7e")
    # white steps with stones set in them
    p.fill(yy >= 46, dither(.66 + (n1 - .5) * .4, ["#c9bfa8", "#e6dcc4", "#fbf4e2"], 2))
    y, k = 50, 0
    while y < 128:
        h = 6 + k
        p.rect(0, y, 96, 1, "#fffdf4"); p.rect(0, y + h * .45, 96, h * .55 + 1, "#b3a78e"); p.fill((yy >= y + h * .45) & (yy < y + h), dither(.5 + (n1 - .5) * .7, ["#8f836c", "#b3a78e", "#cfc4aa"], 2))
        x = int(rng.integers(0, 5)) + 40
        while x < 96:
            w = int(rng.integers(3, 5 + k // 2))
            p.ellipse(x + w / 2, y + h * .72, w / 2, max(1.0, h * .20), "#efe6cf"); p.rect(x + 1, y + h * .72 - 1, max(1, w - 2), 1, "#fffdf4")
            x += w + int(rng.integers(2, 5))
        y += h; k += 1
    p.fill((yy > 48) & (yy < 56) & (xx > 76), "#e6dcc4"); p.rect(76, 48, 20, 1, "#fffdf4")
    p.poly([(0, 106), (40, 116), (96, 122), (96, 128), (0, 128)], "#d9cdb2"); p.fill((yy > 108 + xx * .14) & (yy >= 106), dither(np.clip(.7 - (40 - xx) / 60 + (noise2(128, 96, 5, 2, 9) - .5) * .5, 0, 1), ["#6b5f50", "#a5977e", "#d9cdb2", "#f4ead2"], 2))
    G = ["#142a1a", "#21432a", "#356339", "#5a8a48", "#8fb45c"]
    for cx, cy, rx, ry in [(4, 66, 13, 12), (18, 62, 11, 9), (30, 66, 9, 11), (8, 84, 14, 14), (24, 86, 13, 14), (6, 104, 13, 12), (22, 106, 11, 10)]:
        bush(p, cx, cy, rx, ry, G if cy < 80 else G[:4], cx + cy)
    # the boy on his step, then the sculpture, then his sister
    p.paste(boy_with_hat(), 51, 50)
    S = Px(96, 128)
    S.poly([(43, 12), (46, 7), (50, 6), (53, 9), (54, 18), (52, 27), (53, 38), (56, 52), (58, 66), (59, 78), (58, 92), (56, 124), (38, 124), (36, 112), (31, 100), (29, 86), (28, 70), (30, 54), (34, 40), (41, 28)], "#a5a099")      # the body, standing on its tail
    S.poly([(31, 98), (24, 103), (22, 108), (30, 107), (37, 104)], "#a5a099")                    # one half of the fluke
    F = Px(96, 128)
    F.poly([(56, 84), (64, 92), (71, 84), (75, 74), (79, 73), (80, 82), (77, 98), (70, 108), (60, 113), (55, 108)], "#a5a099")   # and a smaller one next to it
    for part, base in ((F, .74), (S, .84)):
        m = part.a[..., 3] > 0
        lx = np.array([np.where(m[y])[0].min() if m[y].any() else 0 for y in range(128)])[:, None]
        t = base - (xx - lx) / 44 - np.clip(yy - 60, 0, 60) / 240 + (noise2(128, 96, 5, 6, 12) - .5) * .5 + (n1 - .5) * .14
        p.fill(m, dither(np.clip(t, 0, 1), ["#5f5a5c", "#7f7a79", "#a19b95", "#c2bbb0", "#e0d9ca"], 2.0))
        pad = np.pad(m, 1)
        p.fill(m & ~pad[1:-1, 2:], "#5f5a5c"); p.fill(m & ~pad[1:-1, :-2], "#eee7d8"); p.fill(m & ~pad[:-2, 1:-1], "#eee7d8")
    p.fill(((xx - 36) / 2.6) ** 2 + ((yy - 66) / 5) ** 2 <= 1, "#d9cfb4"); p.fill((((xx - 36) / 2.6) ** 2 + ((yy - 66) / 5) ** 2 <= 1) & (yy > 67), "#4c7240"); p.fill((((xx - 36) / 3.6) ** 2 + ((yy - 66) / 6) ** 2 <= 1) & (((xx - 36) / 2.6) ** 2 + ((yy - 66) / 5) ** 2 > 1), "#7f7a79")
    p.fill(((xx - 49) / 4.0) ** 2 + ((yy - 74) / 7) ** 2 <= 1, "#3a3638"); p.line(47, 10, 52, 13, "#7f7a79"); p.dot(48, 14, "#3a3638"); p.dot(49, 14, "#3a3638")
    p.rect(72, 73, 4, 3, "#e9aa7e"); p.rect(72, 73, 4, 1, "#fbcb9f"); p.rect(75, 76, 2, 1, "#c17f5a")                       # his hand on the fin
    stand(p, little_sister(), 47, 123, .30, 1, 5)
    return p


def big_palm():
    p = Px(128, 96)
    yy, xx = grid(p)
    n1 = noise2(96, 128, 1.8, 1.5, 5)
    rng = np.random.default_rng(6)
    hz = 36
    p.fill(yy >= 0, dither(yy / hz, ["#7fb0cc", "#a3c8d6", "#c6dcdc", "#e6ead8", "#f7ecd0"], 1.6))
    for x, y, w in [(18, 8, 14), (26, 6, 10), (44, 11, 18), (56, 9, 9), (4, 14, 8), (70, 16, 7)]:
        p.rect(x, y, w, 1, "#e9f0ea"); p.rect(x + 2, y + 1, w - 3, 1, "#d3e2e0")
    ridge(p, [(0, 40), (52, 40), (58, 31), (64, 28), (72, 30), (82, 33), (96, 36), (128, 40)], hz, ["#8f93b0", "#a5a8bf", "#bcbccb"], .8, 6, 3)      # hills across the water
    ridge(p, [(0, 38), (22, 36), (36, 30), (46, 26), (54, 28), (64, 32), (74, 35), (128, 42)], hz, ["#c49a72", "#dcb68c", "#efd2aa"], .7, 6, 5)
    for x in range(30, 74):                                      # a white town at their foot
        if rng.random() < .7:
            p.rect(x, 34 - int(rng.integers(0, 2)), 2, 2, ["#fffaf0", "#f0d9c0", "#e2a58c"][int(rng.integers(0, 3))])
    sea = (yy >= hz) & (yy < 43)
    p.fill(sea, dither(.5 + (noise2(96, 128, 8, 1.0, 9) - .5) * .8, ["#2f6f9f", "#4a90b8", "#7fb9cf"], 2)); p.rect(0, hz, 128, 1, "#a9d3dc")
    p.rect(0, 43, 128, 1, "#e9f4ee")
    p.fill((yy >= 44) & (yy < 54), dither(.62 + (noise2(96, 128, 10, 1.6, 4) - .5) * .6, ["#d3b48c", "#e9cfa6", "#f7e6c6"], 2))
    for x, c in [(20, "#ffffff"), (24, "#e9f0f4")]:              # sails, bathers, a parasol
        p.poly([(x, 41), (x + 3, 41), (x + 1, 34)], c)
    for x, c in [(38, "#e2483d"), (41, "#2f6fb8"), (44, "#f2b82a"), (30, "#3a3a48"), (52, "#e2483d"), (79, "#2f8a6a")]:
        p.rect(x, 44, 2, 2, c); p.rect(x, 42, 2, 2, "#c98a62"); p.rect(x, 46, 1, 2, "#c98a62"); p.rect(x + 1, 46, 1, 2, "#a86a48")
    p.rect(74, 38, 1, 9, "#e9e4da"); p.poly([(69, 40), (74, 36), (80, 40)], "#e2483d"); p.poly([(72, 40), (74, 36), (76, 40)], "#ffffff")
    # lawn, scorched by the sun
    lawn = yy >= np.interp(xx, [0, 40, 80, 128], [55, 53, 52, 54])
    p.fill(lawn, dither(np.clip(.52 + (noise2(96, 128, 13, 4, 14) - .5) * 1.1 + (n1 - .5) * .35 - (yy - 54) / 260, 0, 1), ["#5a5a2c", "#7a7a38", "#9a9448", "#bfae62", "#dcc684"], 2.0))
    for _ in range(170):
        x, y = int(rng.integers(0, 128)), int(56 + 40 * rng.random())
        p.dot(x, y, "#4c7a34" if rng.random() < .6 else "#e9d49a"); p.dot(x + 1, y - 1, "#7fa846" if rng.random() < .5 else "#9a9448")
    G = ["#24381c", "#48602a", "#76853a", "#a9a852", "#dcd488"]
    BG = ["#1f3320", "#33502c", "#50703a", "#7a9048"]
    for x, y, r in [(100, 45, 8), (112, 43, 10), (124, 42, 11), (90, 48, 5)]:
        bush(p, x, y, r, r * .8, BG, x)
    p.rect(66, 33, 1, 20, "#3a4238"); p.rect(64, 33, 5, 1, "#3a4238"); p.rect(65, 50, 3, 3, "#3a4238")          # a lamp with two globes on the promenade
    for x in (62, 68):
        p.rect(x, 29, 3, 4, "#ffffff"); p.rect(x, 32, 3, 1, "#8f9a8a"); p.rect(x + 2, 29, 1, 4, "#c9d0c4"); p.dot(x + 1, 28, "#3a4238")
    def stub(cx, foot, w, h):
        for y in range(foot - h, foot):
            f = (y - foot + h) / h
            hw = w / 2 * (.62 + .45 * math.sin(min(1, f * 1.1) * 2.2))
            for x in range(int(cx - hw), int(cx + hw) + 1):
                p.dot(x, y, pick(["#4a3426", "#76553c", "#a57f58", "#cba87c"], .62 - (x - cx) / (w * 1.4) + (.3 if (x + (y % 4 // 2) * 2) % 4 == 0 else -.1), x, y))
    palm(p, 38, 52, 12, 5, G, 9, 11, 0, 3); stub(38, 60, 6, 8)
    palm(p, 82, 51, 8, 4, G, 4, 9, 0, 2); stub(82, 56, 4, 5)
    palm(p, 20, 55, 13, 6, G, 14, 11, 1, 3); stub(20, 63, 8, 9)
    palm(p, 5, 60, 22, 8, G, 21, 13, -1, 4); stub(4, 73, 14, 14)
    # the big one: a trunk like a pineapple
    tx, foot = 101, 91
    sh = ((xx - 84) / 34) ** 2 + ((yy - 90) / 4.6) ** 2
    p.fill((sh < 1) & (B4[yy.astype(int) % 4, xx.astype(int) % 4] < 1.6 - sh * 1.3), "#4a4426")
    palm(p, tx, 62, 40, 12, ["#2c4420", "#506a2c", "#7f8f3c", "#b3b355", "#e6dc92"], 3, 17, 0, 9)
    for y in range(54, foot + 1):
        f = (y - 54) / (foot - 54)
        hw = 5.5 + 12.0 * math.sin(min(1, f * 1.06) * 2.15) ** .9
        for x in range(int(round(tx - hw)), int(round(tx + hw)) + 1):
            p.dot(x, y, pick(["#2b1e18", "#46321f", "#6b5038"], .5 - (x - tx) / 40 + (n1[y, x] - .5) * .8, x, y))
    for r, y in enumerate(range(56, foot, 4)):                    # the stumps of old leaves
        f = (y - 54) / (foot - 54)
        hw = 5.5 + 12.0 * math.sin(min(1, f * 1.06) * 2.15) ** .9
        for c in np.arange(-hw + (r % 2) * 2.6, hw, 5.2):
            x = tx + c
            t = .82 - (c + hw) / (2 * hw) * .55 + (rng.random() - .5) * .2
            col = ["#7a5f48", "#a5866a", "#cbb090", "#ecdabc"][int(np.clip(t * 4, 0, 3))]
            p.rect(x, y, 4, 2, col); p.rect(x + 1, y - 1, 2, 1, col); p.rect(x, y + 2, 4, 1, "#2b1e18"); p.dot(x + 3, y + 1, "#5a4432")
    for x, y in [(96, 86), (99, 88), (93, 88)]:
        p.rect(x, y, 3, 2, "#7fa846"); p.dot(x + 1, y - 1, "#b5cf63")
    for x in range(tx - 16, tx + 17, 2):
        p.line(x, foot, x + int(rng.integers(-2, 3)), foot - 3, "#8a7a4a" if x % 3 else "#5a5a2c")
    stand(p, ta_da(), 62, 92, .35, 1, 3)
    return p
