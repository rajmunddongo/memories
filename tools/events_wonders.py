"""Styles and wonders for the big events: a Japanese map, an embroidered one, a tap that nobody turned off, the tree that reaches the sky, no gravity, and the year 1920.

A name that ends in a digit is one frame of a drawing. Lists of colours go from light to dark. The embroidery has no dark outline: it is thread on linen.
"""
import math

import numpy as np

from goodies import INK, P, art
from pixelkit import Px
from rides import film

LEAF = ["#b9e56c", "#83cb52", "#4fa64a", "#2f7a45", "#1d5638"]
FAR = ["#4fa64a", "#3c8f47", "#2f7a45", "#256a40", "#1d5638"]           # leaves further back
PETAL = ["#ffffff", "#ffe1ea", "#ffbdd2", "#f294b6", "#cf6a95"]
BARK = ["#cf9c62", "#b27d4a", "#94623b", "#734a2e", "#4d3024"]
BRASS = ["#fff3bd", "#ffd25a", "#e3a23c", "#b8742c", "#7f4b24"]
WATER = ["#ffffff", "#c8f2fb", "#8fdcf0", "#4fb0d8"]


# ---------------------------------------------------------------- wood, brass and leaves
def pipe(p, points, r0, r1):
    """Something round along a curve, thick at one end and thin at the other. For every pixel: inside or not, on the light side (1) or the dark one (-1), how far along, and how far away."""
    a, b, c = (np.array(q, float) for q in points)
    y, x = np.mgrid[0:p.h, 0:p.w]
    best, up, at, gap = (np.full((p.h, p.w), 99.) for _ in range(4))
    for t in np.linspace(0, 1, 120):
        (cx, cy), (tx, ty), r = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c, 2 * (1 - t) * (b - a) + 2 * t * (c - b), r0 + (r1 - r0) * t
        far = np.hypot(x - cx, y - cy)
        near, gap = far / r < best, np.minimum(gap, far - r)
        best[near], up[near], at[near] = far[near] / r, (((x - cx) * ty - (y - cy) * tx) / math.hypot(tx, ty) / r * (1 if tx >= 0 else -1))[near], t
    return best <= 1, up, at, gap


def bough(p, points, r0, r1, crack=.14):
    """Wood. What lies behind it gets darker next to it."""
    on, up, at, gap = pipe(p, points, r0, r1)
    p.fill((gap <= 1.1) & ~on & (p.a[..., 3] > 0), BARK[4])
    p.fill(on, BARK[2]); p.fill(on & (up > .45), BARK[1]); p.fill(on & (up > .45) & (up < .62) & (np.sin(at * 17 + 1) > .3), BARK[0]); p.fill(on & (up < -.45), BARK[3])
    p.fill(on & (abs(up - .12) < crack) & (np.sin(at * 13) > -.3), BARK[4]); p.fill(on & (abs(up + .45) < crack) & (np.sin(at * 13 + 3) > .2), BARK[4])


def brass(p, points, r):
    """A shiny pipe."""
    on, up, _, _ = pipe(p, points, r, r)
    for limit, tone in ((9, 1), (.62, 0), (.4, 1), (.05, 2), (-.35, 3), (-.75, 4)):
        p.fill(on & (up <= limit), BRASS[tone])


def ring(p, x, y, w, h, upright=False):
    """a brass ring around the pipe"""
    n = w if upright else h
    for i in range(n):
        tone = BRASS[1 if i < 1 else 0 if i < n * .2 else 1 if i < n * .4 else 2 if i < n * .62 else 3 if i < n * .85 else 4]
        p.rect(*((x + i, y, 1, h) if upright else (x, y + i, w, 1)), tone)


def clump(p, cx, cy, r, tones=LEAF):
    """One round mass of leaves or blossoms."""
    y, x = np.mgrid[0:p.h, 0:p.w].astype(float)
    dx, dy, n, turn = x - cx, (y - cy) / .88, max(7, round(r)), cx * 1.3
    far, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    reach = r - 1.9 + 2 * abs(np.cos(a * n / 2 + turn)) ** .8
    on, light = far <= reach, (-dx * .6 - dy * .8) / r + .1 * np.cos(a * n + turn * 2)
    p.fill((far <= reach + 1.5) & ~on & (dx * .55 + dy > -.1 * r) & (p.a[..., 3] > 0), tones[4])
    tone = np.where(light > .4, 1, np.where(light < -.36, 3, 2))
    for i in (1, 2, 3):
        p.fill(on & (tone == i), tones[i])
    if tones is FAR:
        return
    start = np.random.default_rng(int(cx * 7 + cy * 13))
    for out in np.arange(3.2, r - 1.5, 3.7):              # single leaves catch the light
        n, off = max(3, int(out * 1.25)), start.random() * 6
        for i in range(n):
            x, y = round(cx + out * math.cos(off + i * math.tau / n)), round(cy + out * .88 * math.sin(off + i * math.tau / n))
            if 1 < x < p.w - 2 and 1 < y < p.h - 2 and on[y, x] and on[y, x + 1] and on[y + 1, x + 1]:
                p.rect(x, y, 2, 1, tones[tone[y, x] - 1])
                if tone[y, x] > 1:
                    p.dot(x + 1, y + 1, tones[3])


