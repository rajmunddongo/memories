"""Draws the world map.

Writes three pictures of the same size, one art pixel per picture pixel:
  img/world-day.png    every country in full colour
  img/world-shade.png  every country in shadow
  img/world-ids.png    which country each pixel belongs to (red channel, 0 = sea)
and js/world.js with the numbers the page needs. The page mixes the first two,
so a country lights up as soon as it is listed in js/places.js.
Country shapes: Natural Earth, public domain, through the world-atlas package.
"""
import base64
import io
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

from pixelkit import Px, dither, fractal1, noise2, rgb

ROOT = Path(__file__).resolve().parent.parent
SCALE = 8                      # art pixels per degree of longitude
LON0, LON1 = -26, 58
LAT0, LAT1 = 10, 72.5          # south, north
SEA = ["#1c5f86", "#24729a", "#2f89ab", "#4aa9b9", "#7fd0c4"]
SHADE = ["#2a324c", "#333d59", "#3b4766", "#445274", "#525f86"]


def merc(lat):
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


W = (LON1 - LON0) * SCALE
H = int((merc(LAT1) - merc(LAT0)) * SCALE)


def xy(lon, lat):
    return (lon - LON0) * SCALE, (merc(LAT1) - merc(lat)) * SCALE


def shapes():
    t = json.load(open(Path(__file__).parent / "data" / "countries-50m.json"))
    (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for arc in t["arcs"]:
        x = y = 0
        line = []
        for dx, dy in arc:
            x += dx
            y += dy
            line.append((x * sx + tx, y * sy + ty))
        arcs.append(line)
    for g in t["objects"]["countries"]["geometries"]:
        rings = []
        for poly in (g.get("arcs", []) if g["type"] == "MultiPolygon" else [g.get("arcs", [])]):
            if not poly:
                continue
            pts = []
            for i in poly[0]:
                pts += arcs[i] if i >= 0 else arcs[~i][::-1]
            line, shift = [pts[0]], 0
            for a, b in zip(pts, pts[1:]):       # do not jump across the date line
                shift += -360 if b[0] - a[0] > 180 else 360 if b[0] - a[0] < -180 else 0
                line.append((b[0] + shift, b[1]))
            rings.append(line)
        yield g["properties"]["name"], rings


def countries():
    k = 4
    big = Image.new("I", (W * k, H * k), 0)
    d = ImageDraw.Draw(big)
    names = []
    for name, rings in shapes():
        drawn = False
        for ring in rings:
            for off in (-360, 0, 360):
                q = [tuple(c * k for c in xy(lo + off, max(-60, min(80, la)))) for lo, la in ring]
                xs, ys = [p[0] for p in q], [p[1] for p in q]
                if max(xs) < 0 or min(xs) > W * k or max(ys) < 0 or min(ys) > H * k:
                    continue
                d.polygon(q, fill=len(names) + 1)
                drawn = True
        if drawn:
            names.append(name)
    cells = np.asarray(big).reshape(H, k, W, k).transpose(0, 2, 1, 3).reshape(H * W, k * k)
    counts = np.zeros((H * W, len(names) + 1), np.int16)
    for i in range(k * k):
        np.add.at(counts, (np.arange(H * W), cells[:, i]), 1)
    land = counts[:, 1:].sum(1) > k * k / 2
    ids = np.where(land, counts[:, 1:].argmax(1) + 1, 0).reshape(H, W)
    lab, n = nd.label(ids > 0)
    size = nd.sum(ids > 0, lab, range(1, n + 1))
    for i, s in enumerate(size):
        if s < 2:
            ids[lab == i + 1] = 0
    # islands too small to survive, but worth keeping
    for name, lon, lat, w, h in [("Malta", 14.4, 35.9, 5, 4), ("Spain", 1.44, 38.98, 5, 4), ("Spain", -16.55, 28.28, 6, 5)]:
        x, y = (int(round(c)) for c in xy(lon, lat))
        yy, xx = np.mgrid[0:H, 0:W]
        ids[(((xx - x) / (w / 2)) ** 2 + ((yy - y) / (h / 2)) ** 2) <= 1.05] = names.index(name) + 1
    return ids, names


RIVERS = [
    [(8.2, 48), (10.2, 48.6), (13.4, 48.5), (16.4, 48.15), (18.9, 47.8), (18.9, 46), (20.4, 44.9), (23, 43.8), (27.2, 44.1), (28.6, 45.2)],
    [(9, 47.6), (7.6, 47.7), (8.2, 49.9), (6.8, 51.2), (4.6, 51.9)], [(4.2, 47.6), (2.3, 48.8), (.4, 49.4)],
    [(4.8, 46.4), (4.8, 43.6)], [(7.6, 45), (9.6, 45.1), (12.3, 45)], [(-4.2, 42.6), (-1.2, 41.8), (.6, 40.8)],
    [(19.5, 50), (21.2, 51.8), (18.8, 53), (18.9, 54.2)], [(14.4, 50.4), (13.2, 51.8), (10, 53.6)],
    [(3.6, 45.2), (3, 47.2), (.6, 47.4), (-1.8, 47.3)], [(-2.6, 39.8), (-6.6, 39.7), (-9, 38.8)],
    [(30, 50.6), (32.2, 49), (35, 48.3), (33, 46.6)], [(39.6, 53), (40.2, 48.6), (39.6, 47.2)],
    [(32, 55.8), (37, 56.7), (44, 56.2), (49, 55.6), (47.6, 50.6), (46.2, 48), (47.6, 46.2)],
    [(31, 22), (32.8, 24), (32.6, 26), (31, 28), (31.2, 30), (30.5, 31.4)], [(41, 38.6), (40.8, 36), (43.6, 33.8), (46.6, 31.4), (48.4, 30)],
    [(21.2, 48.6), (20.6, 47.4), (20.1, 46), (20.3, 45.2)],
]
LAKES = [(17.75, 46.9, 4.2, 1.2), (13.3, 58.9, 4.5, 3.4), (14.55, 58.3, 1.1, 3.6), (6.5, 46.42, 2.4, 1), (9.4, 47.65, 1.8, .9),
         (10.7, 45.6, .9, 1.7), (31.5, 60.8, 5.5, 8), (35.5, 61.7, 4, 6), (28.4, 61.6, 3, 2.6), (43, 38.6, 3.6, 2.4), (33.4, 38.7, 1.8, 2.2), (20.75, 41, 1, 1.4)]
PEAKS = [  # line, size, spacing
    ([(6.2, 44.5), (7, 45.9), (8.4, 46.6), (10.4, 47), (12.2, 47.15)], 3, 13), ([(7.6, 45.7), (9.6, 46.3), (11.8, 46.6)], 2, 13),
    ([(14.6, 47.4), (15.8, 47.5)], 2, 9), ([(-1.6, 42.9), (.4, 42.6), (2.3, 42.45)], 2, 8), ([(-6.4, 43), (-4, 43.05)], 2, 8),
    ([(19.3, 49.25), (20.4, 49.2)], 3, 8), ([(22.4, 49), (24.4, 48.1), (25.2, 47.2), (25.7, 46.2)], 2, 9), ([(25.4, 45.55), (23.4, 45.35), (22.6, 45.2)], 2, 9),
    ([(9.6, 44.45), (11.6, 44), (13.4, 42.6), (14.4, 41.6), (15.8, 40.4), (16.2, 39.4)], 1, 8), ([(15.6, 44.7), (17.2, 43.8), (18.9, 43)], 1, 8),
    ([(19.6, 42.6), (20.6, 41.4), (21.4, 39.9), (21.8, 38.9)], 2, 9), ([(23.2, 42.75), (25.6, 42.75)], 1, 8), ([(23.5, 41.75), (24.5, 41.6)], 1, 8),
    ([(7, 60.6), (8.4, 61.8), (10.4, 62.8), (13, 64.4), (15.2, 66.2), (17.6, 68), (20.4, 69.2)], 3, 9), ([(8.6, 60), (9.6, 61), (12.6, 63), (14.6, 65)], 1, 10),
    ([(-5, 57.4), (-4, 57)], 2, 8), ([(-3.2, 54.5)], 1, 8), ([(-3.8, 53)], 1, 8), ([(-5.6, 40.4), (-3.9, 40.9)], 1, 8), ([(-3.3, 37.15), (-2.4, 37.2)], 2, 8), ([(2.8, 45), (3.4, 44.6)], 1, 8),
    ([(-7.6, 31.2), (-5.4, 32.4), (-3.6, 33.6)], 3, 9), ([(-1, 34.8), (3, 36.1), (6.4, 35.5), (8.2, 35.4)], 1, 9),
    ([(30, 37.2), (32.6, 36.8), (34.8, 37.4), (37, 38.2), (39.6, 38.6)], 2, 9), ([(36, 40.7), (39, 40.4), (41.4, 40.6)], 2, 9), ([(43.4, 39.5)], 3, 9),
    ([(38.6, 44.2), (41, 43.6), (43.4, 43), (46, 42.4)], 3, 8), ([(46, 36), (48, 33.8), (50.2, 31.8), (52.4, 29.6)], 2, 10), ([(50.8, 36.1), (53, 36.2)], 2, 9),
    ([(33.8, 28.6)], 2, 8), ([(35.6, 28), (38, 24.4), (41, 20.4), (43.6, 16.6)], 1, 11), ([(38.4, 12.6), (39.4, 11)], 2, 10), ([(56.4, 24.6), (57.6, 23.3)], 1, 8),
    ([(-18.6, 65.4), (-20.6, 65.7)], 1, 9), ([(-22.8, 66)], 1, 8), ([(56.8, 57), (57.4, 60), (57.4, 63)], 2, 10)]
GLACIERS = [(-16.8, 64.45, 9, 7), (-20, 64.7, 5, 4), (-18.8, 64.85, 4, 3), (-19.4, 63.65, 4, 2.4), (7.2, 61.7, 3, 2.4), (13.9, 66.7, 2.4, 2.4)]
# a loop for the little train
RAIL = [(19.05, 47.5), (17.4, 47.9), (16.4, 48.25), (15.6, 49.2), (14.45, 50.05), (13.8, 51.1), (13.4, 52.4), (11.6, 52.5), (9.7, 52.4), (7.4, 52.2), (5.4, 52.1), (4.75, 51.4),
        (3.9, 50.3), (2.6, 49.1), (3.4, 47.6), (4.6, 46.4), (4.95, 45), (5.4, 43.8), (6.6, 43.85), (8, 44.35), (9.1, 45.3), (11, 45.4), (12.6, 45.75), (13.9, 45.95), (14.6, 46.2), (15.9, 45.85), (17.2, 46.4), (18.2, 47.05), (19.05, 47.5)]


def rail_points():
    pts = [xy(*p) for p in RAIL]
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 3))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    p = np.array(out)
    for _ in range(5):          # round the corners
        p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
    return p


