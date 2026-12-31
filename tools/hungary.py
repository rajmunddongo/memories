"""Draws the map of Hungary: the one that opens when somebody taps the country on the world map.

It shows eight times as much detail as world.py, in the same colours. The country lies like a slab of land among its
neighbours, who stay in shadow. Writes
  img/hungary/land-winter.png, -spring, -summer, -autumn
  img/hungary/sprites.png                                everything that stands on it
and js/hungary.js with the numbers the page needs. What stands where is read from js/places.js and js/magyar.js, so that
no tree grows in front of it.
Borders, rivers and lakes: Natural Earth, public domain (data/hungary.json is the part around Hungary).
"""
import base64
import io
import json
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

import folk
import goodies
import night
import tales
import towns
from pixelkit import Px, dither, noise2
from seasons import recoloured, snowed, turned
from world import SEASONS, SHADE, SNOW, SNOWY, TREES, merc

ROOT = Path(__file__).resolve().parent.parent
DATA = json.load(open(Path(__file__).parent / "data" / "hungary.json"))
SCALE = 64                     # art pixels per degree of longitude
LON0, LON1, LAT0, LAT1 = 12.6, 26.4, 43.2, 50.9
W, H = int((LON1 - LON0) * SCALE), int((merc(LAT1) - merc(LAT0)) * SCALE)
CLIFF = 5                      # how high the slab stands above its neighbours


def xy(lon, lat):
    return (lon - LON0) * SCALE, (merc(LAT1) - merc(lat)) * SCALE


# the mountains, one by one: where the foot stands and how high they are (art pixels)
MOUNTAINS = [
    (16.66, 47.4, 12), (16.78, 47.33, 9),                                                             # Kőszeg
    (17.62, 47.31, 18), (17.6, 47.1, 11), (18.02, 47.3, 17), (18.14, 47.46, 12),                      # Bakony
    (18.3, 47.52, 13), (18.88, 47.58, 9),                                                             # Vértes, Pilis
    (18.96, 47.93, 16), (19.1, 47.89, 12), (18.92, 47.84, 9),                                         # Börzsöny
    (19.78, 47.98, 17), (20.0, 48.02, 22), (20.22, 48.0, 18),                                         # Mátra
    (20.44, 48.16, 17), (20.7, 48.24, 15), (20.52, 48.06, 14),                                        # Bükk
    (20.84, 48.44, 13), (21.0, 48.42, 12),                                                            # Aggtelek
    (21.18, 48.34, 16), (21.33, 48.42, 19), (21.46, 48.35, 14), (21.34, 48.27, 11),                   # Zemplén
    (17.94, 46.2, 14), (18.14, 46.24, 16), (18.36, 46.2, 14),                                         # Mecsek
    (18.3, 45.9, 10), (18.44, 45.89, 8),                                                              # Villány
]
ABROAD = [  # the same for the neighbours: the Alps, the Carpathians and so on
    ([(12.8, 47.1), (13.8, 47.2), (15, 47.5), (15.7, 47.7)], 24, 15), ([(13, 46.6), (14.5, 46.45), (15.4, 46.5)], 19, 15), ([(12.8, 47.6), (14, 47.65), (15.2, 47.8)], 18, 15), ([(15.9, 47.35), (16, 47)], 12, 12),
    ([(18.9, 49.15), (19.7, 49.2), (20.4, 49.2)], 24, 13), ([(18.7, 48.85), (19.6, 48.9), (20.3, 48.9)], 18, 13), ([(18.7, 48.5), (19.5, 48.55), (20.5, 48.75)], 12, 13), ([(17.2, 48.4), (18.1, 48.9)], 12, 13), ([(17.6, 49.4), (18.6, 49.6)], 12, 14), ([(21.6, 49.2), (22.6, 49.1), (23.6, 48.6), (24.4, 48.2), (24.8, 47.7), (25.4, 47.1), (25.8, 46.5), (25.9, 45.9)], 18, 15),
    ([(22.6, 46.8), (23.1, 46.5)], 16, 14), ([(22.6, 46.3), (23.2, 46.2)], 13, 14), ([(22.4, 45.3), (23.4, 45.4), (24.5, 45.6), (25.4, 45.5)], 24, 14), ([(21.9, 45.1), (22.3, 44.7)], 13, 14), ([(15.2, 45), (16, 44.4), (17, 43.9), (18.2, 43.5)], 17, 16), ([(16.6, 45.5), (17.7, 45.5)], 9, 14), ([(17.5, 44.6), (18.6, 44.1), (19.6, 43.7)], 14, 17), ([(20.6, 43.6), (21.6, 43.5)], 12, 16),
    ([(14.4, 49), (13.4, 49.4)], 12, 15), ([(15.6, 50.7), (16.6, 50.3), (17.2, 50.1)], 14, 14),
]
VINES = [(21.34, 48.1), (20.42, 47.98), (18.42, 45.85), (18.72, 46.4), (17.48, 46.84), (17.62, 46.88), (16.62, 47.62), (18.2, 47.42), (19.35, 46.35), (19.88, 47.8)]
PUSZTA = [(21.05, 47.52, .30), (19.3, 46.85, .22), (19.7, 46.62, .20)]
WIDE = {"Danube": 2.1, "Donau": 2.1, "Tisa": 1.5, "Drau": 1.1, "Mur": 1.1}       # half the width of the large rivers
SMALL = [[(18.96, 47.8), (19.09, 47.75), (19.12, 47.66), (19.07, 47.6)], [(20.62, 47.62), (20.78, 47.55), (20.86, 47.47)]]
RAIL = [(19.12, 47.44), (18.75, 47.28), (18.43, 47.13), (18.14, 46.86), (17.86, 46.79), (17.5, 46.66), (17.2, 46.5), (17.02, 46.42), (17.4, 46.32), (17.85, 46.33), (18.2, 46.4), (18.55, 46.22), (18.95, 46.13), (19.5, 46.18), (20.0, 46.2),
        (20.45, 46.32), (20.75, 46.55), (21.1, 46.72), (21.45, 47.05), (21.62, 47.42), (21.78, 47.72), (21.6, 47.93), (21.15, 48.0), (20.75, 47.98), (20.5, 47.8), (20.1, 47.72), (19.7, 47.62), (19.4, 47.55), (19.12, 47.44)]