# ---------------------------------------------------------------- the Japanese map
def torii():
    """The gate to a shrine."""
    p = Px(36, 32)
    for y in range(8, 31):                                # two pillars, further apart at the foot
        x, n = 9 - (y > 14) - (y > 22), 4 + (y > 22)
        a, b, c = ("#e2483d", "#ff8a6b", "#a92f3f") if y < 26 else ("#3a3560", "#6e7699", "#2b2836")
        for x in (x, 36 - x - n):
            p.rect(x, y, n, 1, a); p.dot(x, y, b); p.dot(x + n - 1, y, c)
    p.rect(4, 14, 28, 4, "#e2483d"); p.rect(4, 14, 28, 1, "#ff8a6b"); p.rect(4, 17, 28, 1, "#a92f3f")
    p.rect(15, 8, 6, 6, "#ffd25a"); p.rect(16, 9, 4, 4, "#3a3560")
    for x in range(1, 35):                                # the beams on top bend up at both ends
        y = 5 - round(3 * (abs(x - 17.5) / 17) ** 2.2)
        if 1 < x < 34:
            p.rect(x, y + 2, 1, 3, "#e2483d"); p.dot(x, y + 4, "#a92f3f")
        p.rect(x, y - 1, 1, 3, "#3a3560"); p.dot(x, y - 1, "#6e7699")
    return p.outline(INK)


def fuji():
    """The mountain on every postcard from Japan."""
    p = Px(66, 34)
    fingers = [0, 1, 3, 5, 4, 2, 1, 2, 4, 6, 7, 5, 3, 1, 0, 2, 4, 3]
    for x in range(1, 65):
        d = min(1, max(0, abs(x - 32.5) - 5) / 26.5)
        for y in range(2 + round(30.4 * (1 - (1 - d) ** 1.75)) + (x in (31, 32, 35)), 33):
            half = 5 + 26.5 * (1 - (1 - (y - 2) / 30.4) ** .571)
            light, dark = 31 - .16 * half + (y * 7 % 6) * .55, 33.5 + .3 * half + ((y * 5 + 2) % 7) * .5      # spurs run down from the top
            tone = 0 if x < light else 1 if x < dark else 2
            p.dot(x, y, (("#ffffff", "#e3e9fa", "#b7c3ea") if y < 9 + fingers[x % 18] else ("#8f97e2", "#6f78cc", "#525aa8"))[tone])
    return p.outline(INK)


def pagoda():
    """Five storeys, five roofs that turn up at the corners."""
    p = Px(30, 42)
    p.rect(14, 1, 2, 6, "#ffd25a"); p.rect(15, 2, 1, 5, "#c47a2c")
    for y in (2, 4):
        p.rect(13, y, 4, 1, "#ffd25a"); p.rect(15, y, 2, 1, "#c47a2c")
    for i, w in enumerate((8, 9, 11, 12, 14)):
        x, y, n = 20 - w, 6 + 7 * i, 2 * w - 10
        p.rect(x, y + 3, n, 4, "#fff3d6"); p.rect(x + n - 2, y + 3, 1, 4, "#dcc6a0"); p.rect(x, y + 3, n, 1, "#7a3a44")      # a storey
        for post in (x, 14, 15, x + n - 1):
            p.rect(post, y + 4, 1, 3, "#e2483d" if post < 15 else "#a92f3f")
        p.rect(x - 1, y + 6, n + 2, 1, "#e2483d"); p.rect(15, y + 6, x + n - 14, 1, "#c23a3a")
        p.rect(x - 1, y, n + 2, 1, "#7f9fc0"); p.rect(x - 3, y + 1, n + 6, 1, "#557aa3"); p.rect(x - 5, y + 2, n + 10, 1, "#3d5a85")      # and its roof
        p.dot(x - 5, y + 1, "#7f9fc0"); p.dot(x + n + 4, y + 1, "#557aa3"); p.rect(x + n, y + 1, 3, 1, "#3d5a85")
    return p.outline(INK)


