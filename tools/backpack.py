"""The backpack next to the house: what is in it, Cody, and the front door they are waiting at.

Writes img/home/street.png (roof, wall and lawn, repeats sideways), img/home/doorstep.png (door,
window, step), img/home/things.png (everything that moves) and js/backpack.js (where it all goes).
What the things say is in js/places.js.
"""
import json
import math

import numpy as np
from PIL import Image, ImageDraw

from pixelkit import Px, dither, noise1, noise2, rgb, rounded
from sprites import INK, ROOT


# ---------------------------------------------------------------- tools
def shear(p, per):
    """Leans a picture to the right (per > 0) or to the left, one pixel every |per| rows."""
    extra = (p.h - 1) // abs(per)
    o = Px(p.w + extra, p.h)
    for y in range(p.h):
        s = (p.h - 1 - y) // abs(per)
        s = s if per > 0 else extra - s
        o.a[y, s:s + p.w] = p.a[y]
    return o


def blend(p, mask, colour, amount):
    on = mask & (p.a[..., 3] > 0)
    p.a[on, :3] = (p.a[on, :3] * (1 - amount) + rgb(colour) * amount).round()


def framed(p):
    """One pixel of room on every side, then the dark line around the shape."""
    o = Px(p.w + 2, p.h + 2)
    o.paste(p, 1, 1)
    return o.outline(INK)


def tube(p, points, r, ramp):
    """A strap along a curve: dark side, middle, light side."""
    pts = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    yy, xx = np.mgrid[0:p.h, 0:p.w]
    d = np.full((p.h, p.w), 99.); side = np.zeros((p.h, p.w))
    for i, (x, y) in enumerate(pts):
        q = np.hypot(xx - x, yy - y); near = q < d
        d[near] = q[near]; side[near] = (xx - x)[near]
    m = d <= r
    p.fill(m, ramp[1]); p.fill(m & (side > r * .35), ramp[0]); p.fill(m & (side < -r * .35), ramp[2])
    return m


def curve(a, b, c, d, n=24):
    return [tuple((1 - t) ** 3 * np.array(a) + 3 * (1 - t) ** 2 * t * np.array(b) + 3 * (1 - t) * t * t * np.array(c) + t ** 3 * np.array(d)) for t in np.linspace(0, 1, n)]


def mpoly(w, h, pts):
    im = Image.new("1", (w, h)); ImageDraw.Draw(im).polygon([tuple(q) for q in pts], fill=1); return np.array(im)


