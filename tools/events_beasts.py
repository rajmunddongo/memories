"""Animals and monsters for the events: Cody as a thief and as a giant, sheep to count, a black cat, the seven-headed dragon, and what swims at the edge of an old map.

A name that ends in a digit is one frame of a drawing; all frames of a drawing have the same size. Everything looks to the right and
stands on its bottom row. Whatever swims is cut off at the surface and has a few waves of its own.
"""
import math

import numpy as np

from folk import INK, art
from pixelkit import Px

# Cody: coat, its deep shade, ears, light on the back, highlights; then his tan parts, eyes, tongue and mouth, and the sausages
CODY = dict(k="#22212f", d="#14131e", e="#2f3047", s="#4a4f74", g="#7079a3", T="#e09a4e", L="#f3bd7e", t="#b06a35", n="#8a4f2a",
            b="#a5642f", B="#cf8a48", W="#ffffff", p="#f28a94", q="#d9606c", m="#7a2438", H="#e58562", R="#b9503a", r="#83302d", S="#ffe3c0")


# ---------------------------------------------------------------- helpers
def moved(m, dx, dy):
    """A mask, pushed a little to one side."""
    h, w = m.shape
    return np.pad(m, 3)[3 - dy:3 - dy + h, 3 - dx:3 - dx + w]


def beside(m):
    """The pixels right next to a mask."""
    return (moved(m, 1, 0) | moved(m, -1, 0) | moved(m, 0, 1) | moved(m, 0, -1)) & ~m


def oval(p, x, y, a, b):
    """The mask of an ellipse."""
    Y, X = np.mgrid[0:p.h, 0:p.w]
    return ((X - x) / a) ** 2 + ((Y - y) / b) ** 2 <= 1


def lit(p, m, colours, n=2):
    """Fill a mask: a light edge on the upper left, a dark one on the lower right, both n wide."""
    light, base, dark = colours
    p.fill(m, base); p.fill(m & ~moved(m, -n, -n), dark); p.fill(m & ~moved(m, n, n), light)


