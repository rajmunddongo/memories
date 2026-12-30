"""The traveller, 46 pixels tall and dressed for the day, plus one good friend."""
import numpy as np

from pixelkit import Px, rgb

HAIR = dict(h="#2e1d1e", H="#4a2e26", L="#6d4632")
SKIN = dict(s="#f2b78f", S="#cf8a69", t="#ffd6b2", e="#2a1a24", b="#3a2422", m="#a14c40", w="#fff4ea")

HEAD = [
    "....hhhhhh....",
    "..hhHHHHHhhh..",
    ".hHLLLHHHHHhh.",
    ".hLLLHHHHHHhhh",
    "hHLLHHHHHHhhhh",
    "hHHHhhshhHhhhh",
    "hHhtsssssshhhh",
    "hhttsssssssshh",
    "hstbbssssbbsSh",
    "tstststssststSS"[:14],
    "tsstessssetsSS",
    ".ttsessssessS.",
    ".ttsssSSsssSS.",
    ".ttsmssssmSSS.",
    "..tssmmmmsSS..",
    "...tsssssSS...",
    "....SssSSS....",
    "....SSsSSS....",
]
SHORT_HAIR = [
    "....hhhhhhh...",
    "..hHLLHHHhhh..",
    ".hHLLHHHHHhhh.",
    ".hHLHHHHHHhhh.",
    ".hHHHHHHHHhhh.",
    ".hHssshhsssSh.",
    ".hssssssssssh.",
    ".hsssssssssSh.",
]
SIDE = [                                   # looking to the right
    "....hhhhhh....",
    "..hhHHHHHHhh..",
    ".hHHHHHLLLHhh.",
    "hHHHHHHHLLLHh.",
    "hHHHHHHHHHHHh.",
    "hHHHHHHhhhsss.",
    "hHHHHHhsssssst",
    "hHHHHhsssbbbst",
    "hHHhShsssssst.",
    "hHHSsssssesstt",
    ".hhSsssssesstt",
    ".hhSSsssssssst",
    "..hSSssssssst.",
    "...SSssssmmm..",
    "...SSSsssssst.",
    "....SSSSsss...",
    "....SSSs......",
    "....SSss......",
]
CAP = [
    "....wwwwww....",
    "..wwwwwwwwww..",
    ".wwwBBBBBwwww.",
    ".wwwBwBwBwwww.",
    ".wwwBBBBBwwww.",
    ".RRRRRRRRRRRR.",
    "RRRRRRRRRRRRRR",
    "hhrrrrrrrrrrhh",
]

BODY = [                                   # hands in the pockets
    "....3331ss1222....",
    "..33311111111222..",
    ".3331111111111222.",
    ".3331111111111222.",
    "333211111111114222",
    "333211111111114222",
    "333211111111114222",
    "333211111111114222",
    "333211111111114222",
    ".3321111111111422.",
    ".tt211111111114SS.",
    "..ss1111111111SS..",
    "...skkkkkkkkkkS...",
    "....7555555566....",
    "....7555555566....",
]
LEGS = [
    "....7555665566....",
    "....7555.65566....",
    "....7556.65566....",
    "....7556..5566....",
    "....7556..5566....",
    "....7556..5566....",
    "....7556..5566....",
    "....7556..5566....",
    "....7556..5566....",
    "....7556..5566....",
    "....XXXX..XXXX....",
    "...xxxxX..xxxxX...",
    "...XXXXX..XXXXX...",
]
BARE = [
    "....7555665566....",
    "....7555.65566....",
    "....7556.65566....",
    "....7556..5566....",
    "....tssS..tssS....",
    "....tssS..tssS....",
    "....tssS..tssS....",
    "....tssS..tssS....",
    "....tssS..tssS....",
    "....tssS..tssS....",
    "....XXXX..XXXX....",
    "...xxxxX..xxxxX...",
    "...XXXXX..XXXXX...",
]


def tones(main, shade, light, dark=None):
    return {"1": main, "2": shade, "3": light, "4": dark or shade}


def trousers(main, shade, light):
    return {"5": main, "6": shade, "7": light}


def shoes(light, shade):
    return dict(x=light, X=shade)


W, H = 26, 48
OX, HX, TOP = 4, 6, 1                      # where body and head start inside the sprite


