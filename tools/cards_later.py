"""Postcards from Reynisfjara, Bari, the Schneeberg, Orava Castle, Kraków and Berlin."""
import math

import numpy as np

from pixelkit import Px, dither, fractal1, noise1, noise2
from poses import FRIENDS, OUTFITS, hug, thumbs
from scenery import *


def shape(p, points):
    """the mask of a polygon"""
    m = Px(p.w, p.h); m.poly(points, "#000000")
    return m.a[..., 3] > 0


def masonry(p, mask, ramp, seed, rows=(2, 4), wide=(4, 9), light=.5, rough=.55, mortar="#2a272a", slope=0.0):
    """rubble walls: long flat stones in uneven courses, every stone with its own tone"""
    q = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask)
    if not len(ys):
        return
    y = ys.min() - 8
    n = noise2(p.h, p.w, 1.5, 1.3, seed + 3)
    while y <= ys.max() + 8:
        h = int(q.integers(rows[0], rows[1] + 1))
        x = xs.min() - int(q.integers(0, wide[1]))
        while x <= xs.max():
            w = int(q.integers(wide[0], wide[1] + 1)); tone = light + (q.random() - .5) * rough
            for i in range(w):
                y0 = y + int(round((x + i) * slope))
                for j in range(h):
                    a, b = x + i, y0 + j
                    if 0 <= a < p.w and 0 <= b < p.h and mask[b, a]:
                        edge = i == w - 1 or j == h - 1
                        p.dot(a, b, mortar if edge and (h > 1) else pick(ramp, tone + (.16 if j == 0 else -.04) + (n[b, a] - .5) * .3, a, b))
            x += w
        y += h


def rubble(p, mask, ramp, seed, h=3.2, stretch=2.5, light=.5, rough=.7, slope=0.0, top=.10):
    """a wall of flat field stones, no two alike"""
    yy, xx = grid(p)
    q = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask)
    v = yy - xx * slope
    lo, hi = v[mask].min(), v[mask].max()
    pts, y, r_ = [], lo, 0
    while y < hi + h:
        x = xs.min() - h * stretch * q.random()
        while x < xs.max() + h * stretch:
            w = h * stretch * (.6 + .8 * q.random())
            pts.append((x + w / 2, y + (q.random() - .5) * h * .5, w / h, q.random())); x += w
        y += h * (.8 + .4 * q.random()); r_ += 1
    pts = np.array(pts)
    d = np.stack([((np.abs(xx - a) / st) ** 4 + np.abs(v - b) ** 4) ** .25 for a, b, st, _ in pts])
    o = np.argsort(d, 0)[:2]
    d1, d2 = np.take_along_axis(d, o[:1], 0)[0], np.take_along_axis(d, o[1:], 0)[0]
    who = o[0]
    t = light + (pts[who, 3] - .5) * rough - (v - pts[who, 1]) * top + (noise2(p.h, p.w, 1.6, 1.2, seed + 5) - .5) * .14
    p.fill(mask, dither(np.clip(t, .2, 1), ramp, 3.4))
    joint = mask & (d2 - d1 < .62) & ((v > pts[who, 1]) | (np.abs(xx - pts[who, 0]) > pts[who, 2] * h * .3))
    p.fill(joint, dither(np.clip(t * .42, 0, 1), ramp, 3.4))


def crags(p, mask, ramp, seed, size=(5, 13), light=.42, lean=.35):
    """broken rock: flat faces at odd angles, larger towards us, some with a dark crack beside them"""
    yy, xx = grid(p)
    q = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask)
    lo, hi = ys.min(), ys.max()
    pts, y = [], lo - 6.0
    while y < hi + 10:
        s = size[0] + (size[1] - size[0]) * np.clip((y - lo) / max(1, hi - lo), 0, 1)
        x = -s * q.random()
        while x < p.w + s:
            w = s * (.5 + q.random())
            pts.append((x + w * q.random(), y + (q.random() - .5) * s * 1.1, q.random(), q.random() * 2 - 1, .7 + q.random() * .8)); x += w
        y += s * .62
    pts = np.array(pts)
    d = np.stack([np.hypot((xx - a + (yy - b) * lean) * f, yy - b) for a, b, _, _, f in pts])
    o = np.argsort(d, 0)[:2]
    who = o[0]
    d1, d2 = np.take_along_axis(d, o[:1], 0)[0], np.take_along_axis(d, o[1:], 0)[0]
    tone = pts[who, 2] ** 1.5
    t = light - .30 + tone * .62 + pts[who, 3] * (xx - pts[who, 0]) * .022 - (yy - pts[who, 1]) * .018 + (noise2(p.h, p.w, 1.5, 1.3, seed + 5) - .5) * .30
    p.fill(mask, dither(np.clip(t, 0, 1), ramp, 2.6))
    p.fill(mask & (d2 - d1 < .8) & (tone < .30), ramp[0])
    return t


def visitor(p, x, y, h, coat, legs="#22222c", hat="#3a2a28", shade=True):
    """somebody far away on the beach"""
    w = 1 if h < 6 else 2 if h < 9 else 4
    body, leg = max(1, round(h * .42)), max(1, round(h * .38))
    if shade:
        p.rect(x - h, y, h, 1, "#1c1c23")
    p.rect(x, y - leg + 1, w, leg, legs)
    if w > 2:
        p.rect(x + 1, y - leg + 2, 2, leg - 1, "#3a3a44"); p.rect(x + 1, y - leg + 2, 1, leg - 1, legs)
    p.rect(x, y - leg - body + 1, w, body, coat)
    p.rect(x + (w > 2), y - leg - body, max(1, w - 2 * (w > 2)), 1, "#e2ab88" if h >= 6 else hat)
    if h >= 6:
        p.rect(x + (w > 2), y - leg - body - 1, max(1, w - 2 * (w > 2)), 1, hat)