def limb(p, points, r0, r1, colours):
    """Something long and round along a line, r0 thick at first and r1 in the end."""
    m, steps = np.zeros((p.h, p.w), bool), 14 * (len(points) - 1)
    for i in range(steps + 1):
        k = min(i // 14, len(points) - 2)
        x, y = (a + (b - a) * (i / 14 - k) for a, b in zip(points[k], points[k + 1]))
        r = r0 + (r1 - r0) * i / steps
        m |= oval(p, x, y, r, r)
    lit(p, m, colours, 1)
    return m


# ---------------------------------------------------------------- the meadow
def sheep(f):
    """1: head down, something green in her mouth"""
    return art("""
        ..WW.WW..... ..WW.WW.....
        .WWWWWWWWDD. .WWWWWWWW...
        WWWWWWWWDDDD WWWWWWWWWW..
        WWWWWWWDDWDm WWWWWWWWWWDD
        WWWWWWWWdDDm WWWWWWWWDDDD
        wWWWWWWWWDm. wWWWWWWwdDWD
        .wwWWWWww... .wwWWWwwdDDm
        ..DD..DD.... ..DD..DD.Dmm
        ..dd..dd.... ..dd..dd.LLL""", f, w="#d3dff0", D="#4a4560", d="#35314a", m="#7a7496", L="#9bd45e")


def sheephop():
    """Over the fence."""
    return art("""
        .....WW.WW..
        ..WWWWWWWDD.
        .WWWWWWWDDDD
        WWWWWWWDDWDm
        WWWWWWWWdDDm
        WWWWWWWWWDm.
        wWWWWWWWWw..
        .wwWWWwwDDD.
        DDD.......dd
        dd..........""", w="#d3dff0", D="#4a4560", d="#35314a", m="#7a7496")


# ---------------------------------------------------------------- Cody
def codyrun(f):
    """Three sausages, tied together, and nobody is going to get them back. 0 stretched out, 1 gathered, 2 on the way out again."""
    return art("""
        ........HHRR................. ..HHRR...............ss...... .............................
        .......HRRRRrS............... .HRRRRr.......HHRR..seek..... .......HHRR...HHRR...s.......
        .HHRR.SRRRRrr.HHRR....kkkk... .RRRRrrS.HHRRSRRRRrreekkkk... .HHRR.HRRRRr.HRRRRr.seekkk...
        HRRRRrS.rrrr.HRRRRr..ksskkk.. ..rrrr..HRRRRrRRRrrrekssskk.. HRRRRrSRRRRrSRRRRrreeekssskk.
        RRRRrr.......RRRRrrssekkTkk.. ........RRRRrr.rrrr.kkkkTkk.. RRRRrr.rrrr...rrrr..eekkTkk..
        .rrrr.........rrrrReeekWdkkk. ......ss.rrrr......RkkkWdkkk. .rrrr..............ReekWdkkk.
        ...................Rekkkkkkdd .......ks...........Rkkkkkkdd ....................Rkkkkkkdd
        ....ss.............keRTTTTTdd ........kk..ssssss..kRTTTTTdd ....ss..............kRTTTTTdd
        .....sssssssssssskkkkRRRRTTT. ........kkkskkkkkksskRRRRTTT. .....ssssssssssssskkkRRRRTTT.
        ...kkkkkkkkkkkkkkkkkkkTTRRr.. ........kkkkkkkkkkkkkkTTRRr.. .....kkkkkkkkkkkkkkkkkTTRRr..
        ..kkkkkkkkkkkkkkkkkkkkkkkk... ........kkkkk....kkkkkkkk.... .....kkkkkkkkkkkkkkkkkkkkk...
        .TTkkk..........kkkkkk.TTTT.. .........kkkkk...kkkkkk...... .....kkkk........kkkk..ttt...
        ............................. ...........kTT..TTTkk........ ...TTTk..........TTTk........""", f, **CODY)


def codysit():
    """One is left. He looks at whoever is watching, and he is very pleased."""
    return art("""
        ....kkkkkk....
        ..skksssskkee.
        .sekTTkkTTkeee
        seekkkkkkkkeee
        seekWkkkkWkeee
        seeWkWkkWkWeee
        seekkkTTkkkeee
        .eekTTddTTkee.
        ..ekTTddTTHH..
        ...kTdRRRRRRH.
        ...kkTRRRRRRR.
        k.kkkTTTkkrrr.
        kkkkkkTTkkkk..
        .kkTTTkkTTTk..""", **CODY)


CALM = """
.........ggggss......................
......ssgggggggss....................
....ssssggggggsssk...................
...sssssssgsssssTTk..................
..kkkkssssssskTTLTkk.................
.kkkkkkkkkkkkkTTkkkkk................
.kkkkkkkkkkkkkkkkkkkkk...............
kkkkkkkkkkkkkkkddddkksss.............
kkkkkkkkkkkkkkdWWdbdksssss...........
kkkkkkkkkkkkkkdWWddbdkssssss.........
kkkkkkkkkkkkkkdbdddbdkkssssssss......
kkkkkkkkkkkkkkdbBdBbdkkkkssssssddd...
kkkkkkkkkkkkkkkdbbbdkkkkkkksssddggdd.
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkdggdddd
kkkkkkkkkkkkkkkkkkkLLLLLLLkkkkddddddd
kkkkkkkkkkkkkkkkLLLLLLLLLLTTTTddddddd
.kkkkkkkkkkkkkTTTTTTTTTTTTTTTTTddddd.
.kkkkkkkkkkkkTTTTTdTTTTTTTTTTTTTdddT.
..kkkkkkkkkkkTTTTTTdTTTTTTTTTTTTTdTT.
..kkkkkkkkkkkTTTTTTTdddddddddddddTT..
...kkkkkkkkkkTTTTTTTTTpqppTTTTTTTT...
....kkkkkkkkkkttTTTTTTpqppTTTTttt....
......kkkkkkkkkttttttTpqpptttttt.....
........kkkkkkkkkttttkpqppkk.........
......................pppp...........""".split()

WOOF = """
.........ggggss......................
......ssgggggggss....................
....ssssggggggsssT...................
...sssssssgssssTTTk............dddd..
..kkkkssssssskkTTkkk.........ddggddd.
.kkkkkkkkkkkkkkkkkkkk....sssssdgggddd
.kkkkkkkkkkkkkkddddkksssssssssddddddd
kkkkkkkkkkkkkkdWWdbdkkssssssskddddddd
kkkkkkkkkkkkkkdWWddbdkkkkkkkkkkdddddd
kkkkkkkkkkkkkkdbdddbdkkkkkkkLLLTTddd.
kkkkkkkkkkkkkkdbBdBbdkkkkLLLLTTTTTTT.
kkkkkkkkkkkkkkkdbbbdkkkLLLLTTTTTTTT..
kkkkkkkkkkkkkkkkkkkkkLLLTTTTTTTTmWm..
kkkkkkkkkkkkkkkkkkkLLLTTTTTTTmmmWm...
.kkkkkkkkkkkkkkkkLLLTTTTTTmmmmmmmm...
.kkkkkkkkkkkkkkkTTTTTTTTmmmmmmmmm....
..kkkkkkkkkkkkkkTTTTTTmmmmmmmmmmm....
..kkkkkkkkkkkkkkTTTTTdmmmmmmpppp.....
...kkkkkkkkkkkkkTTTTTTmmmpppppppp....
....kkkkkkkkkkkkkTTTTTTmppppppppW....
.....kkkkkkkkkkkkTTTTTTTTpppppTTT....
......kkkkkkkkkkkkTTTTTTTTTTTTTT.....
.......kkkkkkkkkkkkttTTTTTTTTTt......
........kkkkkkkkkkkkkttttttttt.......""".split()

EAR = """
....sggee....
...sgggeee...
..sggggeeee..
.sggggeeeeee.
.sgggeeeeeee.
.sggeeeeeeee.
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeee
sseeeeeeeeeek
sseeeeeeeeeek
.sseeeeeeeeek
.sseeeeeeeekk
.sseeeeeeeek.
..sseeeeeekk.
..sseeeeeekk.
...sseeekkk..
....sekkkk...
.....kkk.....""".split()


def giantcody(f, woof=False):
    """As high as a church, and just as harmless. Four frames of a stroll: he always has three feet on the ground and moves 7 pixels a frame. Or he stands and barks."""
    w, h, k = 108, 62, CODY
    p = Px(w, h)
    Y = np.arange(h)[:, None]

    def over(q):
        """laid on top, with a dark line where the coat would swallow the edge"""
        p.fill(beside(q.a[..., 3] > 0) & (p.a[..., 3] > 0), k["d"]); p.paste(q, 0, 0)

    def leg(x, beat, hind, near):
        """beat 0: just put down in front, 1: under the body, 2: left behind, 3: lifted and on its way forward"""
        beat = 1 if woof else (f - beat) % 4
        dx, up = ((7, 0), (0, 0), (-7, 0), (1, 4))[beat]
        ground = 59 + near - up
        coat, tan, light, shade = (k["k"], k["T"], k["L"], k["t"]) if near else (k["d"], k["t"], k["t"], k["n"])
        knee = [(x + dx * .5 + 1.5, 46 - up * .4), (x + dx - .5, 53 - up)] if hind else [(x + dx * .6, 47 - up * .4)]
        q = Px(w, h)
        bone = limb(q, [(x, 37), *knee, (x + dx, ground - 4)], 6.6, 4.2, [coat] * 3) & (Y <= ground)
        paw = oval(p, x + dx + 2.4, ground - 2, 6.4, 3) & (Y <= ground)
        if near:
            p.fill(beside(bone | paw) & (Y > 40) & (p.a[..., 3] > 0), k["d"])
        p.fill(bone, coat); p.fill((bone & (Y >= ground - 6)) | paw, tan)
        if near:
            p.fill(bone & ~moved(bone, 1, 0) & (Y > 41) & (Y < ground - 6), k["s"])
        p.fill(paw & (Y <= ground - 4), light); p.fill(paw & (Y == ground), shade)
        for i in (4, 7):
            p.rect(x + dx + i, ground - 2, 1, 2, shade)

    sway, bob = (0, 0) if woof else ((0, 1, 0, -1)[f], f % 2)
    tail = limb(p, [(17, 30), (9, 25), (4.6, 17), (4.6 + sway * .7, 8.5), (8 + sway * 1.6, 3)], 3.6, 1.5, [k["k"]] * 3)
    p.fill(tail & ~moved(tail, 1, 0) & (Y < 26), k["s"])
    leg(32, 0, True, False); leg(75, 1, False, False)
    body = oval(p, 25.5, 35.5, 13.8, 13.8) | oval(p, 69.5, 35.5, 14.7, 13.8)
    for x in range(25, 70):                                    # a back with a little dip, a belly that hangs a little
        body[22 + (31 < x < 63):50 + (32 < x < 62), x] = True
    p.fill(body, k["k"]); limb(p, [(70, 31), (77, 17)], 12.5, 10, [k["k"]] * 3)
    p.fill(body & oval(p, 47, 51.5, 24, 5), k["d"])
    for x in range(22, 61):                                    # the light on his back
        top, thick = int(np.argmax(body[:, x])) + 2, round(4 * math.sin(math.pi * (x - 19) / 44) ** .6)
        p.rect(x, top + thick, 1, 1 + (22 < x < 57) + (27 < x < 50), k["e"]); p.rect(x, top, 1, thick, k["s"])
        if 27 <= x <= 50:
            p.rect(x, top, 1, 1 + (31 < x < 44), k["g"])
    p.fill(body & oval(p, 82.6, 37, 4.4, 5.6), k["T"]); p.fill(body & oval(p, 81.6, 35.4, 1.7, 2.6), k["L"])
    leg(24, 2, True, True); leg(67, 3, False, True)
    for a in np.linspace(-2.7, -.1, 60):
        p.dot(round(25 + 11 * math.cos(a)), round(38 + 10.4 * math.sin(a)), k["s"])
    over(Px(w, h).rows(70, 4 + bob, WOOF if woof else CALM, k))
    ear = Px(w, h)
    for j, row in enumerate(EAR):
        ear.rows(67 + round((-3 if woof else 2 * sway) * j / 25), 8 + bob + j, [row], k)
    over(ear)
    return p.outline(INK)


# ---------------------------------------------------------------- the night
def blackcat(f):
    """She crosses the road from left to right, which is said to be the better direction."""
    tail = ("..hll... .hl.ll.. .l...l.. ....hl.. ...hl...", ".hll.... hl.ll... l...hl.. ....hl.. ...hl...")[f % 2].split()
    head = "...h...h.. ...hc.lc.. ...hlllccc ...lcYccYc ...lcccccc".split()
    legs = ("""
        ..cccccccccccccc..
        .ddc.ccc..cc..ddd.
        .dd...cc.cc....dd.
        .dd...cc.cc....dd.""", """
        ..ccccccccccccc...
        ...ccddc..ccddc...
        ...ccdd...ccdd....
        ...cc.....cc......""", """
        ..cccccccccccccc..
        .ccc.ddd..dd..ccc.
        .cc...dd.dd....cc.
        .cc...dd.dd....cc.""", """
        ..ccccccccccccc...
        ...ddccc..ddccc...
        ...ddcc...ddcc....
        ...dd.....dd......""")[f]
    rows = [a + b for a, b in zip(tail, head)] + "...h........ccpcc. ...hhhhllllllccc.. ..lllllllllllccc.. ..clllcccccccc...".split() + legs.split()
    return art("\n".join(rows), c="#2a2740", l="#3b3658", h="#575180", d="#1c1a2c", p="#ee8fb2")


# ---------------------------------------------------------------- the dragon of the folk tales, in pieces
DRAGON = dict(G="#4fa850", g="#2f7a45", Y="#ffd766", u="#e0a13a", O="#f28a3c", o="#c9662a", y="#fff0b3", m="#7a2438", P="#ff8fb0")

WINGS = ["""
.....y.........
....oo.........
...ooOo........
...oOoOoo......
..oOOoOOoo.....
..oOOoOOOoo....
.oOOOoOOOOoo...
.oOOOoOOoOOoo..
oOOOOoOOoOOOoo.
oOO.OoOOOoOOOoo
oO...oOOOoOOOOO
o....oOO.OoOOOO
.....oO....OOOO
.....o......OOO""", """
....y............
...oo............
..ooOoo..........
..oOoOOoo........
.oOOoOOOOoo......
.oOOOoOOOOOoo....
oOOOOoOOoOOOOoo..
oOOOOoOOOoOOOOOoo
oOOOOoOOOoOOOOOOO
oOO.OOoOOOoOOOOOO
oO...OoOO.oOOOOOO
o.....oO...oOOOOO
......oO...oO.OOO
......o.....o..OO"""]


def dragonbody(f):
    """He sits on the castle like a cat on a stove. First the page draws the necks, then him, then the heads."""
    w, h, c = 46, 34, DRAGON
    p, q, b = Px(w, h), Px(w, h), Px(w, h)
    Y, X = np.mgrid[0:h, 0:w]
    limb(q, [(30, 28), (36, 30.4), (41, 30), (42.4, 27), (41, 23)], 1.8, 1.3, (c["G"], c["G"], c["g"]))
    q.rows(38, 16, ["...O..", "..OoO.", ".OOoOo", ".OOoOo", "OOOoOo", ".OOoo.", "...o.."], c)
    p.paste(q.outline(INK), 0, 0)
    wing = art(WINGS[f], **c)
    p.paste(wing, 2 - 2 * f, 2 - 2 * f).paste(wing.flipped(), w - wing.w - 2 + 2 * f, 2 - 2 * f)
    b.fill(oval(b, 22.5, 14, 8.6, 6.6) | oval(b, 22.5, 22, 10.6, 9) | oval(b, 12, 27, 5.4, 5.4) | oval(b, 33, 27, 5.4, 5.4), c["g"])
    b.fill((b.a[..., 3] > 0) & (oval(b, 21, 20, 9.6, 13) | oval(b, 11.4, 26.5, 5, 5) | oval(b, 32, 26, 4.6, 4.6)), c["G"])
    belly = oval(b, 22.5, 21.5, 6.4, 8.4)
    b.fill(belly, c["Y"]); b.fill(belly & (Y > 15) & ((Y - (abs(X - 22.5) < 3.5)) % 3 == 1), c["u"])
    p.paste(b.outline(INK), 0, 0)
    foot = art("""
        ..GGGGG..
        .GGGGGGg.
        GGGGGGGGg
        GyGGyGGyg
        .y..y..y.""", **c)
    return p.paste(foot, 5, 27).paste(foot, 30, 27)


def dragonhead(mood):
    """One seventh of his opinion. 0 calm, 1 with fire in his throat, 2 seeing stars"""
    return art("""
        ..y..y.... ..y..y.... ..y..y....
        ..yGGyG... ..yGGyG... ..yGGyG...
        .GGGGGGG.. .GGGGGGGG. .GGGGGGG..
        gGGGWKGGG. gGGGWKGGGG gGKGKGGGG.
        gGGGWKGGGG gGGGWKGGgG gGGKGGGGGG
        gGGGGGGGgG gGGGGGGGGG gGKGKGGGgG
        gGGGGGGGGG gGGGmmmym. gGGGGGGGGG
        .gGKYYYYY. .gGYmOYO.. .gGKYYPPY.
        ..ggYYYu.. ..ggYYYYY. ..ggYYPP..
        .......... .......... ......PP..""", mood, **DRAGON)


# ---------------------------------------------------------------- here be monsters
SEA = dict(W="#ffffff", w="#c8f2fb", C="#8fdcf0", B="#4fb0d8", K=INK)


def waves(p, y, f):
    """Three rows of small waves on their way to the left."""
    for j, (start, n, middle, end) in enumerate(((0, 5, "W", "w"), (4, 6, "C", "B"), (2, 4, "B", "B"))):
        for x in range(1, p.w - 1):
            i = (x + start + f * 3) % 9
            if i < n:
                p.dot(x, y + j, SEA[middle if 0 < i < n - 1 else end])
            elif j == 0 and p.a[y - 1, x, 3]:                  # no gap where something comes out of the water
                p.dot(x, y, SEA["C"])
    return p


def serpent(f):
    """He has been waving at the ships for five hundred years."""
    w, h, surface = 48, 22, 18
    c = dict(SEA, G="#3fa39a", g="#2b7480", l="#7fd6c2", O="#f2894a", o="#c95f36", S="#fff1d2", s="#e0b070")
    skin = c["l"], c["G"], c["g"]
    p, Y = Px(w, h), np.arange(h)[:, None]
    rise = lambda beat: round(1.4 * math.sin(math.tau * (f / 3 + beat)))

    def out_of_the_water(q):
        q.outline(INK).a[surface + 1:] = 0
        p.paste(q, 0, 0)

    q, up = Px(w, h), rise(0)
    limb(q, [(6, 23), (5.5, 18), (4, 13 + up)], 2.2, 1, skin)
    out_of_the_water(q.rows(1, 9 + up, ["O...O", "OO.Oo", "OOOOo", ".OOo."], c))
    for x, half, top in ((14, 5.2, 11 + rise(.2)), (26.5, 5.8, 9 + rise(.45))):
        q = Px(w, h)
        m = oval(q, x, 20, half, 20 - top)
        lit(q, m, skin)
        for i in (-1, 0, 1):
            u = round(x + i * half * .62)
            q.rows(u - 1, int(np.argmax(m[:, u])) - 2, [".O.", "OOo", ".G."], c)
        for dx, dy in ((1, 4), (-1, 6), (2, 7)):
            q.dot(x + dx, top + dy, c["g"])
        out_of_the_water(q)
    q, up = Px(w, h), max(-1, min(1, rise(.7)))
    m = limb(q, [(37.5, 24), (36.5, 18), (35.6, 12 + up), (37, 7 + up), (39, 6 + up)], 2.8, 2.6, skin)
    front = m & ~moved(m, -2, 0) & (Y > 9)
    q.fill(front, c["S"]); q.fill(front & (Y % 3 == 0), c["s"])
    out_of_the_water(q)
    p.paste(art("""
        ....WWW......
        .O.WWWWWG....
        OO.WWKKWGGG..
        OOGWWKKWGGGG.
        oOOGWWWGGGgGG
        .oOGGGGGGGGGG
        ..oGKGGGGGGGK
        ...gGKKKKKKKg
        ....ggGGGWgg.""", **c), 33, 1 + up)
    return waves(p, surface + 1, f)


def kraken(f):
    """Eight arms, no harm."""
    w, h, surface = 39, 32, 28
    c = dict(SEA, R="#d95f4b", r="#a53c42", l="#f29070", s="#ffe0c2", P="#f7a58c")
    skin = c["l"], c["R"], c["r"]
    p, head = Px(w, h), Px(w, h)
    Y, X = np.mgrid[0:h, 0:w]

    def arm(right, points, r0, r1, suckers):
        q, x_ = Px(w, h), lambda x: 38 - x if right else x
        limb(q, [(x_(x), y) for x, y in points], r0, r1, skin)
        for x, y in suckers:
            q.dot(x_(x), y, c["s"])
        q.outline(INK).a[surface + 1:] = 0
        p.paste(q, 0, 0)

    for right in (0, 1):
        if (f + right) % 2:
            arm(right, [(13, 29), (10, 23), (8.5, 17), (8, 12), (6, 8), (3.5, 7.4), (2, 9.6), (3.4, 12)], 2.3, 1.2, [(11, 23), (10, 20), (9, 17), (9, 14), (7, 10)])
            arm(right, [(14, 30), (9, 28), (4.6, 26), (2.4, 22), (3.4, 18.6), (6, 19)], 2.2, 1.1, [(9, 27), (6, 25), (4, 22), (4, 20)])
        else:
            arm(right, [(13, 29), (10, 23), (9, 17), (8.4, 11), (6.4, 6), (3.6, 5), (2, 7), (3, 9.6)], 2.3, 1.2, [(11, 23), (10, 20), (9, 16), (9, 12), (7, 8)])
            arm(right, [(14, 30), (9, 28), (4.6, 27), (2, 23.6), (2.6, 20), (5.4, 19)], 2.2, 1.1, [(9, 27), (6, 26), (4, 23), (4, 21)])
    lit(head, oval(head, 19, 10 + f, 9.2, 9.4) | ((abs(X - 19) <= 7) & (Y > 14 + f)), skin)
    for x, y in ((14, 4), (17, 6), (23, 5), (21, 8)):
        head.rect(x, y + f, 2, 1, c["P"])
    head.outline(INK).a[surface + 1:] = 0
    p.paste(head, 0, 0)
    for x in (12, 21):
        p.rows(x, 12 + f, [".WWWW.", "WWWWWW", "WWWKKW", "WWWKKW", ".WWWW."], c)
    p.rows(17, 19 + f, ["K...K", ".KKK."], c)
    for right in (0, 1):
        up = (f + right) % 2
        arm(right, [(17, 31), (15.4, 26 - up), (12.6, 24 - up), (10, 25.4 - up), (9, 30)], 1.9, 1.5, [(12, 25 - up), (14, 26 - up), (11, 26 - up)])
    return waves(p, surface + 1, f)


def seabeast(f):
    """A fish as the old mapmakers knew it: from hearsay. It is at least as surprised as they were."""
    w, h, surface = 42, 27, 23
    c = dict(SEA, G="#5b83b5", g="#3c5a8c", l="#93b9dc", O="#f2a04a", o="#cf6f34", S="#fff1d2", s="#e3c08a", m="#7a2438", M="#4d1730", P="#f49aa8", p="#d9707e")
    p, q = Px(w, h), Px(w, h)
    X = np.arange(w)[None, :]
    p.rows(10, 0, [["..wWW...WWw..", ".wC.WW.WW.Cw.", ".W...WWW...W.", "wC...wWC...Cw", "W....WWC....W", ".....wWC.....", ".....WWC.....", ".....wWC....."],
                   [".wWW.....WWw.", "wC..WW.WW..Cw", "W....WWW....W", "C....WWC....C", ".....wWC.....", "W....WWC....W", ".....wWC.....", ".....WWC....."]][f], c)
    p.paste(q.rows(1, 9 - f, ["OO...OO", "OOO.OOo", ".OOOOo.", "..OOo..", "..lGg..", "..lGGg.", "...lGGg", "...lGGG", "....lGG"], c).outline(INK), 0, 0)
    q = Px(w, h)
    m = oval(q, 19, 17 + f, 13.4, 8.6)
    lit(q, m, (c["l"], c["G"], c["g"]))
    belly = m & oval(q, 21, 25 + f, 14, 7.4)
    q.fill(belly, c["S"]); q.fill(belly & (X % 4 == 1), c["s"])
    for x in (12, 24):
        q.rows(x, 6 + f, ["..O.", ".OOo", "OOOo"], c)
    q.outline(INK).a[surface + 1:] = 0
    p.paste(q, 0, 0).paste(art("""
        .PPPP.. .......
        PPPPPP. .PPPP..
        PPmmmPP PPPPPP.
        PmmmmmP PPmmmPP
        PmMMMmP PmmMmmP
        PmMMMmp PmmMmmp
        PmmmmmP PPmmmPp
        PPmmmPp .PPPPp.
        .PPPPp. ..ppp..
        ..ppp.. .......""", f, **c), 30, 10 + f)
    p.rows(19, 10 + f, ["..KKKK..", ".KWWWWK.", "KWWWWWWK", "KWWWKKWK", "KWWWKKWK", "KWWWWWWK", ".KWWWWK.", "..KKKK.."], c)
    p.paste(art("""
        OO...
        OOOO.
        .OOOo
        ..Ooo""", **c), 11, 16 + f)
    return waves(p, surface + 1, f)


def compass():
    """A compass rose; a lily shows where north is."""
    n, brown, gold, cream, blue = 41, "#8a4a3a", "#e0b070", "#fff1d2", "#2a5c9e"
    Y, X = np.mgrid[0:n, 0:n] - 20.
    far = np.hypot(X, Y)

    def points(turn, reach, wide, dark):
        q = Px(n, n)
        for i in range(4):
            a = turn + i * math.pi / 2
            along, side, end = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a), 12.5 if turn == 0 and i == 3 else reach
            m = (along >= 0) & (along <= end + .01) & (abs(side) <= .1 + np.where(along < wide, along, wide * (end + .8 - along) / (end + .8 - wide)))
            q.fill(m, cream); q.fill(m & (side > (.1 if turn == 0 else -.5)), dark)
        return q.outline(INK)

    p, knob = Px(n, n), Px(n, n)
    p.fill(far <= 13.3, brown); p.fill(far <= 12.2, gold); p.fill((far <= 12.2) & (far > 11.2) & (X + Y < 0), "#f3cf95")
    p.outline(INK).paste(points(math.pi / 4, 14.4, 3.8, blue), 0, 0).paste(points(0, 19, 4.6, brown), 0, 0)
    knob.fill(far <= 2.3, gold); knob.dot(20, 20, brown); knob.dot(19, 19, cream)
    return p.paste(knob.outline(INK), 0, 0).paste(art("""
        ....B....
        ...BBB...
        B..BBB..B
        BB.BBB.BB
        .BB.B.BB.
        ..TTTTT..""", B=blue, T=gold), 15, 0)


