"""Brushes for the postcard pictures: skies, clouds, rocks, water, plants, walls."""
import math

import numpy as np

from pixelkit import B4, Px, dither, fractal1, noise1, noise2, rgb


def grid(p):
    yy, xx = np.mgrid[0:p.h, 0:p.w].astype(float)
    return yy, xx


def sky(p, ramp, y1, k=1.5, glow=None):
    yy, xx = grid(p)
    t = yy / y1
    if glow:
        gx, gy, rx, ry, amount = glow
        t = t * (1 - amount * .55) + amount * np.exp(-(((xx - gx) / rx) ** 2 + ((yy - gy) / ry) ** 2))
    p.fill(yy < y1 + 1, dither(t, ramp, k))


def cumulus(p, cx, cy, w, seed, ramp, tall=1.0):
    """a cloud with a flat foot; cy is the foot"""
    yy, xx = grid(p)
    q = np.random.default_rng(seed)
    m = np.zeros((p.h, p.w), bool)
    for f in np.linspace(-1, 1, 5):
        r = w * (.36 - .20 * abs(f)) * (.8 + .5 * q.random()) * tall + 1
        m |= ((xx - cx - f * w * .78) / (r * 1.25)) ** 2 + ((yy - cy + r * .25) / r) ** 2 <= 1
    m &= yy <= cy
    m |= (np.abs(xx - cx) < w * .98 - (cy - yy) * 2) & (yy > cy - 1.5) & (yy <= cy)
    t = np.clip((cy - yy) / (w * .42 * tall), 0, 1) * .95 + (cx - xx) / w * .14 + .10
    p.fill(m, dither(t, ramp, 2.4))


def ridge(p, points, base, ramp, rough=2.0, scale=9, seed=1, light=.0, k=2.2):
    """a hill or mountain range: points are x, y pairs along its top"""
    yy, xx = grid(p)
    xs = np.arange(p.w)
    top = np.interp(xs, [q[0] for q in points], [q[1] for q in points]) + (fractal1(p.w, scale, seed) - .5) * 2 * rough
    top = np.round(top)
    slope = np.gradient(np.convolve(np.pad(top, 3, "edge"), np.ones(7) / 7, "valid"))
    m = (yy >= top[None, :]) & (yy < base)
    depth = (yy - top[None, :]) / max(4.0, base - top.min())
    t = .72 - depth * .55 + light * np.clip(slope[None, :] * 1.6, -.5, .5) + (noise2(p.h, p.w, 5, 3, seed + 5) - .5) * .55
    p.fill(m, dither(t, ramp, k))
    return top


def boulders(p, top, bottom, ramp, crack, seed=1, size=(5, 12), light=(-.6, -.8), flat=1.6, tilt=0.0, tint=None):
    """rubble between two outlines (functions of x or arrays): each stone has a lit side"""
    yy, xx = grid(p)
    xs = np.arange(p.w)
    top = np.round(np.interp(xs, *zip(*top)) if isinstance(top, list) else top)
    bottom = np.interp(xs, *zip(*bottom)) if isinstance(bottom, list) else np.full(p.w, float(bottom))
    region = (yy >= top[None, :]) & (yy < bottom[None, :])
    rng = np.random.default_rng(seed)
    pts = []
    y = float(top.min()) - 2
    lo, hi = float(top.min()), float(bottom.max())
    while y < hi + 6:
        s = size[0] + (size[1] - size[0]) * np.clip((y - lo) / max(1, hi - lo), 0, 1)
        x = -s * rng.random()
        while x < p.w + s:
            pts.append((x + (rng.random() - .5) * s * .7, y + (rng.random() - .5) * s * .4, s, rng.random()))
            x += s
        y += s / flat
    pts = np.array(pts)
    d = np.full((len(pts), p.h, p.w), 1e9)
    for i, (px_, py, s, _) in enumerate(pts):
        d[i] = np.hypot(xx - px_, (yy - py + (xx - px_) * tilt) * flat) / s
    order = np.argsort(d, 0)[:2]
    d1, d2 = np.take_along_axis(d, order[:1], 0)[0], np.take_along_axis(d, order[1:], 0)[0]
    who = order[0]
    ox, oy, s, tone = xx - pts[who, 0], (yy - pts[who, 1]) * flat, pts[who, 2], pts[who, 3]
    lit = (ox * light[0] + oy * light[1]) / s
    t = .50 + lit * .95 + (tone - .5) * .42 + (noise2(p.h, p.w, 2.2, 1.6, seed + 9) - .5) * .30
    c = dither(t, ramp, 3.0)
    p.fill(region, c)
    seam = region & (d2 - d1 < 1.1 / s * 1.0) & (lit < .35)
    p.fill(seam, crack)
    return region