def balaton(ring):
    """The Hungarian sea is drawn wider than it is: there has to be room for everybody in it."""
    a, b = (17.25, 46.71), (18.14, 47.05)
    ux, uy = b[0] - a[0], (merc(b[1]) - merc(a[1]))
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    out = []
    for lon, lat in ring:
        dx, dy = lon - a[0], merc(lat) - merc(a[1])
        along, across = dx * ux + dy * uy, -dx * uy + dy * ux
        across = across * 2.3 - .02
        x, y = a[0] + along * ux - across * uy, merc(a[1]) + along * uy + across * ux
        out.append(((x - LON0) * SCALE, (merc(LAT1) - y) * SCALE))
    return out


def raster(rings, k=4):
    im = Image.new("1", (W * k, H * k))
    d = ImageDraw.Draw(im)
    for q in rings:
        d.polygon([(x * k, y * k) for x, y in q], fill=1)
    a = np.asarray(im).reshape(H, k, W, k).mean((1, 3))
    return a > .5


def strip(line, half):
    """Everything within half its width of a line."""
    m = np.ones((H, W), bool)
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for i in range(n + 1):
            x, y = int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n))
            if 0 <= x < W and 0 <= y < H:
                m[y, x] = False
    return nd.distance_transform_edt(m) <= half


def along(line, gap, rng, stray=.35):
    q = [xy(*c) for c in line]
    if len(q) == 1:
        return [q[0], (q[0][0] + gap * .8, q[0][1] + 2)]
    out = []
    for a, b in zip(q, q[1:]):
        n = max(1, int(math.hypot(a[0] - b[0], a[1] - b[1]) / gap))
        out += [(a[0] + (b[0] - a[0]) * i / n + (rng.random() - .5) * gap * stray, a[1] + (b[1] - a[1]) * i / n + (rng.random() - .5) * gap * stray) for i in range(n)]
    return out + [q[-1]]