def reynisfjara():
    p = Px(128, 96)
    yy, xx = grid(p)
    n1, n2 = noise2(96, 128, 1.5, 1.3, 5), noise2(96, 128, 7, 4, 9)
    q = np.random.default_rng(4)
    hz = 58
    p.fill(yy <= hz, dither(np.clip(yy / hz - (xx - 60) / 700, 0, 1), ["#3a62b2", "#4a77c2", "#6593d4", "#86afe2", "#aecdee", "#d2e5f5"], 1.5))
    for x, y, w in [(86, 50, 42), (74, 52, 30), (102, 53, 26)]:
        p.rect(x, y, w, 1, "#dfecf8")
    # the sea and its surf
    shore = 61.5 + np.clip(np.arange(128) - 68, 0, None) * .075
    sea = (yy > hz) & (yy <= shore[None, :]) & (xx > 64)
    p.fill(sea, dither(np.clip(.36 + (noise2(96, 128, 9, 1.0, 12) - .5) * .8 - (yy - hz) / 40, 0, 1), ["#1c3a72", "#28508f", "#3b6cad", "#6d97cb"], 2.2))
    p.rect(64, hz, 64, 1, "#2a4d8a")
    for x in range(68, 128):
        y = int(round(shore[x]))
        p.dot(x, y, "#ffffff" if q.random() < .86 else "#c9d8ea"); p.dot(x, y + 1, "#f2f6fb" if q.random() < .55 else "#8f9db4")
        if q.random() < .45:
            p.dot(x, y - 2, "#dfe9f5")
    # the needle in the sea
    p.rows(82, 45, ["..n...", "..nm..", ".nnm..", ".nnm..", ".nnnm.", ".nnnm.", ".nnnm.", ".nnnmm", "nnnnmm", "nnnnmm", "nnnnnm", "nnnnnmm", "nnnnnnmm"], dict(n="#23232e", m="#4c4c5a"))
    p.rect(80, 58, 11, 1, "#e6eef7")
    # black sand, trodden by thousands of feet
    sand = yy > np.where(np.arange(128) > 66, shore + 1, 60)[None, :]
    d = np.clip((yy - 60) / 36, 0, 1)
    SA = ["#1b1b22", "#292931", "#383842", "#4a4a55", "#5f5f6b", "#7a7a86"]
    p.fill(sand, dither(np.clip(.58 - d * .20 + (n1 - .5) * (.45 + d * .5) + (noise2(96, 128, 14, 3, 21) - .5) * .30, 0, 1), SA, 2.0))
    for _ in range(300):
        y = int(63 + 33 * q.random() ** .75); x = int(q.integers(0, 128)); w = 1 + int((y - 60) / 11 * q.random())
        p.rect(x, y, w, 1, "#1b1b22"); p.rect(x, y - 1, w, 1, "#6c6c78")
    # the mountain
    top = [(0, 0), (33, 0), (34, 6), (36, 11), (40, 12), (44, 14), (51, 14), (52, 20), (54, 27), (57, 34), (59, 41), (63, 46), (66, 52), (70, 58), (71, 62), (0, 62)]
    hill = shape(p, top)
    BA = ["#29241f", "#40372e", "#5b5042", "#7a6d59", "#9c8d72", "#c0b190"]
    bend = np.clip((yy - 14) / 46, 0, 1)
    u = xx + (1 - bend) * (xx - 44) * .30 + (noise2(96, 128, 9, 7, 31) - .5) * 5             # the pillars lean outwards higher up
    col = noise1(400, .62, 8)[np.clip((u * 1.25 + 60).astype(int), 0, 399)]
    joint = ((yy + np.floor(u / 2.2) * 3.7) % 9) < 1
    t = .50 + (col - .5) * .85 + (n2 - .5) * .42 - joint * .16 - np.clip(xx - 50, 0, 20) / 90 + np.clip(34 - xx, 0, 34) / 190
    p.fill(hill, dither(np.clip(t, 0, 1), BA, 2.6))
    # the dark peak, the dry grass slope, the great boulder
    peak = shape(p, [(12, 0), (33, 0), (34, 6), (36, 12), (27, 15), (18, 13), (10, 6)])
    p.fill(shape(p, [(0, 0), (13, 0), (12, 8), (0, 8)]), dither(np.clip(.40 + (n1 - .5) * .9 - (yy - 2) / 30, 0, 1), ["#352c25", "#5a4427", "#8a6a3a", "#b08a4c"], 2.2))
    p.fill(peak, dither(np.clip(.26 + (noise2(96, 128, 2.2, 5, 14) - .5) * .8 + (xx - 24) / 40, 0, 1), ["#1f1a17", "#352c25", "#4f4336", "#75654f"], 2.4))
    GR = ["#7d5c2e", "#a27c3f", "#c49c55", "#dfbd74", "#f1d998"]
    grass = shape(p, [(0, 7), (10, 9), (18, 14), (30, 15), (36, 13), (51, 14), (50, 18), (36, 18), (27, 24), (16, 30), (8, 36), (0, 40)])
    p.fill(grass, dither(np.clip(.62 + (n2 - .5) * .7 + (n1 - .5) * .45 - (yy - 8) / 90, 0, 1), GR, 2.2))
    p.fill(grass & (xx < 13) & (yy < 12 - xx * .2), dither(np.clip(.4 + (n1 - .5) * .8, 0, 1), ["#5a4427", "#7d5c2e", "#a27c3f"], 2))
    p.poly([(4, 27), (9, 22), (15, 21), (18, 26), (13, 28), (7, 31)], "#a08c68"); p.poly([(4, 27), (9, 22), (15, 21), (12, 24), (6, 29)], "#c9b487"); p.poly([(7, 31), (13, 28), (18, 26), (18, 28), (8, 33)], "#3a3027")
    p.line(0, 34, 6, 31, "#3a3027"); p.line(0, 35, 7, 32, "#2a221c")
    for cx, cy, rx, ry in [(48, 33, 7, 3.4), (41, 20, 6, 2.2), (55, 45, 6, 2.6), (24, 34, 6, 1.8), (9, 46, 7, 3), (61, 49, 3, 1.6), (50, 24, 3, 2), (16, 40, 5, 1.6)]:         # tufts on the ledges
        m = ((xx - cx) / rx) ** 2 + ((yy - cy - (xx - cx) * .28) / ry) ** 2 + (n1 - .5) * 1.4 < .9
        p.fill(m & hill, dither(np.clip(.60 + (cy - yy) / 7 + (n1 - .5) * .6, 0, 1), GR, 2.2)); p.fill(np.roll(m, 1, 0) & ~m & hill, "#40372e")
    # the cave
    cave = shape(p, [(30, 62), (30, 55), (32, 49), (35, 44), (38, 42), (42, 43), (46, 47), (50, 50), (55, 51), (58, 54), (58, 62)])
    c2 = noise1(300, .7, 19)[np.clip((xx * 1.2).astype(int), 0, 299)]
    p.fill(cave, dither(np.clip(np.where(xx > 42, .34 + (c2 - .5) * .9 - (yy - 50) / 60, .10 + (n1 - .5) * .3) - np.clip(47 - yy, 0, 9) / 40, 0, 1), ["#0c0b10", "#17161c", "#27252c", "#3c3838"], 2.4))
    for a, b in [((30, 55), (32, 49)), ((32, 49), (35, 44)), ((35, 44), (38, 42)), ((38, 42), (42, 43))]:
        p.line(*a, *b, "#c0b190")
    # hexagonal pillars like organ pipes, down to the water
    for k, x in enumerate(range(56, 71, 2)):
        y0 = int(50 + k * 1.35 + [0, 1, -1, 1, 0, 1, 0, 1][k % 8]); foot = 62
        p.rect(x, y0, 2, foot - y0, "#5b5042"); p.rect(x, y0, 1, foot - y0, "#a89879" if k % 3 else "#c0b190"); p.rect(x, y0, 2, 1, "#e0d2ae")
        p.dot(x + 1, y0 + 4 + k % 3, "#40372e"); p.dot(x, y0 + 6 - k % 3, "#7a6d59")
    for x in range(0, 71):                                       # the sand banks up against the rock
        y = 61 - (1 if fractal1(128, 7, 3)[x] > .5 else 0) - (1 if x < 30 else 0)
        p.rect(x, y, 1, 2, "#4a4a55" if (x + y) % 3 else "#5f5f6b")
    bird(p, 69, 40, "#22222c", 2)
    for x, y, h, c in [(47, 63, 5, "#d9cf9a"), (52, 63, 5, "#3fa3c8"), (62, 65, 5, "#e8e6ea"), (74, 65, 5, "#c2453a"), (78, 68, 8, "#23303f"), (82, 68, 8, "#3a3f55"), (86, 67, 8, "#b08a5a"), (92, 66, 5, "#23303f"),
                       (98, 66, 5, "#e8e6ea"), (116, 67, 5, "#c2453a"), (121, 67, 5, "#d99a4a")]:
        visitor(p, x, y, h, c)
    visitor(p, 101, 76, 13, "#eef1f7", "#5f6b80", "#2a211f"); visitor(p, 112, 78, 13, "#7d5742", "#1c1c23", "#cfc6b4")
    stand(p, lit(thumbs(), "#a8977c", 1), 23, 104)
    return p