def bush(p, cx, cy, rx, ry, ramp, seed=1, dots=None):
    """a round shrub or tree crown; cy is its middle"""
    yy, xx = grid(p)
    q = np.random.default_rng(seed)
    m = np.zeros((p.h, p.w), bool)
    shade = np.zeros((p.h, p.w))
    lumps = [(0, 0, 1.0)] + [(math.cos(a) * .55, math.sin(a) * .5, .55 + .2 * q.random()) for a in np.linspace(0, 2 * math.pi, 8)[:-1] + q.random()]
    for lx, ly, r in lumps:
        e = ((xx - cx - lx * rx) / (rx * r * .8)) ** 2 + ((yy - cy - ly * ry) / (ry * r * .8)) ** 2
        inside = e <= 1
        s = .55 - ((xx - cx - lx * rx) / (rx * r) * .28 + (yy - cy - ly * ry) / (ry * r) * .48)
        shade = np.where(inside, np.maximum(shade * (m * .35), s - (ly * .22)), shade)
        m |= inside
    t = shade + (noise2(p.h, p.w, 1.7, 1.5, seed + 3) - .5) * .45
    p.fill(m, dither(t, ramp, 2.4))
    if dots:
        for _ in range(int(rx * ry * .16)):
            x, y = int(cx + (q.random() - .5) * 1.7 * rx), int(cy + (q.random() - .5) * 1.7 * ry)
            if 0 <= x < p.w and 0 <= y < p.h and m[y, x]:
                p.dot(x, y, dots[int(q.integers(0, len(dots)))])
    return m


def fir(p, x, y, h, ramp, snow=None, width=.40, seed=1):
    """a conifer standing at y: skirts of branches, the upper ones over the lower"""
    q = np.random.default_rng(seed)
    d, m, l = ramp
    n = max(2, int(round(h / 7.5)))
    p.rect(x, y - 2, 2 if h > 20 else 1, 3, "#3a2a26")
    for t in range(n - 1, -1, -1):
        y0 = y - h + int(t * (h - 2) / n)
        y1 = y - h + int((t + 1) * (h - 2) / n) + (2 if t < n - 1 else 0)
        full = h * width * (t + 1) / n * (.92 + .16 * q.random())
        rows = max(2, y1 - y0)
        for r in range(rows):
            f = r / (rows - 1)
            hw = full * (.22 + .78 * f ** .85)
            lo, hi = -hw - q.random() * 1.2, hw + q.random() * 1.2
            for i in range(int(round(lo)), int(round(hi)) + 1):
                e = i / max(1, hw)
                c = l if e < -.25 else (d if e > .30 else m)
                if f > .82:
                    c = d if e > -.2 or (i + r) % 2 else m
                elif snow and .12 < f < .74 and q.random() < (.86 if abs(e) > .30 else .30) - f * .35:
                    c = snow[0] if e < .25 else snow[1]
                p.dot(x + i, y0 + r, c)
        for i in range(int(-full), int(full) + 1, 2):                # ragged hem
            p.dot(x + i + int(q.integers(0, 2)), y0 + rows, d)


def glitter(p, x0, spread, y0, y1, colours, n, seed=1, grow=.35, long=.12, keep=None):
    """light on water: short dashes gathered under the light"""
    q = np.random.default_rng(seed)
    for _ in range(n):
        y = int(q.integers(y0, y1))
        s = spread + (y - y0) * grow
        x = x0 + q.normal() * s
        close = abs(x - x0) / s
        w = int(1 + q.random() * (2 + (y - y0) * long))
        c = colours[min(len(colours) - 1, int(close * 1.3 + q.random() * .8))]
        for i in range(w):
            a, b = int(x) + i, y
            if 0 <= a < p.w and 0 <= b < p.h and (keep is None or keep[b, a]):
                p.dot(a, b, c)


