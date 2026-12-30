"""Everything in Budapest that rolls, floats, climbs or flies.

A name that ends in a digit is one frame of a drawing. "lit:" is laid over it at night.
"""
import math

from goodies import INK, P, art
from pixelkit import Px
from towns import SNOWY, STONE

LAMP = "#ffe9a0"


def film(text, f=0, line=True, **more):
    """A drawing as text; the frames stand next to each other like on a film."""
    return art("\n".join(r.split()[f] for r in text.strip().splitlines()), line, **more)


def only(p, colours, change=None):
    """What shines at night: just the pixels in these colours, maybe in another one."""
    q, want = Px(p.w, p.h), {c.lower() for c in colours}
    for y in range(p.h):
        for x in range(p.w):
            c = "#%02x%02x%02x" % tuple(p.a[y, x, :3])
            if p.a[y, x, 3] and c in want:
                q.dot(x, y, (change or {}).get(c, c))
    return q


# ---------------------------------------------------------------- on rails
def tram(part):
    """line 4-6, the long yellow one; part: nose, middle, mast"""
    p = art(dict(nose="""
        ............
        ............
        YYYYYYYYYY..
        YCCYCCYCCCY.
        YccYccYcccCY
        YYYYYYYYYYYY
        WWWWWWWWWWWy
        AAAAAAAAAAAA
        .kk.....kk..""", middle="""
        ............
        ............
        YYYYYYYYYYYY
        GCCYCCYCCYCG
        GccYccYccYcG
        GYYYYYYYYYYG
        GWWWWWWWWWWG
        GAAAAAAAAAAG
        ...kk..kk...""", mast="""
        ...GGGGG....
        ....G.G.....
        YYYYYYYYYYYY
        GCCYCCYCCYCG
        GccYccYccYcG
        GYYYYYYYYYYG
        GWWWWWWWWWWG
        GAAAAAAAAAAG
        ...kk..kk...""")[part])
    return p


def dressed(p, seed):
    """In Advent the tram wears lights."""
    q = Px(p.w, p.h).paste(p, 0, 0)
    for x in range(1, p.w - 1):
        for y in (3, 6, 8):
            if (x * 3 + y + seed) % 4 == 0 and q.a[y, x, 3]:
                q.dot(x, y, ("#fff6c8", "#8fe0ff", "#ffffff", "#ffd25a")[(x + y) % 4])
    return q


def kids(part):
    """the Children's Railway"""
    return art(dict(engine="""
        ...........
        ..RRRRRRR..
        ..RCCRCCR..
        RRRRRRRRRRR
        WWWWWWWWWWW
        rrrrrrrrrrr
        .kk.kk.kk..""", carriage="""
        ...........
        .rrrrrrrrr.
        .BCCBCCBCB.
        .BCCBCCBCB.
        .WWWWWWWWW.
        .bbbbbbbbb.
        ..kk...kk..""", last="""
        ....RRR....
        .rrrFKFrrr.
        .BCCRWRCCFF
        .BCCWWWCCB.
        .WWWWWWWWW.
        .bbbbbbbbb.
        ..kk...kk..""")[part])