def bari():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1, n2 = noise2(128, 96, 1.7, 1.5, 5), noise2(128, 96, 6, 9, 9)
    q = np.random.default_rng(8)
    foot = 73 + np.arange(96) * .235                               # where the wall meets the paving
    wall = yy < foot[None, :]
    RED = ["#4f1512", "#6b1f19", "#872b20", "#a43a28", "#c25237", "#dd7c57"]
    leaves = (noise2(128, 96, 3.2, 2.6, 41) * .6 + noise2(128, 96, 1.6, 1.4, 43) * .4)        # the shadows of leaves
    sun = np.clip((36 - xx) / 26, 0, 1) * (leaves > .47)
    p.fill(wall, dither(np.clip(.42 - (xx - 40) / 260 + (n1 - .5) * .16 + (n2 - .5) * .16 + sun * .46, 0, 1), RED, 2))
    ST = ["#6d4a2c", "#94693f", "#bb8f58", "#d8b27a", "#ecd2a2", "#fbeccb"]
    # a sunlit stone band on the left, and the balcony above
    p.poly([(0, 25), (36, 15), (36, 19), (0, 30)], "#ecd2a2")
    band = shape(p, [(0, 25), (36, 15), (36, 19), (0, 30)])
    p.fill(band, dither(np.clip(.80 + (n1 - .5) * .3 - (leaves < .46) * .45, 0, 1), ST, 2)); p.line(0, 30, 36, 19, "#6d2a1e")
    p.poly([(27, 11), (62, -4), (74, -4), (37, 16)], "#cdbfae"); under = shape(p, [(27, 11), (62, -4), (74, -4), (37, 16)])
    p.fill(under, dither(np.clip(.55 + (n1 - .5) * .3 - (xx - 30) / 90, 0, 1), ["#8f8277", "#b3a597", "#d3c6b6", "#eee4d6"], 2))
    p.line(27, 9, 58, -4, "#8a5a34", 2); p.line(27, 11, 60, -3, "#c98f55"); p.line(27, 8, 56, -4, "#e8c08a")
    for x in range(28, 50, 3):
        p.rect(x, 0, 1, max(0, int(8.6 - (x - 27) * .42)), "#231c20")
    # the arched door
    cx, sp = 58, 38
    r = np.hypot(xx - cx, yy - sp)
    arch = lambda R, bottom: ((yy < sp) & (r <= R)) | ((yy >= sp) & (np.abs(xx - cx) <= R) & (yy < bottom))
    gate = arch(21.5, 200) & wall
    ang = np.degrees(np.arctan2(sp - yy, xx - cx))
    seam = np.where(yy < sp, np.min([np.abs(ang - a) * r / 57 for a in (28, 58, 92, 124, 152)], 0) < .6, np.min([np.abs(yy - y) for y in (39, 50, 61, 70, 80, 90)], 0) < .5)
    p.fill(gate, dither(np.clip(.60 + (n1 - .5) * .42 + (n2 - .5) * .3 + (r - 19) * .02 - (yy - 30) / 260, 0, 1), ST, 2.1)); p.fill(gate & seam, "#8a6038")
    p.fill(arch(17.5, 200) & wall, "#a8946c"); p.fill(arch(16.9, 200) & wall, "#f3e8cc"); p.fill(arch(14.4, 200) & wall, "#cdbb92"); p.fill(arch(13.7, 200) & wall, "#ead9b4")
    inner = arch(12.6, 200) & wall
    p.fill(inner, "#ead9b4")
    pane = inner & (yy < 42) & ((xx < 52) | (xx > 55)) & arch(11.6, 200)
    p.fill(pane, dither(np.clip(np.where(xx > 54, .74, .34) - (yy - 26) / 50 + (n2 - .5) * .3, 0, 1), ["#3f2a16", "#6d4a1e", "#a5752c", "#cf9a40", "#edc268"], 2))
    for _ in range(16):                                            # the tree in the glass
        x, y = int(q.integers(47, 53)), int(q.integers(32, 42))
        if pane[y, x]:
            p.dot(x, y, "#2a1f14")
    for x, y in [(57, 30), (58, 31), (59, 30), (60, 31), (59, 32), (61, 30)]:
        p.dot(x, y, "#4a3218")
    for y in (43, 45):                                             # slots for air
        for x in list(range(47, 52, 2)) + list(range(56, 69, 3)):
            p.rect(x, y, 2 if x > 54 else 1, 1, "#33241d")
    WD = ["#24110e", "#381a14", "#4e271c", "#683828"]
    wood = inner & (yy >= 48) & ((xx < 52) | (xx > 55)) & (np.abs(xx - cx) <= 11.4)
    p.fill(wood, dither(np.clip(.46 + (noise2(128, 96, 1.0, 14, 17) - .5) * .7 - (yy - 48) / 160, 0, 1), WD, 2))
    p.rect(52, 26, 1, 70, "#fbf2dc"); p.rect(55, 26, 1, 70, "#a8946c"); p.fill(((xx == 53) | (xx == 54)) & (yy > 24) & wall, "#ead9b4"); p.rect(74, 46, 1, 3, "#8c8478"); p.rect(74, 80, 1, 3, "#8c8478"); p.rect(56, 66, 1, 3, "#c9b48a")
    # stone at the foot of the wall on the right, drain pipe, key safe
    low = wall & (xx >= 80) & (yy > 66)
    masonry(p, low, ST[:5], 6, (5, 8), (6, 10), .48, .3, "#7a5432"); p.rect(80, 66, 16, 1, "#ecd2a2")
    p.rect(88, 0, 5, 95, "#3a1a18"); p.rect(89, 0, 2, 95, "#5e2d28"); p.rect(89, 0, 1, 95, "#8a4a3e"); p.rect(87, 42, 7, 2, "#2a1412"); p.rect(87, 12, 7, 1, "#2a1412")
    p.rect(81, 48, 4, 4, "#24242b"); p.rect(81, 48, 4, 1, "#5b5b66"); p.rect(82, 50, 2, 1, "#9a9aa6")
    # a door further back on the left, half in the sun
    p.poly([(14, 47), (18, 43), (22, 44), (24, 48), (24, 78), (14, 76)], "#d8b27a"); p.poly([(16, 49), (18, 46), (21, 47), (22, 50), (22, 78), (16, 76)], "#5a2f1e"); p.rect(18, 48, 1, 29, "#8a4d30"); p.rect(20, 50, 1, 28, "#3a1c14"); p.rect(17, 56, 3, 4, "#e9e4da")
    p.rect(3, 26, 2, 50, "#6b2a20"); p.rect(3, 26, 1, 50, "#b5563e")
    # paving: worn slabs, light falling through leaves
    fl = ~wall
    PA = ["#3a2f2e", "#55463f", "#74625a", "#917d70", "#b19b8a", "#d2bda8", "#ecdcc6"]
    dapple = noise2(128, 96, 8, 3.4, 51) * .6 + noise2(128, 96, 3.4, 1.7, 53) * .4
    bright = np.clip((dapple - .53) * 9, 0, 1)
    p.fill(fl, dither(np.clip(.36 + (n1 - .5) * .20 + (noise2(128, 96, 14, 5, 57) - .5) * .22 + bright * .30 + ((yy < 88) & (xx < 30)) * .10, 0, 1), PA, 2.4))
    y, row = 70.0, 0
    while y < 128:                                                 # joints, further apart towards us
        gap = 3.0 + (y - 70) * .15
        for x in range(96):
            b = int(round(y + x * .10))
            if 0 <= b < 128 and fl[b, x]:
                p.dot(x, b, "#4a3c38" if (x * 7 + row) % 11 else "#74625a")
        step = 9 + (y - 70) * .42
        for i in range(-2, 14):
            x0 = 48 + (i + (row % 2) * .5 - 5) * step
            for d in range(int(gap)):
                x, b = int(round(x0 + (x0 - 48) * d * .012)), int(round(y + d + x0 * .10))
                if 0 <= x < 96 and 0 <= b < 128 and fl[b, x]:
                    p.dot(x, b, "#4a3c38")
        y += gap; row += 1
    for x in range(96):                                            # a gutter of shadow along the wall
        p.dot(x, int(np.ceil(foot[x])), "#2c2224")
    # plants in terracotta pots
    LF = ["#12201a", "#1e3226", "#2f4a33", "#4b6a42", "#7d9358"]

    def foliage(x0, y0, w, h, n, seed, lightness=.0):
        g = np.random.default_rng(seed)
        for _ in range(n):
            x, y = x0 + g.normal() * w, y0 + g.normal() * h
            c = LF[int(np.clip(g.random() * 3.6 + lightness + (x0 - x) / w * .5, 0, 4))]
            dx = 1 if g.random() < .5 else -1
            p.dot(x, y, c); p.dot(x + dx, y + 1, c)
            if g.random() < .5:
                p.dot(x, y + 1, LF[0])

    def pot(x, y, w, h):
        p.poly([(x, y), (x + w - 1, y), (x + w - 2, y + h - 1), (x + 1, y + h - 1)], "#a8492e"); p.rect(x, y, w, 2, "#cf6f49"); p.rect(x, y + 2, w, 1, "#6b2a1c")
        p.rect(x + 1, y + 3, 2, h - 4, "#c25f3e"); p.rect(x + w - 4, y + 3, 2, h - 4, "#7a3222"); p.rect(x + 1, y + h, w - 1, 1, "#2f2624")
    for a, b in [((25, 80), (22, 14)), ((26, 80), (30, 20)), ((25, 78), (12, 24)), ((26, 60), (33, 38))]:
        p.line(*a, *b, "#3a2a22")
    foliage(18, 18, 9, 8, 210, 1, .4); foliage(26, 38, 5.5, 10, 170, 2); foliage(11, 36, 5, 9, 100, 3, .6); foliage(27, 62, 4.5, 8, 120, 4)
    pot(20, 78, 13, 10); pot(0, 72, 9, 7); foliage(5, 66, 3.4, 4, 46, 5, .5)
    foliage(88, 3, 7, 3.6, 90, 6); foliage(76, 13, 2.6, 4, 26, 7); foliage(90, 28, 4, 5, 44, 8); foliage(84, 38, 3, 3, 20, 12)
    p.line(96, 6, 78, 9, "#3a2a22"); p.line(95, 22, 84, 38, "#3a2a22")
    foliage(90, 66, 4.6, 9, 190, 9); foliage(91, 86, 4, 7, 130, 10); pot(85, 96, 14, 16)
    stand(p, hug(), 47, 121, .34, 1, 14)
    return p


def schneeberg():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1 = noise2(128, 96, 1.6, 1.4, 5)
    q = np.random.default_rng(3)
    hz = 80
    p.fill(yy <= hz + 4, dither(np.clip(yy / hz, 0, 1) ** 1.3, ["#12204a", "#1a2f66", "#254288", "#3a5fae", "#6489cc", "#a3bfe6"], 1.6))
    # a deck of clouds rushing towards us
    z = 1 / (1.16 - np.clip(yy / hz, 0, 1) * .94)
    c = np.zeros((128, 96)); r = np.random.default_rng(3)
    for sx, sy, amp in [(26, 3.4, .42), (11, 1.7, .28), (5, .85, .18), (2.4, .42, .12)]:
        gx, gy = (xx - 50) * z ** .75 / sx * 1.15 + 40, z * 6.4 / sy + 3 * sx
        tab = r.random((128, 128)); xi, yi = np.floor(gx).astype(int), np.floor(gy).astype(int); fx, fy = gx - xi, gy - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b, e, f = tab[yi % 128, xi % 128], tab[yi % 128, (xi + 1) % 128], tab[(yi + 1) % 128, xi % 128], tab[(yi + 1) % 128, (xi + 1) % 128]
        c += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (e * (1 - fx) + f * fx) * fy)
    for gx, gy, rx, ry, amount in [(60, 33, 11, 8, .34), (50, 41, 9, 5, .22), (3, 30, 7, 9, .24), (56, 6, 11, 5, .22), (94, 22, 7, 7, .22), (0, 4, 8, 5, .18), (30, 66, 26, 2.4, .10), (70, 72, 30, 2.4, .12)]:
        c -= amount * np.exp(-(((xx - gx) / rx) ** 2 + ((yy - gy) / ry) ** 2))
    cloud = (c > .385) & (yy < hz - 2)
    core = np.clip((c - .385) / .26, 0, 1)
    relief = np.clip((np.roll(c, 2, 0) - c) * 3.4 + (np.roll(c, 1, 1) - c) * 1.6, -.4, .4)
    t = .98 - core * .62 + relief + (n1 - .5) * .16 - np.clip(yy - 50, 0, 30) / 190
    p.fill(cloud, dither(np.clip(t, 0, 1), ["#4c556f", "#6c7690", "#929cb4", "#b9c2d4", "#dde3ee", "#ffffff"], 1.9))
    # blue mountains one behind the other
    ridge(p, [(0, 80), (24, 79), (40, 81), (58, 80), (72, 82), (96, 82)], 128, ["#4f6fae", "#5f80bc", "#7896cc"], 1.2, 9, 4, .1)
    ridge(p, [(0, 84), (26, 82), (36, 84), (48, 83), (60, 82), (68, 79), (76, 83), (96, 86)], 128, ["#2f4778", "#3b578c", "#4d6ca2"], 1.4, 7, 6, .2)
    ridge(p, [(0, 90), (30, 86), (44, 87), (54, 84), (62, 85), (74, 88), (84, 85), (96, 86)], 128, ["#1f3050", "#2b4164", "#3d5678", "#5a7390"], 1.6, 6, 8, .4)
    for x, y in [(52, 86), (53, 85), (54, 87), (56, 86), (57, 88), (50, 87), (59, 87)]:         # pale crags
        p.dot(x, y, "#a9b4bd"); p.dot(x, y + 1, "#7f8c99")
    f = ridge(p, [(0, 98), (28, 92), (40, 93), (52, 92), (66, 95), (78, 92), (96, 90)], 128, ["#101a1b", "#182624", "#21352f", "#31493c"], 1.4, 5, 12, .3)
    for cx, cy, rx, ry in [(56, 91, 5, 1.6), (63, 93, 5, 1.3), (51, 93, 3, 1), (71, 97, 2.4, .8)]:                            # meadows
        m = ((xx - cx) / rx) ** 2 + ((yy - cy - (xx - cx) * .12) / ry) ** 2 + (n1 - .5) * 1.2 < .9
        p.fill(m, dither(np.clip(.6 + (n1 - .5) * .8, 0, 1), ["#7c8250", "#a5a468", "#cfc78a"], 2))
    for _ in range(260):                                           # treetops
        x, y = int(q.integers(24, 84)), int(q.integers(95, 118))
        s = 1 + (y - 92) // 8
        p.rect(x, y - s, 1, s, "#2a4335" if q.random() < .5 else "#1b2c29"); p.dot(x + 1, y, "#0f1816"); p.dot(x, y - s, "#3f5c45")
    for x, y, h in [(38, 104, 13), (62, 109, 9), (76, 104, 8)]:
        fir(p, x, y, h, ("#0f1a16", "#1a2c22", "#2f4a34"), None, .30, x)
    p.rows(61, 103, ["..y..", ".yYy.", ".yyY.", "yYyyY", ".yYy."], dict(y="#a08a2e", Y="#6f6424"))
    # the gate of rock
    left = [(-1, 66), (4, 66), (7, 67), (8, 64), (12, 63), (15, 66), (18, 70), (21, 74), (24, 80), (28, 83), (32, 88), (35, 93), (36, 99), (39, 102)]
    middle = [(41, 105), (46, 106), (52, 106), (57, 109), (63, 111), (70, 110), (75, 106)]
    right = [(79, 103), (82, 98), (80, 92), (82, 86), (86, 78), (88, 72), (91, 64), (94, 56), (97, 50)]
    rock = shape(p, left + middle + right + [(97, 129), (-1, 129)])
    edge = noise2(128, 96, 2.2, 2.2, 33)
    rock |= shape(p, [(x, y - 1.6) for x, y in left + middle + right] + [(97, 129), (-1, 129)]) & (edge > .5)
    RK = ["#08080c", "#111118", "#1c1d25", "#2b2c36", "#40424d", "#5f626d", "#8b8e97"]
    crags(p, rock, RK, 31, (6, 15), .50)
    crest = np.where(rock.any(0), rock.argmax(0), 127)
    depth = yy - crest[None, :]
    p.fill(rock & (depth < 1) & (n1 > .34), "#8b8e97"); p.fill(rock & (depth >= 1) & (depth < 2) & (n1 > .55), "#5f626d")
    dark = np.clip((yy - 90) / 40, 0, .66)
    c = p.a[..., :3].astype(float); c[rock] = c[rock] * (1 - dark[rock][:, None]); p.a[..., :3] = c.astype(np.uint8)
    for x, y in [(13, 65), (16, 70), (17, 71), (9, 69), (60, 118), (58, 117)]:                                # rusty lichen
        p.dot(x, y, "#7a4030")
    ledge = shape(p, [(38, 106), (43, 104), (54, 104), (59, 107), (55, 110), (43, 110)])
    p.fill(ledge, dither(np.clip(.78 + (n1 - .5) * .5 - (yy - 104) / 9, 0, 1), RK, 2.2)); p.rect(43, 105, 11, 1, "#8b8e97")
    stand(p, OUTFITS["summit"](), 48, 107, .45, 0, 1)
    return p