# ---------------------------------------------------------------- the page that is not there
def cable(p, points, colour):
    """A cable that runs smoothly through all the points."""
    q, line = Px(p.w, p.h), [points[0], *points, points[-1]]
    way = [points[0]]
    for a, b, c, d in zip(line, line[1:], line[2:], line[3:]):
        for t in np.linspace(.1, 1, 10):
            way.append(tuple(.5 * (2 * y + (z - x) * t + (2 * x - 5 * y + 4 * z - w) * t * t + (3 * y - x - 3 * z + w) * t ** 3) for x, y, z, w in zip(a, b, c, d)))
    for a, b in zip(way, way[1:]):
        q.line(*map(round, a + b), colour)
    p.paste(q.outline(INK), 0, 0)


def oops():
    """Error 404. Somebody pulled the plug, and it was certainly not the dog."""
    w, h = 84, 46
    c = dict(h="#4a2e26", H="#6d4632", j="#2e1d1e", l="#ffd6b2", K="#2a1a24", n="#3a2422", m="#a14c40", P="#ee9a7c",
             W="#ffffff", w="#eef1fa", s="#dfe3f0", g="#c9ccd8", G="#a9b0ca", A="#c8f2fb", a="#8fdcf0", Y="#ffd25a")
    trousers, sleeve = ("#535c88", "#3a4266", "#2a3050"), ("#474a63", "#2f3142", "#1f2030")
    orange, teal = "#f28a3c", "#3fb0a4"
    p = Px(w, h)
    Y, X = np.mgrid[0:h, 0:w]

    def piece(points, r0, r1, colours):
        q = Px(w, h); limb(q, points, r0, r1, colours); p.paste(q.outline(INK), 0, 0)

    cable(p, [(33, 18), (41, 20), (47, 26), (49, 33), (47, 40), (51, 44), (57, 42), (57, 36), (52, 34)], teal)
    q = Px(w, h)                                               # legs crossed, two white shoes
    lit(q, oval(q, 11.5, 37.5, 8.4, 6.4) | oval(q, 41.5, 37.5, 8.4, 6.4) | ((X > 11) & (X < 42) & (Y > 33) & (Y < 44)), trousers)
    shoe = art("""
        ..sWWW.
        ssWWWWW
        WWWWWWW
        GGGGGGG""", **c)
    p.paste(q.outline(INK), 0, 0).paste(shoe.flipped(), 13, 40)
    piece([(10, 38.6), (19, 39.4), (30, 41.4)], 2.6, 2.4, trousers)
    p.paste(shoe, 29, 40)
    q = Px(w, h)
    q.poly([(19, 18), (33, 18), (36, 21), (37, 35), (15, 35), (15, 22)], sleeve[1]); q.rect(34, 22, 3, 14, sleeve[2])
    p.paste(q.outline(INK), 0, 0)
    piece([(17, 21), (8, 21), (8.4, 12), (13, 9)], 3, 2.2, sleeve); piece([(35, 21.6), (40, 28), (37, 34)], 2.8, 2.2, sleeve)
    cable(p, [(5, 19), (2, 24), (4, 30), (2, 37), (5, 43), (11, 43), (13, 39), (9, 37), (6, 41), (12, 44)], c["Y"])
    p.rows(6, 12, ["...YY.", "YYY...", "......", "......", "....Y.", ".YYY..", "Y....."], c)      # twice around his arm
    p.paste(art("""
        ......hhhhhhhh.....
        ....hhHHHHhhhhh....
        ...hHHHHHhhhhhhhh..
        ..hHHHHhhhhhhhhhhh.
        ..hHHhhhhhhhhhhhhj.
        .hhHhhhhhhhhhhhhhjj
        .hhhhhFhhhhFhhhhhjj
        .hhhFFFFhFFFFFhhhjj
        .hhFFFFFFFFFnnnhhj.
        .hhFFnnnFFFFFFFFhj.
        .lFFFFFFFFFFFFFFFf.
        .lFFFFKKFFFFFKKFFff
        .fFFFFKKFFFFFKKFFf.
        ..FFFFKKFFFFFKKFf..
        ..FFFFFFFFfFFFFFf..
        ..FFPPFFFmmFFPPff..
        ...FFFFFFmmFFFff...
        .....fFFFFFfff.....""", **c), 16, 0).paste(art("""
        FFF.
        FFFF
        FFFf
        .ff.""", **c), 11, 5)
    p.paste(art("""
        .wwwwwwwwwwwwwwwwwww.
        wggggggggggggggggggGG""" + """
        wggggggggggggggggggGG""" * 10, **c), 15, 23)           # the laptop from behind, and its edge
    q = Px(w, h); q.rect(14, 36, 25, 1, c["s"]); q.rect(14, 37, 25, 1, c["G"]); p.paste(q.outline(INK), 0, 0)
    piece([(76, 42), (81, 42.6), (82, 39)], 1.6, .8, (CODY["s"], CODY["k"], CODY["d"]))
    p.paste(art("""
        ......kkkkkkkkkk......
        ....kkksggggsskkkk....
        ...ekksgggggssskkke...
        ..seekkssssskkkkkeee..
        .sseekkkTTkkTTkkkeeee.
        .sseekkTTkkkkTTkkeeee.
        .sseekkWddWkkWddWeeee.
        .sseekWWddWkWWddWeeee.
        .sseekWWWWWkWWWWWeeee.
        .sseekkWWWkkkWWWkeeee.
        .sseekkkkkkkkkkkkeeee.
        .sseekkkTTTTTTkkkeeee.
        .eeeekkTTddddTTkkeeek.
        .eeeekTTTddddTTTkeeek.
        ..eeekTTTTddTTTTkeek..
        ..eeekTTTTdTTTTTkekk..
        ...eekTTddddddddTTk...
        ....ekkTTTTTTTTTTk....
        ......kkTTTTTTTkk.....
        .....kkkkTTTTTkkkk....
        ....skkkkTTLTTkkkkk...
        ...skkkkkkTTTkkkkkkk..
        ...skkkkkkkkkkkkkkkk..
        ..skkkkkkkkkkkkkkkkkk.
        ..kkkkkkkkkkkkkkkkkkk.
        ..kkkkTTTTkkTTTTkkkkk.
        ..kkkTTTTTkkTTTTTkkkk.
        ..kkTTtTtTkkTtTtTTkk..""", **CODY), 57, 16)
    cable(p, [(39, 36), (43, 40), (50, 43), (56, 40), (53, 36), (48, 38), (51, 44), (58, 43), (61, 37), (63, 33)], orange)
    return p.paste(art("""
        wwwwG..
        wwwwGYY
        wwwwG..
        wwwwGYY
        GGGGG..""", **c), 72, 31).rows(36, 4, ["..K..", ".KAK.", "KAAaK", "KAaaK", ".KKK."], dict(c, K=INK))


def sprites():
    films = dict(sheep=(sheep, 2), codyrun=(codyrun, 3), giantcody=(giantcody, 4), blackcat=(blackcat, 4), dragonbody=(dragonbody, 2), serpent=(serpent, 3), kraken=(kraken, 2), seabeast=(seabeast, 2))
    return {**{f"{n}{i}": draw(i) for n, (draw, frames) in films.items() for i in range(frames)}, "sheephop": sheephop(), "codysit": codysit(), "giantcodywoof": giantcody(0, True),
            "dragonhead": dragonhead(0), "dragonheadfire": dragonhead(1), "dragonheaddizzy": dragonhead(2), "compass": compass(), "oops": oops()}
