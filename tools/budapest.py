"""Draws the map of Budapest: the one that opens when somebody taps the capital on the map of Hungary.

No street map: the city as one remembers it. The Danube down the middle, the hills of Buda on the left, Pest on the right,
and everything that matters larger than it is. Places are counted in art pixels from the left and the top of the picture.
Writes
  img/budapest/land-winter.png, -spring, -summer, -autumn
  img/budapest/sprites.png                                everything that stands on it
and js/budapest.js with the numbers the page needs. What stands where is read from js/places.js and js/pesti.js.
"""
import base64
import io
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

import goodies
import pesti
import rides
import sights
from hungary import MOUNTAIN, mountain, packed, pine, railway, slab
from pixelkit import Px, dither, noise2, rgb
from seasons import snowed
from world import SEASONS, SHADE, SNOW, SNOWY, TREES

INK, GLASS, LAMP = "#23204a", "#4f5a80", "#ffe9a0"
ROOT = Path(__file__).resolve().parent.parent
W, H = 860, 700

EDGE = [(430, 177), (470, 175), (505, 189), (531, 204), (546, 227), (576, 235), (602, 254), (634, 270), (656, 300), (663, 336), (651, 366), (642, 395), (650, 425), (634, 456), (601, 471), (576, 493), (541, 501), (511, 513), (481, 521),
        (455, 529), (425, 531), (399, 520), (380, 506), (350, 501), (318, 506), (290, 493), (269, 471), (261, 446), (239, 426), (224, 398), (213, 366), (204, 330), (199, 296), (206, 262), (222, 239), (245, 225), (268, 211), (295, 199), (330, 195), (360, 187), (395, 181)]
DANUBE = [(446, 150, 13), (441, 176, 13), (434, 194, 16), (426, 212, 25), (418, 230, 23), (407, 248, 18), (403, 262, 26), (400, 283, 28), (396, 304, 23), (389, 324, 14), (384, 345, 13), (383, 370, 13), (388, 396, 13), (400, 420, 13), (416, 444, 13), (430, 464, 14), (437, 476, 14)]
ARMS = [[(434, 472, 10), (424, 490, 9), (416, 510, 8), (411, 545, 8), (404, 600, 8), (380, 690, 8)], [(440, 474, 8), (455, 490, 7), (464, 508, 6), (469, 545, 6), (476, 600, 6), (470, 690, 6)]]                                         # around Csepel
ISLANDS = [[(392, 258), (402, 244), (412, 258), (415, 280), (410, 298), (399, 311), (389, 298), (387, 278)], [(414, 206), (424, 197), (436, 204), (437, 220), (428, 236), (415, 240), (408, 228)]]                                                     # Margaret Island, Óbuda
HILLS = [(230, 268, 15), (292, 250, 13), (302, 238, 19), (322, 246, 13), (226, 322, 15), (246, 336, 19), (270, 344, 13), (232, 384, 14), (254, 400, 12), (290, 430, 15), (308, 438, 11), (286, 226, 11)]
CASTLE = [(312, 316), (334, 306), (354, 314), (361, 332), (361, 352), (362, 374), (366, 396), (352, 405), (328, 405), (302, 402), (296, 386), (300, 364), (303, 340)]                                                                              # the hill below the castle
CITY = [(420, 296), (450, 272), (490, 262), (530, 270), (560, 290), (596, 350), (612, 390), (596, 430), (560, 452), (520, 474), (480, 490), (452, 480), (430, 448), (408, 410), (399, 370), (402, 330)]                                    # houses, wall to wall
PARK, POND = (592, 322, 50, 34), (566, 339, 15, 5)
ROADS = {  # name: width, points
    "grand": (3, [(412, 306), (440, 302), (476, 312), (508, 336), (530, 368), (536, 400), (526, 432), (500, 458), (470, 474), (446, 478)]),
    "small": (3, [(468, 384), (484, 402), (486, 424), (474, 442), (454, 450), (424, 440)]),
    "andrassy": (3, [(470, 386), (508, 362), (556, 326)]), "rakoczi": (3, [(400, 416), (440, 420), (486, 418), (536, 410), (580, 402), (640, 396)]), "ulloi": (3, [(474, 442), (520, 456), (572, 462), (630, 452)]),
    "vaci": (3, [(446, 302), (454, 276), (468, 240), (480, 200)]), "quay": (2, [(418, 296), (406, 326), (400, 350), (399, 372), (404, 396), (416, 420), (432, 444), (448, 464)]),
    "buda": (2, [(400, 200), (392, 226), (380, 256), (369, 286), (370, 312), (369, 344), (367, 372), (372, 398)]), "west": (2, [(371, 312), (344, 300), (316, 292), (290, 290), (262, 300)]), "south": (2, [(392, 452), (376, 466), (350, 470), (318, 476), (290, 470)]),
    "liget": (2, [(556, 326), (590, 306), (626, 312)]),
}
RAIL = [(222, 296), (238, 286), (258, 284), (280, 276), (300, 262), (316, 264), (318, 278), (304, 290), (288, 304), (282, 322), (286, 342), (276, 356), (256, 354), (236, 346), (220, 344), (214, 326), (214, 308)]                      # the Children's Railway