def hero(top, legs, shoe, *, shorts=False, belt="#6b3b28", hair=HAIR, skin=SKIN, head="front", cap=False, shades=False, straps=False, short_sleeves=False,
         tag=False, over=None):
    p = Px(W, H)
    c = {**hair, **skin, **top, **legs, **shoe, "k": belt}
    y = TOP + 18
    bag = straps if isinstance(straps, tuple) else ("#6d3d24", "#8d5433", "#a8623a", "#7d4427", "#96552f", "#6d3d24")
    if straps:                             # the backpack, seen past the shoulders
        p.rect(OX + 1, y - 1, 16, 9, bag[0])
        p.rect(OX + 1, y - 1, 16, 1, bag[1])
    p.rows(OX, y, BODY, c)
    p.rows(OX, y + len(BODY), BARE if shorts else LEGS, c)
    if short_sleeves:
        for j in range(6, 11):
            for i, ch in enumerate(BODY[j]):
                if i < 3 and ch in "3t":
                    p.dot(OX + i, y + j, skin["t"] if i == 0 else skin["s"])
                if i > 14 and ch in "2S":
                    p.dot(OX + i, y + j, skin["S"])
    if straps:
        for j in range(0, 9):
            p.rect(OX + 5, y + j, 2, 1, bag[2]); p.dot(OX + 6, y + j, bag[3])
            p.rect(OX + 11, y + j, 2, 1, bag[4]); p.dot(OX + 12, y + j, bag[5])
    if tag:
        for j in range(0, 6):
            p.dot(OX + 7 + j // 3, y + 1 + j, "#3d6fd0"); p.dot(OX + 10 - j // 3, y + 1 + j, "#3d6fd0")
        p.rect(OX + 8, y + 7, 3, 4, "#f0702f"); p.rect(OX + 8, y + 7, 3, 1, "#ffa05a")
    p.rows(HX, TOP, SIDE if head == "side" else HEAD, c)
    if head == "short":
        for j, r in enumerate(SHORT_HAIR):
            for i in range(14):
                p.a[TOP + j, HX + i] = 0
        p.rows(HX, TOP, SHORT_HAIR, c)
    if cap:
        for j in range(8):
            p.a[TOP + j, HX:HX + 14] = 0
        p.rows(HX, TOP, CAP, {**c, "w": "#f6f1ea", "B": "#2f4fa8", "R": "#d8392f", "r": "#8f2420"})
    if shades:
        p.rect(HX + 2, TOP + 9, 10, 1, "#1c1620")
        p.rect(HX + 3, TOP + 9, 3, 3, "#1c1620"); p.rect(HX + 8, TOP + 9, 3, 3, "#1c1620")
        p.dot(HX + 4, TOP + 10, "#5c6f95"); p.dot(HX + 9, TOP + 10, "#5c6f95")
    if over:
        over(p, OX, y)
    return p


def open_jacket(c, inner):
    """a jacket worn open: only a strip of what is underneath shows"""
    def draw(p, x, y):
        for j in range(1, 13):
            half = 1 + min(2, j // 2)
            for i in range(9 - half - 1, 9 + half + 1):
                p.dot(x + i, y + j, inner["2"] if i >= 9 + half - 1 else inner["1"])
        for j in range(0, 14):
            half = 1 + min(2, j // 2)
            p.dot(x + 9 - half - 2, y + j, c["3"]); p.dot(x + 9 + half + 1, y + j, c["4"])
        p.rect(x + 4, y + 12, 3, 3, c["1"]); p.rect(x + 11, y + 12, 3, 3, c["2"])
        p.rect(x + 4, y + 14, 3, 1, c["4"]); p.rect(x + 11, y + 14, 3, 1, c["4"])
    return draw


def two_marks(c):
    def draw(p, x, y):
        p.rect(x + 6, y + 4, 6, 1, c); p.rect(x + 6, y + 9, 6, 1, c)
        p.rect(x + 7, y + 4, 1, 6, c); p.rect(x + 10, y + 4, 1, 6, c)
    return draw


def also(*fs):
    def draw(p, x, y):
        for f in fs:
            f(p, x, y)
    return draw


def flowers(p, x, y):
    for i, j, c in [(5, 2, "#8fd6e6"), (6, 3, "#ffffff"), (12, 1, "#a6d86a"), (13, 3, "#8fd6e6"), (1, 4, "#ffffff"), (2, 6, "#a6d86a"), (8, 5, "#8fd6e6"), (9, 6, "#ffffff"),
                    (7, 8, "#a6d86a"), (12, 7, "#ffffff"), (13, 8, "#8fd6e6"), (5, 10, "#8fd6e6"), (6, 11, "#ffffff"), (10, 10, "#a6d86a"), (16, 5, "#8fd6e6"), (15, 3, "#ffffff"), (9, 9, "#8a1626"), (4, 6, "#8a1626"), (11, 4, "#8a1626")]:
        p.dot(x + i, y + j, c)


def thumbs_up(sleeve, skin=SKIN):
    """the right arm comes up, thumb out"""
    def draw(p, x, y):
        for j in range(4, 13):
            p.a[y + j, x + 15:x + 18] = 0
        p.rect(x + 14, y + 2, 4, 5, sleeve["1"]); p.rect(x + 15, y + 6, 4, 2, sleeve["2"]); p.dot(x + 16, y + 3, "#8fd6e6")
        p.rect(x + 17, y + 4, 3, 3, skin["s"]); p.rect(x + 18, y + 1, 3, 4, skin["s"]); p.rect(x + 20, y + 1, 1, 5, skin["S"])
        p.rect(x + 17, y - 3, 5, 4, skin["s"]); p.rect(x + 17, y + 0, 5, 1, skin["S"]); p.rect(x + 17, y - 3, 5, 1, skin["t"]); p.rect(x + 20, y - 2, 2, 1, skin["S"])
        p.rect(x + 17, y - 6, 2, 3, skin["t"]); p.dot(x + 18, y - 5, skin["s"]); p.dot(x + 18, y - 4, skin["s"])
    return draw


def hips(sleeve, skin=SKIN):
    """hands on the hips, elbows out"""
    def draw(p, x, y):
        for j in range(4, 13):
            p.a[y + j, x:x + 3] = 0
            p.a[y + j, x + 15:x + 18] = 0
        for side in (0, 1):
            def d(i, j, w, h, c):
                p.rect(x + (i if not side else 18 - i - w), y + j, w, h, c)
            a, b = (skin["t"], skin["s"]) if not side else (skin["s"], skin["S"])
            d(0, 2, 3, 4, sleeve["3"] if not side else sleeve["2"])
            d(-2, 6, 3, 2, a); d(-3, 8, 2, 2, a); d(-2, 10, 3, 2, b); d(0, 11, 4, 2, b)
    return draw


def tied_sweater(c, d):
    def draw(p, x, y):
        p.rect(x + 3, y + 11, 12, 3, c); p.rect(x + 3, y + 13, 12, 1, d)
        p.rect(x + 7, y + 13, 2, 7, c); p.rect(x + 10, y + 13, 2, 6, d); p.rect(x + 7, y + 12, 4, 2, d)
    return draw


WHITE = tones("#eef0f6", "#c2c8dc", "#ffffff", "#9fa8c6")
JEANS = trousers("#5b7ba8", "#41587f", "#7d9cc6")
BLACK = tones("#2b2c3a", "#1b1b27", "#454759", "#12121b")
DARK = trousers("#23243a", "#171727", "#363a58")
SNEAKERS = shoes("#ffffff", "#b4bace")

WARDROBE = {
    "sunset": lambda: hero(tones("#c3cfea", "#8f9dc8", "#e8eefb", "#7482b2"), trousers("#c2a57f", "#94775a", "#dcc49c"), shoes("#8a5a3a", "#5a3626")),
    "doorway": lambda: hero(tones("#dfe7f5", "#aab9da", "#ffffff", "#8c9cc4"), trousers("#cddcf0", "#9db4d4", "#eef5ff"), shoes("#f2f2f4", "#2a2a36"), shorts=True, cap=True, straps=True, tag=True),
    "lasithi": lambda: hero(tones("#d92f3f", "#9c1c30", "#f0525a", "#7a1428"), trousers("#cdb387", "#9c8059", "#e6d2a8"), SNEAKERS, shorts=True, straps=True, short_sleeves=True, over=also(flowers, thumbs_up(tones("#d92f3f", "#9c1c30", "#f0525a")))),
    "amsterdam": lambda: hero(tones("#f1e3c0", "#c4ab84", "#fff6dd", "#9c8262"), JEANS, SNEAKERS, short_sleeves=True, over=lambda p, x, y: (p.rect(x + 7, y + 4, 4, 4, "#8a4a3a"), p.rect(x + 8, y + 5, 2, 2, "#d9a05a"), p.line(x + 5, y, x + 12, y + 10, "#3a2a30"))),
    "paris": lambda: hero(BLACK, JEANS, shoes("#3a3c4c", "#1b1b27"), head="side", over=lambda p, x, y: (p.rect(x + 4, y - 2, 10, 3, "#2b2c3a"), p.rect(x + 4, y - 2, 10, 1, "#454759"), p.rect(x + 4, y + 11, 10, 4, "#23232f"), p.rect(x + 4, y + 14, 10, 1, "#12121b"), p.rect(x + 9, y + 1, 1, 13, "#12121b"))),
    "prague": lambda: hero(WHITE, trousers("#e2cda0", "#b89c70", "#f6e8c4"), SNEAKERS, shorts=True, straps=True, shades=True, short_sleeves=True, belt="#b89c70"),
    "tenerife": lambda: hero(WHITE, trousers("#8fb0d6", "#6484b0", "#b5d0ee"), SNEAKERS, straps=True, short_sleeves=True, over=also(hips(WHITE), tied_sweater("#27305a", "#1a2040"))),
    "london": lambda: hero(BLACK, DARK, shoes("#3a3c4c", "#1b1b27"), over=open_jacket(BLACK, WHITE)),
    "castle": lambda: hero(BLACK, DARK, SNEAKERS, over=also(open_jacket(BLACK, tones("#4a4436", "#37322a", "#5d5646")), two_marks("#e8dcbc"))),
    "friend": lambda: hero(tones("#6d7a94", "#4d5872", "#8f9cb6", "#3a435a"), trousers("#2b3560", "#1c2344", "#3f4c80"), SNEAKERS, head="short", hair=dict(h="#5a3a28", H="#7a5236", L="#9c6e48"),
                           over=open_jacket(tones("#6d7a94", "#4d5872", "#8f9cb6", "#3a435a"), tones("#2c58b8", "#1f4090", "#4a78d8"))),
}

if __name__ == "__main__":
    k = 8
    sheet = Px(W * 5 + 6, H * 2 + 6, "#7cc3ea")
    for n, f in enumerate(WARDROBE.values()):
        sheet.paste(f(), 3 + (n % 5) * W, 3 + (n // 5) * H)
    sheet.image(k).convert("RGB").save("/tmp/hero.png")