def orava():
    p = Px(96, 128)
    yy, xx = grid(p)
    n1, n2 = noise2(128, 96, 1.6, 1.4, 5), noise2(128, 96, 7, 5, 9)
    q = np.random.default_rng(12)
    # heavy clouds with one bright gap
    c = noise2(128, 96, 22, 8, 3) * .55 + noise2(128, 96, 9, 4, 4) * .30 + noise2(128, 96, 3.4, 2, 7) * .15
    glow = np.exp(-(((xx - 34) / 22) ** 2 + ((yy - 20) / 12) ** 2)) * .30
    p.fill(yy < 66, dither(np.clip(.26 + (c - .5) * 1.5 + yy / 110 + glow, 0, 1), ["#4c5976", "#63718f", "#8390ab", "#a8b4c9", "#ccd5e2", "#eef2f6"], 1.7))
    gap = np.exp(-(((xx - 94) / 15) ** 2 + ((yy - 20) / 8) ** 2)) + (c - .5) * .5
    p.fill((yy < 60) & (gap > .52), dither(np.clip(1.25 - gap + (n1 - .5) * .3, 0, 1), ["#4377c2", "#6d9cdc", "#a9c6ec", "#dbe6f2"], 2))
    PL = ["#6b4a30", "#94693f", "#b98d56", "#d3b27c", "#e6d3aa", "#f3ebd9"]                     # weathered plaster: ochre where the white has gone
    worn = noise2(128, 96, 6, 3.4, 21) * .5 + noise2(128, 96, 1.5, 6, 22) * .3 + noise2(128, 96, 2.4, 1.7, 23) * .2
    ROOF = ["#131218", "#1f1e27", "#302f3b", "#4a4856"]

    def plaster(m, light=.5):
        p.fill(m, dither(np.clip(light + (worn - .5) * 1.35, 0, 1), PL, 2.3))

    def window(x, y, w, h, frame="#9a5434"):
        p.rect(x - 1, y - 1, w + 2, h + 2, frame); p.rect(x - 1, y - 1, w + 2, 1, "#c07848"); p.rect(x, y, w, h, "#1f2029"); p.rect(x, y, w, 1, "#5a6b8c")
        for i in range(2, w - 1, 3):
            p.rect(x + i, y, 1, h, "#d8c8a8")
        p.rect(x - 1, y + h + 1, w + 2, 1, "#f3ebd9")
    # the round tower behind
    m = shape(p, [(20, 26), (32, 26), (45, 30), (47, 42), (20, 44)]); plaster(m, .50)
    round_ = np.clip((xx - 20) / 14, 0, 1); p.fill(m & (xx < 34), dither(np.clip(.95 - np.abs(round_ - .3) * .95 + (worn - .5) * .8, 0, 1), PL, 2.2)); p.fill(m & (xx == 34), PL[0])
    p.poly([(18, 30), (18, 27), (22, 24), (28, 23), (33, 25), (47, 31), (47, 33), (33, 28), (27, 27), (21, 28)], ROOF[1]); p.line(18, 27, 22, 24, ROOF[3]); p.line(22, 24, 28, 23, ROOF[3]); p.line(28, 23, 46, 30, ROOF[2])
    p.rect(19, 33, 15, 2, "#5a3d28"); p.rect(19, 33, 15, 1, "#94693f"); p.rect(24, 30, 2, 2, ROOF[0]); p.rect(30, 30, 2, 2, ROOF[0]); p.rect(39, 34, 2, 2, ROOF[0]); p.rect(27, 37, 2, 2, ROOF[0])
    # the great square tower
    front, side = shape(p, [(46, 20), (65, 14), (67, 36), (46, 42)]), shape(p, [(66, 13), (70, 27), (70, 36), (67, 36)])
    plaster(front, .58); p.fill(side, dither(np.clip(.24 + (worn - .5), 0, 1), PL, 2))
    p.poly([(43, 20), (56, 7), (58, 7), (67, 11), (71, 28), (69, 27), (66, 15), (46, 21)], ROOF[1]); p.poly([(43, 20), (56, 7), (57, 7), (59, 16), (46, 20)], ROOF[2]); p.line(57, 7, 67, 11, ROOF[3]); p.line(67, 11, 70, 27, ROOF[2]); p.line(44, 21, 66, 15, ROOF[0])
    p.rect(56, 4, 2, 3, ROOF[1]); p.rect(56, 2, 2, 2, "#8a8794")
    p.rect(54, 21, 3, 3, ROOF[0]); p.rect(54, 20, 3, 1, "#9a7a50"); p.rect(61, 30, 2, 2, ROOF[0])
    p.poly([(41, 34), (55, 30), (56, 32), (44, 37)], "#3d281e")                                       # its wooden balcony
    for x in range(41, 56):
        y = 33.4 - (x - 41) * .27
        p.dot(x, y - 4, "#dcbb84"); p.dot(x, y, "#a9814f")
        if x % 2:
            p.rect(x, y - 3, 1, 3, "#94693f")
    # the long wing below, dormers, a flag
    wing = shape(p, [(0, 45), (45, 41), (84, 33), (84, 76), (0, 76)]); plaster(wing, .66)
    p.poly([(-1, 42), (45, 38), (84, 30), (85, 33), (46, 42), (-1, 46)], ROOF[1]); p.line(0, 42, 45, 38, ROOF[3]); p.line(45, 38, 84, 30, ROOF[3]); p.line(0, 46, 46, 42, "#6b4a30"); p.line(46, 42, 84, 34, "#6b4a30")
    for x, y in [(8, 38), (20, 37), (32, 36), (60, 31)]:
        p.rect(x, y + 1, 5, 4, "#b8713f"); p.rect(x + 1, y + 2, 3, 3, "#dfe8f2"); p.rect(x + 2, y + 2, 1, 3, "#8a9ab4"); p.poly([(x - 1, y + 1), (x + 2, y - 1), (x + 5, y + 1)], "#3d281e")
    p.rect(12, 28, 1, 10, "#4a4a55"); p.rect(13, 29, 3, 2, "#d23b34"); p.rect(13, 31, 2, 2, "#b02c2c")
    p.rect(46, 42, 1, 30, "#2b2529")
    bay = shape(p, [(2, 46), (14, 46), (14, 58), (2, 58)]); p.fill(bay, dither(np.clip(.5 + (worn - .5), 0, 1), ["#8a4f30", "#b06a40", "#cf8c58"], 2)); p.rect(1, 44, 14, 2, ROOF[1]); p.rect(2, 46, 12, 1, "#6b3a24"); window(5, 48, 6, 4); p.rect(2, 57, 12, 1, "#f3ebd9"); p.rect(3, 58, 10, 1, "#6b3a24"); window(6, 61, 4, 3)
    window(38, 47, 3, 4); window(24, 49, 3, 3)
    bay = shape(p, [(58, 39), (69, 39), (69, 48), (58, 48)]); p.fill(bay, dither(np.clip(.5 + (worn - .5), 0, 1), ["#8a4f30", "#b06a40", "#cf8c58"], 2)); p.rect(57, 38, 13, 1, ROOF[1]); window(60, 41, 6, 4)
    p.fill((np.hypot((xx - 52) / 5.2, (yy - 58) / 5.2) <= 1) & (yy <= 58), "#8b8173"); p.fill((np.hypot((xx - 52) / 3.8, (yy - 58) / 3.8) <= 1) & (yy <= 58), "#24242d"); p.rect(52, 54, 1, 5, "#d8c8a8"); p.rect(47, 59, 11, 1, "#8b8173")
    # the wooden porch
    p.rect(30, 58, 9, 11, "#1d1716"); p.rect(29, 57, 1, 12, "#7a5a3c"); p.rect(39, 57, 1, 12, "#5a3d28"); p.rect(32, 60, 5, 3, "#b98d56"); p.rect(30, 64, 9, 4, "#5a3d28"); p.rect(30, 64, 9, 1, "#94693f")
    p.poly([(26, 60), (29, 56), (32, 53), (37, 53), (40, 56), (42, 59), (39, 58), (30, 58)], ROOF[1]); p.line(29, 56, 32, 53, ROOF[3]); p.line(32, 53, 37, 53, ROOF[3])
    # the white bastion
    ba = shape(p, [(57, 56), (59, 51), (64, 47), (71, 44), (77, 42), (86, 40), (96, 40), (96, 76), (57, 76)])
    p.fill(ba, dither(np.clip(.95 - np.clip(67 - xx, 0, 12) / 16 + (n1 - .5) * .14 + (n2 - .5) * .20 - np.clip(yy - 58, 0, 14) / 50, 0, 1), ["#868a96", "#adb2bd", "#d3d7dd", "#eeefee", "#fbfbf8"], 2.2))
    for a, b in [((57, 55), (59, 51)), ((59, 49), (64, 46)), ((64, 46), (70, 44)), ((70, 42), (77, 41)), ((77, 40), (85, 39)), ((85, 38), (96, 38))]:
        p.line(*a, *b, "#4a2c20", 2)
    p.line(59, 57, 66, 51, "#b9bec8"); p.line(66, 51, 80, 46, "#c6cad2"); p.line(80, 46, 95, 45, "#c6cad2")
    RW = dict(r="#9b2f38", R="#6f1f28", w="#f1efe8", d="#c9c9c6", k="#1c1b22")
    p.rows(61, 55, ["....rr.", "..rrwr.", "rrddkwr", "rdddkwr", "rdwwwwr", "rwwwrrR", "rrrrR.."], RW)
    p.rows(76, 48, ["......rrrrr.", "..rrrrddddr.", "rrddddkkddwr", "rdddddkkdwwr", "rdwwwwwwwwwR", "rwwwwwrrrrR.", "rrrrrrR....."], RW)
    # a tree turning red, and a shingled roof
    p.line(88, 40, 90, 27, "#4a3026"); p.line(89, 34, 84, 29, "#4a3026"); p.line(89, 33, 95, 28, "#4a3026")
    for _ in range(210):
        x, y = 89.5 + q.normal() * 3.8, 30 + q.normal() * 3.4
        if y < 38 and x < 96:
            p.dot(x, y, ["#8a3a28", "#b8552c", "#dd8a3c", "#6a5a30", "#9c4a2a", "#e8a850"][int(q.integers(0, 6))])
    ro = shape(p, [(70, 75), (82, 63), (96, 50), (96, 76), (70, 76)]); p.fill(ro, dither(np.clip(.48 - (((yy * 1.0 + xx * .72) % 3) < 1) * .34 + (n1 - .5) * .4, 0, 1), ROOF, 2)); p.line(70, 75, 82, 63, "#6a6876"); p.line(82, 63, 96, 50, "#6a6876")
    # rough stone walls and the stairs between them
    SW = ["#333036", "#4b474b", "#67615f", "#857d74", "#a59b8b", "#c9bea9"]
    p.fill(yy >= 74, "#333036")
    rubble(p, shape(p, [(32, 70), (54, 70), (54, 90), (32, 90)]), SW[:5], 5, 2.6, 2.3, .34, .5)
    rubble(p, shape(p, [(51, 75), (56, 70), (60, 69), (96, 74), (96, 112), (60, 92), (51, 88)]), SW, 8, 3.2, 2.5, .56, .58, slope=.10)
    p.poly([(50, 75), (56, 68), (61, 67), (96, 72), (96, 75), (60, 70), (52, 77)], SW[0]); p.line(56, 68, 61, 67, SW[3]); p.line(61, 67, 95, 72, SW[3])
    rubble(p, shape(p, [(-1, 64), (31, 67), (34, 68), (34, 88), (27, 90), (27, 114), (-1, 114)]), SW, 3, 3.2, 2.7, .58, .60)
    p.poly([(-1, 62), (31, 65), (35, 67), (35, 69), (-1, 66)], SW[0]); p.line(0, 62, 31, 65, SW[3])
    st = shape(p, [(34, 84), (57, 84), (70, 92), (87, 103), (96, 113), (96, 129), (40, 129), (34, 104)])
    y = 84.0
    while y < 129:                                                 # each step: a worn light edge, a dark riser
        h = 3.0 + (y - 84) * .06
        a, b = int(round(y)), int(round(y + h))
        for yk in range(a, min(128, b)):
            f = (yk - a) / max(1, b - a)
            for x in np.nonzero(st[yk])[0]:
                p.dot(x, yk, pick(["#27252b", "#3f3c42", "#625e61", "#8f8b88", "#bab5ac"], (.92 if yk == a else .62 if f < .5 else .18) + (n1[yk, x] - .5) * .16 + (n2[yk, x] - .5) * .16, x, yk))
        y += h
    p.poly([(57, 83), (61, 82), (90, 101), (96, 107), (96, 113), (87, 106), (59, 88)], "#8f887e"); p.line(58, 83, 90, 101, "#c9bea9"); p.line(60, 88, 88, 106, SW[0]); p.line(88, 106, 96, 113, SW[0])
    # the courtyard: cobbles and fallen leaves
    boulders(p, [(0, 111), (27, 109), (29, 112), (38, 129), (96, 129)], 128, ["#3a383e", "#5c5a5f", "#807e80", "#a5a2a0", "#c9c5bd", "#e4e0d6"], "#2f2d33", 17, (3.2, 5.2), (-.4, -.9), 1.7)
    for _ in range(9):
        x, y = int(q.integers(0, 28)), int(q.integers(112, 127)); p.dot(x, y, "#c8622e"); p.dot(x + 1, y, "#8a3a28")
    # the slanting parapet
    rubble(p, shape(p, [(26, 90), (33, 90), (44, 103), (44, 129), (38, 129), (27, 110)]), SW[:5], 14, 3.0, 2.0, .36, .5, slope=.6)
    p.poly([(24, 88), (32, 87), (46, 101), (43, 105), (36, 102)], "#857d74"); p.line(24, 88, 32, 87, "#c9bea9"); p.line(32, 87, 45, 100, "#c9bea9"); p.line(25, 90, 41, 105, SW[0])
    # the pillar with the stone pine cone
    CO = ["#423c38", "#665d53", "#8d8272", "#b3a68f", "#d9ccb2"]

    def block(x, y, w, h, light=.55):
        m_ = (xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h)
        p.fill(m_, dither(np.clip(light + .34 - (xx - x) / w * .66 + (n1 - .5) * .30, 0, 1), CO, 2.4)); p.rect(x, y, w, 1, CO[4]); p.rect(x, y + h - 1, w, 1, CO[0])
    block(35, 105, 9, 15, .52); block(33, 118, 13, 11, .52); block(33, 101, 13, 3, .5); block(31, 97, 17, 4, .56); block(36, 94, 7, 3, .5)
    p.rows(34, 78, [
        "....CC.....",
        "...CLlo....",
        "..CLoLlo...",
        "..loCLoL...",
        ".CLoLloLo..",
        ".loCLoCLoo.",
        "CLoLloLloo.",
        "loCLoCLooO.",
        "LoLloLloLO.",
        "loCLoCLooO.",
        "LoLloLloLO.",
        ".oCLoCLoO..",
        ".LlloLloO..",
        "..oLlooO...",
        "...OOOO....",
        "...lLoO....",
    ], dict(C="#efe4cc", L="#cfc1a6", l="#a99c86", o="#6f655a", O="#423c38"))
    # four friends on the stairs
    stand(p, FRIENDS["navy-shirt"](), 54, 111, .4, 1, 2)
    stand(p, FRIENDS["glasses"](), 71, 110, .4, 1, 2)
    stand(p, FRIENDS["white-shirt"](), 61, 124, .45, 1, 3)
    stand(p, OUTFITS["leather"](), 80, 127, .45, 1, 3)
    return p