def raster(points, k=4):
    im = Image.new("1", (W * k, H * k))
    ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in points], fill=1)
    return np.asarray(im).reshape(H, k, W, k).mean((1, 3)) > .5


def smooth(points, n=8, closed=True):
    """rounds the corners of a hand-drawn line"""
    p = np.array(points, float)
    out, m = [], len(p)
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] if closed else p[min(m - 1, max(0, i + k))] for k in (-1, 0, 1, 2))
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [p[-1]]


def stream(points, k=4):
    """a river: x, y, half its width"""
    im = Image.new("1", (W * k, H * k))
    d = ImageDraw.Draw(im)
    for x, y, r in smooth(points, 24, False):
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=1)
    return np.asarray(im).reshape(H, k, W, k).mean((1, 3)) > .5


def path(points, width, k=4):
    im = Image.new("1", (W * k, H * k))
    d, q = ImageDraw.Draw(im), smooth(points, 8, False)
    d.line([(x * k, y * k) for x, y in q], fill=1, width=int(width * k), joint="curve")
    return np.asarray(im).reshape(H, k, W, k).mean((1, 3)) > .5


def ground():
    """What is where, the same in every season."""
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    n = noise2(H, W, 9, 9, 41)
    home = raster([(x, y) for x, y in smooth(EDGE)])
    rough = nd.distance_transform_edt(home) - nd.distance_transform_edt(~home) + (n - .5) * 7
    home = rough > 0
    river = stream(DANUBE) | stream(ARMS[0]) | stream(ARMS[1])
    for i in ISLANDS:
        river &= ~raster(smooth(i))
    pond = ((xx - POND[0]) / POND[2]) ** 2 + ((yy - POND[1]) / POND[3]) ** 2 <= 1
    park = ((xx - PARK[0]) / PARK[2]) ** 2 + ((yy - PARK[1]) / PARK[3]) ** 2 + (n - .5) * .5 <= 1
    town = raster(smooth(CITY))
    city = nd.distance_transform_edt(town) - nd.distance_transform_edt(~town) + (n - .5) * 12 > 0
    roads = np.zeros((H, W), bool)
    for w, line in ROADS.values():
        roads |= path(line, w)
    return dict(home=home, river=river, pond=pond & home, park=park & ~river, city=city & home & ~river & ~park, roads=roads & home & ~river, castle=raster(smooth(CASTLE)))


HOUSES = [["..rrr..", ".rrrrR.", "rrrrrRR", "wwwwwss", "wdwdwss", "wwwwwss", "wDwdwss"], [".rrrrrR.", "rrrrrrRR", "wwwwwwss", "wdwdwdss", "wwwwwwss", "wdwdwdss", "wwwwwwss", "wdwDwdss"], ["rrrrrRR", "rrrrrRR", "wdwdwss", "wwwwwss", "wdwdwss", "wwwwwss", "wdwDwss"],
          ["...r....", "..rrR...", ".rrrrRR.", "rrrrrrRR", "wdwwdwss", "wwwwwwss", "wdDwdwss"], ["k.......", "rrrrrrRR", "wwwwwwss", "wdwdwdss", "wwwwwwss", "wdwDwdss"]]