def ripples(p, region, ramp, seed=1, long=9.0, flat=1.15, bias=0.0, depth=.35):
    yy, xx = grid(p)
    ys = np.where(region.any(1))[0]
    d = (yy - ys.min()) / max(1, ys.max() - ys.min())
    n = noise2(p.h, p.w, long, flat, seed) * .65 + noise2(p.h, p.w, long * .45, flat, seed + 7) * .35
    p.fill(region, dither(np.clip(.5 + bias + (n - .5) * 1.15 - (d - .5) * depth * 2, 0, 1), ramp, 2.6))


def lit(sprite, warm=None, side=1, shade=1.0, tint=None):
    """relight a figure: warm rim on one side, the rest darkened or tinted"""
    o = Px(sprite.w, sprite.h)
    o.a = sprite.a.copy()
    on = o.a[..., 3] > 0
    c = o.a[..., :3].astype(float) * shade
    if tint:
        t, amount = tint
        c = c * (1 - amount) + rgb(t) * amount
    if warm:
        pad = np.pad(on, 1)
        rim = on & ~(pad[1:-1, 2:] if side > 0 else pad[1:-1, :-2])
        c[rim] = c[rim] * .25 + rgb(warm) * .75
    o.a[..., :3] = np.clip(c, 0, 255)
    return o


def stand(p, figure, x, y, shadow=None, slant=0, length=9):
    """put a figure down with its feet at x, y"""
    if shadow:
        for j in range(3):
            for i in range(-6 + j, 7 - j + length):
                px_, py = x + i + slant * j, y - 1 + j
                if 0 <= px_ < p.w and 0 <= py < p.h:
                    p.a[int(py), int(px_), :3] = p.a[int(py), int(px_), :3] * (1 - shadow)
    p.paste(figure, x - figure.w // 2, y - figure.h + 1)


def bird(p, x, y, c, s=2):
    for d in range(-s, s + 1):
        p.dot(x + d, y - (abs(d) if abs(d) < s else abs(d) - 1), c)


class Street:
    """One-point perspective. s = distance along a wall (1 at the edge of the picture), h = height in pixels there."""

    def __init__(self, p, vx, vy):
        self.p, self.vx, self.vy = p, vx, vy

    def k(self, x, side):
        return (self.vx - x) / self.vx if side < 0 else (x - self.vx) / (self.p.w - 1 - self.vx)

    def x(self, s, side):
        return self.vx - self.vx / s if side < 0 else self.vx + (self.p.w - 1 - self.vx) / s

    def panel(self, side, s0, s1, h0, h1, paint):
        """paint(i, n, v, h, x, y): column i of n, v = 0..1 from bottom to top; or a plain colour"""
        a, b = sorted((self.x(s0, side), self.x(s1, side)))
        a, b = int(round(a)), int(round(b))
        n = max(1, b - a + 1)
        for x in range(max(0, a), min(self.p.w, b + 1)):
            k = max(1e-3, self.k(x, side))
            y0, y1 = int(round(self.vy - h1 * k)), int(round(self.vy - h0 * k))
            for y in range(max(0, y0), min(self.p.h, y1 + 1)):
                if isinstance(paint, str):
                    self.p.dot(x, y, paint)
                else:
                    h = (self.vy - y) / k
                    c = paint((x - a) if side < 0 else (b - x), n, min(1, max(0, (h - h0) / (h1 - h0))), h, x, y)
                    if c:
                        self.p.dot(x, y, c)


def pick(ramp, t, x, y, k=2.4):
    """one dithered colour"""
    v = min(1, max(0, t)) * (len(ramp) - 1)
    i = int(v)
    f = min(1, max(0, (v - i - .5) * k + .5))
    return ramp[min(len(ramp) - 1, i + (1 if f > B4[int(y) % 4, int(x) % 4] else 0))]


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