def krakow():
    p = Px(128, 96)
    yy, xx = grid(p)
    n1, n2 = noise2(96, 128, 1.5, 1.3, 5), noise2(96, 128, 8, 6, 9)
    sky(p, ["#142c78", "#1b3a92", "#2650ad", "#3a69c4", "#5e8dd8", "#8fb3e6"], 84)
    BR = ["#4a1c18", "#6b2a20", "#8f3b28", "#b04f33", "#cb6b46", "#e08c62"]

    def bricks(m, light):
        p.fill(m, dither(np.clip(light + (n1 - .5) * .34 + (n2 - .5) * .18 - ((yy % 2) < 1) * .05, 0, 1), BR, 2.2))

    def lancet(x, y, h, w=3, white=True):
        """a pointed window with a white stone surround"""
        if white:
            p.rect(x - 1, y, w + 2, h, "#efe6d6"); p.rect(x, y - 1, w, 1, "#efe6d6")
        p.rect(x, y + 1, w, h - 1, "#231a24"); p.rect(x + w // 2, y, 1, 1, "#231a24"); p.rect(x, y + 1, 1, h - 1, "#3c3040")
        p.rect(x - 1, y + h, w + 2, 1, "#ffffff")

    def tower(x, w, y0, y1, storey, light):
        m = (xx >= x) & (xx < x + w) & (yy >= y0) & (yy < y1)
        bricks(m, light); bricks(m & (xx >= x + w - 3), light - .22); bricks(m & (xx < x + 1), light + .2)
        y = y1 - storey
        while y > y0 - storey + 2:
            if y >= y0:
                p.rect(x, y, w, 1, "#e6d3ba"); p.rect(x, y + 1, w, 1, BR[0])
            if y + 3 > y0:
                lancet(x + w // 2 - 1, y + 3, storey - 5)
                for a in (x + 2, x + w - 5):                       # blind niches, plastered pale
                    p.rect(a, y + 4, 2, storey - 6, "#e3d3bc"); p.dot(a, y + 3, "#e3d3bc"); p.rect(a + 1, y + 4, 1, storey - 6, "#bca88e")
            y -= storey
    # roof and gable of the nave
    p.poly([(50, 40), (57, 25), (64, 40)], "#2e2a33"); p.poly([(50, 40), (57, 25), (57, 40)], "#4a4450"); p.rect(57, 21, 1, 4, "#3a3540"); p.dot(57, 20, "#d9b25a")
    bricks((xx >= 48) & (xx < 66) & (yy >= 40) & (yy < 90), .50); p.rect(49, 40, 16, 1, "#e6d3ba")
    # the great window
    for w, c in [(5.4, "#efe6d6"), (4.2, "#241c2a")]:
        m = (np.abs(xx - 57) <= w) & (yy < 63) & ((yy >= 49) | (np.hypot(np.abs(xx - 57) + 5.4 - w * 0 - 3, yy - 49) <= w + 3.2))
        p.fill(m & (yy > 41), c)
    for x in (55, 57, 59):
        p.rect(x, 47, 1, 16, "#8d93a8")
    for x, y in [(56, 45), (58, 45), (57, 44), (55, 46), (59, 46), (57, 46)]:
        p.dot(x, y, "#b9bfd0")
    tower(32, 18, 22, 90, 10, .56)
    tower(64, 17, 31, 90, 10, .50)
    # left: an eight-sided lantern and the famous spire with its little turrets
    p.rect(32, 21, 18, 1, "#efe6d6"); p.rect(33, 20, 16, 1, "#3a3540")
    bricks((xx >= 36) & (xx < 46) & (yy >= 13) & (yy < 21), .66); bricks((xx >= 43) & (xx < 46) & (yy >= 13) & (yy < 21), .3); lancet(40, 15, 4, 2)
    p.poly([(36, 13), (41, -3), (46, 13)], "#2c3a46"); p.poly([(36, 13), (41, -3), (41, 13)], "#46596a"); p.rect(38, 5, 6, 1, "#f0c95a"); p.dot(37, 4, "#f0c95a"); p.dot(44, 4, "#f0c95a"); p.dot(40, 4, "#fff0a8")
    for x in (33, 47):
        p.rect(x, 14, 2, 6, "#6b2a20"); p.rect(x, 14, 1, 6, "#b04f33"); p.poly([(x - 1, 14), (x + .5, 8), (x + 2, 14)], "#46596a"); p.dot(x, 7, "#f0c95a")
    for x in (36, 45):
        p.rect(x, 8, 1, 5, "#5d7386"); p.dot(x, 7, "#f0c95a")
    # right: the lower tower with a round helmet
    p.rect(63, 30, 19, 1, "#efe6d6"); p.rect(64, 29, 17, 1, "#3a3540")
    bricks((xx >= 67) & (xx < 78) & (yy >= 25) & (yy < 29), .5)
    p.ellipse(72, 23, 6, 4.4, "#3d4c58"); p.ellipse(70.6, 22, 3.6, 3, "#5d7386"); p.rect(66, 24, 13, 1, "#2c3a46"); p.rect(71, 15, 3, 4, "#46596a"); p.rect(71, 15, 1, 4, "#8094a4"); p.poly([(70, 15), (72, 11), (74, 15)], "#2c3a46"); p.dot(72, 10, "#f0c95a")
    for x in (64, 79):
        p.rect(x, 26, 2, 3, "#46596a"); p.dot(x, 25, "#2c3a46"); p.dot(x + 1, 25, "#2c3a46"); p.dot(x, 24, "#f0c95a")
    # the porch with its green copper dome
    p.ellipse(57, 58, 4.2, 4.6, "#4f8a72"); p.ellipse(55.6, 57, 2, 3, "#86bfa2"); p.rect(57, 50, 1, 4, "#e0b04a"); p.rect(52, 58, 11, 2, "#2c4a42"); p.rect(52, 60, 11, 7, "#24332f")
    for x in (52, 55, 59, 62):
        p.rect(x, 60, 1, 7, "#6fa58c")
    p.rect(57, 61, 1, 4, "#f0c95a"); p.rect(50, 67, 15, 2, "#e8d3a4"); p.rect(50, 69, 15, 1, "#a98a5a"); p.rect(51, 70, 13, 20, "#d8bd88"); p.rect(54, 73, 7, 17, "#4a2a1e"); p.rect(51, 70, 1, 20, "#f3e2b8")
    # houses round the square
    p.rect(0, 58, 20, 26, "#e2b34e"); p.rect(0, 58, 20, 1, "#f5d684"); p.fill((xx < 20) & (yy >= 70) & (yy < 84), "#a87c34"); p.poly([(0, 52), (16, 55), (21, 58), (0, 58)], "#3a3540"); p.line(0, 52, 16, 55, "#5b5562")
    for x in range(2, 20, 4):
        p.rect(x, 61, 2, 3, "#4a3a34"); p.rect(x, 67, 2, 3, "#4a3a34"); p.dot(x, 61, "#8fa4c4")
    bricks((xx >= 22) & (xx < 33) & (yy >= 62 - (xx - 22) * .8) & (yy < 90), .24)
    p.rect(84, 61, 26, 24, "#cdb594"); p.rect(84, 61, 26, 1, "#ecdcc0"); p.rect(84, 59, 26, 2, "#6b5a52"); p.fill((xx >= 84) & (xx < 110) & (yy > 74) & (yy < 85), "#a48c70")
    for x in range(87, 109, 5):
        p.rect(x, 64, 2, 4, "#3f3a44"); p.rect(x, 71, 2, 4, "#3f3a44"); p.rect(x - 1, 63, 4, 1, "#f3e6cc")
    bricks((xx >= 81) & (xx < 88) & (yy >= 56 + (xx - 81)) & (yy < 90), .2)
    HO = ["#a89c8c", "#c9beac", "#e4dbca", "#f7f1e4"]
    house = (xx >= 108) & (yy >= 34) & (yy < 90)
    for gx in (113, 125):                                          # two scrolled gables side by side
        house |= ((xx - gx) / 5.6) ** 2 + ((yy - 33) / 7) ** 2 <= 1
    p.fill(house, dither(np.clip(.72 + (n1 - .5) * .2 - (xx - 108) / 70 - (yy - 34) / 200, 0, 1), HO, 2)); p.fill(house & (xx < 109.5), "#8f8272")
    for gx in (113, 125):
        for a in np.linspace(0, math.pi, 22):
            x, y = gx + math.cos(a) * 5.8, 33 - math.sin(a) * 7
            p.dot(round(x), round(y), "#c98a4a")
        p.rect(gx - 1, 24, 3, 1, "#c98a4a"); p.dot(gx, 23, "#8a5a34"); p.dot(gx - 3, 31, "#c98a4a"); p.dot(gx + 3, 31, "#c98a4a")
    for x in (112, 121):
        for y in (39, 49):
            p.rect(x, y, 4, 6, "#33364a"); p.rect(x, y, 4, 1, "#6d86b4"); p.rect(x - 1, y + 6, 6, 1, "#fffaf0"); p.rect(x + 2, y, 1, 6, "#c9beac")
    p.rect(108, 58, 20, 1, "#b0683c"); p.rect(108, 59, 20, 2, "#d9a06a")
    for x in (112, 121):
        p.ellipse(x + 1.5, 67, 3.4, 4.4, "#33364a"); p.rect(x - 1, 67, 6, 9, "#33364a"); p.rect(x + 1, 63, 1, 13, "#c9beac")
    # the square, parasols, people
    fl = yy >= 82
    p.fill(fl, dither(np.clip(.46 + (n1 - .5) * .5 - (yy - 82) / 60, 0, 1), ["#5a5058", "#766a6e", "#948789", "#b5a8a4"], 2.2))
    for x0, w, y in [(0, 15, 76), (113, 15, 76), (21, 9, 79)]:
        p.poly([(x0 - 1, y), (x0 + w / 2, y - 5), (x0 + w, y)], "#ffffff"); p.poly([(x0 + w / 2, y - 5), (x0 + w, y), (x0 + w * .6, y)], "#c9d0de"); p.rect(x0, y, w, 1, "#aeb7ca"); p.rect(x0 + w // 2, y + 1, 1, 7, "#6b5a52")
    p.rect(1, 78, 12, 5, "#7a3a30")
    for x in range(1, 13, 2):
        p.rect(x, 78, 1, 4, ["#e2483d", "#ffd25a", "#3d8bd4", "#ffffff", "#4fa64a", "#ff9a5a"][x // 2 % 6])
    for x, c_ in [(17, "#2f3a5a"), (19, "#c23a34"), (24, "#e8e2d8"), (27, "#3a3a44"), (104, "#7a3a30"), (107, "#e8e2d8"), (111, "#2f3a5a")]:
        p.rect(x, 81, 1, 3, c_); p.dot(x, 80, "#e2ab88"); p.rect(x, 84, 1, 2, "#22222c")
    # four friends arm in arm
    base = 110
    a, b, c_, d = FRIENDS["mushrooms"](), FRIENDS["white-shirt-arms"](), FRIENDS["glasses"](), OUTFITS["krakow"]()
    xa, xb, xc, xd = 35, 54, 73, 92
    ys = base - 28                                                 # where the shoulders of the middle one are
    stand(p, b, xb, base)
    for x0, x1, c1, c2 in [(xa - 3, xb - 8, "#f2b78f", "#ffd6b2"), (xb + 8, xc + 4, "#e8a67e", "#f2b78f")]:
        p.rect(x0, ys - 1, x1 - x0, 4, c1); p.rect(x0, ys - 1, x1 - x0, 1, c2); p.rect(x0, ys + 2, x1 - x0, 1, "#cf8a69")
    p.rect(xb - 13, ys - 1, 7, 5, "#eef0f6"); p.rect(xb - 13, ys - 1, 7, 1, "#ffffff"); p.rect(xb - 13, ys + 3, 7, 1, "#c2c8dc"); p.rect(xb + 7, ys - 1, 7, 5, "#dfe3ee"); p.rect(xb + 7, ys - 1, 7, 1, "#ffffff"); p.rect(xb + 7, ys + 3, 7, 1, "#b0b8d0")
    stand(p, a, xa, base + 2); stand(p, c_, xc, base + 1); stand(p, d, xd, base - 1)
    for x, y in [(xa - 10, ys + 2), (xc + 6, ys + 1)]:             # his hands on their shoulders
        p.rows(x, y, ["tsss", "tsss", "sSsS", ".s.S"], dict(s="#f2b78f", S="#cf8a69", t="#ffd6b2"))
    return p


def berlin():
    p = Px(128, 96)
    yy, xx = grid(p)
    n1, n2 = noise2(96, 128, 1.5, 1.3, 15), noise2(96, 128, 11, 3.2, 21)
    SKY = ["#12357a", "#184a98", "#2063b4", "#2f7fcc", "#4a9bde", "#76b8ec", "#a9d3f2"]
    p.fill(yy < 80, dither(np.clip(yy / 92 + (xx - 40) / 420, 0, 1), SKY, 1.6))
    CLOUD = ["#16264f", "#1f3a70", "#2b5394", "#3a70b4"]                                                    # long evening clouds
    for cx, cy, w, h in [(54, 21, 15, 4), (22, 33, 16, 2.4), (8, 36, 12, 1.6), (72, 3, 16, 3), (116, 41, 17, 3.4), (120, 6, 13, 2.2), (30, 43, 10, 1.6)]:
        d = 1 - ((xx - cx) / w) ** 2 - ((yy - cy) / h) ** 2 + (n2 - .5) * 1.5
        p.fill(d > .25, dither(np.clip(.25 + (cy + h - yy) / h * .3 + (n1 - .5) * .3, 0, 1), CLOUD, 2))
    STONE = ["#4c443f", "#7b6f62", "#a4967e", "#cbbb98", "#eadcb6", "#fff6d8"]
    LIGHT = "#fffbea"

    def stone(m, light, rough=.16):
        p.fill(m, dither(np.clip(light + (n1 - .5) * rough, 0, 1), STONE, 2.2))

    def box(x, y, w, h):
        return (xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h)

    # behind the gate: the trees of the park, and the dark roofs beside it
    tops = 57 + (fractal1(128, 7, 31) - .5) * 5
    p.fill((yy >= tops[None, :]) & (yy < 80), "#121a2c"); p.fill((yy >= tops[None, :] + 1) & (yy < 80) & (n1 > .62), "#1d2a40")
    p.fill((yy >= 48.5) & (yy < 60) & ((xx < 28) | (xx > 104)), "#161c30")
    # the two wings, lit from within
    for side in (0, 1):
        x = xx if not side else 127 - xx
        lift = 0 if not side else 2
        top = 45 - lift + x * (.22 + .03 * side)
        m = x < 28
        stone(m & (yy >= top) & (yy < top + 5), .56 - (x - 6) / 90)
        p.fill(m & (yy >= top) & (yy < top + 1), "#e2d3ae"); p.fill(m & (yy >= top + 4) & (yy < top + 5), "#5d5348")
        under = m & (yy >= top + 5) & (yy < 74)
        p.fill(under, "#241f2a")
        for k, (a, w) in enumerate([(-2, 4), (5, 4), (11, 3), (16, 3), (20, 2), (24, 2)]):
            col = under & (x >= a) & (x < a + w)
            stone(col, .74 - k * .07); p.fill(under & (x >= a + w) & (x < a + w + 1) & (yy < 70), LIGHT if k < 3 else "#e9d6a4"); p.fill(col & (x < a + 1), STONE[2])
    # the gate: attic with its steps, cornice, frieze
    stone(box(28, 25, 77, 7), .60)
    for k in range(4):                                             # broad steps climb towards the middle
        for x0, x1 in [(37 + k * 4, 56), (77, 96 - k * 4)]:
            p.rect(x0, 30 - k, x1 - x0, 1, LIGHT if k % 2 == 0 else "#d9c9a0")
        for x0, x1 in [(37, 37 + k * 4), (96 - k * 4, 96)]:
            p.rect(x0, 30 - k, x1 - x0, 1, "#b7a684")
    p.fill((yy >= 25) & (yy < 27) & (xx >= 37) & (xx < 96), dither(np.clip(yy / 92 + (xx - 40) / 420, 0, 1), SKY, 1.6)); p.fill((yy >= 27) & (yy < 28) & (((xx >= 37) & (xx < 45)) | ((xx >= 88) & (xx < 96))), dither(np.clip(yy / 92 + (xx - 40) / 420, 0, 1), SKY, 1.6))
    for x0 in (28, 96):                                            # the corner blocks
        stone(box(x0, 25, 9, 6), .86); p.rect(x0, 25, 9, 1, LIGHT); p.rect(x0, 24, 9, 1, "#a4967e"); p.rect(x0 + 2, 27, 5, 2, "#fff6d8")
    stone(box(55, 23, 23, 8), .80); p.rect(54, 22, 25, 1, "#fff6d8"); p.rect(54, 23, 25, 1, "#8d7f6a")
    for x in range(57, 77):                                        # the relief under the chariot
        p.dot(x, 26 + (x * 5) % 3, "#a89672"); p.dot(x, 28 - (x * 3) % 2, "#c9b88e" if x % 3 else "#8d7f6a")
    p.rect(26, 31, 81, 1, LIGHT); p.rect(25, 32, 83, 1, "#eadcb6"); p.rect(25, 33, 83, 1, "#a4967e"); p.rect(27, 34, 79, 1, "#5d5348")
    stone(box(28, 35, 77, 4), .54)
    for x in range(29, 105, 5):                                    # triglyphs
        p.rect(x, 35, 2, 4, "#8d806c"); p.rect(x, 35, 1, 4, "#6d6254")
    p.rect(28, 39, 77, 1, "#eadcb6"); stone(box(28, 40, 77, 2), .62)
    # six columns, and the light between them
    COLS = [(28, 6), (41, 5), (55, 5), (73, 5), (87, 5), (99, 6)]
    for i, ((a, wa), (b, wb)) in enumerate(zip(COLS, COLS[1:])):
        x0, x1 = a + wa, b
        p.rect(x0, 42, x1 - x0, 2, LIGHT); p.rect(x0, 44, x1 - x0, 1, "#e9cf94")
        edge = [(x0, 3)] if i == 0 else [(x0, 2)] if i == 1 else [(x0, 1), (x1 - 1, 1)] if i == 2 else [(x1 - 2, 2)] if i == 3 else [(x1 - 3, 3)]
        for x, w in edge:                                          # the inner sides of the passages
            p.fill(box(x, 42, w, 31), dither(np.clip(1.08 - (yy - 42) / 60, 0, 1), ["#a98a58", "#d9bd84", "#f6e4b4", LIGHT], 2))
    for x, w in COLS:
        m = box(x, 42, w, 31)
        stone(m, .52)
        for i, c in enumerate(["#c9bda0", "#a89b84", "#b9ac92", "#94876f", "#7b6f5e", "#6a5f51"][:w - 1] + ["#5d5348"]):       # fluted: every groove has its shadow
            p.fill(m & (xx >= x + i) & (xx < x + i + 1), c)
        p.fill(m & (n1 > .72), "#d6c9aa"); p.rect(x - 1, 41, w + 2, 1, "#d9cba6"); p.rect(x - 1, 42, w + 2, 1, "#8d806c"); p.rect(x - 1, 71, w + 2, 2, "#8d806c"); p.rect(x - 1, 71, w + 2, 1, "#cbbb98")
    # Victoria and her four horses
    p.rows(56, 6, [
        "..........g..........",
        ".........gGg.........",
        "..........d..........",
        ".........gwg.........",
        ".........gdg.........",
        "..........d..........",
        ".........gwg.........",
        "........gwwwg........",
        "..w.....gwwwg.....w..",
        ".www.w.ggwwwgg.w.www.",
        ".wwwgww.gwwwg.wwgwww.",
        ".w.wwwwwgdwdgwwwww.w.",
        "...wwwwwgdwdgwwwww...",
        "..wwwgwwddddd.wgwww..",
        "..w.wgw.wdddw.wgw.w..",
        "..w.w.w.wdddw.w.w.w..",
    ], dict(w="#f2fff6", g="#9fe0c8", G="#d9f6e6", d="#3f8f80"))
    # the square
    fl = yy >= 73
    p.fill(fl, dither(np.clip(.50 + (n1 - .5) * .5 - (yy - 73) / 40 - np.abs(xx - 66) / 260, 0, 1), ["#23283c", "#363d54", "#4f566e", "#737a90"], 2.2))
    for y in (75, 78, 82, 87, 93):
        p.fill((yy == y) & (n1 > .35), "#2b3148")
    p.fill((yy >= 73) & (yy < 75) & (xx > 26) & (xx < 107), "#8f8a86"); p.fill((yy >= 73) & (yy < 74) & (xx > 30) & (xx < 103) & (n1 > .4), "#d9c9a0")
    p.rect(115, 62, 1, 14, "#8f97ac"); p.rect(114, 60, 3, 3, "#d23a4a"); p.dot(115, 61, "#2f55b0")             # a road sign
    for x, y, c, l in [(109, 78, "#1a1d2c", "#262b40"), (118, 80, "#23263a", "#5b7ba8"), (122, 79, "#1a1d2c", "#20243a"), (125, 82, "#c3cbdc", "#5b7ba8"), (15, 78, "#23263a", "#20243a"), (18, 79, "#7a2f3c", "#262b40"), (22, 77, "#1a1d2c", "#20243a")]:
        p.rect(x, y - 6, 2, 1, "#2b2230"); p.rect(x, y - 5, 2, 1, "#cf9a7e"); p.rect(x, y - 4, 2, 4, c); p.dot(x - 1, y - 3, c); p.rect(x, y, 1, 4, l); p.rect(x + 1, y, 1, 3, l)
    # three friends arm in arm
    base = 107
    a, b, c_ = FRIENDS["dark-jacket"](), FRIENDS["grey-jumper"](), FRIENDS["black-jumper"]()
    xa, xb, xc = 43, 63, 83
    a, b, c_ = (lit(q, "#ffe2ae", side, .93, ("#22356e", .10)) for q, side in ((a, -1), (b, 1), (c_, 1)))
    ys = base - 28
    stand(p, b, xb, base)
    for x0, x1 in [(xa + 2, xb - 6), (xb + 7, xc - 2)]:              # his arms behind their necks
        p.rect(x0, ys - 1, x1 - x0, 6, "#23242f"); p.rect(x0, ys - 1, x1 - x0, 1, "#4a4c5e"); p.rect(x0, ys + 4, x1 - x0, 1, "#14141b")
    stand(p, a, xa, base + 1); stand(p, c_, xc, base + 2)
    for x, y in [(xa - 10, ys + 2), (xc + 6, ys + 3)]:             # and his hands on their shoulders
        p.rows(x, y, ["tsss", "tsss", "sSsS", ".s.S"], dict(s="#e2a780", S="#b9785c", t="#f4c49e"))
    return p


def murau():
    """Four of us arm in arm on the snow, up on the mountain above Murau."""
    INK, SKIN, SHADE, BLACK = "#23204a", "#f6cba8", "#dfa37f", "#20202a"
    unit = lambda n: (n - n.min()) / (n.max() - n.min())
    p = Px(96, 128); yy, xx = grid(p)
    # the sky, deep blue above and pale above the mountains
    p.fill(yy < 76, dither(np.clip(yy / 72 - (xx - 48) / 700, 0, 1), ["#2d4f94", "#335aa6", "#3c68b8", "#4a7ac9", "#5f90d8", "#7da9e4", "#a3c5ee"], 1.5))
    for cx, cy, rx, ry in ((6, 61, 13, 4), (20, 62, 11, 3), (31, 59, 8, 3), (43, 61, 9, 2), (37, 53, 5, 2), (27, 54, 3, 1), (56, 51, 3, 1), (4, 53, 3, 1), (60, 62, 8, 2), (90, 62, 9, 2)):
        p.ellipse(cx, cy + 1, rx, ry, "#c9d3ea"); p.ellipse(cx, cy, rx, ry, "#fff3dc"); p.ellipse(cx - 1, cy - .5, rx * .6, ry * .6, "#ffffff")
    # snowy ridges, then the dark woods
    n = unit(noise2(128, 96, 2.2, 1.4, 5)); back = 64 + 1.8 * np.sin(xx / 8.5) + 1.1 * np.sin(xx / 3.7 + 1) - 2.4 * np.exp(-((xx - 88) / 3.2) ** 2)
    p.fill((yy >= back) & (yy < 80), dither(np.clip((yy - back) / 8 + (n - .5) * .9, 0, 1), ["#f4f8ff", "#cfdcf2", "#9db4dc", "#7089bd", "#4d659c"], 1.2))
    front = 68.5 + 1.5 * np.sin(xx / 12 + 2.2) + .7 * np.sin(xx / 4.1)
    p.fill((yy >= front) & (yy < 80), dither(np.clip((yy - front) / 6 + (n - .5) * .8, 0, 1), ["#4a5f92", "#35497a", "#293a66", "#223158"], 1.1))
    # trampled snow: small lumps far away, big ones in front, lit from the left
    def lumps(a, b, s):
        q = unit(noise2(128, 96, a, b, s)); return np.clip(.34 + 2.6 * (np.roll(q, -1, 1) - np.roll(q, 1, 1)) + 1.7 * (np.roll(q, -1, 0) - np.roll(q, 1, 0)), 0, 1)
    near = np.clip((yy - 74) / 42, 0, 1); snow = yy >= 73.5 - xx / 60
    p.fill(snow, dither(np.clip(lumps(1.6, 1, 9) * (1 - near) + lumps(3.1, 2, 12) * near - .1 * (yy < 77), 0, 1), ["#ffffff", "#f2f6fe", "#dde7f8", "#bccdec", "#98aedc", "#7c94c9"], 1.0))

    def skier(goggles, lens, main, shade, light, legs, legs2, extra, smile, outer=()):
        q = Px(25, 52)
        for s in outer:                                                                                    # an arm that hangs down
            x = 2 if s < 0 else 20
            q.rect(x, 19, 3, 12, main), q.rect(x + (2 if s > 0 else 0), 20, 1, 11, shade if s > 0 else light)
        q.rect(6, 31, 6, 15, legs), q.rect(13, 31, 6, 15, legs), q.rect(10, 32, 2, 14, legs2), q.rect(17, 32, 2, 14, legs2)
        for x in (5, 13): q.rect(x, 45, 7, 4, "#9298a8"), q.rect(x, 47, 7, 2, "#5f6577"), q.dot(x + 2, 45, "#ffffff")
        q.rect(6, 17, 13, 1, main), q.rect(5, 18, 15, 14, main), q.rect(17, 19, 3, 13, shade), q.rect(5, 19, 2, 12, light), q.rect(5, 31, 15, 1, shade)
        q.rect(8, 15, 9, 3, BLACK)                                                                          # the scarf
        q.rect(8, 1, 9, 1, BLACK), q.rect(6, 2, 13, 1, BLACK), q.rect(5, 3, 15, 11, BLACK), q.rect(8, 2, 5, 1, "#4a4a5c")
        q.rect(7, 9, 11, 7, SKIN), q.rect(16, 9, 2, 6, SHADE), q.rect(7, 15, 11, 1, SHADE)
        q.rect(5, 4, 15, 5, goggles)
        for i in range(13): q.rect(6 + i, 5, 1, 3, lens[i * len(lens) // 13])
        q.rect(7, 5, 3, 1, "#ffffff")
        for x in (9, 14): q.rect(x, 11, 1, 2, INK), q.dot(x - 1 if x < 12 else x + 1, 13, "#f0a58e")
        q.dot(12, 12, SHADE); smile(q); extra(q)
        return q.outline(INK) or q

    def grin(q): q.rect(10, 14, 4, 1, "#ffffff"), q.dot(9, 13, "#b5604c"), q.dot(14, 13, "#b5604c")
    def calm(q): q.rect(10, 14, 4, 1, "#b5604c")
    def smirk(q): q.rect(10, 14, 4, 1, "#b5604c"), q.dot(14, 13, "#b5604c")
    def bearded(q): q.rect(8, 14, 9, 2, "#6b4632"), q.rect(10, 13, 5, 1, "#6b4632"), q.rect(10, 14, 4, 1, "#ffffff")
    def one(q):
        q.rect(12, 18, 1, 13, "#111119"), q.rect(8, 21, 1, 4, "#e8583c"), q.rect(15, 20, 1, 4, "#e8583c"), q.rect(2, 30, 3, 4, "#15151d")
        q.rect(7, 9, 1, 3, "#4a2f22"), q.rect(17, 9, 1, 3, "#4a2f22"), q.rect(8, 9, 2, 1, "#4a2f22")
    def two(q):
        q.rect(12, 18, 1, 13, "#9cc8ea"), q.rect(7, 18, 2, 10, "#2f4250"), q.rect(16, 18, 2, 10, "#2f4250"), q.rect(8, 2, 9, 1, "#e9ecf4"), q.rect(8, 1, 7, 1, "#ffffff")
        q.rect(5, 18, 3, 3, "#15151d"), q.rect(17, 18, 3, 2, SKIN)                                         # the hands of the other two
    def three(q):
        q.rect(5, 18, 15, 3, BLACK), q.rect(5, 21, 15, 1, "#f0843c"), q.rect(5, 25, 1, 6, BLACK), q.rect(19, 24, 1, 7, BLACK), q.rect(12, 18, 1, 13, "#c3c8d2"), q.rect(6, 32, 1, 13, "#ffffff"), q.rect(8, 15, 9, 2, BLACK)
    def four(q):
        q.rect(6, 17, 13, 1, BLACK), q.rect(5, 20, 5, 1, "#ffffff"), q.rect(14, 20, 5, 1, "#ffffff"), q.rect(12, 18, 1, 13, "#1f3b8c"), q.rect(20, 21, 1, 9, "#ffffff")
        q.rect(20, 30, 3, 2, SKIN), q.rect(19, 32, 4, 4, "#15151d")

    team = [(8, 66, skier("#15151d", ["#39466b", "#232c48"], "#2b2b36", "#1c1c25", "#41414f", "#24242e", "#191921", one, calm, (-1,))),
            (26, 68, skier("#3a3a48", ["#ff6a4a", "#ffae3c", "#ffe25a", "#8fdc5a", "#35c3c0"], "#bfe2f9", "#93c0e6", "#e6f5ff", "#24242e", "#191921", two, grin)),
            (45, 67, skier("#ffffff", ["#54465f", "#2f2838"], "#eceef2", "#c3c8d2", "#ffffff", "#dc343a", "#a8222d", three, bearded)),
            (64, 65, skier("#15151d", ["#dbe8fa", "#8fb0e4", "#4f76bd"], "#2f56bf", "#213f95", "#5079de", "#24242e", "#191921", four, smirk, (1,)))]
    for x, y, q in team:                                                                                   # blue shadows on the snow
        p.ellipse(x + 11, y + 50, 13, 2.4, "#8ea6d8")
    for x, c in ((26, "#2b2b36"), (45, BLACK), (64, "#2f56bf")):                                            # arm in arm
        p.rect(x - 3, 87, 9, 6, INK), p.rect(x - 3, 88, 9, 4, c)
    p.rect(61, 88, 6, 1, "#ffffff")
    for x, y, q in team: p.paste(q, x, y)
    rng = np.random.default_rng(4)
    for x, y, q in team:                                                                                   # up to the ankles in it
        for k in range(4, 22):
            h = int(rng.integers(0, 3)); p.rect(x + k, y + 50 - h, 1, h + 1, "#ffffff" if rng.random() < .55 else "#dde7f8")
    return p