def cog():
    """The cogwheel railway climbs, so it is drawn on a slope."""
    p = art("""
        ....WWWWWWWWWWWW
        ....RCCRCCRCCRCR
        ....RCCRCCRCCRCR
        ....RRRRRRRRRRRR
        ....WWWWWWWWWWWW
        ....rrrrrrrrrrrr
        .....kgk....kgk.""", False)
    q = Px(p.w, p.h + 6)
    for x in range(p.w):
        for y in range(p.h):
            if p.a[y, x, 3]:
                q.a[y + 5 - x // 4, x] = p.a[y, x]
    return q.outline(INK)


def metro(f):
    """The little underground, cut open: two flights of stairs, white tiles, and a yellow car that fits in a cupboard."""
    p = Px(30, 19)
    p.rect(1, 6, 28, 2, "#cbb8a0"); p.rect(1, 6, 28, 1, "#e9dcc6")
    for x in (3, 23):                                     # the way down, iron railings and a globe lamp
        p.rect(x, 3, 5, 3, "#4f7a5a"); p.rect(x, 3, 5, 1, "#7fae88"); p.dot(x + 1, 5, "#2f5540"); p.dot(x + 3, 5, "#2f5540")
    p.rect(9, 1, 1, 5, "#4f7a5a"); p.rect(8, 1, 3, 2, LAMP); p.rect(20, 1, 1, 5, "#4f7a5a"); p.rect(19, 1, 3, 2, LAMP)
    p.rect(1, 8, 28, 10, "#f2eee4"); p.rect(1, 8, 28, 1, "#8f3a3a")
    for x in range(4, 29, 7):
        p.rect(x, 9, 1, 8, "#4f7a5a")
    p.rect(1, 17, 28, 1, "#6e7699")
    car = art("""
        YYYYYYYYYYYYY
        YCCYkkYCCYCCY
        YCCYkkYCCYCCY
        YYYYkkYYYYYYY
        AAAAkkAAAAAAA
        .kk.......kk.""", False)
    x0 = (-14, -5, 8, 8, 8, 19, 29)[f]
    for y in range(1, 7):
        for x in range(1, 14):
            if car.a[y, x, 3] and 1 <= x0 + x < 29:
                p.a[10 + y, x0 + x] = car.a[y, x]
    return p.outline(INK)


def hev():
    """the green suburban train"""
    return art("""
        .........GG.............
        .EEEEEEEEEEEEEEEEEEEEEE.
        ECCECCEkkECCECCEkkECCECE
        ECCECCEkkECCECCEkkECCECE
        SSSSSSSkkSSSSSSSkkSSSSSS
        eeeeeeekkeeeeeeekkeeeeeY
        ..kk.kk..........kk.kk..""")


# ---------------------------------------------------------------- uphill
def siklo(f):
    """the funicular: one car goes up, the other one comes down"""
    p = Px(22, 21)
    p.poly([(2, 2), (9, 2), (18, 19), (9, 19)], "#d8ccb8"); p.poly([(2, 2), (4, 2), (11, 19), (9, 19)], "#b9ab97")
    for a, b in ((4, 11), (7, 15)):
        p.line(a, 2, b, 19, "#7d7371")
    for i, c in ((f / 3, ("#c96a3a", "#8f4426")), (1 - f / 3, ("#e0b04a", "#a87a2a"))):
        x = round((4 if c[0] == "#c96a3a" else 8) + 7.6 * i); y = round(2 + 12 * i)
        p.rect(x - 1, y, 5, 5, c[0]); p.rect(x - 1, y + 4, 5, 1, c[1]); p.rect(x, y + 1, 3, 2, "#d8f2f8"); p.rect(x + 1, y + 1, 1, 2, c[0]); p.rect(x - 1, y - 1, 5, 1, "#f6ead0")
    return p.outline(INK)


def chairlift(f):
    """f 3: somebody has lost a shoe"""
    p, wood, dark = Px(44, 34), "#6e7699", "#4a5074"
    for x, y in ((5, 5), (37, 17)):
        p.rect(x, y, 2, 33 - y - 1, wood); p.rect(x + 1, y, 1, 33 - y - 1, dark); p.rect(x - 2, y, 6, 1, dark)
    p.outline(INK)
    for x in range(1, 43):
        y = 3 + round((x - 1) * .38 + 1.6 * math.sin((x - 5) / 32 * math.pi))
        p.dot(x, y, INK); p.dot(x, y + 1, "#a9b0ca")
    for i, (c, h) in enumerate((("#e2483d", "#5a3825"), ("#3d8bd4", "#ffd25a"), ("#4fa64a", "#c9662a"))):
        x = 8 + i * 12 + (f % 3) * 4 - 4
        y = 5 + round((x - 1) * .38 + 1.6 * math.sin((x - 5) / 32 * math.pi))
        q = art("""
            ..G...
            ..G...
            ..hh..
            ..FF..
            G.cc..
            G.cccF
            GGGGG.
            ..b.b.
            ..k.k.""", True, c=c, h=h, b="#3a3560")
        p.paste(q, x - 3, y)
    if f == 3:
        p.rect(23, 29, 4, 2, "#e2483d"); p.rect(23, 28, 2, 1, "#e2483d"); p.rect(23, 31, 4, 1, "#ffffff"); p.dot(22, 25, "#ffffff"); p.dot(27, 24, "#ffffff")
    return p


# ---------------------------------------------------------------- on the road
def trolley(f):
    return film("""
        ggg................... ....g...g.............
        ...ggg................ Y....g.g.....Y........
        ......gggg............ ..Y..g.g..Y...........
        ..........gg.......... .....gg...............
        .RRRRRRRRRRRRRRRRRRRR. .RRRRRRRRRRRRRRRRRRRR.
        RRCCRCCRCCRkkRCCRCCCCR RRCCRCCRCCRkkRCCRCCCCR
        RRCCRCCRCCRkkRCCRCCCCR RRCCRCCRCCRkkRCCRCCCCR
        RRRRRRRRRRRkkRRRRRRRRR RRRRRRRRRRRkkRRRRRRRRR
        WWWWWWWWWWWkkWWWWWWWWY WWWWWWWWWWWkkWWWWWWWWY
        rrrrrrrrrrrrrrrrrrrrrr rrrrrrrrrrrrrrrrrrrrrr
        ..kgk...........kgk... ..kgk...........kgk...""", f)


def bus(f):
    """the bendy one, and it plays the accordion"""
    return film("""
        .BBBBBBBBBBkgkgkBBBBBBBBBB. ...BBBBBBBBBBkkBBBBBBBBBB..
        BCCBCCBCCBBgkgkgBCCBkkBCCCB ..BCCBCCBCCBBggBCCBkkBCCCB.
        BCCBCCBCCBBkgkgkBCCBkkBCCCB ..BCCBCCBCCBBkkBCCBkkBCCCB.
        BBBBBBBBBBBgkgkgBBBBkkBBBBB ..BBBBBBBBBBBggBBBBkkBBBBB.
        WWWWWWWWWWWkgkgkWWWWkkWWWWY ..WWWWWWWWWWWkkWWWWkkWWWWY.
        bbbbbbbbbbbgkgkgbbbbbbbbbbb ..bbbbbbbbbbbggbbbbbbbbbbb.
        ..kgk....kgk........kgk.... ....kgk...kgk.......kgk....""", f)


def taxi(f):
    return film("""
        ......RRRR....... ......RRRR.....FF
        .....YYYYYYY..... .....YYYYYYY..FF.
        ....YCCCYCCCY.... ....YCCCYCCCYFF..
        ...YCCCCYCFKFY... ...YCCCCYCFKFY...
        YYYYYYYYYYYYYYYYy YYYYYYYYYYYYYYYYy
        YYkWkWkWkWkYYYYYy YYkWkWkWkWkYYYYYy
        AAAAAAAAAAAAAAAAA AAAAAAAAAAAAAAAAA
        ..kgk.......kgk.. ..kgk.......kgk..""", f)


# ---------------------------------------------------------------- on the water
def boat():
    return art("""
        .........R.......
        ...WWWWWWGWWW....
        ...bCCbCCbCCb....
        .WWWWWWWWWWWWW...
        .WCCWCCWCCWCCWW..
        WWWWWWWWWWWWWWWWW
        .BBBBBBBBBBBBBBB.
        ..RRRRRRRRRRRRR..""")


def kayak(f):
    return film("""
        Y................. ................Y.
        YY......OO........ ........OO.....YY.
        .n......FF........ ........FF....n...
        ..nn...EEEE....... .......EEEE.nn....
        ....nFFEEEEF...... ......FEEEEFn.....
        ......nn.EE....... .......nnnn.......
        .RRRRRRRnnRRRRRRR. .RRRRnnRRRRRRRRRR.
        ..rrrrrrrrnnrrrr.. ..nnrrrrrrrrrrrr..
        C.CCC..C...nYY.CCC YYCCC..C.CC...CCC.""", f)


def polo(f):
    return film("""
        ...YYY......... ...............
        ..YYYYY........ ............YY.
        ..YYYYy........ ...........YYYY
        ...FFy......... ...........YYYy
        ...FF.BBBB..... ......BBBB..yy.
        ...FF.BBWBB.... ......BBWBB....
        ...FFrBFKFK.... ....rrBFKFK....
        ...FFrrFFFF.... ....rrrFFFF.FF.
        ...FFF.FWWF.... .....FFFWWFFFF.
        ....FFFFFFFFF.. ...FFFFFFFFFF..
        .W..FFFFFFFFFF. .W.FFFFFFFFF...
        WCCWWCCCCCWWCCW WCCWWCCCCCWWCCW
        .CCCCCCWCCCCCC. .CCCCCCWCCCCCC.""", f, True)


def rowing(f):
    return film("""
        ....SSS....PP..... ....SSS....PP.....
        ....FFF...PPPP.... ....FFF...PPPP....
        ....FKF...FKFP.... ....FKF...FKFP....
        ...BBBB...FFF..... ....BBBB..FFF.....
        ...BBBFFnnRRR..... ....BBFF..RRR.....
        TTTTTTTTnnTTTTTTT. TTTTTTTTnTTTTTTTT.
        .tttttttttnnttt... .ttttttnnttttttt..
        CC.CCCC.CC..nn.CC. CCC.CCnn.CCCC.CCC.""", f)


# ---------------------------------------------------------------- in the air, and nearly there
def plane(f):
    return film("""
        BB...............................
        BBB..............................
        .BBB.............................
        .BWBBWWWWWWWWWWWWWWWWWWWWWW......
        .WWWWWWWWWWWWWWWWWWWWWWWCCCWW....
        .WWcWcWcWcWcWcWcWcWcWcWWWWCCWWW..
        ..WWWWWWWWWWWWWWWWWWWWWWWWWWWWWW.
        ....wwwwwwwwBBBBBwwwwwwwwwwwwww..
        ..........BBBBbb.................
        ........GGGGbb...................
        ......bbbb.......................""" if not f else """
        BB...............................
        BBB..............................
        .BBB.............................
        RBWBBWWWWWWWWWWWWWWWWWWWWWW......
        .WWWWWWWWWWWWWWWWWWWWWWWCCCWW....
        .WWcWcWcWcWcWcWcWcWcWcWWWWCCWWW..
        ..WWWWWWWWWWWWWWWWWWWWWWWWWWWWWW.
        ....wwwwwwwwBBBBBwwwwwwwwwwwwww..
        ..........BBBBbb.................
        ........GGGGbb...................
        ......Rbbb.......................""", 0)


def suitcase():
    return art("""
        ...nnnn....
        ...n..n....
        TTTTTTTTTTT
        TBBTTTTTRRT
        TBBTTYYTRRT
        TTTTTYYTTTT
        tttttttttWW
        TTTGGTTTTWk
        TTTTTTTTTWW
        .k.......k.""")


def airport(f):
    """f 1: she measures it once more"""
    return film("""
        ...NNN................ ...NNN................
        ..NNNNN......nnn...... ..NNNNN......nnn......
        ..NFFFN....VVVVVVV.... ..NFFFN....VVVVVVV....
        ..FKFKF....VvVVVvV.... ..FKFKF..YYYYYYYYYYY..
        ..FFfFF....VvVVVvV.... ..FFFFF.F.YVYVYVYVY.F.
        ...FFF.....VvVVVvV.... ...FRF.FF.VvVVVvV.....
        ..BBRBB..GGVVVVVVVGG.. ..BBRBBB.GGVVVVVVVGG..
        .BBBWBBB.g.VvVVVvV.g.. .BBBWBB..g.VvVVVvV.g..
        .FBBBBBF.g.VvVVVvV.g.. .FBBBBB..g.VvVVVvV.g..
        ..BBBBB..g.VvVVVvV.g.. ..BBBBB..g.VvVVVvV.g..
        ..bbbbb..GGGGGGGGGGG.. ..bbbbb..GGGGGGGGGGG..
        ...F.F...G...G...G.G.. ...F.F...G...G...G.G..
        ...k.k...GGGGGGGGGGG.. ...k.k...GGGGGGGGGGG..""", f)


def wheel(f):
    """the Ferris wheel in the middle of town"""
    p, cx, cy, r = Px(31, 34), 15, 15, 11.6
    for x, s in ((8, 1), (22, -1)):
        p.line(cx, cy, x, 31, "#dbe6f4", 2); p.line(cx + s, cy, x + s, 31, "#a9b0ca", 2)
    for i in range(120):
        a = i / 120 * math.tau
        p.dot(round(cx + r * math.cos(a)), round(cy + r * math.sin(a)), "#ffffff" if i % 10 < 5 else "#dbe6f4")
    for i in range(12):
        a = i / 12 * math.tau + f * math.tau / 48
        for q in range(3, 11):
            if i % 2 == 0:
                p.dot(round(cx + q * math.cos(a)), round(cy + q * math.sin(a)), "#dbe6f4")
    p.rect(cx - 1, cy - 1, 3, 3, "#ffd25a"); p.rect(5, 31, 21, 2, "#6e7699"); p.rect(5, 31, 21, 1, "#a9b0ca")
    p.outline(INK)
    for i in range(12):
        a = i / 12 * math.tau + f * math.tau / 48
        x, y = round(cx + r * math.cos(a)), round(cy + r * math.sin(a))
        p.rect(x - 1, y - 1, 3, 4, INK); p.rect(x - 1, y, 3, 2, ("#e2483d", "#ffd25a", "#3d8bd4", "#4fa64a")[i % 4]); p.rect(x - 1, y - 1, 3, 1, "#ffffff")
    return p


def fountain(f):
    """the musical fountain on Margaret Island"""
    p = Px(23, 21)
    tall = ((7, 11, 16, 11, 7), (11, 8, 12, 8, 11), (5, 14, 9, 14, 5))[f]
    for i, h in enumerate(tall):
        x = 3 + i * 4
        for y in range(h):
            p.dot(x, 16 - y, "#ffffff" if y > h - 3 else "#c8f2fb"); p.dot(x + 1, 16 - y, "#8fdcf0") if y < h - 1 else None
        p.dot(x - 1, 17 - h + 1, "#c8f2fb"); p.dot(x + 2, 17 - h + 2, "#8fdcf0")
    p.rect(1, 16, 21, 3, STONE[0]); p.rect(1, 16, 21, 1, SNOWY); p.rect(2, 16, 19, 1, "#5cc0e6"); p.rect(2, 19, 19, 1, STONE[1])
    return p.outline(INK)


# ---------------------------------------------------------------- two more bridges
def petofi():
    """the one that nobody photographs"""
    p = Px(42, 11)
    p.rect(1, 2, 40, 1, "#a9c4b8"); p.rect(1, 3, 40, 2, "#7d9c92"); p.rect(1, 5, 40, 1, "#58746e")
    for x in range(1, 41, 4):
        p.dot(x, 1, "#a9c4b8")
    for x in (10, 28):
        p.rect(x, 5, 4, 5, STONE[0]); p.rect(x + 3, 5, 1, 5, STONE[1])
    for a, b in ((1, 10), (14, 28), (32, 41)):
        for x in range(a, b):
            if min(x - a, b - 1 - x) < 2:
                p.dot(x, 6, "#58746e")
    return p.outline(INK)


def megyeri():
    """the one in the north, with the famous vote about its name"""
    p = Px(46, 27)
    for x in (13, 32):
        for i in range(1, 11):
            if i % 3 == 0:
                for s in (-1, 1):
                    p.line(x, 3, x + s * i, 20, "#cfd9ea")
        p.line(x, 1, x - 3, 24, "#f4f7fb", 1); p.line(x, 1, x + 3, 24, "#c3cde0", 1); p.rect(x - 1, 1, 3, 3, "#ffffff")
    p.rect(1, 20, 44, 2, "#f4f7fb"); p.rect(1, 22, 44, 1, "#aeb8cc")
    return p.outline(INK)


def picnic(bridge):
    """whoever likes the green bridge sits on it"""
    p = Px(bridge.w, bridge.h).paste(bridge, 0, 0)
    for x, y, c, h in ((18, 9, "#e2483d", "#5a3825"), (23, 9, "#3d8bd4", "#eeb04f"), (4, 7, "#ffd25a", "#2b2836"), (39, 8, "#9a6bd0", "#c9662a"), (28, 7, "#ffffff", "#8a5a3a")):
        p.rect(x - 1, y - 2, 4, 6, INK); p.rect(x, y - 1, 2, 1, h); p.rect(x, y, 2, 1, "#f3b98d"); p.rect(x, y + 1, 2, 2, c)
    return p


def sprites():
    from sights import liberty
    s = {}
    for n in ("nose", "middle", "mast"):
        s["tram4" + n] = tram(n)
        s["winter:tram4" + n] = dressed(tram(n), len(n))
    s["tram4nose-left"], s["winter:tram4nose-left"] = s["tram4nose"].flipped(), s["winter:tram4nose"].flipped()
    s.update(kidsengine=kids("engine"), kidscarriage=kids("carriage"), kidslast=kids("last"), cog=cog(), hev=hev(), boat=boat(), suitcase=suitcase(), petofibridge=petofi(), megyeribridge=megyeri(), libertypicnic=picnic(liberty()))
    s["hev-left"], s["boat-left"], s["kidslast-left"] = s["hev"].flipped(), s["boat"].flipped(), s["kidslast"].flipped()
    for f in range(7):
        s[f"metro{f}"] = metro(f)
    for f in range(4):
        s[f"siklo{f}"], s[f"chairlift{f}"], s[f"wheel{f}"] = siklo(f), chairlift(f), wheel(f)
    for f in range(3):
        s[f"fountain{f}"] = fountain(f)
    for f in range(2):
        for n, d in (("trolley", trolley), ("bendybus", bus), ("taxi", taxi), ("kayak", kayak), ("polo", polo), ("rowing", rowing), ("plane-b", plane), ("airport", airport)):
            s[f"{n}{f}"] = d(f)
        for n in ("trolley", "bendybus", "kayak", "rowing"):
            s[f"{n}{f}-left"] = s[f"{n}{f}"].flipped()
    return s
