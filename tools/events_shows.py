"""Sports and shows for the big events of the year: ski jumping, football, swimming, cycling, motor racing, handball, a festival by the sea, an asteroid and an eclipse.

A name that ends in a digit is one frame of a drawing. Everybody looks to the right and stands on the bottom row.
"""
import math

import numpy as np

from goodies import INK, P, art
from pixelkit import Px, rgb
from rides import film


def inked(text, frame=0, **more):
    """Like film(), but the text brings its own outline: K is ink, and nothing is added around it."""
    rows = [r.split()[frame] for r in text.strip().splitlines()]
    return Px(len(rows[0]), len(rows)).rows(0, 0, rows, {**P, **more})


# ---------------------------------------------------------------- ski jumping
SUIT = dict(H="#e2483d", V="#a5e6ee", L="#8cc4ee", J="#3d8bd4", j="#2a5c9e", Z="#ffd25a", z="#e0953a")


def fir(tall):
    """A fir with snow on its branches."""
    return art("...W... ..WEe.. ..EEe.. .WEEeW. ..EEe.. .EEEEe. WWEEEeW .EEEEe. WWEEeWW ...n..." if tall else "..W.. .WEe. .EEe. WEEeW .EEe. EEEEe WWEeW ..n..", E="#2f8a52", e="#1f6644", W="#eef4fb")


def jumphill():
    """A small ski jump: a hut on a wooden tower, the track down to the take-off, and firs in the snow."""
    p, snow, wood, dark, light = Px(34, 36), Px(34, 36), "#a9743f", "#7a4d2a", "#d9a05a"
    track = [round(11 + 13.4 * (1 - max(0, 1 - i / 21) ** 2.3)) for i in range(23)]      # how high the snow lies, from x = 8 on
    for x in (13, 20, 27):
        y = track[x - 8] + 2
        p.rect(x, y, 1, 32 - y, wood); p.rect(x + 1, y, 1, 32 - y, dark)
    p.rect(2, 11, 7, 21, INK)
    for x in (2, 7):
        p.rect(x, 11, 1, 21, wood); p.rect(x + 1, 11, 1, 21, dark)
    for y in range(11, 32):
        p.dot(4 + (y - 11) % 3, y, light)
    for y in (11, 17, 23, 29):
        p.rect(2, y, 7, 1, light)
    for x in range(8, 30):
        a, b = track[x - 8], max(track[x - 8] + 1, track[x - 7])
        p.rect(x, a, 1, b - a + 1, "#ffffff"); p.dot(x, b + 1, P["s"]); p.dot(x, b + 2, wood)
    p.rect(1, 6, 9, 5, P["t"]); p.rect(1, 10, 9, 1, dark); p.rect(7, 7, 2, 3, "#4a3040"); p.rect(2, 7, 3, 2, P["C"]); p.dot(2, 7, "#ffffff")
    p.rect(2, 4, 7, 1, "#ffffff"); p.rect(1, 5, 9, 1, "#ffffff"); p.rect(0, 6, 11, 1, P["s"])
    p.outline(INK).rect(5, 0, 1, 4, INK); p.rect(6, 0, 3, 2, P["R"])
    snow.rect(1, 31, 32, 3, "#ffffff"); snow.rect(5, 30, 8, 1, "#ffffff"); snow.rect(1, 34, 32, 1, P["s"]); snow.rect(8, 32, 4, 1, P["w"]); snow.rect(26, 32, 5, 1, P["w"])
    return p.paste(snow.outline(INK), 0, 0).paste(fir(True), 12, 23).paste(fir(False), 20, 26).paste(fir(False), 0, 25)


def jumper(f):
    """In the air: nose over the tips of the skis, arms at the body."""
    return film("""
        .............HHHH.. .............HHHH..
        ............HWHHHH. ............HWHHHH.
        .........LLLHHVVVV. .........LLLHHVVVV.
        .......LLJJJHHFFF.. .......LLJJJHHFFF..
        .....LLJJJJJJFFF... .....LJJJJJJJFFF...
        ....LJFFFJJJ....... ...FFFFJJJJ........
        ...LjjjJJj......... ...jjjjJJj.........
        ..jjjj............. ..jjjj...........ZZ
        ..kkk............ZZ ..kkk........ZZZZZ.
        ..kkk....ZZZZZZZZZ. ..kkk...ZZZZZZ.....
        ...ZZZZZZZZ........ ...ZZZZZZZ.........
        ZZZZZ.............. ZZZZZ..............""", f, **SUIT)