def ground():
    """What is where, the same in every season."""
    names, ids = [None], np.zeros((H, W), np.uint8)
    for name in sorted(DATA["land"]):
        names.append(name)
        ids[raster([[xy(*p) for p in ring] for ring in DATA["land"][name]]) & (ids == 0)] = len(names) - 1
    home = ids == names.index("Hungary")
    seams = (ids == 0) & (nd.maximum_filter(ids, 3) > 0) & (nd.minimum_filter(np.where(ids == 0, 99, ids), 3) < 99)        # hairlines between two countries
    fill = nd.distance_transform_edt(ids == 0, return_distances=False, return_indices=True)
    ids = np.where(seams, ids[tuple(fill)], ids)
    home = ids == names.index("Hungary")
    water, large = np.zeros((H, W), bool), np.zeros((H, W), bool)
    for name, line in DATA["rivers"]:
        half = WIDE.get(name, .55)
        m = strip([xy(*p) for p in line], half)
        water |= m
        large |= m & (half > 1)
    for line in SMALL:
        water |= strip([xy(*p) for p in line], .55)
    lake = np.zeros((H, W), bool)
    for name, ring in DATA["lakes"]:
        lake |= raster([balaton(ring) if name == "Lake Balaton" else [xy(*p) for p in ring]])
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    x, y = xy(18.6, 47.21)
    lake |= ((xx - x - (yy - y) * -1.6) / 5.5) ** 2 + ((yy - y) / 1.7) ** 2 <= 1               # Lake Velence
    return dict(ids=ids, names=names, home=home, river=water & ~lake, large=large & ~lake, lake=lake)



MOUNTAIN = {  # rock and woods: on the ridge, in the light, in the shade, in the dark; the trees at the foot; the line around it all
    "summer": (["#f6ead0", "#d9c5a0", "#9c887c", "#77676a"], ["#a5dc68", "#74bd55", "#3f8d4c", "#2b6d45"], ["#44a04e", "#1b5a3d"], "#29394c"),
    "spring": (["#fbf1d6", "#decba8", "#a38f82", "#7d6e6e"], ["#bdec76", "#8ad05a", "#4d9e50", "#357d48"], ["#5cb352", "#256b41"], "#2c3f50"),
    "autumn": (["#f7e6c0", "#d5b98c", "#99806e", "#745e5a"], ["#f7cf63", "#e6a03f", "#b4642f", "#8c472c"], ["#d07a30", "#7f3a28"], "#432e3a"),
    "winter": (["#ffffff", "#f1f7fd", "#a9bddf", "#849bc6"], ["#ffffff", "#e3ecf7", "#9db3d4", "#7b93bc"], ["#6f9a9c", "#355c6e"], "#46597f"),
}


def pine(p, x, y, c, snow=None):
    """A tree of 3 x 5."""
    light, dark = c
    for i, j, k in ((0, -4, light), (-1, -3, light), (0, -3, dark), (0, -2, light), (1, -2, dark), (-1, -2, light), (-1, -1, light), (0, -1, dark), (1, -1, dark)):
        p.dot(x + i, y + j, k)
    if snow:
        p.dot(x, y - 4, snow)
        p.dot(x - 1, y - 2, snow)


