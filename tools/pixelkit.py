"""Small helpers for drawing pixel art with numpy: one array cell is one art pixel."""
import math
import struct
import zlib

import numpy as np
from PIL import Image, ImageDraw


def rgb(colour):
    colour = colour.lstrip("#")
    return np.array([int(colour[i:i + 2], 16) for i in (0, 2, 4)], float)


def bayer(n):
    if n == 1:
        return np.zeros((1, 1))
    b = bayer(n // 2)
    return np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])


B4 = (bayer(4) + .5) / 16
B8 = (bayer(8) + .5) / 64


def dither(t, ramp, k=1.6, pattern=B4):
    """Ordered dither of a 0..1 field through a list of colours. k > 1 keeps flat bands with short dithered seams."""
    colours = np.array([rgb(c) for c in ramp])
    v = np.clip(t, 0, 1) * (len(ramp) - 1)
    i = np.floor(v).astype(int)
    f = np.clip((v - i - .5) * k + .5, 0, 1)
    h, w = t.shape
    m = len(pattern)
    threshold = pattern[(np.arange(h) % m)[:, None], (np.arange(w) % m)[None, :]]
    return colours[np.clip(i + (f > threshold), 0, len(ramp) - 1)]


def _smooth(a):
    return a * a * (3 - 2 * a)


def noise1(n, scale, seed):
    r = np.random.default_rng(seed).random(4096)
    x = np.arange(n) / scale
    i = np.floor(x).astype(int)
    f = _smooth(x - i)
    return r[i % 4096] * (1 - f) + r[(i + 1) % 4096] * f


def fractal1(n, scale, seed, octaves=3):
    total, amp, weight = 0, 1, 0
    for o in range(octaves):
        total = total + amp * noise1(n, scale / 2 ** o, seed + o * 17)
        weight += amp
        amp *= .5
    return total / weight


def noise_at(x, seed):
    r = np.random.default_rng(seed).random(8192)
    i = np.floor(x).astype(int)
    f = _smooth(x - i)
    return r[i % 8192] * (1 - f) + r[(i + 1) % 8192] * f


def noise2(h, w, sx, sy, seed, wrap=None):
    """Value noise. wrap = width in noise cells after which it repeats, for tiles."""
    r = np.random.default_rng(seed).random((256, 256))
    m = wrap or 256
    y, x = np.arange(h) / sy, np.arange(w) / sx
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = _smooth(y - yi)[:, None], _smooth(x - xi)[None, :]
    a, b = r[yi % 256][:, xi % m], r[yi % 256][:, (xi + 1) % m]
    c, d = r[(yi + 1) % 256][:, xi % m], r[(yi + 1) % 256][:, (xi + 1) % m]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


class Px:
    """An RGBA picture you draw on one pixel at a time."""

    def __init__(self, w, h, bg=None):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)
        if bg:
            self.a[..., :3] = rgb(bg)
            self.a[..., 3] = 255

    def dot(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x, :3] = rgb(c)
            self.a[y, x, 3] = 255

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(self.w, int(x + w)), min(self.h, int(y + h))
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1, :3] = rgb(c)
            self.a[y0:y1, x0:x1, 3] = 255

    def line(self, x0, y0, x1, y1, c, t=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for i in range(n + 1):
            f = i / max(1, n)
            for k in range(t):
                self.dot(round(x0 + (x1 - x0) * f), round(y0 + (y1 - y0) * f) + k, c)

    def ellipse(self, cx, cy, rx, ry, c):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.fill(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1, c)

    def poly(self, points, c):
        im = Image.new("1", (self.w, self.h))
        ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=1)
        self.fill(np.array(im), c)

    def fill(self, mask, c):
        """Fill a mask with one colour, or with the matching cells of a colour array."""
        self.a[mask, :3] = rgb(c) if isinstance(c, str) else c[mask]
        self.a[mask, 3] = 255

    def rows(self, x, y, rows, palette, flip=False):
        """Draw from text: one character per pixel, looked up in palette, '.' is empty."""
        for j, r in enumerate(rows):
            for i, ch in enumerate(r[::-1] if flip else r):
                if ch in palette:
                    self.dot(x + i, y + j, palette[ch])
        return self

    def paste(self, other, x, y):
        x, y = int(x), int(y)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + other.w), min(self.h, y + other.h)
        if x1 <= x0 or y1 <= y0:
            return self
        src = other.a[y0 - y:y1 - y, x0 - x:x1 - x]
        on = src[..., 3] > 0
        self.a[y0:y1, x0:x1][on] = src[on]
        return self

    def outline(self, c, skip=None):
        m = self.a[..., 3] > 0
        p = np.pad(m, 1)
        near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        edge = near & ~m
        self.a[edge, :3] = rgb(c)
        self.a[edge, 3] = 255
        return self

    def flipped(self):
        o = Px(self.w, self.h)
        o.a = self.a[:, ::-1].copy()
        return o

    def turned(self, quarter):
        a = np.rot90(self.a, quarter).copy()
        o = Px(a.shape[1], a.shape[0])
        o.a = a
        return o

    def trimmed(self):
        ys, xs = np.where(self.a[..., 3] > 0)
        a = self.a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        o = Px(a.shape[1], a.shape[0])
        o.a = a
        return o

    def image(self, k=1):
        im = Image.fromarray(self.a, "RGBA")
        return im.resize((self.w * k, self.h * k), Image.NEAREST) if k > 1 else im

    def save(self, path, k=1):
        im = self.image(k)
        if (self.a[..., 3] == 255).all():
            im = im.convert("RGB")
            n = len(np.unique(self.a.reshape(-1, 4), axis=0))
            if n <= 256:
                im = im.quantize(colors=n, dither=Image.Dither.NONE)
        im.save(path, optimize=True)

    def save_sheet(self, path):
        """Many colours with holes in between. Without the filters that PNG has for photos, flat pixels take a third less room."""
        rows = np.zeros((self.h, 1 + self.w * 4), np.uint8)
        rows[:, 1:] = self.a.reshape(self.h, -1)
        packer = zlib.compressobj(9, zlib.DEFLATED, 15, 9)
        parts = [(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0)), (b"IDAT", packer.compress(rows.tobytes()) + packer.flush()), (b"IEND", b"")]
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + b"".join(struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d)) for k, d in parts))

    def save_cut(self, path):
        """The same with holes in it, for pictures of up to 255 colours."""
        on = self.a[..., 3] > 0
        colours, at = np.unique(self.a[on, :3], axis=0, return_inverse=True)
        index = np.zeros((self.h, self.w), np.uint8)
        index[on] = at.reshape(-1) + 1
        im = Image.fromarray(index, "P")
        im.putpalette([255, 0, 255, *colours.reshape(-1).tolist()])
        im.save(path, optimize=True, transparency=0)


def rounded(h, w, x, y, rw, rh, r):
    """Mask of a rounded rectangle."""
    yy, xx = np.mgrid[0:h, 0:w]
    dx = np.maximum(np.maximum(x + r - xx - .5, xx + .5 - (x + rw - r)), 0)
    dy = np.maximum(np.maximum(y + r - yy - .5, yy + .5 - (y + rh - r)), 0)
    return (dx * dx + dy * dy <= r * r) & (xx >= x) & (xx < x + rw) & (yy >= y) & (yy < y + rh)