def jumperland():
    """Down again: knees bent, one foot in front, arms out."""
    far = art("""
        ..jjjj.........
        kkkjj..........
        zzzzzzzzz......""", **SUIT)
    return Px(17, 16).paste(far, 0, 10).paste(art("""
        .....HHHH......
        ....HWHHHH.....
        ....HHVVVV.....
        F...HHFFFF...F.
        FFL..FFFF..JFF.
        .LLLLJJJJJJJJ..
        ..LJJJJJJJJJ...
        ....JJJJJ......
        ....JJJJJJJ....
        ....jjJJJJJJ...
        .........JJJ...
        .........JJJ...
        ........kkkk..Z
        ....ZZZZZZZZZZ.""", **SUIT), 0, 0)


# ---------------------------------------------------------------- football
def goldball(f):
    """An old leather ball, only golden; the seams roll."""
    return film("""
        ..YsY.. ..sYY.. ..sYs.. ..YYs..
        .WWsYY. .WYsYY. .WsYsY. .WWsYY.
        sssssss sWYYsYY WYsYsYY WYsYYYs
        YYYYYYA YsYYYsA sssYsss YsYYYsA
        sssssss YYsYYAs YYsYsAA sYYYsYA
        .AAsAA. .YYsAA. .YsYsA. .YYsAA.
        ..AsA.. ..AAs.. ..sYs.. ..sAA..""", f, W="#fff6c9", A="#e9a93a", s="#b9762a")


