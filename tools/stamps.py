"""Passport stamps (img/stamps/), postage stamps and the postmark."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pixelkit import Px, dither, noise2, rgb, rounded

ROOT = Path(__file__).resolve().parent.parent
FONTS = [ImageFont.truetype(str(Path(__file__).parent / "data" / "fonts" / f"Tiny5-{s}.ttf"), 8) for s in ("latin", "latin-ext")]
INKS = dict(navy="#33407f", wine="#a63a5f", green="#2f7352", plum="#6b3f86", rust="#b4552d", teal="#22707f")


def letters(text):
    """a row of 5 pixel tall letters as a mask"""
    parts = []
    for ch in text:
        font = FONTS[1] if ord(ch) > 255 else FONTS[0]
        w = max(1, round(font.getlength(ch)))
        im = Image.new("L", (w, 12), 0)
        ImageDraw.Draw(im).text((0, 9), ch, fill=255, font=font, anchor="ls")
        parts.append(np.asarray(im) > 110)
    m = np.hstack(parts)
    return m[:, :np.where(m.any(0))[0].max() + 1]


def write(p, cx, base, text, c):
    m = letters(text)
    x0, y0 = int(round(cx - m.shape[1] / 2)), base - 9
    for y, x in zip(*np.where(m)):
        p.dot(x0 + x, y0 + y, c)
    return m.shape[1]


def line_art(sprite, c):
    """the sprite as an ink drawing: outlines and dark areas only"""
    solid = sprite.a[..., 3] > 0
    lum = np.where(solid, (sprite.a[..., :3].astype(float) @ np.array([.3, .59, .11])) / 255, 1)
    o = Px(sprite.w, sprite.h)
    yy, xx = np.mgrid[0:sprite.h, 0:sprite.w]
    pad = np.pad(solid, 1)
    rim = solid & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    step = np.zeros_like(solid)
    step[:, :-1] |= (lum[:, :-1] < lum[:, 1:] - .13) & solid[:, 1:]
    step[:-1] |= (lum[:-1] < lum[1:] - .13) & solid[1:]
    o.fill(solid & (rim | step | (lum < .36) | ((lum < .52) & ((xx + yy) % 2 == 0))), c)
    return o


def passport(sprite, name, date, shape, ink):
    c = INKS[ink]
    w = max(sprite.w + 20, letters(name).shape[1] + 18, 54)
    h = sprite.h + (24 if date else 17) + 6
    if shape == "round":
        w, h = max(w + 8, 60), h + 8
    p = Px(w, h)
    yy, xx = np.mgrid[0:h, 0:w]

    def body(i):
        if shape == "round":
            return ((xx - (w - 1) / 2) / (w / 2 - i)) ** 2 + ((yy - (h - 1) / 2) / (h / 2 - i)) ** 2 <= 1
        if shape == "cut":
            m = (xx >= i) & (xx < w - i) & (yy >= i) & (yy < h - i)
            d = 9 + i * .6
            return m & (xx + yy >= d) & (w - 1 - xx + yy >= d) & (xx + h - 1 - yy >= d) & (w - 1 - xx + h - 1 - yy >= d)
        return rounded(h, w, i, i, w - 2 * i, h - 2 * i, max(1, (7 if shape == "soft" else 2) - i * .7))

    ring = body(0) & ~body(2) if shape != "thin" else body(0) & ~body(1)
    ring |= body(3) & ~body(4)
    p.fill(ring, c)
    top = 6 + (4 if shape == "round" else 0)
    drawing = line_art(sprite, c)
    p.paste(drawing, (w - sprite.w) // 2, top)
    base = top + sprite.h + 9
    worn = noise2(h, w, 3, 3, len(name) * 7 + w)
    p.a[(p.a[..., 3] > 0) & (worn < .16), 3] = 0      # a hurried border guard
    write(p, w / 2, base, name, c)
    if date:
        write(p, w / 2, base + 7, date, c)
    return p


def postage(sprite, name, sky, ground="#2f8fbe"):
    w, h = max(34, sprite.w + 10, letters(name).shape[1] + 10), max(42, sprite.h + 15 if name in ("MAGYARORSZÁG", "BUDAPEST") else 0)
    p = Px(w, h, "#ffffff")
    for x in range(1, w, 3):
        p.a[0, x, 3] = p.a[h - 1, x, 3] = 0
    for y in range(1, h, 3):
        p.a[y, 0, 3] = p.a[y, w - 1, 3] = 0
    iw, ih = w - 6, h - 6
    q = Px(iw, ih)
    q.fill(np.ones((ih, iw), bool), dither(np.repeat((np.arange(ih) / (ih * .8))[:, None], iw, 1), sky, 1.5))
    q.rect(0, ih - 9, iw, 9, "#ffffff")
    q.paste(sprite, (iw - sprite.w) // 2, ih - 9 - sprite.h + 1)
    write(q, iw / 2, ih - 1, name, "#33407f")
    return p.paste(q, 3, 3)


def postmark():
    d, waves = 35, 30
    p = Px(d + waves, d)
    yy, xx = np.mgrid[0:d, 0:d + waves].astype(float)
    c = (d - 1) / 2
    r = np.hypot(xx - c, yy - c)
    ink = "#33407f"
    p.fill((r <= c + .3) & (r > c - 1), ink)
    p.fill((r <= c - 3) & (r > c - 4), ink)
    for k in range(4):
        y0 = c - 8 + k * 5.4
        for x in range(int(c + math.sqrt(max(0, c * c - (y0 - c) ** 2))) + 1, d + waves):
            p.dot(x, round(y0 + 1.4 * math.sin((x - d) * .62)), ink)
    p.a[(p.a[..., 3] > 0) & (noise2(d, d + waves, 3, 3, 9) < .15), 3] = 0
    x, y = xx - c, yy - c                          # a compass in the middle
    rose = (np.abs(x) / 10.5) ** .62 + (np.abs(y) / 10.5) ** .62 <= 1
    inner = (np.abs(x) / 8.6) ** .62 + (np.abs(y) / 8.6) ** .62 <= 1
    dark = np.floor((np.arctan2(y, x) + math.pi) / (math.pi / 4)) % 2 == 0
    p.fill(rose & (dark | ~inner), ink)
    return p


STAMPS = {  # file: sprite, lettering, date of the first photo there, shape, ink
    "greece": ("crete", "HELLAS", "28 VI 2022", "round", "navy"), "netherlands": ("amsterdam", "NEDERLAND", "16 VII 2022", "sharp", "rust"),
    "france": ("paris", "FRANCE", "14 I 2023", "cut", "plum"), "czechia": ("prague", "ČESKO", "2 VII 2023", "soft", "green"), "sweden": ("vasa", "SVERIGE", "25 VII 2023", "sharp", "navy"),
    "spain": ("tenerife", "ESPAÑA", "26 I 2024", "round", "wine"), "uk": ("london", "UNITED KINGDOM", "23 IV 2024", "soft", "plum"), "italy": ("pisa", "ITALIA", "24 VI 2024", "cut", "green"),
    "germany": ("castle", "DEUTSCHLAND", "15 V 2026", "sharp", "teal"),
    "iceland": ("geyser2", "ÍSLAND", "9 III 2025", "round", "teal"), "portugal": ("tram", "PORTUGAL", "", "soft", "rust"), "poland": ("krakow", "POLSKA", "27 IX 2026", "cut", "wine"),
    "slovakia": ("orava", "SLOVENSKO", "25 IX 2026", "round", "green"), "austria": ("hohewand", "ÖSTERREICH", "27 VI 2026", "sharp", "wine"), "slovenia": ("lakechurch", "SLOVENIJA", "", "soft", "teal"),
    "croatia": ("walled", "HRVATSKA", "", "cut", "navy"), "romania": ("bran", "ROMÂNIA", "", "sharp", "plum"), "malta": ("luzzu", "MALTA", "", "round", "rust"),
    "tunisia": ("caleche", "TUNISIE", "", "soft", "wine"), "turkey": ("balloon0", "TÜRKİYE", "", "round", "plum"), "uae": ("mosque", "U.A.E.", "29 I 2026", "cut", "teal"),
}
DAY, DUSK, GREY, SNOW, NIGHT, HOT = ["#4f9fdb", "#8fcfee", "#d8f1ee", "#fff0c8"], ["#57337a", "#c75a80", "#f68f6c", "#ffd795"], ["#7f9fc0", "#a9c3da", "#d5e2ec"], ["#8fb7de", "#c9def0", "#ffffff"], ["#12143c", "#2b2560", "#57337a"], ["#7fc4e0", "#c9e6e0", "#fbe6b8", "#f9c987"]
POSTAGE = {"crete": ("HELLAS", DUSK), "amsterdam": ("NEDERLAND", NIGHT), "paris": ("FRANCE", GREY), "prague": ("ČESKO", DAY), "vasa": ("SVERIGE", ["#3a2a3f", "#6b4a4a", "#b9774a"]),
           "tenerife": ("ESPAÑA", DAY), "london": ("UK", GREY), "cruise": ("M. MUSICA", DUSK), "castle": ("DEUTSCHLAND", SNOW),
           "caleche": ("TUNISIE", HOT), "crayfish": ("SVERIGE", ["#1c3f86", "#3f74c4", "#8fb7e4"]), "portofino": ("ITALIA", DAY), "piste": ("ÖSTERREICH", DAY), "ibiza": ("ESPAÑA", DAY), "peak": ("ÖSTERREICH", DAY, "hohewand"), "mosque": ("ABU DHABI", HOT), "dubai": ("DUBAI", DUSK),
           "basalt": ("ÍSLAND", DAY), "bari": ("ITALIA", DAY), "orava": ("SLOVENSKO", GREY), "krakow": ("POLSKA", ["#1b3a92", "#3a69c4", "#8fb3e6"]), "brandenburg": ("DEUTSCHLAND", ["#184a98", "#2f7fcc", "#76b8ec"]),
           # the towns of Hungary
           "church": ("MAGYARORSZÁG", DAY), "parliament": ("MAGYARORSZÁG", DUSK), "tihany": ("MAGYARORSZÁG", DAY), "esztergom": ("MAGYARORSZÁG", DAY), "gyor": ("MAGYARORSZÁG", GREY), "sopron": ("MAGYARORSZÁG", GREY), "keszthely": ("MAGYARORSZÁG", DAY),
           "bory": ("MAGYARORSZÁG", DUSK), "pecs": ("MAGYARORSZÁG", HOT), "holloko": ("MAGYARORSZÁG", DAY), "eger": ("MAGYARORSZÁG", DUSK), "diosgyor": ("MAGYARORSZÁG", GREY), "tokaj": ("MAGYARORSZÁG", HOT),
           "debrecen": ("MAGYARORSZÁG", DAY), "gyula": ("MAGYARORSZÁG", DUSK), "szeged": ("MAGYARORSZÁG", DAY), "kecskemet": ("MAGYARORSZÁG", DAY),
           # the sights of Budapest
           "bigparliament": ("BUDAPEST", DUSK), "basilica": ("BUDAPEST", DAY), "budacastle": ("BUDAPEST", DUSK), "bastion": ("BUDAPEST", DAY), "citadella": ("BUDAPEST", DAY), "gellert": ("BUDAPEST", GREY), "watertower": ("BUDAPEST", DAY), "lookout": ("BUDAPEST", DUSK),
           "opera": ("BUDAPEST", NIGHT), "heroes": ("BUDAPEST", DAY), "baths": ("BUDAPEST", SNOW), "vajdahunyad": ("BUDAPEST", DUSK), "synagogue": ("BUDAPEST", DAY), "market": ("BUDAPEST", GREY), "keleti": ("BUDAPEST", DUSK), "cafe": ("BUDAPEST", NIGHT)}


def build(sprites):
    size = {}
    for file, (sprite, name, date, shape, ink) in STAMPS.items():
        p = passport(sprites[sprite], name, date, shape, ink)
        size[file] = [p.w, p.h]
        p.save(ROOT / "img" / "stamps" / f"{file}.png")
    for sprite, (name, sky, *art) in POSTAGE.items():     # a small landmark can have a larger drawing on its stamp
        p = postage(sprites[art[0] if art else sprite], name, sky)
        size["post-" + sprite] = [p.w, p.h]
        p.save(ROOT / "img" / "stamps" / f"post-{sprite}.png")
    js = ROOT / "js" / "sprites.js"                 # their sizes, so the page can leave room before they have loaded
    lines = [l for l in js.read_text().splitlines() if not l.startswith("window.STAMPS")]
    js.write_text("\n".join(lines + ["window.STAMPS = " + json.dumps(size, separators=(",", ":")) + ";"]) + "\n")
    postmark().save(ROOT / "img" / "stamps" / "postmark.png")
    print("stamps", len(STAMPS), "+", len(POSTAGE))


if __name__ == "__main__":
    import sights
    import towns
    from sprites import all_sprites
    build({**all_sprites(), **towns.sprites(), **sights.sprites()})