def draw(keep_clear):
    """keep_clear: list of (lon, lat, half width, height) kept free of trees for the markers."""
    ids, names = countries()
    land = ids > 0
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    lon = xx / SCALE + LON0
    lat = np.degrees(2 * np.arctan(np.exp(np.radians(merc(LAT1) - yy / SCALE))) - math.pi / 2)
    far = nd.distance_transform_edt(~land)
    deep = nd.distance_transform_edt(land)
    broad, fine = noise2(H, W, 13, 10, 3), noise2(H, W, 5, 4, 8)
    mix = broad * .6 + fine * .4
    p = Px(W, H, SEA[0])

    # sea: paler towards every coast
    p.fill(~land, dither(np.clip(1 - (far - 1) / 13 + (broad - .5) * .5, 0, 1) * .78, SEA, 1.7))
    p.fill(~land & (far < 1.5), "#b9ecd9")

    # land by climate
    lush = dither(.12 + .76 * mix, ["#5aa04a", "#6fb84f", "#86c85a", "#a2d568"], 2.2)
    dry = dither(.1 + .8 * mix, ["#bb9f52", "#cfb566", "#e2ce7f", "#eedd9a"], 2.2)
    cold = dither(.1 + .8 * mix, ["#3f8455", "#4f9760", "#6cae72"], 2.2)
    tundra = dither(.05 + .9 * mix, ["#55735a", "#6d8c66", "#8aa678", "#a9bd8c"], 2.2)
    sand = dither(.1 + .8 * mix, ["#d6b067", "#e6c67b", "#f2da98"], 2.0)
    wobble = (broad - .5)
    colour = lush.copy()
    south = (41.6 - lat) / 5 + wobble * 1.5
    iberia = (lon < 3) & (lat < 43.2)
    south = np.where(iberia, (42.2 - lat) / 3 + (lon + 7) * .05 + wobble * 1.3, south)
    south = np.where((lon > 27) & (lat < 41), (40.6 - lat) / 4 + .25 + wobble * 1.2, south)
    colour = np.where((south > .5)[..., None], dry, colour)
    colour = np.where(((lat > 57.6 + wobble * 5) & (lon > 3))[..., None], cold, colour)
    colour = np.where(((lat > 67.6 + wobble * 5) & (lon > 3))[..., None], tundra, colour)
    colour = np.where(((lon < -12) & (lat > 60))[..., None], tundra, colour)
    colour = np.where(((lon > 44) & (lat > 42) & (lat < 49.5 + wobble * 5))[..., None], dry, colour)
    desert_edge = np.interp(lon, [-20, -10, -6, 0, 8, 12, 20, 25, 33, 36, 40, 46, 58], [30.4, 30.6, 33, 34.6, 34.6, 32.8, 32.2, 31.4, 31, 32, 35.2, 34, 31])
    desert = lat < desert_edge + wobble * 2.2
    colour = np.where((desert & ~((lon < -12) & (lat > 27)))[..., None], sand, colour)
    colour = np.where((lat < 13.5 + wobble * 3)[..., None], dry, colour)
    p.fill(land, colour)
    p.fill(land & (deep < 1.5), "#f2dfa2")
    island = (lon < -12) & (lat > 60)
    p.fill(land & (deep < 1.5) & island, "#6a6a72")

    # ice
    for lo, la, rx, ry in GLACIERS:
        x, y = xy(lo, la)
        r = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 + (fine - .5) * .9
        p.fill(land & (r < 1), dither(np.clip(1.1 - r + (fine - .5) * .4, 0, 1), ["#bcd6e6", "#dcecf4", "#ffffff"], 2))

    # low cliff under south-facing coasts; it belongs to the country above it
    up = np.zeros_like(land)
    up[1:] = land[:-1]
    cliff = ~land & up
    p.fill(cliff, "#c79a5e")
    p.fill(cliff & island, "#4a4a55")
    above = np.zeros_like(ids)
    above[1:] = ids[:-1]
    under = np.zeros_like(land)
    under[1:] = cliff[:-1]
    p.fill(~land & under & ~cliff, "#1b6582")

    # borders
    right, down = np.roll(ids, -1, 1), np.roll(ids, -1, 0)
    right[:, -1], down[-1] = ids[:, -1], ids[-1]
    border = land & (((right != ids) & (right > 0)) | ((down != ids) & (down > 0)))
    p.fill(border, p.a[..., :3].astype(float) * .80)

    # rivers and lakes
    for river in RIVERS:
        q = [xy(*c) for c in river]
        for a, b in zip(q, q[1:]):
            n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])))
            for i in range(n + 1):
                f = i / max(n, 1)
                x = round(a[0] + (b[0] - a[0]) * f + math.sin(i * .55) * .9)
                y = round(a[1] + (b[1] - a[1]) * f + math.cos(i * .7) * .9)
                if 0 <= x < W and 0 <= y < H and land[y, x]:
                    p.dot(x, y, "#4aa9c4")
    for lo, la, rx, ry in LAKES:
        x, y = xy(lo, la)
        r = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2
        p.fill(land & (r <= 1), "#3f9fbe")
        p.fill(land & (r <= .35), "#2f89ab")

    rng = np.random.default_rng(11)
    busy = np.zeros((H, W), bool)          # already used, or to be kept clear
    for lo, la, half, tall in keep_clear:
        x, y = (int(round(c)) for c in xy(lo, la))
        busy[max(0, y - tall):y + 3, max(0, x - half):x + half + 1] = True
    rail = rail_points()
    for x, y in rail:
        busy[int(y) - 2:int(y) + 4, int(x) - 2:int(x) + 3] = True

    # the railway
    last = None
    along = 0
    steps = np.vstack([rail, rail[:1]])
    for (x0, y0), (x1, y1) in zip(steps, steps[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for i in range(n):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            if (x, y) == last or not land[y, x]:
                continue
            last = (x, y)
            along += 1
            p.dot(x, y, "#6b4c42" if along % 3 else "#e9d9b0")
            if land[y + 1, x]:
                p.dot(x, y + 1, "#54803f" if along % 3 else "#8a6a55")

    things = []
    # mountains
    for line, size, gap in PEAKS:
        q = [xy(*c) for c in line]
        spots = [q[0]] if len(q) == 1 else []
        for a, b in zip(q, q[1:]):
            n = max(1, int(math.hypot(a[0] - b[0], a[1] - b[1]) / gap))
            spots += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        for x, y in spots:
            for extra in range(2 if size > 1 else 1):
                things.append((y + rng.random() * 5 - 2.5 - extra * 3, x + rng.random() * 5 - 2.5 + extra * 4, "peak", size - extra * (rng.random() < .5)))
    # fields, trees, palms, dunes
    wood = noise2(H, W, 11, 9, 77)
    near = np.zeros((H, W), bool)
    for y, x, *_ in things:
        near[max(0, int(y) - 9):int(y) + 2, max(0, int(x) - 7):int(x) + 8] = True
    for _ in range(26000):
        x, y = int(rng.integers(2, W - 3)), int(rng.integers(8, H - 3))
        if not land[y, x] or deep[y, x] < 3 or busy[y, x] or near[y, x]:
            continue
        la, lo, w = lat[y, x], lon[y, x], wood[y, x]
        kind = None
        if (desert[y, x] and not (lo < -12 and la > 27)) or la < 13.5:
            kind = "palm" if (w > .70 and rng.random() < .28) else "dune" if (w < .36 and rng.random() < .25) else None
        elif lo < -12 and la > 60:
            kind = "rock" if w > .62 and rng.random() < .3 else None
        elif 44.5 < la < 55.5 and w < .34 and rng.random() < .4:
            kind = "field"
        elif w > (.60 if la < 43 else .47 if la < 57 else .32) and la < 68.5:
            kind = "pine" if la > 56 or (la > 45.5 and rng.random() < .33) else "cypress" if la < 44.5 and rng.random() < .4 else "tree"
        if not kind:
            continue
        rx, ry = (6, 5) if kind == "field" else (7, 5) if kind == "dune" else (3, 3)
        if near[max(0, y - ry):y + ry, max(0, x - rx):x + rx].any():
            continue
        near[y - 2:y + 1, x - 2:x + 3] = True
        things.append((y, x, kind, 0))

    warm = lambda x, y: lat[min(H - 1, int(y)), min(W - 1, max(0, int(x)))] < 43.4
    for y, x, kind, size in sorted(things, key=lambda t: (t[2] != "field", t[2] != "dune", t[0])):
        x, y = int(x), int(y)
        if not (0 <= x < W and 10 <= y < H - 2) or not land[y, x]:
            continue
        if kind == "peak":
            h = {1: 6, 2: 9, 3: 12}.get(size, 6)
            if busy[max(0, y - 3):y + 1, max(0, x - 3):x + 4].any():
                continue
            lean = rng.random() * .5
            for r in range(h):
                half = int(r * .78)
                for i in range(-half, half + 1):
                    if not (0 <= x + i < W):
                        continue
                    left = i <= -1 + lean * r * .3
                    if r == h - 1 and (x + i * 3) % 4 == 0:
                        continue            # a softer foot
                    snow = r < h * .40 + (1 if (i * 3 + x) % 5 < 2 else 0) and size > 1
                    p.dot(x + i, y - h + 1 + r, ("#ffffff" if left else "#bccbe8") if snow else ("#978ea9" if left else "#605b84"))
        elif kind in ("tree", "pine", "cypress", "palm", "rock"):
            art = {"tree": [".aa.", "aaab", "aabb", ".bb.", ".c.."], "pine": ["..a..", "..a..", ".aab.", ".aab.", "aaabb", "..c.."],
                   "cypress": [".a.", ".a.", "aab", "aab", "aab", ".c."], "palm": ["a.a.a", ".aba.", "a.c.b", "..c..", "..c.."], "rock": [".a..", "aab."]}[kind]
            tone = {"tree": ("#3f9147", "#2c6f3c") if not warm(x, y) else ("#7f9a3d", "#5f7a30"), "pine": ("#2f7a4e", "#1f5c40"), "cypress": ("#3f7a42", "#2a5a34"),
                    "palm": ("#4f9a46", "#2f7340"), "rock": ("#8b8b93", "#5b5b66")}[kind]
            p.rows(x - 2, y - len(art) + 1, art, {"a": tone[0], "b": tone[1], "c": "#5a4030"})
        elif kind == "field":
            c = [("#d8c25a", "#c3a945"), ("#a8d35e", "#8fbf4c"), ("#e3cf72", "#cdb457"), ("#b9a24e", "#9f8a40")][int(rng.integers(0, 4))]
            for j in range(4):
                for i in range(7):
                    if land[min(H - 1, y - j), min(W - 1, x - 3 + i)]:
                        p.dot(x - 3 + i, y - j, c[(i + (j > 1)) % 2])
        elif kind == "dune":
            for i, o in enumerate((1, 0, 0, 0, 1, 2)):
                p.dot(x - 3 + i, y + o, "#c79c55")
                p.dot(x - 3 + i, y + o - 1, "#fbe9b4")

    day = p
    # the same land in shadow, keeping a hint of trees and mountains
    lum = (day.a[..., :3].astype(float) @ np.array([.3, .59, .11])) / 255
    dark = Px(W, H)
    dark.a = day.a.copy()
    dark.fill(land, dither(np.clip((lum - .28) * .75, 0, 1), SHADE, 1.4))
    dark.fill(land & (deep < 1.5), "#7486a6")
    dark.fill(border, "#5b6b8f")
    dark.fill(cliff, "#262e47")
    ids_out = np.where(cliff, above, ids)

    # spots where the sea glitters
    glints = []
    for gy in range(4, H - 3, 9):
        for gx in range(2, W - 7, 14):
            x, y = int(gx + rng.integers(0, 9) + (gy // 9 % 2) * 6), int(gy + rng.integers(0, 6))
            if x + 5 < W and y + 1 < H and far[y, x + 2] > 5 and far[y, min(W - 1, x + 5)] > 5:
                glints += [x, y]
    return day, dark, ids_out, names, glints, rail


def build(keep_clear):
    day, dark, ids, names, glints, rail = draw(keep_clear)
    day.save(ROOT / "img" / "world-day.png")
    dark.save(ROOT / "img" / "world-shade.png")
    # which country each pixel belongs to: kept inside world.js, so the page also works when opened straight from a folder
    raw = io.BytesIO()
    Image.fromarray(ids.astype(np.uint8), "L").save(raw, "PNG", optimize=True)
    iso = json.load(open(Path(__file__).parent / "data" / "iso.json"))
    shapes_ = json.load(open(Path(__file__).parent / "data" / "countries-50m.json"))["objects"]["countries"]["geometries"]
    code = {g["properties"]["name"]: iso.get(g.get("id") or "", "") for g in shapes_}
    code["Kosovo"] = "XK"
    data = dict(w=W, h=H, scale=SCALE, west=LON0, north=LAT1, names=[None] + names, codes=[""] + [code.get(n, "") for n in names], glints=glints,
                rail=[round(float(v), 1) for q in rail for v in q], ids="data:image/png;base64," + base64.b64encode(raw.getvalue()).decode())
    (ROOT / "js" / "world.js").write_text("// Made by tools/world.py. Do not edit by hand.\nwindow.WORLD = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("world", W, H, len(names), "countries,", len(glints) // 2, "glints,", len(rail), "rail points")


if __name__ == "__main__":
    build([])