def mountain(p, x, y, h, season, seed):
    """Rock above, woods below, light from the left; a zigzag ridge between the two sides, and trees at the foot."""
    rock, wood, tree, edge = MOUNTAIN[season]
    r = np.random.default_rng(seed)
    def slope():
        """How far a side has come out in each row: steep at the top, a shoulder on the way, wide at the foot."""
        w, out, sill = 0., [0], int(h * r.uniform(.3, .62))
        for j in range(1, h):
            q = j / h
            w += (.8 if q < .3 else 1.05 if q < .7 else 1.3) * (1.9 if j == sill else .45 if sill < j < sill + h * .16 else 1)
            out.append(int(round(w)))
        return out
    left, right = slope(), slope()
    ridge, at, way, leg = [0], 0., r.choice([-1, 1]), max(3, h // 5)
    for j in range(1, h):
        if j % leg == 0:
            way = -way
        at += way * .85 + .12
        ridge.append(int(round(np.clip(at, -left[j] * .5, right[j] * .5))))
    line = h * (.5 if h > 12 else .42)
    wave = lambda i: (0, 1, 2, 1, 0, 2)[(i + 60) % 6]
    gully = r.uniform(.45, .62)
    for j in range(h):
        v = y - h + 1 + j
        for i in range(-left[j], right[j] + 1):
            lit = i <= ridge[j]
            high = j < line + wave(i) - 2 * (not lit)
            tone = 1 if lit else 2
            if lit and i == ridge[j] and j < h * .8:
                tone = 0
            k = j - h * .4
            if not lit and k > 0 and i > right[j] - k * .55:
                tone = 3
            if lit and k > 1 and -left[j] * gully - k * .16 < i <= -left[j] * gully + k * .1:
                tone = 2
            p.dot(x + i, v, (rock if high else wood)[tone])
        p.dot(x - left[j] - 1, v, edge)
        p.dot(x + right[j] + 1, v, edge)
    p.dot(x, y - h, edge)
    white = "#ffffff" if season == "winter" else None
    at = -left[-1] + int(r.integers(0, 3))
    while at < right[-1]:
        pine(p, x + at, y + 1 + int(r.integers(0, 3)), tree, white)
        at += int(r.integers(3, 8))
    for t in range(h // 6):
        j = int(h * r.uniform(.72, .86))
        pine(p, x + int(r.integers(-left[j] + 2, right[j] - 1)), y - h + 1 + j, tree, white)


def far_mountain(p, x, y, h):
    """A far mountain of the neighbours, in shadow."""
    for r in range(h):
        half = int(r * .82)
        for i in range(-half, half + 1):
            if r > h - 2 and (x + i * 3) % 4 == 0:
                continue
            left, cap = i < r * .16 - 1 + (r % 4 == 0), r < h * .36 + ((i * 3 + x) % 5 < 2) * 2 - 1
            p.dot(x + i, y - h + 1 + r, ("#a3b2d6" if left else "#7888b0") if cap else ("#5a688f" if left else "#39425f"))


VILLAGES = [["......k......", "......w......", ".rrr.kwk.rrr.", "rrrRRwwsrrrRR", "wdwssdwswdwss"], ["..rrrR..k....", ".rrrrRR.w....", ".wdwwss.wrrR.", "..rrrR.wwsrrR", ".rrrrRRwdswds"], [".rrR....rrrR.", "rrrRR..rrrrRR", "wdwss..wdwwss"]]
FIELD = [["abababababab", "abababababab", "abababababab", "abababababab", "abababababab", "abababababab"], ["aaaaaaaaaaaa", "bbbbbbbbbbbb", "aaaaaaaaaaaa", "bbbbbbbbbbbb", "aaaaaaaaaaaa", "bbbbbbbbbbbb"]]


def slab(p, home, river, cold, grass, falls):
    """The edge of the land: earth below it, a dark line around it, a shadow on whatever lies next to it. falls: where rivers leave."""
    h, w = home.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    p.fill(home & (nd.distance_transform_edt(home) < 1.5) & ~river, "#f4f8fd" if cold else grass)
    below = np.zeros((h, w), int)
    for k in range(CLIFF, 0, -1):
        below[np.roll(home, k, 0) & ~home] = k
    shadow = nd.shift(home.astype(float), (CLIFF + 4, 3), order=0) > .5
    p.fill(shadow & ~home, p.a[..., :3].astype(float) * .68)
    earth = {1: "#eccb8d", 2: "#d3a565", 3: "#b98650", 4: "#9b6b43", 5: "#7b5239"}
    fall, near = np.zeros((h, w), bool), np.zeros((h, w), bool)
    for x, y in falls:
        near |= np.hypot(xx - x, yy - y) < 14
    for k, c in earth.items():
        m = below == k
        p.fill(m, c)
        p.fill(m & ((xx.astype(int) * 7 + k * 3) % 11 < 2) & (k > 1), earth[min(5, k + 1)])
        fall |= m & np.roll(home & river, k, 0) & near
    p.fill(fall, np.where((xx + yy)[..., None] % 3 < 1, rgb3("#eefaff"), rgb3("#8fd0ea")))
    solid = home | (below > 0)
    p.fill(nd.binary_dilation(solid) & ~solid, "#1c2040")
    return below, shadow, solid


def draw(season, g, clear=()):
    """clear: boxes (x, y, half width, height) of what will stand on the map."""
    C, own, rng = SEASONS[season], np.random.default_rng(5), np.random.default_rng(23)
    cold = season == "winter"
    home, ids, lake, river = g["home"], g["ids"], g["lake"] & g["home"], g["river"]
    land = home & ~lake & ~river
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    peaks, high = [], np.zeros((H, W))                                             # the mountains, and the wooded country around them
    for lo, la, h in MOUNTAINS:
        x, y = (int(round(c)) for c in xy(lo, la))
        # nobody is to stand in the middle of a slope: things stand in front of a mountain or behind it
        if any(abs(a - x) < half * .7 + h * .6 and y - h * .8 < b < y + 2 for a, b, half, tall in clear):
            if season == "summer":
                print("no room for the mountain at", lo, la)
            continue
        peaks.append((y, x, "mountain", h))
        high = np.maximum(high, np.clip(1.3 - np.hypot((xx - x) / (h * 1.9), (yy - y + h * .2) / (h * 1.05)), 0, 1))
    broad, fine = noise2(H, W, 26, 20, 3), noise2(H, W, 7, 6, 8)
    mix = broad * .55 + fine * .45
    p = Px(W, H, SHADE[1])

    # the neighbours, in shadow
    p.fill(ids > 0, dither(np.clip(.08 + .55 * mix, 0, 1), SHADE, 1.6))
    sea = ids == 0
    p.fill(sea, dither(np.clip(1 - nd.distance_transform_edt(sea) / 40, 0, 1) * .8, ["#1d3553", "#22405f", "#2a4d6e"], 1.6))
    p.fill(sea & (nd.distance_transform_edt(sea) < 1.5), "#56799a")
    right, down = np.roll(ids, -1, 1), np.roll(ids, -1, 0)
    p.fill((ids > 0) & (((right != ids) & (right > 0)) | ((down != ids) & (down > 0))), "#6b7ba0")
    p.fill(river & ~home, "#2f5580")
    p.fill(g["large"] & ~home, "#35608f")
    p.fill(g["lake"] & ~home, "#35608f")

    # the country: the plain is flat and bright, the west and the north are hilly and wooded
    slope = nd.gaussian_filter(broad * 1.2 + high * 1.6 + fine * .25, 1.6)
    relief = np.clip((np.roll(slope, -2, (0, 1)) - np.roll(slope, 2, (0, 1))) * 3.4, -.4, .4)
    lon = xx / SCALE + LON0
    west = np.clip((18.95 - lon) * 1.4, 0, 1)
    bright = np.clip(.62 + .5 * (mix - .5) - .26 * west - relief * (.35 + .65 * np.maximum(west, high)), 0, 1)
    p.fill(home, dither(bright, C["lush"], 2.0))
    dry = np.zeros((H, W))
    for lo, la, r in PUSZTA:
        x, y = xy(lo, la)
        dry = np.maximum(dry, 1 - np.hypot(xx - x, (yy - y) * 1.15) / (r * SCALE))
    p.fill(land & (dry + (fine - .5) * .9 > np.where(lon > 19.05, .22, .6)), dither(np.clip(.2 + .8 * mix, 0, 1), C["dry"], 2.0))
    woods = land & (high + (fine - .5) * .5 > .42)
    p.fill(woods, dither(np.clip(.3 + .8 * (mix - .5) - relief * 1.2, 0, 1), C.get("litter", C["lush"][:3]), 2.0))
    snowy = land if cold else np.zeros_like(land)
    p.fill(snowy, dither(np.clip(.55 + .9 * (mix - .5) - relief * 1.1, 0, 1), SNOW, 1.9))

    # water
    shore = nd.distance_transform_edt(~lake)
    flow = C["river"] if cold else C["sea"][2]
    p.fill(home & (shore > 0) & (shore < 1.5), "#7f9cc0" if cold else C["beach"])
    inner = nd.distance_transform_edt(lake)
    p.fill(lake, dither(np.clip(1 - inner / 6.5 + (fine - .5) * .3, 0, 1), ["#93c6de", "#b4dcec", "#d8f0f8"] if cold else [C["sea"][2], C["sea"][3], C["sea"][4]], 1.6))
    p.fill(home & river, flow)
    big = home & g["large"]
    p.fill(big, "#8fc3dc" if cold else C["sea"][1])
    p.fill(big & (np.roll(~g["large"], 1, 0) | np.roll(~g["large"], 1, 1)), "#c9e8f2" if cold else C["sea"][3])
    bank = land & nd.binary_dilation(big)
    p.fill(bank, p.a[..., :3].astype(float) * (np.array([.86, .9, .95]) if cold else .84))

    below, shadow, solid = slab(p, home, river, cold, C["lush"][3], [xy(18.85, 45.92), xy(20.2, 46.13)])      # the Danube and the Tisza leave

    busy = lake | nd.binary_dilation(river & home, iterations=2) | ~home
    for x, y, half, tall in clear:
        busy[max(0, y - tall):y + 3, max(0, x - half):x + half + 1] = True
    rail = rail_points()
    for x, y in rail:
        busy[int(y) - 2:int(y) + 4, int(x) - 2:int(x) + 3] = True
    railway(p, rail, C, home, cold)

    things = list(peaks)
    for line, size, gap in ABROAD:
        for x, y in along(line, gap, rng, .5):
            things += [(y, x, "peak", size - rng.integers(0, 5)), (y + 7, x + gap * .5, "peak", size * .7 - rng.integers(0, 3))]
    near = np.zeros((H, W), bool)

    def free(x, y, rx, up):
        return not (near[max(0, y - up):y + 2, max(0, x - rx):x + rx + 1].any() or busy[max(0, y - up):y + 2, max(0, x - rx):x + rx + 1].any())

    def take(x, y, rx, up):
        near[max(0, y - up):y + 2, max(0, x - rx):x + rx + 1] = True

    for y, x, kind, size in things:
        if kind == "mountain":
            take(x, y + 3, int(size * 1.1), size)
    for lo, la in VINES:
        x, y = (int(round(c)) for c in xy(lo, la))
        if free(x, y, 8, 7):
            take(x, y, 8, 7)
            things.append((y, x, "vines", 0))
    for _ in range(900):
        if sum(t[2] == "village" for t in things) > 26:
            break
        x, y = int(rng.integers(0, W)), int(rng.integers(0, H))
        if home[y, x] and high[y, x] < .3 and free(x, y, 9, 8) and all(abs(t[0] - y) + abs(t[1] - x) > 34 for t in things if t[2] == "village"):
            take(x, y, 8, 6)
            things.append((y, x, "village", int(rng.integers(0, 3))))
    for gy in range(4, H - 4, 4):                                                  # the woods: one little tree next to the other
        for gx in range(2, W - 3, 5):
            x, y = gx + gy // 4 % 2 * 2 + int(rng.integers(0, 3)), gy + int(rng.integers(0, 3))
            if woods[y, x] and high[y, x] + (fine[y, x] - .5) > .5 and not busy[y - 4:y + 2, x - 1:x + 2].any() and not any(k == "vines" and abs(a - y) < 9 and abs(b - x) < 10 for a, b, k, h in things):
                things.append((y, x, "fir", 0))
                take(x, y, 1, 3)
    grove = noise2(H, W, 15, 12, 77)
    for _ in range(9000):
        x, y = int(rng.integers(2, W - 3)), int(rng.integers(8, H - 3))
        if ids[y, x] == 0:
            continue
        if not home[y, x]:
            if grove[y, x] > .56 and not near[y - 3:y + 1, x - 2:x + 3].any() and below[y, x] == 0 and not shadow[y, x]:
                take(x, y, 2, 2)
                things.append((y, x, "far", 0))
            continue
        plain = high[y, x] < .22 and dry[y, x] < .1
        if plain and grove[y, x] < .5 and rng.random() < (.9 if lon[y, x] > 18.9 else .35) and free(x, y, 6, 5):
            crop = int(rng.integers(0, 8))                                         # one field, and often others next to it
            for dx, dy in ((0, 0), (13, 0), (0, 7), (13, 7)):
                u, v = min(W - 9, x + dx), min(H - 3, y + dy)
                if (dx or dy) and rng.random() < .45 or not free(u, v, 6, 5) or high[v, u] > .25 or not home[v - 5:v + 1, u - 6:u + 6].all():
                    continue
                things.append((v, u, "field", (crop + dx + dy) % 8))
            for dx, dy in ((0, 0), (13, 0), (0, 7), (13, 7)):
                if any(t[0] == min(H - 3, y + dy) and t[1] == min(W - 9, x + dx) and t[2] == "field" for t in things[-4:]):
                    take(min(W - 9, x + dx), min(H - 3, y + dy), 6, 5)
        elif (high[y, x] > .3 or grove[y, x] > (.6 if lon[y, x] > 18.9 else .52)) and dry[y, x] < .1 and free(x, y, 2, 3):
            take(x, y, 2, 2)
            things.append((y, x, "pine" if high[y, x] > .5 and rng.random() < .4 else "tree", 0))

    for y, x, kind, size in sorted(things, key=lambda t: (t[2] in ("field", "vines") and -1 or 0, t[0])):
        x, y = int(x), int(y)
        if kind == "mountain":
            mountain(p, x, y, size, season, x * 7 + y)
        elif kind == "peak":
            if not nd_any(solid, x, y, int(size)) and ids[min(H - 1, y), min(W - 1, max(0, x))]:
                far_mountain(p, x, y, int(size))
        elif kind == "far":
            p.rows(x - 1, y - 2, [".a.", "aab", ".b."], {"a": "#4c5a80", "b": "#2f3857"})
        elif kind == "fir":
            pine(p, x, y, MOUNTAIN[season][2], "#ffffff" if cold else None)
        elif kind in ("tree", "pine"):
            leaves = C["trees"][int(own.integers(0, len(C["trees"])))] if kind == "tree" else ("#2f7a4e", "#1f5c40")
            art = (SNOWY if cold else TREES)[kind]
            p.rows(x - 2, y - len(art) + 1, art, {"a": leaves[0], "b": leaves[1], "c": "#5a4030", "w": "#ffffff", "s": "#b9cde4"})
        elif kind == "village":
            p.rows(x - 6, y - len(VILLAGES[size]) + 1, VILLAGES[size], dict(k="#7a4a38", w="#fff6df", s="#d9cdb4", d="#6b4636", r="#ffffff" if cold else "#e0604a", R="#c9d8ec" if cold else "#b5423a"))
        elif kind == "vines":
            for j in range(7):
                for i in range(-7, 8):
                    row = (i + j) % 3 == 0
                    p.dot(x + i, y - j, {"winter": ("#8b6f63", "#e6eff9"), "spring": ("#5fae49", "#c49a63"), "summer": ("#3f9147", "#b98f58"), "autumn": (("#c9402f", "#e8812f")[(i // 3 + j) % 2], "#a8805a")}[season][0 if row else 1])
        elif kind == "field":
            c = C["fields"][size % 4]
            for j, row in enumerate(FIELD[size // 4]):
                for i, ch in enumerate(row):
                    tone = c[ch == "b"]
                    if cold:
                        tone = ("#f4f8fd", "#c3d3e8")[ch == "b"]
                    elif season == "summer" and size in (2, 5):                    # sunflowers
                        tone = "#8a5a1e" if (i * 2 + j) % 5 == 0 else ("#ffd23a", "#f2b92a")[(i + j) % 2]
                    elif season == "spring" and size in (1, 6):                    # rape in flower
                        tone = ("#f7e64f", "#e2ce35")[ch == "b"]
                    p.dot(x - 6 + i, y - 5 + j, tone)
            if season == "autumn" and size % 2:                                    # bales of straw
                for i in (-3, 2):
                    p.rect(x + i, y - 3, 2, 2, "#f0d27a"); p.dot(x + i + 1, y - 2, "#c79a45")
    if season in ("spring", "autumn"):                                             # flowers in the meadows, leaves on the ground
        for _ in range(2600):
            x, y = int(own.integers(2, W - 3)), int(own.integers(8, H - 3))
            if land[y, x] and not near[y, x] and not busy[y, x] and fine[y, x] > .5:
                p.dot(x, y, (("#ffffff", "#ffd23a", "#f48fb4", "#fff0f5", "#b98be0") if season == "spring" else ("#e8812f", "#d24a30", "#f0a637"))[int(own.integers(0, 5 if season == "spring" else 3))])
    glints = []
    for gy in range(0, H, 5):
        for gx in range(0, W, 9):
            x, y = gx + int(rng.integers(0, 5)), gy + int(rng.integers(0, 3))
            if y + 1 < H and x + 4 < W and lake[y, x:x + 4].all() and inner[y, x + 1] > 1.5:
                glints += [x, y]
    return p, glints, rail


def rgb3(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def nd_any(mask, x, y, h):
    """Would a mountain of this height reach the slab?"""
    r = int(h * .75)
    return mask[max(0, y - h):y + 4, max(0, x - r):x + r + 1].any()


def rail_points():
    pts, out = [xy(*q) for q in RAIL], []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 4))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    p = np.array(out)
    for _ in range(9):         # round the corners
        p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
    return p


def railway(p, rail, C, home, cold):
    last, along_ = None, 0
    steps = np.vstack([rail, rail[:1]])
    for (x0, y0), (x1, y1) in zip(steps, steps[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for i in range(n):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            if (x, y) == last or not home[y, x]:
                continue
            last = (x, y)
            along_ += 1
            p.dot(x, y, "#6b4c42" if along_ % 3 else "#e9d9b0")
            p.dot(x, y + 1, C["under_rail"] if along_ % 3 else "#8a6a55")



# ------------------------------------------------------------------ everything that stands on the map
WALKERS = ["buso", "csikos", "matyas", "matyi", "pig", "stag", "oldcar", "citytram"]                                   # they go both ways
OPEN_AIR = ["paprika", "kekes", "ninehole", "chainbridge", "citytram", "cave", "bell", "chimneycake", "makosign", "appletree", "climber", "still"]     # snow settles on them, as on the towns


def sprites():
    home, more = towns.sprites(), {**folk.sprites(), **tales.sprites(), **goodies.sprites()}
    s = {**home, **more}
    for n, p in more.items():
        if n.rstrip("0123456789") in WALKERS:
            s[n + "-left"] = p.flipped()
    for n, p in list(s.items()):
        if n in home or n.split("-")[0].rstrip("0123456789") in OPEN_AIR:
            s["winter:" + n] = snowed(p)
        if n in home:
            s["autumn:" + n] = turned(p) if n != "tokaj" else recoloured(p, {towns.FRESH: "#eebb52", towns.LAWN: "#dd8a34", towns.DEEP: "#a9452d"})      # there the vines turn
    return {**s, **night.lamps(s)}


def places(s):
    """What stands where, read from the two lists the page uses: x, y, half the width, height."""
    out = []
    for f, pattern in (("places", r'sprite: "(\w+)"'), ("magyar", r'f: (?:rest\(|\[)"(\w+)"')):
        for line in (ROOT / "js" / f"{f}.js").read_text().splitlines():
            name, at, far = re.search(pattern, line), re.search(r"at: \[([\d.]+), ([\d.]+)\]", line), re.search(r"far: (\d+)", line)
            if name and at and name[1] in s and LON0 < float(at[1]) < LON1 and "country:" not in line:
                x, y = xy(float(at[1]), float(at[2]))
                out.append((int(round(x)), int(round(y)), s[name[1]].w // 2 + 2 + (int(far[1]) if far else 0), s[name[1]].h + 2, name[1]))
    return out


def packed(s):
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
    return sheet, {n: [*spots[n], s[n].w, s[n].h, 1] for n in s}           # the 1 tells the page to look in this sheet


def build():
    folder = ROOT / "img" / "hungary"
    folder.mkdir(exist_ok=True)
    g, s = ground(), sprites()
    sheet, atlas = packed(s)
    sheet.save_sheet(folder / "sprites.png")
    clear = [q[:4] for q in places(s)]
    for season in SEASONS:
        p, glints, rail = draw(season, g, clear)
        p.save(folder / f"land-{season}.png")
    ids = np.where(g["lake"] & g["home"], 0, g["ids"])                     # the lake is nobody's land
    raw = io.BytesIO()
    Image.fromarray(ids.astype(np.uint8), "L").save(raw, "PNG", optimize=True)
    data = dict(w=W, h=H, scale=SCALE, west=LON0, north=LAT1, names=g["names"], codes=[], glints=glints, rail=[round(float(v), 1) for q in rail for v in q],
                ids="data:image/png;base64," + base64.b64encode(raw.getvalue()).decode(), sprites=atlas)
    (ROOT / "js" / "hungary.js").write_text("// Made by tools/hungary.py. Do not edit by hand. sprites: name: [x, y, width, height, 1] in img/hungary/sprites.png\nwindow.HUNGARY = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("hungary", W, H, len(s), "sprites", sheet.w, sheet.h, len(clear), "places")


if __name__ == "__main__":
    build()