WALLS = [("#f6ead0", "#d3c09a"), ("#f2d58a", "#cba75c"), ("#eeb394", "#c78468"), ("#cfe3cf", "#a3bfa6"), ("#d3dceb", "#a5b3cc"), ("#f7f1e4", "#cfc6b6")]
ROOFS = [("#d0593f", "#a34132"), ("#b9543c", "#8c3b2e"), ("#9a6a52", "#754c3c"), ("#8d95ab", "#6a7289"), ("#c9764a", "#9d5636")]


def house(p, x, y, kind, wall, roof, cold):
    art = HOUSES[kind]
    if cold:                                              # snow on the roof, down to the last row of tiles
        last = max(j for j, row in enumerate(art) if "r" in row)
        art = [row.replace("r", "o").replace("R", "O") if j < last else row for j, row in enumerate(art)]
    p.rows(x, y - len(art) + 1, art, dict(r=ROOFS[roof][0], R=ROOFS[roof][1], w=WALLS[wall][0], s=WALLS[wall][1], d="#6d7391", D="#7a5242", k="#8a6a58", o="#ffffff", O="#c3d4ec"))


def terrace(p, m, cold, tall, top):
    """a hill with walls around it: a slab on the slab"""
    yy, xx = np.mgrid[0:H, 0:W]
    for k in range(tall, 0, -1):
        edge = np.roll(m, k, 0) & ~m
        c = ["#efe3c8", "#d8c8a8", "#c0ae8e", "#a99677", "#927f66", "#7d6c5a"][min(5, k - 1)]
        p.fill(edge, c)
        p.fill(edge & ((xx + (yy // 2 % 2) * 2) % 5 == 0), "#8f7d66")
    p.fill(m, top)
    rim = m & ~np.roll(m, -1, 0)
    p.fill(rim, "#ffffff" if cold else "#fff3d8")
    p.fill((np.roll(m, tall + 1, 0) & ~np.roll(m, tall, 0)) & ~m, p.a[..., :3].astype(float) * .72)


def draw(season, g, clear=()):
    """clear: boxes (x, y, half width, height) of what will stand on the map."""
    C, own, rng = SEASONS[season], np.random.default_rng(7), np.random.default_rng(31)
    cold = season == "winter"
    home, river, pond, park, city, roads = (g[k] for k in ("home", "river", "pond", "park", "city", "roads"))
    water = (river | pond) & home
    land = home & ~water
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    broad, fine = noise2(H, W, 24, 18, 3), noise2(H, W, 7, 6, 8)
    mix = broad * .55 + fine * .45
    p = Px(W, H, SHADE[1])

    # the country around the city, in shadow
    p.fill(np.ones((H, W), bool), dither(np.clip(.10 + .55 * mix, 0, 1), SHADE, 1.6))
    p.fill(river & ~home, "#35608f")

    # the ground: hills in Buda, stone in Pest, grass everywhere else
    high = np.zeros((H, W))
    peaks = []
    for x, y, h in HILLS:
        if any(abs(a - x) < half * .7 + h * .6 and y - h * .8 < b < y + 2 for a, b, half, tall in clear):
            print("no room for the hill at", x, y) if season == "summer" else None
            continue
        peaks.append((y, x, "mountain", h))
        high = np.maximum(high, np.clip(1.35 - np.hypot((xx - x) / (h * 2.1), (yy - y + h * .2) / (h * 1.2)), 0, 1))
    slope = nd.gaussian_filter(broad * 1.2 + high * 1.6 + fine * .25, 1.6)
    relief = np.clip((np.roll(slope, -2, (0, 1)) - np.roll(slope, 2, (0, 1))) * 3.4, -.4, .4)
    west = np.clip((380 - xx) / 90, 0, 1)
    p.fill(home, dither(np.clip(.62 + .5 * (mix - .5) - .24 * west - relief * (.35 + .65 * west), 0, 1), C["lush"], 2.0))
    woods = land & (high + (fine - .5) * .5 > .42)
    p.fill(woods, dither(np.clip(.3 + .8 * (mix - .5) - relief * 1.2, 0, 1), C.get("litter", C["lush"][:3]), 2.0))
    STONE = ["#c6b189", "#d6c39b", "#e4d3ae", "#efe2c4"]
    if cold:
        p.fill(land, dither(np.clip(.55 + .9 * (mix - .5) - relief * 1.1, 0, 1), SNOW, 1.9))
        STONE = ["#a9b9d2", "#bccbe0", "#d0dcec", "#e2eaf5"]
    p.fill(city & land, dither(np.clip(.5 + .8 * (mix - .5), 0, 1), STONE, 2.0))
    p.fill(roads & land, "#f6eed8" if not cold else "#c9d6e8")
    p.fill(roads & land & ~np.roll(roads, -1, 0), "#cbb78f" if not cold else "#9fb2cf")

    # the Danube, the pond in the park, the quays
    deep = nd.distance_transform_edt(water)
    p.fill(water, dither(np.clip(1 - deep / 9 + (fine - .5) * .35, 0, 1), ["#7fb4d3", "#93c6de", "#b4dcec"] if cold else [C["sea"][1], C["sea"][2], C["sea"][3]], 1.7))
    p.fill(pond & home, "#cfe9f3" if cold else C["sea"][3])
    lit = water & (np.roll(~water, 1, 0) | np.roll(~water, 1, 1))
    p.fill(lit, "#d8f0f8" if cold else C["sea"][4])
    bank = land & nd.binary_dilation(water)
    p.fill(bank, "#dfe8f4" if cold else C["beach"])
    quay = bank & (yy > 296) & (yy < 468) & (xx > 360)
    p.fill(quay, "#e9e2d2" if not cold else "#eef4fb")
    p.fill(np.roll(quay, 1, 0) & water, "#9c917f" if not cold else "#8fa3c0")

    below, shadow, solid = slab(p, home, river, cold, C["lush"][3], [(411, 531), (468, 522)])
    grass = dither(np.clip(.6 + .5 * (mix - .5), 0, 1), SNOW if cold else C["lush"], 2.0)
    terrace(p, g["castle"], cold, 7, grass)

    busy = nd.binary_dilation(water, iterations=2) | ~home | nd.binary_dilation(roads)
    for x, y, half, tall in clear:
        busy[max(0, y - tall):y + 3, max(0, x - half):x + half + 1] = True
    rail = rail_points()
    for x, y in rail:
        busy[int(y) - 2:int(y) + 4, int(x) - 2:int(x) + 3] = True
    railway(p, rail, C, home, cold)
    hill = np.zeros((H, W), bool)
    for k in range(9):
        hill |= np.roll(g["castle"], k, 0)
    near = np.zeros((H, W), bool)

    def free(x, y, rx, up):
        return not (near[max(0, y - up):y + 2, max(0, x - rx):x + rx + 1].any() or busy[max(0, y - up):y + 2, max(0, x - rx):x + rx + 1].any())

    def take(x, y, rx, up):
        near[max(0, y - up):y + 2, max(0, x - rx):x + rx + 1] = True

    things = list(peaks)
    for y, x, kind, size in things:
        take(x, y + 3, int(size * 1.1), size)
    for gy in range(4, H - 4, 4):                                                  # the woods
        for gx in range(2, W - 3, 5):
            x, y = gx + gy // 4 % 2 * 2 + int(rng.integers(0, 3)), gy + int(rng.integers(0, 3))
            if woods[y, x] and high[y, x] + (fine[y, x] - .5) > .5 and not busy[y - 4:y + 2, x - 1:x + 2].any() and not hill[y, x]:
                things.append((y, x, "fir", 0))
                take(x, y, 1, 3)
    for y in range(280, 500, 11):                                                  # houses, wall to wall
        x = 396 + int(rng.integers(0, 8))
        while x < 640:
            k = int(rng.integers(0, 5))
            w, h = len(HOUSES[k][0]), len(HOUSES[k])
            v = y + int(rng.integers(0, 2))
            if city[v, x + w // 2] and city[v - h + 1, x + w // 2] and not busy[v - h:v + 2, x - 1:x + w + 1].any() and not near[v - h:v + 1, x:x + w].any():
                things.append((v, x, "house", (k, int(rng.integers(0, 6)), int(rng.integers(0, 5)))))
                near[v - h:v + 1, x:x + w] = True
                x += w + int(rng.integers(0, 2)) + (3 if rng.random() < .16 else 0)
            else:
                x += 2
    grove = noise2(H, W, 13, 11, 77)
    for _ in range(9000):
        x, y = int(rng.integers(6, W - 10)), int(rng.integers(10, H - 3))
        if not home[y, x]:
            if grove[y, x] > .55 and not near[y - 3:y + 1, x - 2:x + 3].any() and below[y, x] == 0 and not shadow[y, x] and not river[y - 3:y + 2, x - 2:x + 3].any():
                take(x, y, 2, 2)
                things.append((y, x, "far", 0))
            continue
        if hill[y, x]:
            continue
        if not city[y, x] and not park[y, x] and high[y, x] < .3 and rng.random() < .30 and free(x + 4, y, 6, 9):      # a house with a garden
            k = (0, 3)[int(rng.integers(0, 2))]
            things.append((y, x, "house", (k, int(rng.integers(0, 6)), int(rng.integers(0, 5)))))
            take(x + 4, y, 7, 9)
        elif (park[y, x] or grove[y, x] > .5 or (city[y, x] and rng.random() < .5)) and free(x, y, 2, 3):
            take(x, y, 2, 2)
            things.append((y, x, "tree", 0))

    for y, x, kind, size in sorted(things, key=lambda t: t[0]):
        if kind == "mountain":
            mountain(p, x, y, size, season, x * 7 + y)
        elif kind == "far":
            p.rows(x - 1, y - 2, [".a.", "aab", ".b."], {"a": "#4c5a80", "b": "#2f3857"})
        elif kind == "fir":
            pine(p, x, y, MOUNTAIN[season][2], "#ffffff" if cold else None)
        elif kind == "house":
            house(p, x, y, *size, cold)
        elif kind == "tree":
            leaves = C["trees"][int(own.integers(0, len(C["trees"])))]
            art = (SNOWY if cold else TREES)["tree"]
            p.rows(x - 2, y - len(art) + 1, art, {"a": leaves[0], "b": leaves[1], "c": "#5a4030", "w": "#ffffff", "s": "#b9cde4"})
    glints = []
    for gy in range(0, H, 6):
        for gx in range(0, W, 11):
            x, y = gx + int(rng.integers(0, 6)), gy + int(rng.integers(0, 4))
            if y + 1 < H and x + 4 < W and water[y, x:x + 4].all() and deep[y, x + 1] > 3:
                glints += [x, y]
    return p, glints, rail


def rail_points():
    return np.array(smooth(RAIL, 10))


# ------------------------------------------------------------------ everything that stands on the map
OPEN_AIR = ["tunnel", "labyrinth", "panel", "inspector", "oldlady", "ruinbar", "turul", "anonymus", "megyeribridge", "petofibridge", "libertypicnic", "chainbridge", "siklo", "gyros", "legionary", "escape", "kidsengine", "kidscarriage", "kidslast", "cog", "hev", "trolley", "bendybus", "taxi", "metro", "chairlift"]    # snow settles on them, as on the sights
HILLY = dict(zip(("#4fa64a", "#7fcf58", "#2f7a45", "#6fc050", "#5fae49", "#9bd45e"), ("#dfe9f6", "#ffffff", "#9fb9d8", "#c9d9ec", "#dfe9f6", "#ffffff")))    # their grass lies under snow, all of it


RUSTY = dict(zip(HILLY, ("#c9b04e", "#e0cc6a", "#a9572c", "#e8912f", "#c9b04e", "#e0cc6a")))    # and in autumn it has the colours of the trees
GRASSY = ("citadella", "watertower", "lookout", "tunnel", "vajdahunyad")
GOLDEN = np.array([rgb(c) for c in ("#fff0b8", "#ffdc94", "#f4c878", "#e6b468", "#d29c58", "#b8844a", "#9a6a40", "#7e5236", "#f0a860", "#d07a48", "#a8563a", "#8a4434", "#b8c08a", "#8fa878", "#6c8a68", "#4f7058", "#c8b8a0", "#a09088")])


def recoloured(p, change):
    q = Px(p.w, p.h).paste(p, 0, 0)
    for a, b in change.items():
        q.a[(p.a[..., :3] == rgb(a)).all(2) & (p.a[..., 3] > 0), :3] = rgb(b)
    return q


def floodlit(p, dim=()):
    """The same drawing at night: lamps on the walls, light in the windows. What is nearly black stays dark."""
    q = Px(p.w, p.h)
    a = p.a[..., :3].astype(float)
    glass = (a == rgb(GLASS)).all(2)
    bright = a.max(2)
    wall = (p.a[..., 3] > 0) & (bright > 118) & ~glass
    warm = np.clip(a[wall] * np.array([1.02, .84, .56]) + np.array([14, 4, 0]), 0, 255)
    q.a[wall, :3] = GOLDEN[np.abs(warm[:, None] - GOLDEN[None]).sum(2).argmin(1)]
    q.a[wall, 3] = 255
    q.a[glass & (p.a[..., 3] > 0)] = [*rgb("#fff0b8").astype(int), 255]
    for c in dim:                                         # water and lawns are nobody's business at night
        q.a[(a == rgb(c)).all(2)] = 0
    return q


def sprites():
    big, small = sights.sprites(), {"chainbridge": goodies.chainbridge(), **rides.sprites(), **pesti.sprites()}
    s = {**big, **small}
    for n, p in list(s.items()):
        if n in big or n.split("-")[0].rstrip("0123456789") in OPEN_AIR:
            s["winter:" + n] = snowed(recoloured(p, HILLY) if n in GRASSY else p)
        if n in GRASSY:
            s["autumn:" + n] = recoloured(p, RUSTY)
    dark = ("#4fa64a", "#7fcf58", "#2f7a45", "#6fc050", "#3f8fe0", "#6bb6f2", "#3dbccf", "#a5ecec", "#5fae49", "#9bd45e")
    for n in (*big, "chainbridge", "megyeribridge"):
        s["lit:" + n] = floodlit(big[n] if n in big else small[n], dark)
    for n in ("tram4nose", "tram4nose-left", "tram4middle", "tram4mast"):
        s["lit:" + n] = rides.only(s["winter:" + n], ["#a5e6ee", "#74d3e0", "#fff6c8", "#8fe0ff", "#ffffff", "#ffd25a"], {"#a5e6ee": LAMP, "#74d3e0": LAMP})
    for n in ("boat", "boat-left"):
        s["lit:" + n] = rides.only(s[n], ["#a5e6ee"], {"#a5e6ee": LAMP})
    s["lit:panel"] = rides.only(s["panel"], [GLASS], {GLASS: "#ffd98a"})
    for y in range(9, 38, 4):                             # some are asleep already
        for i, x in enumerate((5, 9, 13, 17)):
            if (y * 7 + i * 5) % 9 < 4:
                s["lit:panel"].a[y:y + 2, x:x + 2] = 0
    s["lit:ruinbar"] = rides.only(s["ruinbar"], ["#ffd25a", "#ff7ab0", "#6fe08a", "#58c8ff"])
    for f in range(2):
        s[f"lit:gyros{f}"] = rides.only(s[f"gyros{f}"], ["#ffd25a", "#ff8a3c", "#ffe9a0", "#ffffff", "#c9662a", "#e8a67e"])
        s[f"lit:fair{f}"] = rides.only(s[f"fair{f}"], ["#ffd25a", "#6fe08a", "#ff7a6a", "#8fe0ff", "#fff6e0", "#eeb04f"])
        s[f"lit:stage{f}"] = rides.only(s[f"stage{f}"], ["#ff5d8f", "#ffd25a", "#58c8ff", "#6fe08a"])
        s[f"lit:count{f}"] = rides.only(s[f"count{f}"], ["#ffd25a", "#f28a3c", "#efeaf8"])
    for f in range(3):
        s[f"lit:fountain{f}"] = rides.only(s[f"fountain{f}"], ["#ffffff", "#c8f2fb", "#8fdcf0"], {"#c8f2fb": ("#ff9ad0", "#8fe0ff", "#ffe08a")[f], "#8fdcf0": ("#c05ad0", "#4fa0f0", "#ff9a5a")[f]})
    for f in range(4):
        s[f"lit:wheel{f}"] = rides.only(s[f"wheel{f}"], ["#e2483d", "#ffd25a", "#3d8bd4", "#4fa64a", "#ffffff"])
    for f in range(7):
        s[f"lit:metro{f}"] = rides.only(s[f"metro{f}"], [LAMP, "#f2eee4", "#a5e6ee", "#ffd25a"], {"#f2eee4": "#e8d9b0"})
    return s


def places(s):
    """What stands where, read from the two lists the page uses: x, y, half the width, height."""
    out = []
    for f, pattern in (("places", r'sprite: "(\w+)"'), ("pesti", r'f: (?:rest\(|\[)"([\w-]+)"')):
        text = (ROOT / "js" / f"{f}.js").read_text()
        for line in (text[text.index("  budapest: ["):] if f == "places" else text).splitlines():
            name, at, far = re.search(pattern, line), re.search(r"at: \[(\d+), (\d+)\]", line), re.search(r"far: (\d+)", line)
            if name and at and name[1] in s and '"hover"' not in line:
                out.append((int(at[1]), int(at[2]), s[name[1]].w // 2 + 2 + (int(far[1]) if far else 0), s[name[1]].h + 1, name[1]))
    return out


def line(points, n=6):
    """a way for somebody who moves, as a flat list"""
    return [round(float(v), 1) for q in smooth(points, n, False) for v in q[:2]]


def fewer(p, most=255):
    """Colours that look the same become one, so that the sheet fits into a small file."""
    on = p.a[..., 3] > 0
    colours, at, n = np.unique(p.a[on, :3], axis=0, return_inverse=True, return_counts=True)
    c, to = colours.astype(float), np.arange(len(colours))
    far = np.abs(c[:, None] - c[None]).sum(2)
    np.fill_diagonal(far, 1e9)
    for _ in range(len(c) - most):
        i, j = np.unravel_index(far.argmin(), far.shape)
        a, b = (i, j) if n[i] < n[j] else (j, i)          # the rarer one gives way
        to[to == a] = b
        n[b] += n[a]
        far[a, :] = far[:, a] = 1e9
    p.a[on, :3] = colours[to[at.reshape(-1)]]
    return p


def build():
    folder = ROOT / "img" / "budapest"
    folder.mkdir(exist_ok=True)
    g, s = ground(), sprites()
    sheet, atlas = packed(s)
    fewer(sheet).save_cut(folder / "sprites.png")
    clear = [q[:4] for q in places(s)]
    for season in SEASONS:
        p, glints, rail = draw(season, g, clear)
        p.save(folder / f"land-{season}.png")
    ids = np.where(g["home"], np.where(g["river"] | g["pond"], 0, 1), 2)             # nothing, the city, and whatever lies around it
    raw = io.BytesIO()
    Image.fromarray(ids.astype(np.uint8), "L").save(raw, "PNG", optimize=True)
    data = dict(w=W, h=H, flat=True, names=[None, "Hungary", "around"], codes=[], glints=glints, rail=[round(float(v), 1) for q in rail for v in q],
                lines=dict(tram=line(ROADS["grand"][1]), river=line([(x, y) for x, y, r in DANUBE if y > 320])),
                ids="data:image/png;base64," + base64.b64encode(raw.getvalue()).decode(), sprites=atlas)
    (ROOT / "js" / "budapest.js").write_text("// Made by tools/budapest.py. Do not edit by hand. sprites: name: [x, y, width, height, 1] in img/budapest/sprites.png\nwindow.BUDAPEST = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("budapest", W, H, len(s), "sprites", sheet.w, sheet.h, len(clear), "places")


if __name__ == "__main__":
    build()