def sakura():
    """A cherry tree on its best day of the year."""
    p, q = Px(34, 30), Px(34, 30)
    bough(p, [(14, 27), (14, 21), (18, 13)], 2.7, 1.8, 0); bough(p, [(14, 22), (11, 18), (7, 14)], 1.8, 1.3, 0); bough(p, [(16, 20), (21, 18), (26, 14)], 1.8, 1.3, 0)
    p.a[29:] = 0
    p.outline(INK)
    for c in ((7, 12, 6), (26, 12, 6.2), (17, 8, 7.4), (11, 7, 5.8), (22, 7, 5.6), (16, 13, 5)):
        clump(q, *c, PETAL)
    p.paste(q.outline(INK), 0, 0)
    for x, y in ((4, 22), (8, 26), (6, 28), (20, 27), (24, 23), (23, 28), (28, 26), (30, 20)):
        p.dot(x, y, PETAL[2 + x // 4 % 2])
    return p


def koi(f, a, b, c):
    """A streamer in the shape of a carp. The wind comes from the right."""
    flat = Px(32, 10).rows(0, 0, """
        ............bbbbbb..............
        bb.......bbaaaaaaaaaaaaaaaa.....
        abbb...baaaaaaaaaaaaaaaaaaaaaa..
        .aabbbaacacacacacaaabWWWaaaaaaW.
        ..aaaaacacacacacacabWWKKWaaaaaKW
        ..aaaaaacacacacacaabWWKKWaaaaaKW
        .aabbaaacacacacacaaabWWWaaaaaaW.
        abbb...bWWWWWWWWaaaaaaaaaaaWWW..
        bb........WWWWWWWWWWWWWWWW......
        ..............bbbb..............""".split(), dict(a=a, b=b, c=c, W="#ffffff", K=INK))
    p = Px(34, 14)
    for x in range(32):
        y = 2 + round((32 - x) / 32 * 1.9 * math.sin(x / 4.6 + f * math.pi))
        p.a[y:y + 10, x + 1] = flat.a[:, x]
    return p.outline(INK)


def crane(f):
    """Whoever folds a thousand of them has a wish. This one is real."""
    return film("""
        .....WWWW................... ............................
        ......WWWWWW...wwww......... ............................
        .......WWWWWW.wwwww......... ............................
        .......kWWWWWWwwwww.....RR.. ........................RR..
        ........kWWWWWWwwww....RRWW. .......................RRWW.
        ........kkWWWWWWwww....kWKYY .......................kWKYY
        .........kkWWWWWWww...kkkWW. ......................kkkWW.
        ..........kkWWWWWww..WWkk... .....................WWkk...
        ....kk....kWWWWWWWwWWWkk.... ....kk......WWWWWWWWWWkk....
        ...kkkkWWWWWWWWWWWWWWkk..... ...kkkkWWWWWWWWWWWWWWkk.....
        ....kkkWWWWWWWWWWWWWk....... ....kkkWWWWWWWWWWWWWk.......
        GGGGGkkkWWWWWWWWWWw......... GGGGGkkwwWWWWWWWWWww........
        GGGGGG..wwwwwwwwww.......... GGGGGG.kkWWWWWWWwwww........
        ............................ .......kkWWWWWWwwwww........
        ............................ ......kkWWWWWWwwwww.........
        ............................ ......kWWWWWW.wwww..........
        ............................ .....kWWWWWW...ww...........
        ............................ .....WWWWW..................""", f, w="#cfdaec", G="#5a5f7e", Y="#e0b04a")


def paperlamp():
    """A red paper lantern."""
    return art("""
        ..kkk..
        .RRRRR.
        RHRRRRr
        rrrrrrr
        RHRRRRr
        rrrrrrr
        RHRRRRr
        rrrrrrr
        .RRRRr.
        ..kkk..
        ...Y...
        ...Y...""")


def omoide():
    """The word for memories."""
    p = Px(52, 18)
    for x, rows in ((1, """
        .##############.
        .##############.
        .##....##....##.
        .##############.
        .##############.
        .##....##....##.
        .##############.
        .##############.
        ................
        ......###.......
        .##.##.###..##..
        .##.##...#..###.
        ##..##.......##.
        ##..##....##.###
        ##..########..##
        .....######....."""), (20, """
        .............
        ##...........
        ##......##...
        ##......###..
        ##.......##..
        ##.......###.
        ##........##.
        ##........##.
        ##...#....###
        ###.##.....##
        .##.##.....##
        .#####.......
        ..###........"""), (36, """
        ......###......
        ......###......
        .##...###...##.
        .##...###...##.
        .##...###...##.
        .##...###...##.
        .#############.
        .#############.
        ......###......
        ##....###....##
        ##....###....##
        ##....###....##
        ##....###....##
        ###############
        ###############
        .............##""")):
        p.rows(x, 1, rows.split(), {"#": "#fff6df"})
    return p.outline(INK)


# ---------------------------------------------------------------- the embroidered map
THREAD = dict(R="#d92b34", r="#a01c36", H="#ff7d6e", P="#ffb7bd", Y="#ffc93c", y="#fff0b0", O="#f28a2c", B="#2f72c4", b="#1d4b93", C="#8ccbf2", E="#3f9a45", L="#93d052", W="#fffdf2")


def stitched(text, mirror=""):
    """Embroidery. Mirror x: the text is the left half of it, xy: a quarter. The threads run outwards and shine a little in turn."""
    rows = text.split()
    if "x" in mirror:
        rows = [r + r[-2::-1] for r in rows]
    if "y" in mirror:
        rows += rows[-2::-1]
    p = Px(len(rows[0]), len(rows)).rows(0, 0, rows, THREAD)
    y, x = np.mgrid[0:p.h, 0:p.w]
    dx, dy = x - (p.w - 1) / 2, y - (p.h - 1) / 2
    thread = np.where(abs(dx) > abs(dy) * 1.8, y % 2, np.where(abs(dy) > abs(dx) * 1.8, x % 2, np.where(dx * dy > 0, x - y, x + y) // 2 % 2))
    p.a[..., :3] = np.where(thread[..., None] == 1, (p.a[..., :3] * .95).round(), p.a[..., :3])
    return p


def flowerA():
    """A red rose with eight petals."""
    return stitched("""
        .........RR
        .EEE...RRRR
        .LEEE.RRRHH
        .LLEERRrRHP
        .LLLRRRRrHP
        ...RRHHRrHH
        ..RRRHPHRrr
        .RRrRRHHrYY
        .RRRrRRrYYY
        RRHHHHrYYBB
        RRHPPHrYYBC""", "xy")


def flowerB():
    """A blue flower with five petals."""
    return stitched("""
        ........BBB
        .LL....BBCC
        LLEE...BCCC
        .EEEE..BCCB
        ..EEBBBbCCb
        ..BBBCCbBCb
        .BBCCCCCbWW
        .BCCCBBWWYY
        .BCCBbbWYYR
        .BBCCBBWYRR
        .BBBCCBWYYR
        ..bbBBBbWYY
        .EE.bbBBbWW
        LLEEEBCbBCb
        .LLEBBCBCCb
        ...EBCCCCCb
        ....BBCCCBb
        .....BBBB.E
        ........EEE
        ........LLE
        .........LE""", "x")


def flowerC():
    """A yellow flower with leaves all around it."""
    return stitched("""
        ......EE..Y
        ....LLEE.YY
        .....LLEYYY
        ...YYYLEYYO
        .L.YYYYOYyO
        .LLYYyyOYyR
        EELLYyyORRR
        EEEEOOORRRY
        ..YYYYRRYYY
        .YYyyRRYYBB
        YYYOORRYYBW""", "xy")


def tulip():
    """The tulip that is on every painted chest in Hungary."""
    return stitched("""
        ........Y
        .R.....YY
        RR....YYO
        RRR..YYOO
        RHR..YYOB
        RHHRrYOBB
        RHPHRrOBC
        RHPHRrOBB
        RRHPHRrOB
        .RHPHRrOO
        .RRHHHRrO
        ..RRHHRrr
        ...RRRRRr
        .....rrEE
        .LL.....E
        LLLE....E
        LEELE...E
        .EEELE..E
        ..EEELE.E
        ...EEEELE
        .....EEEE""", "x")


def folkbird():
    """A bird with a crest and a tail in three colours."""
    return stitched("""
        ...............Y.R.Y...
        ................RYR....
        ...............BBBBB...
        ..............BBBBWBB..
        RR............BBBWbBYYY
        RRR...........BBBBBBYO.
        HRRR..........BBBBBB...
        .HRRR........CBBBBB....
        YYHRRRR.....BCBYBYB....
        OYYYHRRRBBBBBBCBYBYB...
        .OOYYYRRBBHHHHBCBYBB...
        EE.OOYYRBHRRRRHBCBYB...
        LEEEOObBHRYRYRRHBCBB...
        .LLEEEbHRRRRRRRHBBB....
        ...LLLbbHHRYRYRHBB.....
        .......bbbHHHHHBB......
        .........bbbbbbb.......
        ...........O..O........
        ..........OO.OO........""")


def folkheart():
    """A heart with a white seam and small flowers in it."""
    return stitched("""
        ...RRRR...
        .RRWRWRRR.
        RRWRRRRWRR
        RWRRYRRRWR
        RRRYBYRRRW
        RWRRYRERRR
        RRRRERRWWR
        RWRREEWWWB
        .RRRLEWWYY
        .RWRRLRBYO
        ..RRRRWWYY
        ..RWRRWWWB
        ...RRRRWWR
        ....RWRLEE
        .....RRWLE
        .......RRW
        ........RR""", "x")


def granny(f):
    """She embroiders the whole country. f 1: she pulls the thread through."""
    c = dict(P="#f08a7a", m="#c0504a", C="#dff6fa", S="#fff6df", t="#e0b070", n="#a9713f")
    p = Px(18, 21).paste(art("""
        ...RRRRR...
        .RRYRRRYRR.
        RRRRRYRRRRr
        RRwwwwwwwRr
        RwFFFFFFFwr
        RFCCCFCCCFr
        RGCKCGCKCGr
        RFCCCFCCCFr
        RPPFFfFFPPr
        RFFmFFFmFFr
        .RFFmmmFFr.
        ..RRRrRRR..
        ..RRbrbRRb.
        .bbwbbbwbb.
        bbbWWWWWbbb
        bwbWRWYWbwb
        bbbWEWEWbbb
        bbwRYRYRwbb
        ..kkk.kkk..""", **c), 0, 0)
    p.paste(art("..tttt.. .tSSSSn. tSSRRSSn tSRYYRSn tSRYYRSn tSSRRSEn .nSSEEn. ..nnnn..", **c), 8, 10)
    p.paste(art("....FF ....FF ...bbb ..bbb. bbbb.. bbb..." if f else "bb... bbbFF .bbFF", **c), *((8, 5) if f else (7, 11)))
    for x, y in ((16, 8), (16, 9), (16, 10), (15, 11), (15, 12), (14, 13)) if f else ():
        p.dot(x, y, P["R"])
    for x, y in ((16, 5), (17, 4)) if f else ((13, 14), (14, 15)):      # the needle
        p.dot(x, y, P["G"])
    return p


# ---------------------------------------------------------------- somebody has left the water on
def faucet(f):
    """f 2: closed. The stream looks the same again after eight rows, so it can be as long as it has to be."""
    p, tones = Px(52, 44), {**P, **{str(i): c for i, c in enumerate(BRASS)}}
    brass(p, [(-6, 18), (12, 18), (30, 18)], 5); brass(p, [(29, 18), (44, 18), (44, 26)], 5)
    ring(p, 4, 11, 4, 15); brass(p, [(16, 18), (19, 18), (22, 18)], 7.6)
    ring(p, 14, 8, 11, 4, True); ring(p, 17, 5, 5, 4, True); ring(p, 38, 25, 13, 5, True)
    p.a[30:] = 0
    for x, y in ((5, 24), (6, 25), (7, 24), (12, 23), (13, 24), (14, 24), (25, 23), (26, 22), (15, 11), (23, 11), (39, 29), (40, 29), (40, 28), (47, 29)):      # it is old
        p.dot(x, y, "#6fae93" if x % 2 else "#4c8f7c")
    reach = 13 if f < 2 else 8                            # closed: the handle has been turned
    brass(p, [(19 - reach, 4), (19, 4), (19 + reach, 4)], 1.9)
    for x in (16 - reach, 16 + reach):
        p.rows(x, 1, ["..111..", ".10112.", "1001122", "1011123", "1111223", ".12233.", "..334.."], tones)
    p.rows(15, 0, [".........", "..11111..", ".1BBBBB2.", ".1BWBBB3.", ".1BBBBb3.", ".1BBBbb3.", "..22333.."], tones)
    p.outline(INK)
    if f == 2:
        return p.paste(art("..W.. ..W.. .WCc. .WCc. WCccB WCccB .cBB.", W=WATER[0], C=WATER[1], c=WATER[2], B=WATER[3]), 41, 30)
    p.rect(39, 30, 11, 14, INK)
    for y in range(31, 44):
        for x in range(9):
            shine = (y - 4 * f + (0, 5, 2, 7, 4, 1, 6, 3, 0)[x]) % 8 < 3
            p.dot(40 + x, y, WATER[((1, 0, 1, 2, 1, 2, 2, 3, 3), (0, 0, 0, 0, 0, 1, 1, 2, 2))[shine][x]])
    return p


def duck(f):
    """A bath duck that has outgrown the bath. f 1: a little lower in the water."""
    p, y = Px(28, 24), f
    p.poly([(1, 7 + y), (3, 6 + y), (8, 11 + y), (4, 17 + y), (2, 14 + y)], "#ffd93f"); p.ellipse(12, 15 + y, 10.6, 6.2, "#ffd93f"); p.ellipse(18, 7 + y, 6.2, 5.9, "#ffd93f")
    p.fill((p.a[..., 3] > 0) & (np.add.outer(np.arange(24) * .9, np.arange(28) * .25) > 19 + y), "#f2b23c")
    p.poly([(23, 6 + y), (26, 7 + y), (26, 9 + y), (23, 10 + y)], P["O"]); p.rect(23, 9 + y, 3, 1, P["o"])
    p.rows(5, 12 + y, ["..yyyy...", "oyYYYYYy.", ".oYYYYYYo", "..ooYYoo.", "....oo..."], dict(y="#fff3b0", Y="#ffe469", o="#d98f2a"))
    p.rect(20, 5 + y, 2, 3, INK); p.dot(20, 5 + y, "#ffffff"); p.rect(14, 3 + y, 2, 1, "#fff3b0"); p.rect(13, 4 + y, 2, 2, "#fff3b0"); p.rect(20, 9 + y, 2, 1, "#ff9f5c")
    p.a[21:] = 0
    p.outline(INK)
    p.a[21:] = 0                                          # the rest of it is under water
    for x, y, w, tone in ((0, 21, 28, 1), (2, 22, 24, 2), (6, 23, 16, 3), (3 + 2 * f, 21, 7, 0), (17 - 2 * f, 21, 6, 0), (8 - 3 * f, 22, 6, 1), (18 + 2 * f, 22, 4, 1)):
        p.rect(x, y, w, 1, WATER[tone])
    return p


# ---------------------------------------------------------------- the tree that reaches the sky
MOSS = dict(l="#b9e56c", m="#76bf4f", d="#4a9a47")
TOADSTOOLS = ["...RRR..", "..RWRRR.", ".RRRRWRr", ".RRWRRrr", "...SSs..", "RR.SSs..", "WRrSSs..", "Ss.KKK..", "SsK....."]
CRACKS = ["6,0 6,5 5,9 5,14 6,19 6,23", "11,0 11,4 9,8 9,13", "12,9 12,14 11,18 11,23", "16,0 16,6 15,8", "15,18 16,20 16,23", "22,0 22,3 23,7 23,15 22,19 22,23", "27,0 27,6 28,10 27,15 27,23", "30,3 30,9", "3,8 3,13", "25,10 25,14"], \
         ["6,0 6,4 7,8 7,12 6,17 6,23", "11,0 11,7 12,11 12,15 11,19 11,23", "16,0 16,3 15,5", "15,18 16,20 16,23", "22,0 22,3 23,5", "23,18 22,20 22,23", "27,0 27,5 28,9 28,15 27,19 27,23", "3,3 3,7", "9,12 9,18", "30,12 30,18"]


def bark(kind):
    """One piece of the trunk. The cracks leave it where the next piece goes on with them, whichever of the two that is."""
    p = Px(34, 24)
    for y in range(24):
        a, b = [3 < y < 9 or 15 < y < 20, 7 < y < 14][kind], [5 < y < 11 or 18 < y < 22, 2 < y < 7 or 12 < y < 19][kind]
        p.rect(2 - a, y, 30 + a + b, 1, BARK[2]); p.rect(2 - a, y, 5 + a, 1, BARK[1]); p.rect(22, y, 10 + b, 1, BARK[3])
    for path in CRACKS[kind]:
        points = [tuple(map(int, q.split(","))) for q in path.split()]
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            for y in range(y0, y1 + 1):
                x = round(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
                p.dot(x, y, BARK[3 if x < 9 else 4]); p.dot(x + 1, y, BARK[0 if x < 14 else 1 if x < 20 else 2])
    return p


def trunk(kind):
    """The same with what lives on it: moss, and toadstools or a hole where a branch has been."""
    p = bark(kind).outline(INK)
    if kind:
        p.rows(14, 6, ["...DDDD..", "..DLLMMD.", ".DLDDDDMD", ".DLDKKDMD", "DLDKKKDMD", "DLDKKKDMD", "DMDKKDMMD", "DMMDDDMD.", ".DMMMMD..", "..DDDD..."], dict(D=BARK[4], L=BARK[0], M=BARK[1], K="#2b1c1c"))
        return p.rows(1, 14, ["llm...", "lmmmm.", "mmmmmd", "mmdmd.", "dd.d..", "d....."], MOSS).rows(27, 2, ["..lm.", ".lmmd", "lmmmd", "mmd.d", ".d..."], MOSS)
    p.rows(1, 3, [".llm....", "llmmmm..", "lmmmmmmd", "mmmdmmd.", "mdm.dd..", ".d..d..."], MOSS)
    return p.rows(22, 9, TOADSTOOLS, {**P, "S": "#fff0cf", "s": "#dcc6a0", "K": BARK[4]})


def goldapple():
    """One of the apples from the top of the tree."""
    return art("""
        ...N.EE
        ...NEE.
        .YYNYA.
        YyyYYYA
        YyYYYYA
        YYYYYAa
        YYYYAAa
        .YA.Aa.""")


def small_apple():
    """The same from further away."""
    return art("...N. .YNYA YyYYA YYYYA .YAA.")


def castle():
    """Whoever climbs all the way up finds it."""
    return art("""
        ...........YRR.........
        ...........YRRR........
        ...........Y...........
        ...........V...........
        ...Y......HVv.......Y..
        ...V......HVv.......V..
        ..HVv....HVVvv.....HVv.
        ..HVv....HVVvv.....HVv.
        .HVVvv..HVVVvvv...HVVvv
        .HVVvv..HVVVvvv...HVVvv
        ..WWw....WWWww.....WWw.
        ..WDw....WDWDw.....WDw.
        ..WDw....WDWDw.....WDw.
        ..WWw....WWWww.....WWw.
        ..WWwW.W.WWWww.W.W.WWw.
        ..WWwWWWWWWWwwWWWWwWWw.
        ..WDwWWWWWYYwwWWWWwWDw.
        ..WDwWDWWYNNYwWWDWwWDw.
        ..WWwWWWWYNNYwWWWWwWWw.
        ..WWwWWWWYNNYwWWWWwWWw.
        ..WWwWWWWYNNYwWWWWwWWw.""", W="#fff6e0", w="#dcc6a0", V="#8a5fc4", v="#5f3f98", H="#b993e6", D="#4a3f78")


def treetop():
    """The lowest rows are a piece of trunk, so that the next one fits below."""
    p, house, wood, leaves, line = (Px(132, 74) for _ in range(5))
    for c in ((30, 41, 17), (102, 41, 17), (66, 37, 19), (47, 35, 14), (87, 34, 14)):
        clump(p, *c, FAR)
    far = p.outline(INK).a[..., 3] > 0
    wood.paste(bark(0), 49, 50)
    bough(wood, [(58, 70), (55, 59), (32, 50)], 7.4, 4); bough(wood, [(73, 70), (76, 59), (100, 50)], 7.4, 4)
    seam = bark(0)
    seam.a[:18] = 0
    p.paste(house.paste(castle(), 54, 1), 0, 0).paste(wood.paste(seam, 49, 50).outline(INK), 0, 0)
    for c in ((14, 49, 12.5), (118, 49, 12.5), (30, 56, 13), (103, 56, 13), (22, 38, 12), (110, 37, 12), (44, 47, 13), (88, 47, 13), (66, 45, 14), (36, 31, 11), (96, 30, 11), (52, 32, 11), (80, 32, 11), (66, 31, 10.5)):
        clump(leaves, *c)
    line.a = leaves.a.copy()
    line.outline(INK)                                     # but no line between leaves and leaves
    leaves.fill((line.a[..., 3] > 0) & (leaves.a[..., 3] == 0) & (~far | (house.a[..., 3] > 0) | (wood.a[..., 3] > 0)), INK)
    p.paste(leaves, 0, 0)
    for x, y in ((8, 45), (24, 57), (20, 33), (39, 45), (34, 26), (50, 34), (62, 47), (78, 37), (86, 49), (94, 28), (108, 38), (101, 58), (117, 50)):
        p.paste(small_apple(), x, y)
    return p


def branch(side):
    """The first eight pixels lie on the trunk. There the edge is only a crack in the bark, so that the branch grows out of it."""
    right = side == "R"
    at = lambda x: x if right else 57 - x
    p, leaves = Px(58, 30), Px(58, 30)
    bough(p, [(at(7), 21), (at(22), 23), (at(43), 11)], 6.6, 2.2); bough(p, [(at(17), 21), (at(30), 23), (at(47), 21)], 3.4, 1.8, 0); bough(p, [(at(14), 18), (at(18), 15), (at(19), 8)], 2.6, 1.6, 0)
    bare = p.a[..., 3] == 0
    p.outline(INK)
    for x in range(8):
        for y in np.flatnonzero(bare[:, at(x)] & (p.a[:, at(x), 3] > 0)):
            p.dot(at(x), y, BARK[4])
    for x, y, r in ((20, 7, 6.4), (47, 21, 7.4), (33, 8, 6.6), (49, 10, 8), (40, 12, 8)) if right else ((19, 8, 6.4), (45, 21, 7.4), (49, 11, 8), (32, 7, 7), (40, 13, 8)):
        clump(leaves, at(x), y, r)
    p.paste(leaves.outline(INK), 0, 0)
    for x, y in ((30, 22), (47, 6)) if right else ((29, 22), (43, 9)):
        p.paste(small_apple(), at(x) - (0 if right else 6), y)
    return p


def roots():
    """Where the trunk meets the ground."""
    p, top = Px(70, 20).paste(bark(1), 18, 0), bark(1)
    p.a[9:] = 0
    top.a[5:] = 0
    for path, r0, r1 in (([(25, 3), (18, 13), (3, 17)], 6, 2), ([(44, 3), (51, 13), (66, 17)], 6, 2), ([(30, 7), (28, 14), (19, 18)], 4.6, 2.4), ([(40, 7), (42, 14), (51, 18)], 4.6, 2.4), ([(35, 7), (34, 14), (34, 20)], 4.4, 3)):
        bough(p, path, r0, r1)
    p.paste(top, 18, 0).rows(13, 9, ["....lm.", "..lmmmd", ".lmmmd.", "lmmdmd.", "mmd.d..", "dd....."], MOSS).rows(56, 5, TOADSTOOLS[:5] + 3 * TOADSTOOLS[4:5], {**P, "S": "#fff0cf", "s": "#dcc6a0"})
    return p.outline(INK)


def climber(f):
    """The little swineherd of the tale, seen from behind."""
    return film("""
        .......WW... .......WW...
        F..kkkkW.... ...kkkkW...F
        FF.kkkkk.... ...kkkkk..FF
        WW.RRRRR.... ...RRRRR..WW
        WWkkkkkkkk.. ..kkkkkkkkWW
        .WWNNNNNN... ...NNNNNNWW.
        ..WWNNNNW... ...WNNNNWW..
        ..WWWWWWWWW. .WWWWWWWWW..
        ..WWWWWWwWWF FWWwWWWWWW..
        ..wWWWWWw.FF FF.wWWWWWw..
        ...RRRRRR... ...RRRRRR...
        ...WWWWWWWW. .WWWWWWWW...
        ...WWWwWWWWW WWWWWwWWW...
        ...WWWw.wWWW WWWw.wWWW...
        ..WWWw..kkk. .kkk..wWWW..
        ..WWW....... .......WWW..
        ..kkk....... .......kkk..""", f, k="#3a3658")


# ---------------------------------------------------------------- no gravity
def astro(f):
    """Rajmi, weightless."""
    return film("""
        ....wwwwwww.... ....wwwwwww....
        ...wCCCCCCCw... ...wCCCCCCCw...
        ..wCWNNNNNCCw.. ..wCWNNNNNCCw..
        ..wWNNNNNNNCw.. ..wWNNNNNNNCw..
        ..wCNFFFNFNCw.. ..wCNFFFNFNCw..
        ..wCNFFFFFFCw.. ..wCNFFFFFFCw..
        ..wCFKFFKFFCw.. ..wCFKFFKFFCw..
        ..wCCFFFFFCCw.. ..wCCFFFFFCCw..
        ...wCCFfFCCw... ...wCCFfFCCw...
        ....GGGGGGG.... WW..GGGGGGG....
        .WWWWWWWWWWWWW. .WWWWWWWWWWWWW.
        WWWwWRWBWWwWWWW ..WwWRWBWWwWWWW
        GG..WWWWWWw..GG ....WWWWWWw..GG
        ....WWWWWWw.... ....WWWWWWw....
        ....WWWwWWw.... ....WWWwWWw....
        ...WWW..WWw.... ....WWw..WWw...
        ..GWW....WWG... ...GWW....WWG..
        ..GG......GG... ...GG......GG..""", f)


def cosmocody():
    """Our dog, weightless. He takes it well."""
    return art("""
        ............wwwww...
        ..........wwCCCCCww.
        ..........wCkkkkCCw.
        ..k......wCkkkkkkCCw
        ..kk.www.wWkkkTkkCCw
        ...kWWWWgwCqqkWKkTCw
        ...kWWWWgwCqqkkTTTTw
        ..kkSSSSSwCqqkkTTTKw
        .kkkkkkkkkwCqkkkTCw.
        kkkkkkkkkSwwCCCCCww.
        kkkkkkkkkkSSwwwwwTT.
        TTk....kkkkkSSSkkTT.
        TT.......kkkkkkk....""", k="#22212f", S="#4a4f74", T="#e09a4e", q="#3d405f")


# ---------------------------------------------------------------- 1920
def hatlady(f):
    """A lady of 1920 who runs after her hat."""
    return film("""
        ....NNNNN....... ....NNNNN.......
        ...NNNNNNN...... ...NNNNNNN......
        ...NNNNFFF....FF ...NNNNFFF......
        ...NNNFKFK...FFF ...NNNFKFK....FF
        ...NNNFFFF..FFF. ...NNNFFFF..FFFF
        ...NNFFFRF.VVF.. ...NNFFFRF.VVFF.
        ....N.FFF.VVV... ....N.FFF.VVV...
        .....WWWWVVV..FF .....WWWWVVV....
        ....VVVVVVVVFFFF ....VVVVVVVFFFFF
        ....VVVVVVVVFF.. ....VVVVVVVVFFFF
        ....VVVVVV...... ....VVVVVV......
        ...VVVVVV....... ....VVVVVV......
        ...YYYYYY....... ....YYYYYY......
        ..VVvVVvV....... ...VVvVVvV......
        .VVVvVVvVV...... ..VVVvVVvVV.....
        VVVvVVVvVV...... .VVVvVVVvVV.....
        .FF.....FF...... ....FFFF........
        kk.......kk..... ....kkkkk.......""", f, V="#3fa39b", v="#2c7a78")


def hat():
    """It would rather fly on its own."""
    return art("""
        ....SSSSSS....
        ...SSSSSSSS...
        ...SSSSSSSS...
        ...VVVVVHHV...
        ...VVVVHYYH...
        SSSSSSSHYYHSSS
        tSSSSSSSHHSSSt
        .tttttttttttt.""", V="#2c7a78", H="#ff8fb0", S="#f7e3b4")


def projector():
    """It shows the whole thing on two reels."""
    p = Px(26, 26)
    for x in (4, 11, 18):
        p.line(11, 16, x + (x > 11), 24, "#8a5a3a"); p.line(12, 16, x + 1 + (x > 11), 24, "#5a3825" if x > 4 else "#c28d52")
    p.rect(4, 10, 14, 7, "#4a5074"); p.rect(4, 10, 14, 1, "#8f98b8"); p.rect(16, 11, 2, 6, "#33375a"); p.rect(6, 12, 5, 3, "#ffd25a"); p.rect(6, 12, 5, 1, "#fff0b3")
    p.rect(2, 12, 2, 1, "#a9b0ca"); p.rect(1, 12, 1, 4, "#a9b0ca"); p.rect(18, 11, 3, 5, "#a9b0ca"); p.rect(18, 14, 3, 2, "#6e7699"); p.rect(21, 10, 3, 7, "#c9ccd8"); p.rect(21, 14, 3, 3, "#8f98b8"); p.rect(23, 11, 1, 5, "#fff0b3")
    for x in (6, 16):
        p.ellipse(x, 5, 4.3, 4.3, "#c9ccd8")
    p.outline(INK)
    for x in (6, 16):
        for a, b in ((0, 0), (-2, -2), (2, -2), (-2, 2), (2, 2)):
            p.dot(x + a, 5 + b, INK)
    return p


def sprites():
    s = {d.__name__: d() for d in (torii, fuji, pagoda, sakura, paperlamp, omoide, flowerA, flowerB, flowerC, tulip, folkbird, folkheart, treetop, roots, goldapple, cosmocody, hat, projector)}
    s.update(faucetoff=faucet(2), branchL=branch("L"), branchR=branch("R"))
    for f in range(2):
        s[f"koi{f}"], s[f"koiR{f}"] = koi(f, "#3d8bd4", "#2a5c9e", "#a5e6ee"), koi(f, "#e2483d", "#a92f3f", "#ffc2d6")
        for d in (crane, granny, faucet, duck, trunk, climber, astro, hatlady):
            s[f"{d.__name__}{f}"] = d(f)
    return s