def goalposts(w, h, first, second):
    """A goal from the front and a little from above: the net goes back like a tent."""
    p, q, floor = Px(w, h), Px(w, h), h - 7
    Y, X = np.mgrid[0:h, 0:w]
    side = np.minimum(X, w - 1 - X)                       # how far it is to the nearer post
    p.fill((side >= 4 - Y) & (Y < floor) & ((side % 3 == (w // 2 - 2) % 3) | (Y % 3 == 0)), P["w"])
    p.fill((Y == 0) & (side > 3) | (Y < 4) & (side == 4 - Y) | (Y == floor) & (side > 4) | (Y > floor) & (side == 5 + floor - Y), P["g"])
    q.fill((Y > 3) & (Y < 6) & (side > 0) | (Y > 3) & (Y < h - 1) & (side > 0) & (side < 3), first)
    q.fill((q.a[..., 3] > 0) & (np.where(Y < 6, side - 1, Y - 4) // 3 % 2 == 1), second)
    return p.paste(q.outline(INK), 0, 0)


def goal():
    """The big one, for football."""
    return goalposts(32, 20, "#ffffff", "#ffffff")


# ---------------------------------------------------------------- swimming and diving
WATER = {"1": "#ffffff", "2": "#c8f2fb", "3": "#8fdcf0", "4": "#4fb0d8"}
CAPS = dict(R=("#e2483d", "#a92f3f"), B=("#3d8bd4", "#2a5c9e"), Y=("#ffd25a", "#e0a63a"), G=("#4fa64a", "#2f7a45"))


def swim(cap, f):
    """Crawl: the arm in front, the arm behind, and over the top for some air."""
    return inked("""
        .................... ...KKK.............. ......KKKKKKKKK.....
        .........KKKKK...... ..KFFFK..KKKKK...... .....KFFFFFFFFFKK...
        ........KHWHHHK..KK. .KFFFFFKKHWHHHK..... .....KFFKKKKKKFFFK..
        .......KHWHHHHHKKFFK .KFFKFFKHWHHHHHK.... ....KFFKHWHHHHKKFFK.
        .......KHHHHHHHKFFFK .KFFKKFFKHHHHHHK.... ....KFFKHHHHHHHKKFFK
        .......KHHFKFKKFFFK. .KFFKKFFKHFKFKFK.... ....KFFKHHFKFKFKKFFK
        ....KKKKHFFFFKFFfK.. ..KKKKFFFKFFFFFK.... ...KFFFKHFFFFFFK.KK.
        1..KFFFFFKKKKFFfK... ...KKFFFFFKKKKK..... 1..KFFFFKFFmmFK.....
        ..KFFFFFFFFFFffK.... 1.KFFFFFFFFFffK..... .1KFFFFFFKmmKK......
        11.2FFFFFFFfffK221.. .11.2FFFFFFFfff221.. 1.12FFFFFFFfff221...
        .21332233112233112.1 1.2332233112233112.. .213322331122332112.""", f, H=CAPS[cap][0], m="#7a2438", **WATER)


def diver(f):
    """Arms up, off he goes, a somersault, and in with the hands first."""
    if f == 3:
        return Px(14, 16).paste(diver(2).trimmed().turned(-1), 1, 2)
    return inked("""
        .KK........KK. ..........KKK. .............. .....KKKKK....
        KFFKKKKKKKKFFK .......KKKFFFK .............. ....KFFKFFK...
        KFFKNNNNNNKFFK ....KKKNNKFFFK .....KKKKK.... ....KFFKFFK...
        KFFKNNNNNNKFFK ...KNNNNNNFFK. ...KKNNNNNK... ....KFFKFFK...
        KFFKNFKFKFKFFK ...KNNNNNNFFK. ..KFFNNNNNNK.. ....KRRRRrK...
        KFFKFFFFFFKFFK ...KNNFKFKFK.. .KFFFNFKFKFK.. ....KRRRRrK...
        .KFFKFFFFKFFK. ...KNFFFFFK... .KFFFFFFFFFK.. ....KFFFFfK...
        ..KFFFFFFFFK.. ....KFFFFK.... .KFfKKKKFFKKK. ...KFFFFFFfK..
        ...KFFFFFfK... ...KFFFFfK.... .KRfFFFFKFFFFK ..KFFFFFFNNK..
        ...KFFFFFfK... ...KFFFfK..... .KRRKKKKFFFFFK ..KFKFKFNNNK..
        ...KRRRRRrK... ..KRRRRrK..... ..KRRRFFFFFFK. ..KNNNNNNNNK..
        ...KRRKKRrK... .KFRRRrK...... ...KKFFFFKFFK. ...KKKNNKKK...
        ...KFFKKFfK... KFFFFfK....... .....KKKK.KK.. ....KFKKFfK...
        ...KFFKKFfK... KFFFFK........ .............. ....KFFFFfK...
        ...KFFKKFfK... .KFFK......... .............. .....KFFfK....
        ...KKKKKKKK... ..KK.......... .............. ......KKK.....""", f - (f > 3))


def splash(f):
    """In he goes: a small splash, a big one, and down it comes."""
    return inked("""
        ................. ....1.......1.... .................
        ................. ........1........ 1......1.......1.
        ................. ..1....121...1... ...1........1....
        ................. ......12321...... .........1.......
        ................. .1.1...232...1.1. ..2...1.....2..1.
        .......1......... ..121..232..121.. 1....2..1........
        ....1.....1...... ..2321.232.1232.. ...1.....2..1..2.
        ......121....1... 1..2321232123.2.1 .12..1.1...2.21..
        ..1..12321.1..... ..1233232332321.. ..21.2.1.2.1.12..
        ...12.232.21..1.. .123432343234321. 1232.12221.2321..
        ..1233232332321.. 12344333334433421 23343233323343321
        .234433334433432. 23444333334443332 .234443334443432.""", f, **WATER)


def cards10():
    """Three judges, and for once they agree."""
    p = Px(28, 13)
    for x, y, sleeve in ((0, 1, "#e2483d"), (18, 1, "#4fa64a"), (9, 0, "#3d8bd4")):
        arm, card = Px(28, 13), Px(28, 13)
        arm.rect(x + 3, 9, 4, 2, P["F"]); arm.rect(x + 3, 11, 4, 1, sleeve); arm.rect(x + 2, 12, 6, 1, sleeve)
        card.rect(x + 1, y + 1, 8, 7, "#ffffff")
        p.paste(arm.outline(INK), 0, 0).paste(card.outline(INK), 0, 0).rows(x + 2, y + 2, [".r.rrr", "rr.r.r", ".r.r.r", ".r.r.r", ".r.rrr"], P)
    return p


# ---------------------------------------------------------------- cycling
TEAMS = dict(  # jersey, its light and shade, helmet and its vents, bicycle
    Y=("#ffd25a", "#fff0b3", "#d9a034", "#ffffff", "#8f9bbd", "#ffd25a"), R=("#e2483d", "#ff8a6b", "#a92f3f", "#ffffff", "#8f9bbd", "#e2483d"), G=("#4fa64a", "#9bd45e", "#2f7a45", "#ffffff", "#8f9bbd", "#4fa64a"),
    B=("#3d8bd4", "#8cc4ee", "#2a5c9e", "#ffffff", "#8f9bbd", "#3d8bd4"), W=("#ffffff", "#ffffff", "#b4c7e0", "#e2483d", "#a92f3f", "#e2483d"))


def team(c):
    """The colours of one rider."""
    return dict(zip("JLjHhc", TEAMS[c]), S="#3a4a7a", v="#dbe6f4", w="#c9d3e6")


def wheel(f):
    """A wheel with four spokes, straight or turned by an eighth."""
    return inked("""
        ..KKK.. ..KKK..
        .KgWgK. .KWgWK.
        KggWggK KgWgWgK
        KWWGWWK KggGggK
        KggWggK KgWgWgK
        .KgWgK. .KWgWK.
        ..KKK.. ..KKK..""", f)


def rider(c, f=0):
    """A racing cyclist, deep over the handlebars; f: which leg is down."""
    return Px(22, 17).paste(wheel(f), 0, 10).paste(wheel(f), 15, 10).paste(inked("""
        ...........KKKKKK..... ...........KKKKKK.....
        .........KKHHhHhHK.... .........KKHHhHhHK....
        ........KHHhHhHhHHK... ........KHHhHhHhHHK...
        .......KhHHhHhHhHHHK.. .......KhHHhHhHhHHHK..
        ....KKKKKKNFKFKFFKK... ....KKKKKKNFKFKFFKK...
        ..KKLLLLJJKFFFFFFK.... ..KKLLLLJJKFFFFFFK....
        .KJJJJJJJJJKFFFFK..... .KJJJJJJJJJKFFFFK.....
        .KSJJJJJJJJJKKKKKKK... .KSJJJJJJJJJKKKKKKK...
        .KSSSjjJKJJJJFFFvvK... .KSSSjjJKJJJJFFFvvK...
        ..KSSSSSSKJJJFFKKvK... ..KSSSSSSSSFFKFKKvK...
        ...KKSSSSFKKKKKKKvK... ...KKSSSSSSFFFKKKvK...
        .....KKKFFKccccccK.... .....KKKKKKKFFKcccK....
        ........KFFKwwwK.c.... ........KffKWWWK.c....
        ...cccccKFFKKKKK..c... ...cccccKffKKKKK..c...
        ........KFFK.......... ........KffK..........
        ........KWWWK......... ........KwwwK.........
        ........KKKKK......... ........KKKKK.........""", f, **team(c)), 0, 0)


def riderlost(f):
    """He has taken a wrong turn. Several, by the look of it."""
    p, colours = Px(23, 20).paste(wheel(0), 0, 13).paste(wheel(0), 16, 13), team("Y")
    p.line(3, 16, 19, 16, colours["c"]); p.line(17, 9, 19, 16, colours["c"])
    return p.paste(inked("""
        .....KKKKKK............ .....KKKKKK............
        ...KKHHHHHHKK.......... ...KKHHHHHHKK..........
        ..KHHhHHhHHhHK......... ..KHHhHHhHHhHK.........
        KKKHHhHHhHHhHK......... KKKHHhHHhHHhHK.........
        KFFKKKKKKKKKKK......... KFFKKKKKKKKKKK.........
        KFFKNFFFFFFFK.......... KFFKFFFFFFFNK..........
        KFFKNFFKFFKFK.......... KFFKFKFFKFFNK..........
        .KJJKFFFFFFFKKKKKKKKKK. .KJJKFFFFFFFKKKKKKKKKK.
        .KJJKKFFRFFKKQQqQQQqQQK .KJJKKFRFFFKKQQqQQQqQQK
        ..KJJJKKKKKJKQEqCQQqEQK ..KJJJKKKKKJKQEqCQQqEQK
        ...KJJJJJJJJFFQCQQRqEQK ...KJJJJJJJJFFQCQQRqEQK
        ...KJJJJJJJFFFQRRQqQQQK ...KJJJJJJJFFFQRRQqQQQK
        ....KJJJJjKKKQRqQQQqCQK ....KJJJJjKKKQRqQQQqCQK
        ....KJJJjjK.KQQqEEQqQQK ....KJJJjjK.KQQqEEQqQQK
        ....KSSSSSK.KKKKKKKKKK. ....KSSSSSK.KKKKKKKKKK.
        ....KSSSSSK............ ....KSSSSSK............
        ....KFFKFFK............ ....KFFKFFK............
        ....KFFKFFK............ ....KFFKFFK............
        ....KFFKFFKK........... ....KFFKFFKK...........
        ....KWWKWWWK........... ....KWWKWWWK...........""", f, Q="#fff1d2", q="#e3c790", E="#8ccf5f", C="#5cc0e6", **colours), 0, 0)


# ---------------------------------------------------------------- motor racing
def racecar(f):
    """Our own little team: cream and teal, with one orange stripe."""
    p = inked("""
        KKKKKK......KKKK................
        KTTTTK.....KHHHHK...............
        KOOOOK....KTHHVVVK..............
        KKttKKKKKKTTHHVVVKKK............
        ..KtKKTTTTTTKHHHKTTTKKKK........
        ..KKCCCCCCCCCKKKCCCCCCCCKKKK....
        .KCCCCCCCCCCCCCCCCCCCCCCCCCCKK..
        .KOOOOOOOOOOOOOOOOOOOOOOOOOOOOK.
        .KTTTTTTTTTTTTTTTTTTTTTTTTTTTTTK
        ..KttttttttttttttttttttttttKKKKK
        ...KKKKKKKKKKKKKKKKKKKKKKKKOOOOK
        ...........................KKKKK""", C="#fff1d2", T="#2fa39a", t="#1f7378", H="#ffd25a", V="#a5e6ee")
    tyre = inked("""
        ..KKKK.. ..KKKK..
        .KdkkkK. .KdkkkK.
        KdkWgkkK KdkgWkkK
        KkWgGgkK KkgGgWkK
        KkgGgWkK KkWgGgkK
        KkkgWkkK KkkWgkkK
        .KkkkkK. .KkkkkK.
        ..KKKK.. ..KKKK..""", f, d="#5a5470")
    return p.paste(tyre, 2, 4).paste(tyre, 21, 4)


# ---------------------------------------------------------------- handball
def throw(shirt, f):
    """She runs up, jumps and throws; the ball is a drawing of its own."""
    return film("""
        .....NNNNN.... FF...NNNNN.... ......NNNNN...
        ....NNNNNNN... FFF.NNNNNNN... .....NNNNNNN..
        ....NNFFFFN... .FF.NNFFFFN... .....NNFFFFN..
        .NNNNFFKFKF... .JJNNFFKFKF... ..NNNNFFKFKF..
        .NNNNFFFFFF... .NJJNFFFFFF... .NNNN.FFFFFF..
        ..N...FFFF.... NNNJJ.FFFF.F.. ..N....FFFF...
        .....JJJJJ.... .N.JJJJJJFFF.. .....JJJJJJFF.
        ..FFJJJJJJFF.. ....JJJJJFF... ....JJJJJJJFFF
        .FFFJJJJJJFFF. ....JJJJJ..... ..FFJJJJJ...FF
        ..F..JJJJj..F. ...JJJJj...... .FFFJJJJj.....
        .....JJJJj.... ...JJJJj...... ..F.JJJJj.....
        .....WWWWW.... ...WWWWWFFF... ....WWWWW.....
        ....WWWwWWW... ..WWWWWWFFFF.. ....WWWwWW....
        ...FFF...FFF.. .FFFwW...FFF.. ...FFF.WFFF...
        ..FFF....FFF.. .FF.....kkk... ..FFF....FF...
        .kkF......FF.. FFF.....kk.... .kkF.....FF...
        .kk.......kkk. kkk........... .kk......kkk..""", f, J=CAPS[shirt][0], j=CAPS[shirt][1], N="#8a5a3a")


def keeper(f):
    """Nothing gets past him: arms up, or a leap to the side."""
    return film("""
        .FF...........FF.. ................FF
        .FFG...nnn...GFF.. ...............FFF
        ..GG.nnnnnnn.GG... ..............GGF.
        ..GGGnnnnnnnGGG... ......nnnnn..GGG..
        ...GGnFFFFFnGG.... .....nnnnnnnGGG...
        ...GGFFKFKFFGG.... .....nnnnnnnGGG...
        ....GFFFFFFFG..... .....nFFFFFFGGG.FF
        .....GFFFFFG...... .....FFKFKFFGGGGFF
        .....GGGGGGG...... .....FFFFFFFGGGGF.
        .....GGGGGGG...... ......FFFFFGGGG...
        .....GGGGGgg...... .....GGGGGGGG.....
        .....kkkkkkk...... ....GGGGGGGg......
        ....kkkkkkkkk..... ...kkGGGGGg.......
        ...kkkk...kkkk.... ..kkkkkkkk........
        ...kkk.....kkk.... .kkkkkkkk.........
        ..WWW.......WWW... .WWkkWWW..........""", f, G="#4fa64a", g="#2f7a45", k="#33304a", n="#c9662a")


def handball():
    """The ball: it is thrown with one hand, so it is small."""
    return art("WYY YYO YOO")


def minigoal():
    """The small one, for handball, with red and white posts."""
    return goalposts(24, 17, P["R"], "#ffffff")


# ---------------------------------------------------------------- the festival by the sea
LAMPS = ("#ff5d8f", "#ffc2d6"), ("#ffd25a", "#fff6c9"), ("#58c8ff", "#d6f4ff")


def showstage(f):
    """A night by the sea: an arch full of lamps, a singer, two dancers and everybody who came."""
    p, cx, base = Px(60, 40), 29.5, 30
    Y, X = np.mgrid[0:40, 0:60]

    def dome(rx, ry):
        return (((X - cx) / rx) ** 2 + ((Y - base) / ry) ** 2 <= 1) & (Y < base)
    p.fill(dome(28.7, 29.4), "#5b48a0"); p.fill(dome(27.5, 28.1), "#3a2f66"); p.fill(dome(21.9, 21.9), "#5b48a0")
    sky = dome(20.9, 20.9)
    sea = sky & (Y > 20)
    p.fill(sky, "#1b2048"); p.fill(sea, "#24598c"); p.fill(sky & (Y == 21), "#3f86b4")
    for x, y in ((17, 17), (22, 13), (26, 11), (43, 18), (31, 13)):
        p.dot(x, y, "#fff6c9")
    p.ellipse(37, 13, 2.4, 2.4, "#fff6c9"); p.rect(38, 14, 2, 1, "#ffe08c"); p.dot(38, 13, "#ffe08c")
    for i, (x, y, w) in enumerate(((36, 22, 3), (34, 24, 4), (37, 26, 3), (12, 24, 3), (20, 26, 4), (44, 25, 3), (10, 28, 4), (21, 22, 3))):
        p.fill(sea & (Y == y) & (X >= x + (i + f) % 3 - 1) & (X < x + (i + f) % 3 - 1 + w), "#fff6c9" if i < 3 else "#5cc0e6")
    for i in range(17):
        a, (c, light) = math.pi * (i + .5) / 17, LAMPS[(i + f) % 3]
        x, y = round(cx - 24.7 * math.cos(a) - .5), round(base - 24.6 * math.sin(a) - .5)
        p.rect(x, y, 2, 2, c); p.dot(x, y, light)
    for i in range(29):
        a = math.pi * (i + .5) / 29
        p.dot(round(cx - 28 * math.cos(a)), round(base - 28.7 * math.sin(a)), "#7f6ac8" if (i + f) % 3 else "#fff6c9")
    p.rect(1, 30, 58, 2, "#b98ae0"); p.rect(1, 30, 58, 1, "#e6c8ff"); p.rect(1, 32, 58, 7, "#6a55b0"); p.rect(22, 28, 16, 1, "#e6c8ff"); p.rect(22, 29, 16, 1, "#b98ae0")
    p.outline(INK)

    def dancer(pose, **colours):
        return film("""
            .F.nnnn.F. ...nnnn... ...nnnn.FF
            .F.nnnnnF. ..nnnnnn.. ..nnnnnnF.
            .FnFKFKnF. ..nFKFKn.. ..nFKFKnF.
            ..FFFFFF.. ..FFFFFF.. ...FFFFFF.
            ..FaaaaF.. .FFaaaaFF. ..FaaaaF..
            ...aaaa... F..aaaa..F FFFaaaa...
            ...aaaa... FF.aaaa.FF ...aaaa...
            ..bbbbbb.. ...bbbb... ..bbbbbb..
            ..bb..bb.. ...bbbb... ..bb.bbb..
            ..bb..bb.. ...bbbb... .bb...bb..
            .kk....kk. ..kk..kk.. .kk...kk..""", pose % 3, **colours)
    p.paste(dancer(f + 1, a="#4fc7a5", b="#2f7a8a", n="#8a5a3a"), 9, 17).paste(dancer(f + 2, a="#ff7ab0", b="#9a4fc0", n="#e0a63a").flipped(), 39, 17)
    p.paste(film("""
        ...HHHHH..... ...HHHHH..... ..HHHHH......
        ..HHHHHHH.... ..HHHHHHH.... .HHHHHHH.....
        ..HFKFKFH.... ..HFKFKFH.... .HFKFKFH.....
        ..HFFFFFHgg.. ..HFFFFFHgg.. .HFFFFFHgg...
        ..HHFmFKgWg.. ..HHFmFKgWg.. .HHFmFKgWg...
        ..H.FFF.KGG.. ..H.FFF.KGG.. .H.FFF.KGG...
        ..YYYYYYKFFF. ..YYYYYYKFFF. .YYYYYYKFFF..
        ..FYWYYFFFF.. FFFYWYYFFFF.. ..FYYWFFFF...
        ..FYYYY...... F..YYYY...... ..FYYYY......
        ...YWYYY..... ..YYYWYY..... ...YYWYY.....
        ..YYYYWYY.... .YYWYYYYY.... ..YWYYYYY....
        ...FF.FF..... ...FF.FF..... ...FF.FF.....
        ...kk.kk..... ...kk.kk..... ...kk.kk.....""", f, H="#d9662f", m="#a92f3f"), 24, 14)
    p.rect(0, 37, 60, 3, INK)
    for i, x in enumerate(range(-2, 60, 7)):              # the first rows, seen from behind
        p.rows(x, 33 + (i + f) % 2, ["..KKKK..", ".KvhhhK.", ".KhhhhK.", ".KhhhhK.", "KKKffKKK", "KssssssK", "KssssssK"], dict(K=INK, h=("#4a3460", "#5a3448", "#34407a")[i % 3], s=("#2f2a55", "#3a2850")[i % 2], v="#8a78c8", f="#b9786a"))
    return p


# ---------------------------------------------------------------- up in the sky
def asteroid(f):
    """It flies past, far away and slowly turning, and it is very sorry about all the fuss."""
    p, tones = Px(56, 46), np.array([rgb(c) for c in ("#d3c9bb", "#aea195", "#887c78", "#665c62")])
    Y, X = np.mgrid[0:46, 0:56]
    a = np.arctan2(Y - 23.2, X - 27.5)
    bump = 1 + .045 * np.cos(2 * a + .7) + .05 * np.cos(3 * a - 1.1) + .025 * np.cos(5 * a + 2) + .018 * np.cos(8 * a + .4) + .012 * np.cos(6 * a + f * math.pi / 2)
    x, y = (X - 27.5) / 25.6 / bump, (Y - 23.2) / 22.1 / bump
    body = x * x + y * y <= 1
    light = .58 * np.sqrt(np.clip(1 - x * x - y * y, 0, 1)) - .52 * x - .62 * y      # the sun is up on the left
    tone = 3 - (light > .02).astype(int) - (light > .44) - (light > .82)
    p.fill(body, tones[tone])
    for lat, apart, start, size in ((-62, 72, 8, .15), (-33, 58, 30, .2), (1, 58, 0, .13), (37, 58, 8, .19), (62, 80, 45, .15)):
        for k in range(-3, 4):                            # after four frames every crater is where the next one was
            east, south = math.radians(start + (k + f / 4) * apart), math.radians(lat)
            x0, y0 = math.cos(south) * math.sin(east), math.sin(south)
            if abs(east) > 1.5 or lat == 1 and abs(x0) < .6:
                continue
            u, v = (x - x0) / size / max(.3, math.cos(east)), (y - y0) / size / 1.05 / max(.5, math.cos(south))
            pit = body & (u * u + v * v <= 1)
            p.fill(body & ~pit & (u * u + v * v <= 1.8) & (u + v > .5), tones[np.maximum(tone - 1, 0)])
            p.fill(pit, "#4b4350"); p.fill(pit & (u + v > .1), "#776b6b")
    p.outline(INK)
    for x in (20, 30):
        p.rows(x, 20, ["WKK", "WKK", "KKK", "KKv"], dict(W="#ffffff", K=INK, v="#6f6b90"))
    p.rect(16, 25, 3, 2, "#ee8a86"); p.rect(34, 25, 3, 2, "#ee8a86"); p.rows(24, 25, ["K..K.", ".KK.K"], P)
    p.line(18, 18, 21, 16, INK); p.line(31, 16, 34, 18, INK)
    return p.rows(37, 15, [".C.", ".C.", "CWC", "CCC"], dict(C="#8fdcf0", W="#ffffff"))


def disc(p, cx, cy, r, colour):
    """A clean round disc."""
    Y, X = np.mgrid[0:p.h, 0:p.w]
    p.fill((X - cx) ** 2 + (Y - cy) ** 2 <= r, colour)


def sunbig():
    """The sun before the moon comes along."""
    p = Px(27, 27)
    Y, X = np.mgrid[-13:14, -13:14]
    ray = 1 - 3.2 * np.abs((np.arctan2(Y, X) * 12 / math.tau + .5) % 1 - .5)
    p.fill(np.hypot(X, Y) <= 9.2 + 3.3 * np.clip(ray, 0, 1), "#f2932f")
    disc(p, 13, 13, 74, "#ffbf3f"); disc(p, 12.2, 12.2, 58, "#ffd25a"); disc(p, 10.4, 10.4, 13.7, "#fff0b3")
    return p.outline(INK)


def moondisc():
    """The new moon: hardly anything to see, except when it is in the way."""
    p = Px(21, 21)
    disc(p, 10, 10, 109, "#1d1b3a")
    for x, y, r in ((6, 6, 5), (14.5, 7.5, 2.6), (7.5, 14.5, 2.6), (14, 14, 5), (11.5, 3.5, .6)):
        disc(p, x, y, r, "#2b2850")
    return p


def corona(f):
    """What is left of the sun when the moon covers it: a ring, and white streamers of all lengths."""
    p = Px(41, 41)
    Y, X = np.mgrid[-20:21, -20:21]
    r, a, reach = np.hypot(X, Y), np.degrees(np.arctan2(Y, X)), np.full((41, 41), 12.4)
    for i, (at, far, wide) in enumerate(((10, 20.5, 26), (48, 17.5, 22), (84, 20.6, 20), (118, 16.5, 16), (148, 18.5, 22), (190, 21, 28), (232, 18, 22), (264, 20.8, 18), (300, 17, 20), (334, 19, 20))):
        off = np.abs((a - at - 6 * f + 183) % 360 - 180)
        reach = np.maximum(reach, 12.4 + (far - 12.4 - 1.6 * ((i + f) % 2)) * np.clip(1 - off / wide, 0, 1))
    for part, c in ((1, "#a9b8dc"), (.62, "#dfe9fb"), (.3, "#ffffff")):
        p.fill((r * r > 109) & (r <= 11 + (reach - 11) * part), c)
    p.fill((r * r > 109) & (r <= 11.7), "#fff6c9")
    return p


FRAMES = dict(jumper=2, goldball=4, diver=5, splash=3, riderlost=2, racecar=2, keeper=2, showstage=3, asteroid=4, corona=2)


def sprites():
    o = dict(jumphill=jumphill(), jumperland=jumperland(), goal=goal(), cards10=cards10(), handball=handball(), minigoal=minigoal(), sunbig=sunbig(), moondisc=moondisc())
    o.update({f"{n}{f}": globals()[n](f) for n, frames in FRAMES.items() for f in range(frames)})
    o.update({f"swim{c}{f}": swim(c, f) for c in "RBYG" for f in range(3)})
    o.update({f"rider{c}{f}": rider(c, f) for c in "YRGBW" for f in range(2)})
    o.update({f"rider{c}": rider(c) for c in "RGBW"})
    o.update({f"throw{c}{f}": throw(c, f) for c in "RB" for f in range(3)})
    return o