def tilt(p, per):
    """Lets the right side hang lower, one pixel every per columns."""
    o = Px(p.w, p.h + (p.w - 1) // per)
    for x in range(p.w): k = x // per; o.a[k:k + p.h, x] = p.a[:, x]
    return o


def grid(w, h): return np.mgrid[0:h, 0:w]


# ---------------------------------------------------------------- what is in the backpack
BRASS, BRASS2 = "#ffd25a", "#b97f24"


def laptop():
    """An open, plain silver laptop with some code on it."""
    w, h = 48, 38; p = Px(w, h); y, x = grid(w, h)
    p.fill(rounded(h, w, 4, 0, 40, 28, 2), "#c9d1e0"); p.rect(6, 0, 36, 1, "#f2f6fc"); p.fill(rounded(h, w, 5, 1, 38, 26, 1), "#1b1b27"); p.rect(7, 3, 34, 22, "#1d2547"); p.rect(7, 3, 34, 2, "#2b3563")
    for k, c in ((8, "#e2483d"), (10, "#ffd25a"), (12, "#4fb75f")): p.dot(k, 3, c)
    T, Y, P, W, D = "#7ee0c0", "#ffd25a", "#f49aa8", "#dfe3f0", "#6b78b0"                                                           # lines of code
    for k, row in enumerate(((1, (P, 6), (W, 9)), (3, (T, 8), (D, 4), (Y, 5)), (3, (W, 5), (T, 7)), (5, (P, 4), (Y, 10)), (5, (D, 13),), (3, (W, 3), (T, 5), (P, 4)), (1, (P, 2),), (1, (D, 8), (W, 6)))):
        a = 9 + row[0]
        for c, n in row[1:]: p.rect(a, 7 + k * 2, n, 1, c); a += n + 1
    p.rect(12, 21, 2, 1, "#ffffff"); p.poly([(41, 3), (41, 14), (34, 3)], "#26305a")
    p.rect(5, 27, 38, 2, "#6e7699")                                                                                                 # hinge
    deck = mpoly(w, h, [(5, 28), (42, 28), (47, 35), (0, 35)]); p.fill(deck, "#c3cddf"); p.fill(deck & (y == 28), "#8a95b2")
    for k in range(3):
        for a in range(8 - k, 40 + k, 3): p.rect(a, 29 + k * 2 - (k == 2), 2, 1, "#34364e")
    p.rect(19, 34, 10, 1, "#e6ebf5"); p.rect(0, 35, 48, 2, "#a9b4cb"); p.rect(0, 35, 48, 1, "#eef2f9"); p.rect(20, 35, 8, 1, "#8a95b2"); p.rect(1, 37, 46, 1, "#7b86a4")
    return framed(p)


def tablet():
    """A tablet with a paused episode: an evening sky, power lines, a play button."""
    w, h = 50, 37; p = Px(w, h); y, x = grid(w, h); p.fill(rounded(h, w, 0, 0, w, h, 4), "#c9d1e0"); p.fill(rounded(h, w, 1, 1, w - 2, h - 2, 3), "#1b1b27"); s = (x >= 4) & (x <= 45) & (y >= 4) & (y <= 32)
    q = Px(w, h); q.fill(s, dither(np.clip((y - 4) / 23, 0, 1), ["#3a4796", "#6a5bb4", "#b06ab0", "#ee8596", "#ffb27e", "#ffdc9a"], 1.5))
    for a, b in ((8, 6), (15, 5), (24, 6), (12, 9)): q.dot(a, b, "#dfe4ff")
    c = np.zeros((h, w), bool)                                                                                                      # one big summer cloud
    for a, b, r in ((37, 11, 5.2), (32, 14, 4.6), (42, 14, 5), (36, 17, 6), (28, 18, 4), (44, 19, 5), (33, 21, 5), (24, 21, 3), (40, 22, 6)): c |= ((x - a) / r) ** 2 + ((y - b) / (r * .92)) ** 2 <= 1
    c &= y <= 24; e = np.pad(c, 1); lit = c & ~(e[:-2, 1:-1] & e[1:-1, :-2]); q.fill(c, "#ffd9cf"); q.fill(c & (noise2(h, w, 4, 3, 9) > .56), "#fff4ea"); q.fill(c & (y >= 18) & (noise2(h, w, 5, 3, 4) > .42), "#f2a3b4"); q.fill(c & (y >= 22), "#d987ae"); q.fill(lit, "#ffffff")
    q.ellipse(15, 24, 3.6, 3.6, "#fff6c8"); q.fill(s & (((x - 15) / 6.) ** 2 + ((y - 24) / 5.) ** 2 <= 1) & (((x - 15) / 3.6) ** 2 + ((y - 24) / 3.6) ** 2 > 1) & ((x + y) % 2 == 0), "#ffe9b0")   # low sun
    D = "#2a1f4a"; q.poly([(4, 33), (4, 28), (10, 26), (16, 28), (20, 28), (20, 27), (27, 27), (27, 29), (34, 26), (41, 29), (46, 28), (46, 33)], D); q.rect(22, 29, 2, 1, "#ffd25a"); q.rect(9, 29, 2, 1, "#ffd25a")   # roofs
    q.rect(8, 8, 1, 24, D); q.rect(5, 10, 7, 1, D); q.rect(6, 13, 5, 1, D)                                                                # a pole and its wires
    for y0, y1, dip in ((9, 5, 4), (12, 8, 4)):
        for a in range(9, 46): t = (a - 9) / 37; q.dot(a, round(y0 + (y1 - y0) * t + dip * 4 * t * (1 - t)), "#4a3568")
    q.a[~s] = 0; m = (((x - 21) / 6.6) ** 2 + ((y - 16) / 6.6) ** 2 <= 1); q.fill(m, "#2b2440"); ring = m & ~(((x - 21) / 5.6) ** 2 + ((y - 16) / 5.6) ** 2 <= 1); q.fill(ring, "#ffffff")
    for k in range(4): q.rect(19 + k, 13 + k, 1, 7 - 2 * k, "#ffffff"); q.rect(20 + k, 13 + k, 1, 7 - 2 * k, "#ffffff")
    p.paste(q, 0, 0); p.rect(4, 31, 42, 2, "#8a8fb0"); p.rect(4, 31, 24, 2, "#e2483d"); p.rect(27, 30, 2, 4, "#ffffff")                      # how far it is
    return framed(shear(p, -12))


def reader():
    """An e-reader in its cover, open at a page with two swords."""
    w, h = 29, 40; p = Px(w, h); p.fill(rounded(h, w, 0, 1, 27, 39, 2), "#8a2b45"); p.rect(0, 4, 1, 32, "#b24d68")
    p.fill(rounded(h, w, 3, 0, 26, 38, 3), "#2f3042"); p.rect(6, 0, 20, 1, "#5b6484"); p.rect(28, 4, 1, 30, "#1b1b27")
    p.rect(6, 4, 20, 28, "#efece2"); p.rect(6, 4, 20, 1, "#fbf9f2"); p.rect(24, 5, 2, 27, "#dedacd")
    g, G = "#8e8b82", "#4c4a52"
    p.rect(11, 6, 10, 1, G); p.rect(8, 9, 16, 14, "#dedacd")
    for i in range(11):                                        # two crossed swords
        for f in (1, -1):
            x0 = 16 + f * (6 - i) - (f < 0); p.dot(x0, 9 + i, G); p.dot(x0 - f, 9 + i, "#a9a59a") if i < 8 else None
    for a, b in ((10, 16), (11, 17), (12, 18), (13, 19), (21, 16), (20, 17), (19, 18), (18, 19), (10, 21), (21, 21), (9, 21), (22, 21)): p.dot(a, b, G)
    for k, n in ((25, 16), (27, 14), (29, 16)): p.rect(8, k, n, 1, g)
    p.rect(8, 31, 6, 1, "#c9c5b8"); p.rect(13, 35, 6, 1, "#5b6484")
    return framed(shear(p, 10))


def pad():
    """A game controller."""
    w, h = 42, 28; p = Px(w, h); y, x = grid(w, h)
    body = rounded(h, w, 3, 3, 36, 15, 6) | (((x - 8.5) / 8.4) ** 2 + ((y - 15.5) / 11.5) ** 2 <= 1) | (((x - 32.5) / 8.4) ** 2 + ((y - 15.5) / 11.5) ** 2 <= 1)
    body &= ~((((x - 20.5) / 9.5) ** 2 + ((y - 25) / 7.) ** 2 <= 1))
    p.rect(5, 1, 9, 4, "#5b6484"); p.rect(5, 1, 9, 1, "#8a95b2"); p.rect(27, 1, 9, 4, "#5b6484"); p.rect(27, 1, 9, 1, "#8a95b2")
    p.fill(body, dither(np.clip(1.02 - (x * .4 + y) / 34, 0, 1), ["#23243a", "#34364e", "#474a66"], 2.0)); p.fill(body & (y <= 4) & (x > 7) & (x < 34), "#6b6f92")
    p.rect(16, 4, 10, 3, "#8fd3ea"); p.rect(16, 4, 10, 1, "#d6f2fb")
    p.rect(8, 7, 3, 9, "#c9d1e0"); p.rect(5, 10, 9, 3, "#c9d1e0"); p.rect(8, 10, 3, 3, "#a9b4cb")
    for a, b, c, d in ((32, 7, "#ffd25a", "#fff0b3"), (36, 10, "#e2483d", "#ff9a8c"), (32, 13, "#4fb75f", "#a8e6a0"), (28, 10, "#3d8bd4", "#a5d2f7")): p.rect(a - 1, b, 3, 3, c); p.dot(a - 1, b, d)
    for a in (15, 27): p.ellipse(a - .5, 16.5, 4, 4, "#1b1b27"); p.ellipse(a - .5, 16, 2.9, 2.9, "#5b6484"); p.ellipse(a - 1, 15.4, 1.5, 1.5, "#8a95b2")
    p.dot(18, 9, "#8a95b2"); p.dot(19, 9, "#8a95b2"); p.dot(23, 9, "#8a95b2"); p.dot(24, 9, "#8a95b2")
    return framed(p)


def phone():
    """A phone with a photo and a heart on it."""
    w, h = 17, 28; p = Px(w, h); p.fill(rounded(h, w, 0, 0, w, h, 3), "#2b2c3a"); p.rect(3, 0, 11, 1, "#5b6484"); y, x = grid(w, h); s = rounded(h, w, 1.5, 1.5, 14, 25, 2)
    p.fill(s, dither(np.clip((y - 1) / 20, 0, 1), ["#3a6fc0", "#5b9be0", "#9fd0f5", "#ffd9a0"], 1.7)); p.rect(6, 2, 5, 1, "#2b2c3a")
    p.fill(rounded(h, w, 3, 5, 11, 9, 1), "#ffffff"); p.rect(4, 6, 9, 6, "#8fd3ea"); p.poly([(4, 11), (7, 8), (9, 10), (10, 9), (12, 11)], "#3f8f6a"); p.dot(11, 7, "#ffd25a"); p.rows(4, 16, [".#.#.", "#####", "#####", ".###.", "..#.."], {"#": "#e2483d"}); p.rect(11, 17, 2, 3, "#ffffff")
    return framed(p)


def buds():
    """White earbuds popping out of their open case."""
    w, h = 29, 25; p = Px(w, h); y, x = grid(w, h)
    p.fill(rounded(h, w, 3, 3, 23, 14, 5), "#eef2f9"); p.fill(rounded(h, w, 5, 5, 19, 12, 3), "#6a7596"); p.fill(rounded(h, w, 5, 5, 19, 12, 3) & (y <= 6), "#515b7c")                  # the lid, open
    B = ["..KKKK..", ".KWWWWK.", "KTTWWWWK", "KTtWWWwK", ".KKWWwK.", "..KWwK..", "..KWwK..", "..KWwK..", "..KWwK..", "..KWwK..", "..KWwK.."]; C = dict(K=INK, W="#ffffff", w="#c9d1e0", T="#5b6484", t="#8a95b2")
    p.rows(5, 1, B, C); p.rows(16, 1, B, C, flip=True)
    b = rounded(h, w, 1, 12, 27, 13, 6); p.fill(b, dither(np.clip(1.08 - x / 48 - (y - 12) / 30, 0, 1), ["#a9b4cb", "#d3daea", "#f4f6fc", "#ffffff"], 2.0)); p.fill(b & (y == 12), "#8a95b2"); p.fill(b & (y == 13), "#ffffff"); p.rect(14, 17, 1, 1, "#4fb75f"); p.fill(b & (y >= 24), "#a9b4cb")
    return framed(p)


def boot(flip=True):
    """A hiking boot with red laces and a little mud."""
    w, h = 34, 30; y, x = grid(w, h); M = lambda pts: (mpoly(w, h, pts)[:, ::-1] if flip else mpoly(w, h, pts)); X = (w - 1 - x) if flip else x
    p = Px(w, h); up = M([(4, 3), (15, 3), (17, 10), (22, 14), (29, 17), (32, 21), (32, 24), (3, 24), (3, 15), (4, 9)])
    p.fill(M([(13, 0), (19, 1), (20, 6), (16, 8), (13, 5)]), "#8b94b0")                                                              # tongue
    p.fill(up, dither(np.clip(.84 - x / 60 - (y - 3) / 44, 0, 1), ["#4d5674", "#6a7596", "#8792b4", "#a9b4d0"], 2.0))
    p.fill(M([(3, 2), (15, 2), (16, 6), (3, 6)]), "#c2cbe0"); p.fill(M([(3, 5), (15, 5), (16, 6), (3, 6)]), "#7c87a8")                 # padded collar
    p.fill(up & (X >= 24) & (y >= 16), "#2f3042"); p.fill(up & (X >= 24) & (y == 17), "#5b6484"); p.fill(up & (X <= 8) & (y >= 14), "#3a4156"); p.fill(up & (X == 9) & (y >= 14), "#2f3042")
    p.fill(up & (y == 23), "#c98f2e")
    d = lambda a, b, c: p.dot(w - 1 - a if flip else a, b, c)
    for a0, b0, a1, b1 in ((13, 7, 17, 8), (14, 10, 18, 11), (16, 13, 21, 13), (18, 15, 23, 16)):
        n = a1 - a0
        for i in range(n + 1): d(a0 + i, round(b0 + (b1 - b0) * i / n), "#ff6a52" if i % 4 else "#e2483d")
        d(a0 - 1, b0, BRASS)
    for a, b in ((17, 5), (18, 4), (19, 5), (20, 6), (15, 6), (21, 7), (16, 4)): d(a, b, "#e2483d")                                   # the bow
    sole = (X >= 2) & (X <= 33) & (y >= 24) & (y <= 26); p.fill(sole, "#23243a"); p.fill((X >= 2) & (X <= 33) & (y == 24), "#c9d1e0"); p.fill((X >= 3) & (X <= 32) & (y == 27) & ((X // 3) % 2 == 0), "#23243a")
    for a, b in ((8, 26), (9, 26), (14, 25), (20, 26), (21, 26), (27, 25), (28, 26), (5, 25), (30, 22), (26, 21)): d(a, b, "#9a6a3a")   # mud
    return p


def boots():
    """Both of them, the far one in the shade."""
    b = framed(boot()); o = Px(b.w + 8, b.h + 3); o.paste(b, 8, 0); blend(o, np.ones((o.h, o.w), bool), INK, .16); o.paste(b, 0, 3); return o


def shoe():
    """A running shoe."""
    w, h = 31, 18; y, x = grid(w, h); M = lambda pts: mpoly(w, h, pts); p = Px(w, h)
    p.fill(M([(10, 0), (15, 2), (14, 6), (9, 4)]), "#ffd25a")                                                                       # tongue
    up = M([(2, 5), (4, 2), (9, 3), (13, 6), (20, 9), (27, 11), (29, 13), (2, 14)]); p.fill(up, dither(np.clip(1.0 - (y - 2) / 15 - x / 120, 0, 1), ["#2a5c9e", "#3d8bd4", "#6bb3ee"], 2.0))
    p.fill(M([(4, 3), (9, 3), (10, 5), (5, 5)]), "#1f3f7a"); p.rect(2, 4, 2, 5, "#ffd25a"); p.fill(up & (x >= 23), "#6bb3ee"); p.fill(up & (x >= 23) & ((x + y) % 2 == 0), "#8cc8f6")
    for a, b in ((8, 13), (9, 12), (10, 11), (11, 10), (12, 9), (13, 8), (9, 13), (10, 12), (11, 11), (12, 10), (13, 9), (13, 13), (14, 12), (15, 11), (16, 10), (14, 13), (15, 12), (16, 11)): p.dot(a, b, "#ffffff")   # two stripes
    for a, b in ((14, 6), (16, 7), (18, 8), (20, 9)): p.dot(a, b, "#ffffff"); p.dot(a + 1, b, "#ffffff")                                    # laces
    p.poly([(1, 13), (29, 12), (30, 14), (29, 16), (4, 17), (1, 16)], "#ffffff"); p.fill((y >= 16) & (p.a[..., 3] > 0), "#c2c8dc"); p.rect(3, 17, 8, 1, "#e2483d"); p.rect(14, 16, 14, 1, "#e2483d")
    return p


def shoes():
    """The running shoes hang from the strap by their laces."""
    s = framed(tilt(shoe(), 7)); o = Px(s.w + 9, s.h * 2 + 6)
    def lace(x0, y0, x1, y1, c, t):
        for y in range(y0, y1 + 1):
            x = round(x0 + (x1 - x0) * (y - y0) / (y1 - y0)); o.rect(x - t, y, 2 * t + 1, 1, c)
    q = Px(o.w, o.h); q.paste(s, 0, 8); blend(q, np.ones((q.h, q.w), bool), INK, .10); o.paste(q, 0, 0); o.paste(s, 8, 22)
    for t, c in ((1, INK), (0, "#ffffff")): lace(13, 2, 13, 13, c, t); lace(14, 2, 21, 26, c, t)
    o.rect(9, 0, 9, 5, INK); o.rect(10, 1, 3, 3, "#ffffff"); o.rect(14, 1, 3, 3, "#ffffff"); o.rect(13, 2, 1, 1, "#c2c8dc"); return o


def carabiner(sleeve):
    """The large kind that goes on a steel cable: wide at the bottom, a sleeve to squeeze on the outer side. sleeve: dark, middle, light."""
    w, h = 17, 25
    p = Px(w, h)
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    def egg(inset):
        t = np.clip((Y - inset) / (h - 1 - 2 * inset), 0, 1)
        ends = np.where(t < .22, ((.22 - t) / .22) ** 2, np.where(t > .68, ((t - .68) / .33) ** 2, 0))
        return (np.abs(X - 8) <= np.minimum(7.4 - inset, 4.6 + 3.4 * np.clip((t - .05) / .55, 0, 1) ** .8 - inset) * np.sqrt(np.clip(1 - ends, 0, 1))) & (Y >= inset) & (Y <= h - 1 - inset)
    m = egg(0) & ~egg(3)
    glow = (8 - X) / 8 + (12 - Y) / 20
    p.fill(m, "#c3cbdd"); p.fill(m & (glow > .62), "#ffffff"); p.fill(m & (glow < -.62), "#8f97b0")
    s = m & (X >= 10) & (Y >= 5) & (Y <= 16)
    p.fill(s, sleeve[1]); p.fill(s & (Y <= 6), sleeve[2]); p.fill(s & np.isin(Y, (9, 12, 16)), sleeve[0])
    return framed(p)


def ferrata():
    """The via ferrata set: two arms that stretch, each with a carabiner for the steel cable."""
    w, h = 44, 59
    p = Px(w, h)
    Y, X = np.mgrid[0:h, 0:w]
    arm, orange, red = ["#1c8f98", "#35b8c0", "#8fe3e4"], ["#c9662a", "#f28a3c", "#ffb770"], ["#a92f3f", "#e2483d", "#ff8a6b"]
    part = lambda q: p.paste(q.outline(INK), 0, 0)
    q = Px(w, h); m = rounded(h, w, 19, 1, 7, 12, 3) & ~rounded(h, w, 21, 3, 3, 8, 1); q.fill(m, orange[1]); q.fill(m & (X == 25), orange[0]); q.fill(m & (X == 19), orange[2]); part(q)      # the loop it hangs by
    for pts in (curve((18, 18), (19, 28), (9, 23), (9, 36)), curve((26, 18), (25, 27), (35, 21), (35, 34))):                   # the arms
        q = Px(w, h); m = tube(q, pts, 2.3, arm); q.fill(m & (Y % 3 == 0), arm[0]); part(q)
    q = Px(w, h); m = rounded(h, w, 14, 8, 17, 14, 3); q.fill(m, red[1]); q.fill(m & (X <= 15), red[2]); q.fill(m & (X >= 29), red[0])     # the little bag that catches a fall
    q.rect(16, 10, 13, 1, "#ffd25a"); q.rect(16, 11, 13, 1, red[0]); q.rect(27, 11, 2, 2, "#ffd25a"); q.rect(17, 14, 11, 5, "#fff6e2"); q.rect(18, 15, 5, 1, INK); q.rect(18, 17, 8, 1, "#a9b0ca"); part(q)
    c = carabiner(orange)
    mirrored = Px(c.w, c.h); mirrored.a = c.a[:, ::-1].copy()
    p.paste(mirrored, 0, 32); p.paste(c, 25, 30)
    for x, y in ((6, 31), (32, 29)):                                                                                       # where arm and carabiner meet
        q = Px(w, h); q.rect(x, y, 7, 5, "#3a3f58"); q.rect(x, y, 7, 1, "#6a7199"); part(q)
    return p


def ski(tone, dark, light):
    """One ski seen from above: wide tip, narrow waist, the binding in the middle."""
    w, h = 9, 104
    p = Px(w, h); Y, X = np.mgrid[0:h, 0:w]
    t = Y / (h - 1)
    half_ = 2.5 + 1.1 * np.abs(2 * t - 1.02) ** 1.8
    half_ = np.where(Y < 9, half_ * np.sqrt(np.clip(1 - ((9 - Y) / 9.5) ** 2, 0, 1)), half_)
    m = np.abs(X - 4) <= half_
    p.fill(m, tone); p.fill(m & (X <= 2), light); p.fill(m & (X >= 6), dark)
    p.fill(m & (np.abs(Y - 26 - (X - 4)) < 5), "#fff6e2"); p.fill(m & (np.abs(Y - 20 - (X - 4)) < 1), "#fff6e2"); p.fill(m & (np.abs(Y - 84 + (X - 4)) < 3), "#fff6e2")
    p.fill(m & (Y >= h - 3), "#c9d0e0")
    p = framed(p)
    b = Px(11, 30); b.rect(2, 1, 7, 7, "#3a3f58"); b.rect(2, 1, 7, 1, "#6a7199"); b.rect(4, 4, 3, 3, "#ffd25a"); b.rect(3, 9, 5, 9, "#8f97b0"); b.rect(3, 9, 1, 9, "#c9d0e0"); b.rect(2, 19, 7, 9, "#3a3f58"); b.rect(2, 19, 7, 1, "#6a7199"); b.rect(4, 22, 3, 5, "#e2483d")
    return p.paste(b.outline(INK), 0, 40)


def skis():
    """Leaning on the frame of the door, together with the poles."""
    a, b = shear(ski("#3d8bd4", "#2a5c9e", "#74b3e8"), -15), shear(ski("#e2483d", "#a92f3f", "#ff8a6b"), -15)
    o, pole = Px(34, a.h + 6), Px(9, 92)
    pole.rect(4, 8, 1, 80, "#c9d0e0"); pole.rect(3, 0, 3, 10, "#3a3f58"); pole.rect(3, 0, 1, 10, "#6a7199"); pole.rect(3, 3, 3, 1, "#ffd25a"); pole.rect(2, 80, 5, 2, "#ffd25a"); pole.rect(4, 82, 1, 8, "#8f97b0")
    pole = shear(framed(pole), -13)
    o.paste(pole, 16, 10); o.paste(pole, 11, 16)
    o.paste(b, 7, 0); o.paste(a, 0, 4)
    return o


# ---------------------------------------------------------------- the backpack itself, brown leather
LEATHER = ["#5a2f1f", "#7d4427", "#a05a34", "#bd7446", "#d69258"]
SEAM, THREAD = "#4a2518", "#eec48c"
W, H, CX, TOP, BOTTOM = 130, 164, 65, 70, 156
yy, xx = np.mgrid[0:H, 0:W]


def half(y):
    t = np.clip((y - TOP) / (BOTTOM - TOP), 0, 1); r = 13; d = np.clip(y - (BOTTOM - r), 0, r)
    return 36 + 6 * np.sin(np.pi * np.clip(t * 1.02, 0, 1) ** .85) - (r - np.sqrt(np.maximum(r * r - d * d, 0)))


def rim(x): return TOP + 6.5 * np.sqrt(np.clip(1 - ((x - CX) / 36.5) ** 2, 0, 1))


def behind():
    """What stands behind the things: the open lid, the dark inside, the shoulder straps."""
    p = Px(W, H)
    s = Px(W, H)
    tube(s, curve((34, 76), (10, 84), (8, 128), (30, 148)), 3.4, ["#5a2f1f", "#8d5433", "#bd7446"]); tube(s, curve((96, 76), (120, 84), (122, 128), (100, 148)), 3.4, ["#5a2f1f", "#7d4427", "#a05a34"])
    s.outline(INK); p.paste(s, 0, 0)
    l = Px(W, H); lid = rounded(H, W, 30, 42, 70, 36, 11); l.fill(lid, "#a05a34"); l.fill(lid & (yy < 45), "#d69258"); l.fill(lid & (xx > 94), "#7d4427")
    inner = rounded(H, W, 33, 45, 64, 36, 8); l.fill(inner, "#33477f"); l.fill(inner & ((xx + yy) % 8 == 0) & ((xx - yy) % 8 == 0), "#8fa6dc"); l.fill(inner & (yy < 47), "#22315e"); l.outline(INK); p.paste(l, 0, 0)
    p.fill((((xx - CX) / 36.5) ** 2 + ((yy - TOP) / 6.5) ** 2 <= 1), "#2a1622"); p.fill((((xx - CX) / 36.5) ** 2 + ((yy - TOP) / 6.5) ** 2 <= 1) & (yy < TOP - 3), "#4a2518")
    return p


def front(name="RAJMI"):
    """The front of the bag; the things stand behind its edge."""
    p = Px(W, H); hw = half(yy); u = (xx - CX) / np.maximum(hw, 1); v = (yy - TOP) / (BOTTOM - TOP)
    body = (np.abs(xx - CX) <= hw) & (yy <= BOTTOM) & (yy >= rim(xx))
    light = -.5 * u + .86 * np.sqrt(np.clip(1 - u * u, 0, 1)); grain = noise2(H, W, 5, 3, 7) - .5
    p.fill(body, dither(np.clip(.16 + .70 * light - .20 * v + .12 * grain, 0, 1), LEATHER, 1.9))
    edge = body & (yy < rim(xx) + 4); p.fill(edge, "#bd7446"); p.fill(edge & (yy < rim(xx) + 1), "#e3a56c"); p.fill(edge & (yy >= rim(xx) + 3), SEAM); p.fill(edge & (xx > 88) & (yy >= rim(xx) + 1), "#8d5433")
    for side in (-1, 1):                                       # side seams
        for y in range(80, 146):
            x = round(CX + side * (half(np.array(y)) - 7)); p.dot(x, y, SEAM if side > 0 else "#7d4427")
            if y % 3: p.dot(x - side * 2, y, "#c98f5c" if side < 0 else "#a8683e")
    for x in (43, 82):                                         # two open belts with brass buckles
        p.rect(x, 76, 6, 24, "#8d5433"); p.rect(x, 76, 1, 24, "#c98050"); p.rect(x + 5, 76, 1, 24, "#5a2f1f"); p.poly([(x, 100), (x + 5, 100), (x + 3, 104), (x + 2, 104)], "#8d5433")
        for y in (81, 85): p.dot(x + 2, y, SEAM); p.dot(x + 3, y, SEAM)
        p.rect(x - 2, 89, 10, 7, SEAM); p.rect(x - 1, 90, 8, 5, BRASS); p.rect(x + 1, 91, 4, 3, "#7d4427"); p.rect(x - 1, 94, 8, 1, BRASS2); p.rect(x + 2, 91, 1, 4, "#fff0b3")
    k = Px(W, H); top = 112 + 2 * np.sqrt(np.clip(1 - ((xx - CX) / 27.) ** 2, 0, 1)); pk = rounded(H, W, 38, 106, 54, 45, 7) & (yy >= top) & (yy >= 113); pu = (xx - CX) / 27.   # the pocket
    k.fill(pk, dither(np.clip(.86 - .34 * pu - .22 * pu * pu - .012 * (yy - 112) + .10 * grain, 0, 1), LEATHER, 1.9))
    k.fill(pk & (yy < top + 3), "#d69258"); k.fill(pk & (yy < top + 1), "#f0b77e"); k.fill(pk & (yy >= top + 3) & (yy < top + 4), SEAM)
    inner = rounded(H, W, 41, 104, 48, 44, 5) & ~rounded(H, W, 42, 104, 46, 43, 5) & (yy >= 119); k.fill(inner & ((xx + yy) % 3 > 0), THREAD); k.outline(SEAM); p.paste(k, 0, 0)
    blend(p, body & (yy > 152), "#4a2518", .45)
    lx, ly, lw, lh = 49, 124, 33, 15                           # the name label
    p.rect(lx - 1, ly - 1, lw + 2, lh + 2, SEAM); p.rect(lx, ly, lw, lh, "#fff6e2"); p.rect(lx, ly + lh - 1, lw, 1, "#ddcfae"); p.rect(lx + 1, ly + 1, lw - 2, 1, "#e2483d"); p.rect(lx + 1, ly + lh - 3, lw - 2, 1, "#e2483d")
    F = dict(R=["##.", "#.#", "##.", "#.#", "#.#"], A=[".#.", "#.#", "###", "#.#", "#.#"], J=["..#", "..#", "..#", "#.#", ".#."], M=["#...#", "##.##", "#.#.#", "#...#", "#...#"], I=["#", "#", "#", "#", "#"])
    x = lx + (lw - sum(len(F[c][0]) + 1 for c in name) + 1) // 2
    for c in name: p.rows(x, ly + 5, F[c], {"#": INK}); x += len(F[c][0]) + 1
    p.outline(INK)
    return p


def pocket_edge():
    """The pocket's own front, so that the phone can stand in it."""
    f, p = front(), Px(W, H); top = 112 + 2 * np.sqrt(np.clip(1 - ((xx - CX) / 27.) ** 2, 0, 1)); m = (yy >= np.maximum(top, 113) - 1) & (xx >= 37) & (xx <= 92) & (yy <= 152); p.a[m] = f.a[m]; return p


def closed():
    """The backpack before it opens: the lid lies over the front."""
    f, p, s = front(), Px(W, H), Px(W, H)
    tube(s, curve((34, 76), (10, 84), (8, 128), (30, 148)), 3.4, ["#5a2f1f", "#8d5433", "#bd7446"]); tube(s, curve((96, 76), (120, 84), (122, 128), (100, 148)), 3.4, ["#5a2f1f", "#7d4427", "#a05a34"]); s.outline(INK); p.paste(s, 0, 0)
    k = Px(W, H); tube(k, curve((54, 66), (54, 52), (76, 52), (76, 66)), 2.4, ["#5a2f1f", "#8d5433", "#bd7446"]); k.outline(INK); p.paste(k, 0, 0); p.paste(f, 0, 0)
    l = Px(W, H); u = (xx - CX) / 40.; low = 101 + 5 * np.sqrt(np.clip(1 - u * u, 0, 1)); m = rounded(H, W, 26, 60, 78, 60, 12) & (yy <= low); lt = -.5 * u + .86 * np.sqrt(np.clip(1 - u * u, 0, 1)); l.fill(m, dither(np.clip(.30 + .66 * lt - .006 * (yy - 60) + .12 * (noise2(H, W, 5, 3, 7) - .5), 0, 1), LEATHER, 1.9))
    l.fill(m & (yy <= 61), "#e3a56c"); l.fill(m & (yy > low - 1.2), "#5a2f1f"); st = m & (yy > low - 5.2) & (yy <= low - 4.2) & ((xx % 3) > 0) & (np.abs(u) < .88); l.fill(st, THREAD); l.outline(INK); p.paste(l, 0, 0)
    blend(p, (yy > low + 1) & (yy < low + 4) & (np.abs(xx - CX) < 38) & (yy > 100), "#3a1f12", .45)
    for x in (43, 82):
        p.rect(x, 62, 6, 40, "#7d4427"); p.rect(x, 62, 1, 40, "#c98050"); p.rect(x + 5, 62, 1, 40, "#4a2518"); p.poly([(x, 102), (x + 5, 102), (x + 3, 108), (x + 2, 108)], "#7d4427")
        for y in (70, 76, 82): p.dot(x + 2, y, SEAM); p.dot(x + 3, y, SEAM)
        p.rect(x - 2, 89, 10, 9, SEAM); p.rect(x - 1, 90, 8, 7, BRASS); p.rect(x + 1, 91, 4, 5, "#7d4427"); p.rect(x - 1, 96, 8, 1, BRASS2); p.rect(x + 2, 91, 1, 6, "#fff0b3")
    p.paste(phone(), 56, 99)
    p.paste(pocket_edge(), 0, 0)
    return p


# ---------------------------------------------------------------- Cody, black and tan, a dachshund (more or less)
COAT, DARK, SHEEN, GLOSS = "#22212f", "#14131e", "#3d4160", "#6a719a"
TAN, TAN2, TAN3 = "#cf7f33", "#eaa659", "#9a5721"
CW, CH, G = 78, 46, 43  # G: the ground


def head(p, x, y, awake):
    """Looking to the right. (x, y): middle of the skull."""
    Y, X = np.mgrid[0:p.h, 0:p.w]; q = Px(p.w, p.h); P = lambda pts: mpoly(p.w, p.h, [(x + a, y + b) for a, b in pts])
    skull = ((X - x) / 9.2) ** 2 + ((Y - y) / 8.2) ** 2 <= 1; muzzle = P([(2, -5), (10, -2), (17, 0), (20, 2), (20, 6), (17, 9), (8, 10), (0, 9)])
    q.fill(skull | muzzle, COAT); q.fill(skull & (Y <= y - 5) & (X >= x - 5), SHEEN); q.fill(skull & (Y <= y - 7) & (X >= x - 2) & (X <= x + 4), GLOSS); q.fill(muzzle & (X >= x + 8) & (X <= x + 16) & (Y <= y - 1 + (X - x - 8) * .28), SHEEN)
    low = muzzle & (Y >= y + 3 + (X - x) * .05) & (X >= x + 3) & (X <= x + 16); q.fill(low, TAN); q.fill(low & (Y <= y + 4) & (X <= x + 12), TAN2); q.fill(low & (Y >= y + 9), TAN3)
    for i in range(9): q.dot(x + 10 + i, y + 7 - (i > 5), DARK)                                                                    # mouth
    q.dot(x + 9, y + 6, DARK); q.ellipse(x + 19, y + 2.5, 2.4, 2.3, DARK); q.rect(x + 18, y + 1, 2, 1, GLOSS)                         # nose
    q.rect(x + 3, y - 5, 3, 2, TAN2); q.dot(x + 5, y - 4, TAN)                                                                    # eyebrow dot
    if awake: q.rect(x + 3, y - 2, 5, 4, DARK); q.rect(x + 4, y - 2, 3, 4, "#8a5426"); q.rect(x + 5, y - 1, 2, 2, DARK); q.dot(x + 4, y - 2, "#ffffff"); q.dot(x + 5, y - 2, "#ffffff"); q.dot(x + 3, y + 1, GLOSS)
    else:
        for a, b in ((2, 0), (3, 1), (4, 2), (5, 2), (6, 1), (7, 0)): q.dot(x + a, y + b, GLOSS)
    if awake: q.rect(x + 12, y + 8, 4, 5, "#f28a94"); q.rect(x + 13, y + 9, 1, 3, "#d9606c"); q.rect(x + 13, y + 13, 2, 1, "#f28a94")   # tongue
    ear = P([(-8, -6), (-2, -7), (1, -2), (1, 6), (-1, 11), (-4, 13), (-8, 12), (-11, 6), (-11, -1)])
    e = np.pad(ear, 1); rim_ = (e[:-2, 1:-1] | e[2:, 1:-1] | e[1:-1, :-2] | e[1:-1, 2:]) & ~ear & (q.a[..., 3] > 0); q.fill(rim_, DARK)
    ear &= Y <= G; rim_ &= Y <= G; q.fill(ear, "#2f3047"); q.fill(ear & (X <= x - 8), SHEEN); q.fill(ear & (X <= x - 6) & (Y <= y - 3), GLOSS); q.fill(ear & (Y >= y + 10), COAT)
    p.paste(q, 0, 0)


def cody(awake=False):
    """Lying on the lawn, asleep or looking up."""
    w, h, g = CW, CH, G; p = Px(w, h); Y, X = np.mgrid[0:h, 0:w]
    tube(p, curve((9, g - 13), (3, g - 15), (0, g - 23), (4, g - 29)) if awake else curve((9, g - 8), (3, g - 9), (0, g - 4), (7, g - 1)), 1.8, [DARK, COAT, SHEEN])
    p.ellipse(62, g - 2, 5, 2.2, TAN3); p.rect(54, g - 6, 7, 5, DARK)                                                               # the far paw
    body = rounded(h, w, 7, g - 18, 45, 19, 8) | (((X - 16) / 10.5) ** 2 + ((Y - g + 9) / 9.4) ** 2 <= 1) | (((X - 45) / 10) ** 2 + ((Y - g + 9) / 9.8) ** 2 <= 1); body &= Y <= g
    if awake: body |= mpoly(w, h, [(38, g - 16), (43, g - 27), (56, g - 24), (57, g - 8), (46, g - 2)])
    p.fill(body, COAT); top = np.argmax(body, axis=0)[None, :]
    p.fill(body & (Y <= top + 3) & (X > 9) & (X < 42), SHEEN); p.fill(body & (Y >= top + 1) & (Y <= top + 2) & (X > 17) & (X < 36), GLOSS); p.fill(body & (Y >= g - 6) & (X > 25) & (X < 43) & (Y >= g - 4 - (np.sin((X - 25) / 5.8) * 3)), "#3a2f38"); p.fill(body & (Y >= g - 1), DARK)
    for a in np.linspace(-1.9, .9, 60): p.dot(round(17 + 9 * math.cos(a)), round(g - 7 + 8 * math.sin(a)), GLOSS if -1.5 < a < -.5 else SHEEN)          # thigh
    for a in np.linspace(-2.5, -.1, 40): p.dot(round(46 + 8 * math.cos(a)), round(g - 6 + 8 * math.sin(a)), SHEEN)                      # shoulder
    p.ellipse(24, g - 1.6, 6.6, 2.4, TAN); p.rect(20, g - 4, 8, 1, TAN2); [p.dot(a, b, TAN3) for a in (25, 28) for b in (g - 1, g)]          # paws
    p.rect(48, g - 8, 8, 6, COAT); p.rect(49, g - 8, 6, 1, SHEEN); p.ellipse(58, g - 1.6, 7, 2.4, TAN); p.rect(54, g - 4, 8, 1, TAN2); [p.dot(a, b, TAN3) for a in (59, 62) for b in (g - 1, g)]
    if awake: p.rect(52, g - 14, 4, 5, "#c9c2c4"); p.rect(53, g - 15, 3, 1, "#c9c2c4"); p.rect(52, g - 10, 2, 1, "#9a93a0"); head(p, 49, g - 26, True)
    else: head(p, 54, g - 11, False)
    q = Px(w + 2, h + 2); q.paste(p, 1, 1); return q.outline(INK)


def zzz():
    """He is asleep most of the time."""
    p = Px(16, 14); p.rows(1, 8, ["####", "..#.", ".#..", "####"], {"#": "#ffffff"}); p.rows(9, 1, ["#####", "...#.", "..#..", ".#...", "#####"], {"#": "#ffffff"}); return p.outline(INK)


# ---------------------------------------------------------------- the front of the house
THINGS = {  # name: drawing, where it stands on the backpack's sheet (left, top), how much of it can be seen
    "tablet": (tablet, 19, 32, 38), "reader": (reader, 73, 30, 41), "pad": (pad, 46, 53, 22), "phone": (phone, 56, 94, 21),
    "shoes": (shoes, 86, 75, 54), "laptop": (laptop, 79, 125, 40), "boots": (boots, 2, 131, 35), "buds": (buds, 48, 140, 27),
    "ferrata": (ferrata, 3, 75, 56), "skis": (skis, -1, 44, 86)}          # these two come and go with the seasons, see js/places.js
STREET = dict(w=288, h=520, eave=110, floor=236, door=104)  # eave: where the wall begins, floor: where it ends, door: the middle of the door
STEP = dict(w=270, h=196, door=110, floor=128)
DOG = -39  # Cody's place, left of the middle of the door
YARD = {  # lawn, flowers, blades of grass, bush, its flowers, what grows under the window, its flowers
    "summer": (["#5fae49", "#76bf53", "#8fd062"], ["#ffd25a", "#f49aa8", "#ffffff"], "#4b9a45", ["#2f7a45", "#3f8f45", "#58a84e", "#76c25c"], ["#f49aa8", "#ffffff"], ["#3f8f45", "#58a84e", "#76c25c"], ["#e2483d", "#ff8a7a"]),
    "spring": (["#69b94c", "#83cc57", "#9fdd68"], ["#ffd23a", "#f48fb4", "#ffffff", "#b98be0", "#e2483d"], "#4f9f42", ["#3a8840", "#4f9f42", "#6fc04f", "#97da62"], ["#ffc2d6", "#ffffff"], ["#3f9147", "#58ad4a", "#84cf5c"], ["#f48fb4", "#ffd9e4"]),
    "autumn": (["#93a046", "#aeac4b", "#c8b956"], ["#e8812f", "#d24a30", "#f0a637", "#e9c23f"], "#8a8438", ["#8c3a26", "#b9551f", "#d9702c", "#f0a637"], ["#d24a30", "#f7c65a"], ["#6b7c45", "#8c9048", "#a8a45c"], ["#9a5bd0", "#d0a4f0"]),
    "winter": (["#c9d9ec", "#e2ecf7", "#f6faff"], ["#ffffff", "#b4c7e0"], "#a9bfdb", ["#1f5c40", "#2a6e4a", "#2f7a4e", "#3f9160"], ["#e2483d", "#ffffff"], ["#1f5c40", "#2f7a4e", "#3f9160"], ["#e2483d", "#ff8a7a"]),
}


def snow(p, mask, seed=7):
    """A soft white blanket."""
    p.fill(mask, dither(np.clip(noise2(p.h, p.w, 9, 6, seed, p.w // 9) * 1.1, 0, 1), ["#d8e5f3", "#ebf3fb", "#ffffff"], 1.5))


def lights(p, x0, x1, y, step=12):
    """Fairy lights on a slack wire."""
    for x in range(x0, x1):
        p.dot(x, y + round(2.2 * math.sin(math.pi * ((x - x0) % step) / step)), INK)
    for i, x in enumerate(range(x0 + step // 2, x1, step)):
        c, d = [("#ff5d50", "#ffc9c0"), ("#ffd84d", "#fff6d0"), ("#58c8ff", "#d8f3ff"), ("#6fe08a", "#dcffe4")][i % 4]
        p.rect(x - 2, y + 3, 5, 5, INK); p.rect(x - 1, y + 3, 3, 1, INK); p.rect(x - 1, y + 4, 3, 3, c); p.dot(x - 1, y + 4, d)


def street(season="summer"):
    """Roof, wall and lawn. They repeat sideways, so that they fill any screen."""
    lawn, petals, blade = YARD[season][:3]
    w, h, eave, floor, door = STREET.values()
    p, r = Px(w, h), np.random.default_rng(8)
    Y, X = np.mgrid[0:h, 0:w]
    p.fill(np.ones((h, w), bool), dither(np.clip(.62 + .5 * (noise2(h, w, 9, 7, 3, 32) - .5), 0, 1), ["#ecd29c", "#f6dfae", "#fdeecb"], 1.6))
    for x, y in ((-92, 40), (-70, 84), (70, 26), (66, 90), (112, 62), (168, 34)):  # some bricks show through
        x, y = door + x, eave + y
        p.rect(x, y, 9, 4, "#e3b987"); p.rect(x, y + 4, 9, 1, "#cf9f70"); p.rect(x + 5, y + 5, 9, 4, "#e8c294"); p.rect(x + 5, y + 9, 9, 1, "#cf9f70")
    tone = noise1(400, 1, 5)
    for j, y0 in enumerate(range(eave - 12, -14, -9)):
        for x in range(-6 - (j % 2) * 6, w + 12, 12):
            round_ = ((X - x - 5.5) / 6) ** 2 + ((Y - y0 - 6.5) / 5) ** 2 <= 1
            t = (X >= x) & (X < x + 12) & (Y >= y0) & (Y < y0 + 12) & ((Y < y0 + 7) | round_) & (Y < eave - 1)
            p.fill(t, "#d9503f" if tone[(j * 31 + x % w) % 400] < .72 else "#c9453a")
            p.fill(t & ((X == x + 11) | (round_ & (Y >= y0 + 7) & (((X - x - 5.5) / 6) ** 2 + ((Y - y0 - 5.3) / 5) ** 2 > 1))), "#a8342f")
            p.fill(t & (((X >= x + 2) & (X <= x + 4) & (Y == y0 + 6)) | ((X == x + 2) & (Y == y0 + 7))), "#e8705e")
    if season == "winter":
        a = 2 * math.pi * np.arange(w) / w
        low = np.round(eave - 26 + 5 * np.sin(3 * a) + 4 * np.sin(8 * a + 1) + 2 * np.sin(19 * a))[None, :]
        snow(p, Y < low); p.fill((Y >= low) & (Y < low + 2), "#b4c7e0"); p.fill((Y >= low + 2) & (Y < low + 4), "#8f2c2b")
        ridge = np.round(eave - 5 + 1.6 * np.sin(5 * a) + 1.2 * np.sin(13 * a + 2))[None, :]
        snow(p, (Y >= ridge) & (Y < eave - 1), 9)
    if season == "autumn":                                # the wind left some leaves up there
        for _ in range(46):
            x, y = int(r.integers(0, w - 4)), int(r.integers(4, eave - 6))
            c = petals[int(r.integers(0, 4))]
            p.rect(x, y, 3, 2, c); p.dot(x + 3, y + 1, c); p.dot(x, y, "#7d2c28")
    p.rect(0, eave - 1, w, 6, INK); p.rect(0, eave, w, 4, "#fff8e6"); p.rect(0, eave + 3, w, 1, "#d9c79a")
    shade_of_the_roof(p, eave)
    p.fill(Y >= floor, dither(np.clip(noise2(h, w, 6, 4, 21, 48) + .1, 0, 1), lawn, 1.3))
    p.rect(0, floor - 1, w, 1, INK)
    for _ in range(int(w * (h - floor) / (130 if season == "summer" else 100))):
        x, y, k = int(r.integers(0, w - 3)), int(r.integers(floor + 6, h - 1)), int(r.integers(0, 5))
        if k < 3:
            c = petals[k if season == "summer" else int(r.integers(0, len(petals)))]
            p.rect(x, y, 2 if season != "autumn" else 3, 1, c); p.dot(x, y + 1, blade if season != "autumn" else c)
            if season == "autumn":
                p.dot(x + 1, y + 1, c); p.dot(x + 1, y - 1, c)
        else:
            p.dot(x, y, blade); p.dot(x + 1, y - 1, blade); p.dot(x + 2, y, blade)
    if season == "winter":
        lights(p, 0, w, eave + 6)
        for x in range(4, w, 9):                           # icicles between the lights
            n = 3 + (x * 5) % 6
            for j in range(n):
                p.rect(x - (j < n - 3), eave + 5 + j, 1 + (j < n - 3), 1, "#ffffff" if j < n - 2 else "#cfe4f6")
        for i in range(26):                                # somebody has been out already
            x, y = 2 + i * 11, floor + 72 + round(9 * math.sin(i * .62)) + (i % 2) * 4
            p.rect(x, y, 3, 2, "#a9bfdb"); p.dot(x - 1, y - 2, "#a9bfdb"); p.dot(x + 1, y - 2, "#a9bfdb"); p.dot(x + 3, y - 2, "#a9bfdb")
    return p


def shade_of_the_roof(p, eave):
    Y, X = np.mgrid[0:p.h, 0:p.w]
    blend(p, (Y >= eave + 5) & (Y < eave + 10), INK, .30)
    blend(p, (Y >= eave + 10) & (Y < eave + 13) & ((X + Y) % 2 == 0), INK, .30)


def doorstep(season="summer"):
    """What stands only once: the green door, the lamp, the window with its flowers, a bush, the step with the mat."""
    lawn, _, blade, hedge, buds_, box, bloom = YARD[season]
    w, h, cx, floor = STEP.values()
    p, r = Px(w, h), np.random.default_rng(8)
    Y, X = np.mgrid[0:h, 0:w]
    d, x0, eave, top = 104, cx - 52, floor - 126, floor - 115
    p.rect(x0 - 9, top - 9, d + 18, floor - top + 9, INK); p.rect(x0 - 8, top - 8, d + 16, floor - top + 8, "#fff8e6"); p.rect(x0 + d + 3, top - 5, 3, floor - top + 5, "#e6d8b0")
    p.rect(x0 - 3, top - 3, d + 6, 2, "#d9c79a"); p.rect(x0 - 3, top - 3, 2, floor - top + 3, "#d9c79a"); p.rect(x0 - 1, top - 1, d + 2, floor - top + 1, INK)
    door = (X >= x0) & (X < x0 + d) & (Y < floor) & (Y >= top)
    p.fill(door, dither(np.clip(.66 - .32 * (X - x0) / d + .22 * (noise2(h, w, 2.2, 40, 11) - .5), 0, 1), ["#1f5a43", "#2a6e51", "#358060"], 1.8))
    for i in range(0, d, 13):
        p.rect(x0 + i, top, 1, floor - top, "#1a4c39"); p.rect(x0 + i + 1, top, 1, floor - top, "#47967a")
    p.rect(x0, floor - 16, d, 16, "#24604a"); p.rect(x0, floor - 17, d, 1, "#4b9c7e"); p.rect(x0, floor - 2, d, 2, "#174334"); p.rect(x0, top, d, 1, "#174334")
    for x in range(x0 + 6, x0 + d - 3, 13):
        p.dot(x, floor - 9, BRASS2); p.dot(x, floor - 10, BRASS)
    # the window
    a, b, ww, wh = cx + 100, floor - 106, 50, 34
    p.rect(a - 6, b - 6, ww + 12, wh + 12, INK); p.rect(a - 5, b - 5, ww + 10, wh + 10, "#fff8e6"); p.rect(a - 1, b - 1, ww + 2, wh + 2, INK)
    glass = (X >= a) & (X < a + ww) & (Y >= b) & (Y < b + wh)
    p.fill(glass, dither(np.clip((X - a + (b + wh - Y)) / (ww + wh), 0, 1), ["#4a9cc4", "#74bfe0", "#a5dcf0", "#d6f2fb"] if season != "winter" else ["#e08a34", "#f2ae4a", "#ffcf6b", "#ffe9a8"], 1.6))
    p.poly([(a + 6, b + wh), (a + 16, b), (a + 22, b), (a + 12, b + wh)], "#e8f8fd" if season != "winter" else "#fff3c8")
    for c0, side in ((a, a), (a + ww - 11, a + ww - 1)):  # curtains
        cloth = glass & (X >= c0) & (X < c0 + 11) & (np.abs(X - side) < 11 - 6 * ((Y - b) / wh))
        p.fill(cloth, "#fff6e2"); p.fill(cloth & ((X - c0) % 4 == 3), "#e8d6b0")
    p.rect(a + ww // 2 - 1, b, 3, wh, "#fff8e6"); p.rect(a, b + wh // 2 - 1, ww, 3, "#fff8e6"); p.rect(a + ww // 2 + 1, b, 1, wh, "#d9c79a"); p.rect(a, b + wh // 2 + 1, ww, 1, "#d9c79a")
    y = b + wh + 6
    p.rect(a - 9, y + 6, ww + 18, 13, INK); p.rect(a - 8, y + 7, ww + 16, 11, "#a05a34"); p.rect(a - 8, y + 7, ww + 16, 2, "#c98050"); p.rect(a - 8, y + 16, ww + 16, 2, "#7d4427")
    leaves = Px(w, h)
    for _ in range(85):
        leaves.ellipse(int(r.integers(a - 7, a + ww + 7)), int(r.integers(y - 3, y + 6)), 2.6, 2.2, box[int(r.integers(0, 3))])
    p.paste(leaves.outline(INK), 0, 0)
    for _ in range(20):
        u, v = int(r.integers(a - 6, a + ww + 5)), int(r.integers(y - 4, y + 4))
        p.rect(u, v, 3, 3, bloom[0]); p.dot(u, v, bloom[1]); p.dot(u + 1, v + 1, BRASS)
    p.rect(a - 9, y + 6, ww + 18, 1, INK)
    # the lamp
    a, b = cx + 72, floor - 102
    p.rect(a + 3, b - 6, 2, 6, INK); p.rect(a - 1, b, 10, 3, INK); p.rect(a, b + 3, 8, 11, INK); p.rect(a + 1, b + 3, 6, 10, "#ffd25a"); p.rect(a + 2, b + 5, 4, 6, "#fff6c8"); p.rect(a + 1, b + 14, 6, 1, INK)
    shade_of_the_roof(p, eave)
    # the bush
    a, b, k, bush = cx - 88, floor - 6, 20, Px(w, h)
    spot = lambda t, s: (a + math.cos(t) * k * s, b + math.sin(t) * k * .8 * s)
    for _ in range(70):
        bush.ellipse(*spot(r.random() * 6.283, r.random() ** .5), 4.5, 4, hedge[int(r.integers(0, 3))])
    for _ in range(46):
        bush.ellipse(*spot(2.2 + r.random() * 2.6, r.random() ** .5), 2.4, 2, hedge[3])
    for _ in range(16):
        u, v = spot(r.random() * 6.283, r.random() ** .5)
        bush.rect(u, v, 2, 2, buds_[0]); bush.dot(u, v, buds_[1])
    bush.a[floor + 4:] = 0
    p.paste(bush.outline(INK), 0, 0)
    # the step and the mat
    a, b, deep, edge = cx - 84, cx + 84, 19, 5
    p.rect(a - 1, floor - 1, b - a + 2, deep + edge + 2, INK); p.rect(a, floor, b - a, deep, "#c3c9da"); p.rect(a, floor, b - a, 2, "#e6eaf4"); p.rect(a, floor + deep, b - a, edge, "#8f97b0"); p.rect(a, floor + deep, b - a, 1, "#6e7699")
    for _ in range(80):
        p.rect(int(r.integers(a, b - 2)), int(r.integers(floor + 3, floor + deep - 1)), 2, 1, "#a9b0c6")
    half_ = 50 + (Y - floor - 4) * .35
    mat = (np.abs(X - cx) <= half_) & (Y >= floor + 2) & (Y <= floor + 15)
    p.fill(mat, "#b5853f"); p.fill(mat & ((X + Y) % 2 == 0), "#a37534"); p.fill(mat & ((np.abs(X - cx) >= half_ - 4) | (Y <= floor + 3) | (Y >= floor + 14)), "#7a5426")
    if season == "winter":
        n = noise2(h, w, 5, 4, 31)
        swept = np.abs(X - cx) - half_ - 3 - 5 * n > 0       # snow on the step, except where people walk
        snow(p, (X >= a) & (X < b) & (Y >= floor) & (Y < floor + deep) & swept, 5)
        snow(p, (X >= a) & (X < b) & (Y >= floor + deep) & (Y < floor + deep + 1 + 2 * n) & (np.abs(X - cx) > 40 + 20 * n), 6)
        lights(p, 54, 174, eave + 6)                         # the string from the wall goes on over the door
        for x0_, x1_, y_ in ((cx + 91, cx + 91 + ww + 18, floor - 106 + wh + 12),):
            for x in range(x0_, x1_):                        # on the flower box
                k = 2 + round(1.4 * math.sin(x * .5) + math.sin(x * .23))
                p.rect(x, y_ - k + 1, 1, k + 1, "#ffffff"); p.dot(x, y_ + 1, "#cfdff0")
        for x in range(cx - 108, cx - 68):                   # on the bush
            on = np.where(bush.a[:, x, 3] > 0)[0]
            if len(on):
                k = 4 + round(2 * math.sin(x * .7))
                p.rect(x, on[0], 1, k, "#ffffff"); p.dot(x, on[0] + k, "#cfdff0"); p.dot(x, on[0] - 1, INK)
        # a dry place for Cody
        e = ((X - (cx + DOG + 38)) / 47) ** 2 + ((Y - (floor + 45)) / 13) ** 2 + (n - .5) * .5
        p.fill(e < 1.16, "#ffffff"); p.fill((e < 1.16) & (e > 1.02), "#b4c7e0")
        p.fill(e < 1, dither(np.clip(noise2(h, w, 6, 4, 21), 0, 1), YARD["summer"][0], 1.3)); p.fill((e < 1) & (e > .9), "#4b9a45")
    if season == "autumn":
        for _ in range(90):                                  # leaves on the step
            u = int(r.integers(a, b - 3)); v = int(r.integers(floor + 1, floor + deep - 2))
            if abs(u - cx) > 44 + r.random() * 30:
                c = YARD["autumn"][1][int(r.integers(0, 4))]
                p.rect(u, v, 3, 1, c); p.rect(u + 1, v - 1, 1, 3, c)
        for u, k in ((cx - 76, 9), (cx - 62, 6)):            # and two pumpkins
            q, v = Px(w, h), floor + 12
            for i in (-1, 1, 0):
                q.ellipse(u + i * k * .62, v - k * .7, k * .55, k * .8, "#f28a3c" if i else "#f7a052")
            q.outline(INK); q.rect(u, v - k * 1.5 - 3, 2, 4, "#5f7a30"); q.rect(u - k * .32, v - k * 1.2, 1, k, "#c9662a"); q.rect(u + k * .36, v - k * 1.2, 1, k, "#c9662a")
            p.paste(q, 0, 0)
        q, way = Px(w, h), lambda t: (cx + 77 + 6 * math.sin(t * 7.5) + 3 * math.sin(t * 17), floor - 2 - t * 74)
        for _ in range(95):                                  # the vine under the lamp has turned red
            t = r.random() ** 1.25
            u, v = way(t)
            q.ellipse(u + (r.random() - .5) * 13 * (1.1 - t), v + (r.random() - .5) * 5, 2.4, 1.9, ["#d24a30", "#b93a2a", "#e8812f", "#8c2f2c"][int(r.integers(0, 4))])
        p.paste(q.outline(INK), 0, 0)
    if season == "spring":
        for i, u in enumerate(list(range(cx - 118, cx - 104, 6)) + list(range(cx + 88, w - 4, 8))):   # tulips along the wall
            c, k = [("#e2483d", "#ff8a7a"), ("#ffd23a", "#fff0b3"), ("#f48fb4", "#ffd9e4"), ("#9a6bd0", "#d0a4f0")][i % 4], 9 + (i * 5) % 4
            q = Px(w, h)
            q.rect(u, floor + 4 - k, 1, k, "#3a8840"); q.rows(u - 2, floor + 1 - k - 2, ["c.c.c", "ccccc", "cdccc", ".ccc."], {"c": c[0], "d": c[1]}); q.rows(u - 3, floor, ["g....g", ".g..g.", "..gg.."], {"g": "#58ad4a"})
            p.paste(q.outline(INK), 0, 0)
    return p


def soft(mask, strength):
    """See-through shade."""
    p = Px(mask.shape[1], mask.shape[0])
    p.a[mask, :3] = rgb(INK)
    p.a[..., 3] = np.where(mask, np.round(strength * 255), 0).astype(np.uint8)
    return p


def shade(lid):
    """The shadow the backpack throws on the door and on the mat, with the lid on or off."""
    m = 20
    p = Px(W + 2 * m, H + m)
    if lid:
        p.paste(closed(), m, 0)
    else:
        p.paste(behind(), m, 0); p.paste(front(), m, 0)
    for k, (f, x, y, _) in THINGS.items():
        if k not in ("ferrata", "skis") and (not lid or k not in ("tablet", "reader", "pad", "phone")):
            p.paste(f(), m + x, y)
    on, Y, X = p.a[..., 3] > 0, *np.mgrid[0:p.h, 0:p.w]
    cast = np.zeros_like(on)
    cast[2:, 6:] = on[:-2, :-6]
    ground = np.zeros_like(on)
    for x, y, rx, ry in ((CX + 5, 0, 54, 5), (26, 7, 25, 3.4), (106, 7, 27, 3), (65, 9, 14, 2.4)):
        ground |= ((X - m - x) / rx) ** 2 + ((Y - BOTTOM - y) / ry) ** 2 <= 1
    return soft((cast & (Y < BOTTOM + 5)) | ground, np.where(ground, .35, .30)), m


def tufts():
    """Blades of grass in front of Cody."""
    p = Px(68, 3)
    for k in range(9):
        for d in range(3):
            p.dot(k * 8 + d, 1 - (d == 1), "#4b9a45")
    return p


def pieces():
    """Every movable drawing from back to front, with its place seen from the middle of the door and the end of the wall."""
    from_sheet = lambda x, y: (x - CX, y - BOTTOM + 8)
    out = {}
    out["skis"] = (THINGS["skis"][0](), *from_sheet(*THINGS["skis"][1:3]))
    for n, lid in (("shade", False), ("shade-closed", True)):
        p, m = shade(lid)
        out[n] = (p, *from_sheet(-m, 0))
    out["closed"], out["back"] = (closed(), *from_sheet(0, 0)), (behind(), *from_sheet(0, 0))
    thing = lambda k: (THINGS[k][0](), *from_sheet(*THINGS[k][1:3]))
    for k in ("tablet", "reader", "pad"):
        out[k] = thing(k)
    out["front"], out["phone"], out["pocket"] = (front(), *from_sheet(0, 0)), thing("phone"), (pocket_edge(), *from_sheet(0, 0))
    for k in ("ferrata", "shoes", "laptop", "boots", "buds"):
        out[k] = thing(k)
    Y, X = np.mgrid[0:8, 0:80]
    out["dogshade"] = (soft(((X - 39.5) / 38) ** 2 + ((Y - 3.5) / 3.2) ** 2 <= 1, .34), DOG - 1, 43)
    out["cody"], out["cody-awake"] = (cody(), DOG, 46 - G - 1), (cody(True), DOG, 46 - G - 1)
    out["tufts"], out["zzz"] = (tufts(), DOG + 6, 46), (zzz(), DOG + 78, 22)
    return out


def build():
    folder = ROOT / "img" / "home"
    folder.mkdir(exist_ok=True)
    for season in YARD:
        street(season).save(folder / f"street-{season}.png")
        doorstep(season).save(folder / f"doorstep-{season}.png")
    cut = {}
    for n, (p, x, y) in pieces().items():
        ys, xs = np.where(p.a[..., 3] > 0)
        q = Px(int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))
        q.a = p.a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        cut[n] = (q, int(x + xs.min()), int(y + ys.min()))
    x = y = shelf = 0
    width, spots = 256, {}
    for n in sorted(cut, key=lambda n: (-cut[n][0].h, n)):
        q = cut[n][0]
        if x + q.w + 1 > width:
            x, y, shelf = 0, y + shelf + 1, 0
        spots[n] = (x, y)
        x += q.w + 1
        shelf = max(shelf, q.h)
    sheet = Px(width, y + shelf)
    for n, (u, v) in spots.items():
        q = cut[n][0]
        sheet.a[v:v + q.h, u:u + q.w] = q.a
    sheet.save(folder / "things.png")
    data = dict(street=STREET, step=STEP, label=[-17, -25, 35, 17], seen={k: t[3] for k, t in THINGS.items()}, pieces={n: [*spots[n], q.w, q.h, x, y] for n, (q, x, y) in cut.items()})
    (ROOT / "js" / "backpack.js").write_text("// Made by tools/backpack.py. Do not edit by hand. pieces, from back to front: [x, y, width, height] in img/home/things.png, then the place seen from the middle of the door and the end of the wall.\nwindow.BACKPACK = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print("backpack", len(cut), sheet.w, sheet.h)


if __name__ == "__main__":
    build()
