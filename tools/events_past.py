"""Giants and the past: what the map shows on its rarest days.

A name that ends in a digit is one frame of a drawing. Everything stands on its bottom row and looks to the right.
"""
import numpy as np

from folk import INK, P, art
from pixelkit import Px

# ---------------------------------------------------------------- the giant from the north
LIGHT, STONE, SHADE, CREVICE = "#cbbba6", "#9c8b7d", "#706067", "#4a3f58"
GLOW, EMBER = "#ff9a2e", "#ffe08a"
MOSS, LEAF, DARK = "#93d25c", "#4fa64a", "#2f7a45"
FIR = dict(L="#57b868", E="#2f8a52", e="#1f6644", n="#5a3825")
SIZE = 124, 118


def block(p, shape, *faces, base=STONE, line=INK):
    """One piece of rock: its shape in the middle tone, then the lighter and darker faces, which never leave the shape."""
    q = Px(p.w, p.h)
    q.poly(shape, base)
    on = q.a[..., 3] > 0
    for c, points in faces:
        f = Px(p.w, p.h)
        f.poly(points, c)
        q.fill(on & (f.a[..., 3] > 0), c)
    return p.paste(q.outline(line), 0, 0)


def crack(p, *points):
    """The fire inside shows."""
    for a, b in zip(points, points[1:]):
        p.line(a[0], a[1] + 1, b[0], b[1] + 1, CREVICE)
    for a, b in zip(points, points[1:]):
        p.line(*a, *b, GLOW)
    for x, y in points[1:-1]:
        p.dot(x, y, EMBER)


TREES = [["..L..", "..E..", ".LEe.", ".LEe.", "LEEee", "..n.."],
         ["...L...", "...E...", "..LEe..", "..LEe..", ".LEEEe.", "..LEe..", ".LEEEe.", "LEEEEee", "...n..."],
         ["....L....", "....E....", "...LEe...", "...LEe...", "..LEEEe..", "...LEe...", "..LEEEe..", ".LEEEEee.", "..LEEEe..", ".LEEEEee.", "LLEEEEeee", "....n...."]]


def tree(p, x, y, size):
    """A fir with its foot at x, y."""
    rows = TREES[size]
    q = Px(p.w, p.h).rows(x - len(rows[0]) // 2, y - len(rows) + 1, rows, FIR)
    return p.paste(q.outline(INK), 0, 0)


def braid(p, x, y0, n):
    """Plaited roots."""
    q = Px(p.w, p.h)
    for i in range(n):
        s = 1 if i % 2 else -1
        q.ellipse(x + s * 1.6, y0 + i * 4, 4.3, 3.3, "#5a3825")
        q.ellipse(x + s * 1.6 - .3, y0 + i * 4 - .4, 3.4, 2.4, "#9a6a42")
        q.ellipse(x + s * 1.6 - 1, y0 + i * 4 - 1, 1.8, 1.1, "#c99762")
    y = y0 + n * 4 - 1
    q.rect(x - 3, y, 7, 3, LEAF); q.rect(x - 3, y, 5, 1, MOSS)
    q.rows(x - 4, y + 3, ["TnnnnNN..", "TnnnnnN..", ".TnNnnNN.", "Tn.nN.nN.", "n..n...N."], dict(T="#c99762", n="#9a6a42", N="#5a3825"))
    return p.paste(q.outline(INK), 0, 0)


CAP = [(8, 83), (11, 72), (18, 64), (24, 56), (30, 60), (36, 68), (37, 78), (31, 85), (22, 82), (14, 87)]
CAP2 = [(86, 78), (87, 68), (93, 60), (99, 56), (104, 63), (113, 64), (115, 72), (115, 83), (109, 87), (101, 82), (92, 85)]


def shoulders(p):
    """Two summits with snow on them, and somebody lives up there."""
    block(p, CAP, (LIGHT, [(8, 83), (11, 72), (18, 64), (24, 56), (22, 72), (14, 84)]), (SHADE, [(30, 60), (37, 68), (37, 78), (31, 85), (26, 80), (30, 70)]))
    block(p, CAP2, (LIGHT, [(86, 78), (87, 68), (93, 60), (99, 56), (98, 66), (92, 78)]), (SHADE, [(105, 60), (115, 64), (115, 83), (109, 87), (103, 82), (107, 72)]))
    for points, ridge in (([(12, 72), (18, 64), (24, 56), (30, 60), (35, 67), (32, 70), (29, 66), (26, 72), (22, 67), (18, 74), (15, 71)], 26),
                          ([(88, 67), (93, 60), (99, 56), (104, 63), (113, 64), (114, 68), (111, 71), (108, 67), (105, 73), (101, 67), (97, 72), (94, 66), (91, 70)], 101)):
        q = Px(p.w, p.h)
        q.poly(points, "#cfdcf0")
        q.a[:, :ridge][q.a[:, :ridge, 3] > 0, :3] = 255
        p.paste(q, 0, 0)
    tree(p, 11, 74, 0)
    p.paste(art("""
        ......n..
        ..WWWWn..
        .WWWWWWw.
        WWWWWWWWw
        .RRRRRrr.
        .RYRRNrr.
        .RYRRNrr."""), 103, 56)


def body():
    """Everything that never moves: belly, shoulders, braids and head."""
    p = Px(*SIZE)
    block(p, [(14, 70), (109, 70), (108, 84), (100, 91), (91, 101), (91, 119), (32, 119), (32, 101), (23, 91), (15, 84)],
          (LIGHT, [(14, 72), (54, 72), (48, 92), (35, 99), (15, 84)]), (SHADE, [(76, 66), (109, 66), (108, 84), (91, 100), (91, 119), (78, 119), (82, 97), (74, 86)]),
          (LIGHT, [(34, 104), (46, 99), (52, 108), (43, 114), (34, 113)]),
          (LEAF, [(30, 108), (36, 105), (41, 106), (46, 110), (42, 113), (38, 111), (36, 115), (30, 113)]), (MOSS, [(30, 108), (36, 105), (41, 106), (44, 108), (36, 109), (30, 111)]),
          (LEAF, [(94, 99), (87, 100), (82, 103), (79, 107), (84, 108), (86, 111), (94, 109)]), (MOSS, [(94, 98), (87, 100), (82, 103), (80, 106), (87, 104), (94, 102)]))
    crack(p, (60, 117), (64, 110), (61, 104), (67, 98), (66, 92)); crack(p, (64, 110), (72, 107), (78, 110)); crack(p, (61, 104), (52, 100), (49, 95))
    shoulders(p)
    # the head: rock, and what grows on it
    for x, y, s in ((49, 31, 0), (56, 28, 2), (65, 26, 1), (74, 31, 2)):
        tree(p, x, y, s)
    block(p, [(44, 40), (48, 32), (56, 28), (68, 28), (76, 32), (80, 40), (81, 54), (78, 64), (45, 64), (42, 54)],
          (LIGHT, [(42, 54), (44, 42), (48, 34), (58, 30), (56, 42), (50, 48), (48, 60)]), (SHADE, [(72, 32), (80, 42), (81, 54), (78, 64), (70, 64), (74, 48)]))
    braid(p, 39, 56, 10); braid(p, 84, 56, 10)
    block(p, [(40, 56), (40, 45), (43, 35), (49, 29), (57, 26), (67, 26), (75, 29), (80, 35), (83, 45), (83, 56), (80, 56), (79, 46), (77, 40), (74, 41), (71, 36), (67, 38), (63, 35), (59, 38), (55, 35), (52, 40), (48, 39), (45, 46), (43, 56)],
          (MOSS, [(40, 56), (40, 45), (43, 35), (49, 29), (57, 26), (60, 26), (52, 33), (46, 40), (43, 56)]), (DARK, [(75, 29), (83, 45), (83, 56), (80, 56), (79, 46), (73, 36)]), base=LEAF)
    for x, y, s in ((43, 40, 1), (61, 33, 1), (52, 35, 1), (70, 34, 0), (79, 40, 1)):
        tree(p, x, y, s)
    block(p, [(43, 53), (41, 60), (39, 67), (43, 67), (43, 75), (48, 75), (48, 83), (53, 82), (55, 91), (59, 88), (62, 97), (65, 88), (69, 91), (71, 82), (76, 83), (76, 75), (81, 75), (80, 67), (84, 67), (82, 60), (80, 53),
              (77, 57), (71, 61), (62, 62), (52, 61), (46, 57)],
          (MOSS, [(43, 52), (41, 60), (39, 67), (43, 67), (43, 75), (47, 75), (50, 66), (46, 57)]), (DARK, [(80, 52), (84, 67), (80, 75), (76, 83), (71, 82), (69, 91), (65, 88), (62, 97), (61, 88), (68, 80), (73, 66), (78, 58)]), base=LEAF)
    for x, y in ((49, 78), (75, 77), (57, 85), (68, 84)):
        tree(p, x, y, 0)
    block(p, [(61, 61), (55, 59), (49, 61), (45, 67), (51, 68), (57, 67), (61, 65), (66, 67), (72, 68), (78, 67), (74, 61), (68, 59)], (LEAF, [(61, 65), (66, 63), (74, 63), (78, 67), (72, 68), (66, 67)]), base=MOSS, line=DARK)
    q = Px(p.w, p.h); q.ellipse(61.5, 55, 6.4, 5.2, STONE); q.ellipse(60, 53.4, 3.8, 2.8, LIGHT); q.rect(58, 52, 2, 1, "#e9dcc8")
    return p.paste(q.outline(CREVICE), 0, 0)


def face(p, mood):
    """The same face every time; only his eyes, brows and mouth say how he feels."""
    up = 3 if mood == "oops" else 0
    if mood == "oops":
        for x in (49, 69):
            q = Px(p.w, p.h); q.ellipse(x + 2.5, 51, 3.2, 3.6, "#ffffff"); p.paste(q.outline(INK), 0, 0); p.rect(x + 2, 50, 2, 3, INK)
    else:
        for x in (51, 70):
            p.rect(x, 50, 3, 4, INK); p.dot(x, 50, "#ffffff")
    if mood == "fix":
        p.rect(56, 68, 12, 1, INK); p.rect(55, 67, 1, 1, INK); p.rect(68, 67, 1, 1, INK); p.rect(57, 69, 10, 2, "#fff6e4"); p.rect(58, 71, 8, 1, INK); p.dot(57, 70, INK); p.dot(66, 70, INK); p.dot(60, 69, "#cfc4b8"); p.dot(63, 69, "#cfc4b8")
        for x in (47, 73):
            p.rect(x, 55, 3, 2, "#d98f7a")
    else:
        p.rect(58, 69, 8, 1, INK); p.rect(60, 70, 4, 1, INK); p.dot(57, 68, INK); p.dot(66, 68, INK); p.dot(56, 67, INK); p.dot(67, 67, INK)
    y = 41 - up
    block(p, [(44, y + 6), (48, y + 2), (57, y), (59, y + 2), (58, y + 5), (49, y + 7)], (MOSS, [(44, y + 5), (48, y + 2), (57, y), (59, y + 1), (50, y + 4)]), base=LEAF)
    block(p, [(79, y + 6), (75, y + 2), (66, y), (64, y + 2), (65, y + 5), (74, y + 7)], (MOSS, [(75, y + 2), (66, y), (64, y + 2), (66, y + 2), (74, y + 3)]), base=LEAF)


def limb(p, *joints, glow=0):
    """An arm of rock; a joint is (x, y, half of the thickness there). glow: how long the crack in its last piece is."""
    for (x0, y0, r0), (x1, y1, r1) in zip(joints, joints[1:]):
        a, b = np.array([x0, y0], float), np.array([x1, y1], float)
        d = (b - a) / np.hypot(*(b - a))
        n = np.array([d[1], -d[0]])
        n = n if n @ (-1, -1.3) > 0 else -n                       # towards the light
        m, rm = (a + b) / 2, max(r0, r1) * 1.05
        at = lambda c, u, v: tuple(c + d * u + n * v)
        block(p, [at(a, -r0 * .5, r0 * .6), at(a, 0, r0), at(m, 0, rm), at(b, 0, r1), at(b, r1 * .5, r1 * .6), at(b, r1 * .5, -r1 * .6), at(b, 0, -r1), at(m, 0, -rm), at(a, 0, -r0), at(a, -r0 * .5, -r0 * .6)],
              (LIGHT, [at(a, -r0, r0 * 1.3), at(b, r1, r1 * 1.3), at(b, r1, r1 * .3), at(m, 0, rm * .1), at(a, -r0, r0 * .5)]),
              (SHADE, [at(a, -r0, -r0 * 1.3), at(b, r1, -r1 * 1.3), at(b, r1, -r1 * .2), at(m, 0, -rm * .5), at(a, -r0, -r0 * .3)]))
    if glow:
        crack(p, *[tuple(np.round(at(m, u * glow, v))) for u, v in ((-7, 2), (-3, -2), (1, 1.6), (6, -2.4))])


HANDS = dict(
    down="""
        ..LLLLmmmmmmmmmdd..
        .LLLLmmmmmmmmmmddd.
        .LLLmmmmmmmmmmmmdd.
        .LLmmmmmmmmmmmmmdd.
        .LLmcmmmmcmmmcmmdd.
        .LmmcLmmmcLmmcLmdd.
        .LmmcLmmmcLmmcLmdd.
        .LmmcLmmmcLmmcLmdd.
        .LmmcLmmmcLmmcLmd..
        ..mdcLmmdcLmmcmd...
        ....cLmmd.Lmd......""",
    thumb="""
        .LLm
        LLmm
        Lmmm
        Lmmd
        Lmmd
        Lmmd
        .mmd
        .md.""",
    flat="""
        .........LLLLLLLLLL..
        ....LLLLLmmmmmmmmmmm.
        ...LLLmmmccccccccccc.
        ..LLLmmmmLLLLLLLLLLLm
        .LLLmmmmmmmmmmmmmmmmm
        .LLmmmmmmccccccccccc.
        LLLmmmmmmLLLLLLLLLLm.
        LLmmmmmmmmmmmmmmmmmm.
        LLmmmmmmmcccccccccc..
        LmmmmmmmmLLLLLLLLm...
        Lmmmmmmmddddddddd....
        .mmmmmddddd..........""",
    pinch="""
        ..LLm.............LLm..
        .LLmmd...........LLmmd.
        .Lmmmd...........Lmmmd.
        .Lmmmd...........Lmmmd.
        .LLmmd...........Lmmdd.
        ..Lmmmd.........LLmmd..
        ..LLmmmd.......LLmmmd..
        ...LmmmmLLLLLLLLmmmdd..
        ...LLmmmmmmmmmmmmmmd...
        ....LmmcLmmcLmmcmmdd...
        ....LmmcLmmcLmmcmmd....
        ....LLmcLmdcLmdcmdd....
        .....Lmmccmmccmmmmd.....
        .....LLmmmmmmmmmmdd....
        .....mmmmmmmmmmmmd.....""")


def hand(p, shape, x, y, flip=False):
    rows = HANDS[shape].split()
    q = Px(p.w, p.h).rows(x, y, rows, dict(L=LIGHT, m=STONE, d=SHADE, c=CREVICE), flip)
    return p.paste(q.outline(INK), 0, 0)


def fist(p, x, y, step=0):
    """Four fingers around a handle; step: how much lower the next finger is."""
    q = Px(p.w, p.h)
    for i in range(4):
        fx, fy, h = x + i * 4, y + round(i * step), 13 if i in (1, 2) else 12
        q.rect(fx, fy, 3, h, STONE); q.rect(fx, fy + 1, 4, h - 2, STONE)
        q.rect(fx, fy, 3, 1, LIGHT); q.rect(fx, fy + 1, 1, h - 4, LIGHT); q.rect(fx + 1, fy + 1, 1, 2, LIGHT); q.rect(fx, fy + h - 2, 3, 2, SHADE)
        if i < 3:
            q.rect(fx + 3, fy + 2, 1, h - 3, CREVICE)
        else:
            q.rect(fx + 2, fy + 2, 2, h - 4, SHADE)
    return p.paste(q.outline(INK), 0, 0)


FLINT = "#dbe6ee", "#a3b4c6", "#6b7d98"
WOOD = "#c99762", "#9a6a42", "#6b432c"


def axe(p, x, y, slope, side, length):
    """A whole tree with a boulder in it. x, y: where the handle goes through the stone; side: 1 the edge is below, -1 above."""
    u = np.array([1, slope]) / np.hypot(1, slope)
    v = np.array([-u[1], u[0]]) * side
    at = lambda *points: [tuple(np.array([x, y]) + u * a + v * b) for a, b in points]
    top, low = sorted((-3, 3), key=lambda b: (v * b)[1])
    stone = [(-11, -8), (-7, -11), (7, -11), (11, -8), (12, 2), (15, 11), (16, 15), (9, 19), (0, 20), (-9, 19), (-16, 15), (-15, 11), (-12, 2)]
    block(p, at(*stone), (FLINT[0], at((-16, 11), (16, 11), (16, 21), (-16, 21))), (FLINT[2], at((4, -12), (12, -12), (12, 2), (15, 11), (5, 11), (6, 0))), base=FLINT[1])
    block(p, at((-length, -3), (17, -3), (17, 3), (-length, 3)), (WOOD[0], at((-length, top), (17, top), (17, top * .3), (-length, top * .3))), (WOOD[2], at((-length, low), (17, low), (17, low * .5), (-length, low * .5))), base=WOOD[1])
    for a in (-7, 7):                                             # roots hold the stone
        q = Px(p.w, p.h)
        (x0, y0), (x1, y1) = at((a, -7), (-a, 7))
        q.line(x0, y0, x1, y1, WOOD[0], 2)
        p.paste(q.outline(INK), 0, 0)


def titan(pose):
    """stand, up, hit, oops, fix: only his arms and his expression change."""
    p, core = Px(*SIZE), body()
    if pose == "up":
        axe(p, 104, 22, -1 / 8, -1, 84)
        limb(p, (20, 74, 8), (11, 52, 8), (28, 36, 7), glow=1); limb(p, (103, 74, 8), (112, 50, 8), (90, 30, 7), glow=1)
        fist(p, 23, 25, -.5); fist(p, 76, 18, -.5)
    if pose == "stand":
        limb(p, (18, 78, 8), (13, 92, 8), (13, 104, 7), glow=.6); hand(p, "down", 3, 103); hand(p, "thumb", 20, 103, True)
        limb(p, (105, 78, 8), (110, 92, 8), (110, 104, 7), glow=.6); hand(p, "down", 102, 103); hand(p, "thumb", 100, 103)
    if pose == "fix":
        limb(p, (22, 80, 8), (14, 96, 8)); limb(p, (103, 74, 8), (113, 52, 8))
    p.paste(core, 0, 0)
    face(p, pose)
    if pose in ("hit", "oops"):
        limb(p, (100, 78, 8), (80, 84, 7))
        limb(p, (18, 78, 8), (20, 95, 8), (38, 84, 7) if pose == "hit" else (44, 77, 7), glow=1)
        axe(p, 104, 97, 1 / 3, 1, 74)
        fist(p, 61, 77, 4 / 3)
        if pose == "hit":
            fist(p, 38, 69, 4 / 3)
        else:
            hand(p, "flat", 44, 62)
        front = Px(*SIZE)                                         # the shoulders stay in front of the arms
        front.poly(CAP, INK); front.poly(CAP2, INK); front.rect(102, 54, 12, 12, INK); front.outline(INK)
        on = (front.a[..., 3] > 0) & (core.a[..., 3] > 0)
        on[:, 33:91] = False
        p.a[on] = core.a[on]
    if pose == "fix":
        limb(p, (12, 96, 8), (12, 70, 7), glow=1)
        hand(p, "pinch", 1, 51)
        p.paste(plaster().turned(1), 7, 32)
        limb(p, (113, 51, 8), (98, 36, 7), glow=1); hand(p, "flat", 75, 25, True)
    return p


def plaster():
    return art("""
        ..SSSSSSSSSSSSSSSSSSSS..
        .SFFFFFFfffffffffFFFFFF.
        SFFfFFfFfWWWWWWfFFfFFfFf
        SFFFFFFFfWWWWWWfFFFFFFFf
        SFfFFfFFfWWWWWWfFfFFfFFf
        SFFFFFFFfWWWWWWfFFFFFFFf
        SFFfFFfFfWWWWWWfFFfFFfFf
        SFFFFFFFfWWWWWWfFFFFFFFf
        .FFFFFFFffffffffFFFFFFf.
        ..ffffffffffffffffffff..""", S="#ffdcb8", W="#fff0da")


# ---------------------------------------------------------------- long before us
def path(p, *points):
    """Mask of a soft, thick line; a point is (x, y, half of the thickness there)."""
    yy, xx = np.mgrid[0:p.h, 0:p.w]
    on = np.zeros((p.h, p.w), bool)
    for a, b in zip(points, points[1:]):
        for t in np.linspace(0, 1, 30):
            x, y, r = (np.array(a) * (1 - t) + np.array(b) * t)
            on |= (xx - x) ** 2 + (yy - y) ** 2 <= r * r
    return on


def oval(p, x, y, rx, ry):
    yy, xx = np.mgrid[0:p.h, 0:p.w]
    return ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1


def moved(on, dx, dy):
    o = np.zeros_like(on)
    h, w = on.shape
    o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = on[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return o


def skin(p, on, light, base, dark, deep=2, line=INK):
    """Something round: light along its upper left edge, dark along the lower right one."""
    q = Px(p.w, p.h)
    q.fill(on, base)
    q.fill(on & ~moved(on, -1, -deep), dark)
    q.fill(on & ~moved(on, 1, deep), light)
    return p.paste(q.outline(line) if line else q, 0, 0)


def feet(p, legs, floor, colours, nail=None):
    """Legs from the hip (x, y, half thickness) to a foot at x, cut off flat at the floor."""
    for (x, y, r), foot, k in legs:
        on = path(p, (x, y, r), ((x + foot) / 2 - .6, (y + floor) / 2, r * .8), (foot, floor - 2, r * .8)) | path(p, (foot, floor - 1, r * .9), (foot + 1, floor - 1, r * .9))
        on[floor + 1:] = False
        skin(p, on, *colours)
        if nail:
            for i in range(k):
                p.dot(foot + r - i * 2, floor, nail)


def spots(p, c, *places):
    """Round spots: x, y and how big (2 or 3)."""
    for x, y, k in places:
        if k == 2:
            p.rect(x, y, 2, 2, c)
        else:
            p.rect(x + 1, y, 3, 3, c); p.rect(x, y + 1, 5, 1, c)


def longneck(f):
    """The neighbour who can look in at every window."""
    p = Px(62, 46)
    a, b, c, belly, under = "#a3e0d2", "#62b3b0", "#418695", "#f6ecc6", "#d8c994"
    near, far = ((37, 15), (32, 21)) if not f else ((32, 21), (37, 15))
    feet(p, [((34, 33, 3.4), far[0], 0), ((19, 33, 3.4), far[1], 0)], 44, (c, c, "#336b80"))
    head = Px(p.w, p.h).rows(45, 1, ["....LLLLLL.....", "..LLLLLLLLLL...", ".LLBBBBBBBBBL..", ".LBBBBWKBBBBBL.", ".LBBBBKKBBBBBBd", ".LBBBBKKBBBBcBd", ".LBPPBBBBBBBBBd", ".LBBBKBBBBBBBdd", ".BBBBBKKKKKKKK.", "..BBBBdyyyyyu..", "...BBB........."], dict(L=a, B=b, d=c, c=c, K=INK, W="#ffffff", P="#f4a08c", y=belly, u=under))
    on = oval(p, 25.5, 28, 14.8, 10.2) | path(p, (35.5, 27, 7.4), (43, 20, 4.8), (46.8, 13, 3.6), (49.4, 8, 3.2)) | path(p, (15, 26, 7.4), (8, 26.5, 4.2), (3, 23.5, 2.2), (1.8, 19, 1.4))
    legs = np.zeros_like(on)
    for x, foot in ((34, near[0]), (18, near[1])):
        legs |= path(p, (x, 31, 4.6), ((x + foot) / 2, 37, 3.6), (foot, 42, 3.2)) | path(p, (foot, 43, 3.3), (foot + 1, 43, 3.3))
    legs[45:] = False
    q = Px(p.w, p.h)
    skin(q, on, a, b, c, line=None)
    low = on & (oval(p, 27, 39, 13, 5.2) | path(p, (42, 28, 3.2), (47.6, 20, 2.4), (50.4, 13, 1.7), (51, 10, 1)))
    q.fill(low, belly); q.fill(low & ~moved(on, -1, -1), under)
    limbed(q, legs, a, b, c)
    p.paste(q.outline(INK), 0, 0)
    spots(p, c, (14, 21, 3), (22, 19, 3), (30, 20, 3), (11, 26, 2), (20, 25, 2), (27, 25, 2), (35, 25, 2), (42, 18, 2), (46, 12, 2), (6, 25, 2))
    p.paste(head.outline(INK), 0, 0)
    p.fill(path(p, (47.4, 13.6, 2.3), (49, 10, 1.9)) & ~low, b)      # the neck goes on without a seam
    for foot in near:
        p.dot(foot + 4, 44, belly); p.dot(foot + 2, 44, belly)
    return p


def limbed(p, on, light, base, dark):
    """A leg on this side of the body: a soft line instead of an outline where the two meet."""
    round_ = on | moved(on, 1, 0) | moved(on, -1, 0) | moved(on, 0, 1) | moved(on, 0, -1)
    p.fill(round_ & (p.a[..., 3] > 0), dark)
    return skin(p, on, light, base, dark, line=None)


def rex(f):
    """All mouth, no reach."""
    p = Px(38, 34)
    a, b, c, belly, under = "#ffb469", "#ea8640", "#b4552c", "#ffe9b8", "#e2bd80"
    near, far = (19, 10) if not f else (11, 18)

    def leg(hip, foot):
        on = path(p, (hip, 22, 5.2), ((hip + foot) / 2 - 1, 27, 3), (foot, 30, 2.4)) | path(p, (foot, 31, 1.9), (foot + 4, 31, 1.9))
        on[33:] = False
        return on

    def claws(foot):
        for i in (0, 2, 4):
            p.dot(foot + 1 + i, 32, belly)
    skin(p, leg(15, far), c, c, "#8a3d24"); claws(far)
    q = Px(p.w, p.h)
    on = path(p, (24, 12, 6), (17, 19, 8), (12, 20, 6.4), (6, 18.5, 3.8), (2.6, 15, 2), (1.6, 11, 1.2))
    skin(q, on, a, b, c, line=None)
    low = on & path(p, (28, 15, 3.4), (25, 20, 3.4), (20, 26, 3.4))
    q.fill(low, belly); q.fill(low & ~moved(on, -1, -1), under)
    for x, y in ((4, 14), (8, 15), (12, 13), (16, 11)):
        q.rows(x, y, ["ccc", ".cc", ".cc", "..c"], dict(c=c))
    q.a[~on] = 0
    limbed(q, leg(14, near), a, b, c)
    p.paste(q.outline(INK), 0, 0); claws(near)
    p.paste(art("""
        BB..
        .BBB
        ..Y.""", B=b, Y=belly), 24, 17)
    return p.paste(Px(p.w, p.h).rows(18, 1, """
        ....LLLLLLLL......
        ..LLLLLLLLLLLL....
        .LLBBBBBBBBBBBLL..
        .LBBBWWWWBBBBBBBL.
        LLBBBWWKKBBBBBcBBd
        LBBBBWWKKBBBBBBBBd
        LBBBBWWWWBBBBBBBBd
        LBBBPPBBBBBBBBBBBd
        LBBBPPKKKKKKKKKKKK
        LBBBBBKWmWmWmWmW..
        .BBBBBBKmmmRRRm...
        .BBBBBBBKKKKKKKd..
        ..BBBBBBBBBBBBd...
        ...ddBBddddddd....""".split(), dict(L=a, B=b, d=c, c=c, K=INK, W="#ffffff", P="#f0675a", m="#7a2438", R="#ff8f9c")).outline(INK), 0, 0)


def threehorn(f):
    """A salad fork on four legs."""
    p = Px(39, 24)
    a, b, c, belly = "#bcaef2", "#9483d6", "#6656a4", "#efe3f4"
    near, far = ((20, 6), (16, 11)) if not f else ((17, 9), (21, 5))

    def leg(hip, foot):
        on = path(p, (hip, 15, 3.2), (foot, 20, 2.4)) | path(p, (foot, 21, 2.4), (foot + 1, 21, 2.4))
        on[23:] = False
        return on
    for hip, foot in ((18, far[0]), (8, far[1])):
        skin(p, leg(hip, foot), c, c, "#4d3f86")
    q = Px(p.w, p.h)
    on = oval(p, 14.5, 11.5, 9.8, 6.6) | path(p, (8, 12, 5), (4, 14.4, 2.3), (1.4, 17.4, 1.1))
    skin(q, on, a, b, c, line=None)
    spots(q, c, (8, 7, 3), (15, 7, 2), (5, 12, 2), (12, 11, 2))
    for hip, foot in ((18, near[0]), (7, near[1])):
        limbed(q, leg(hip, foot), a, b, c)
    q.fill(path(p, (18, 13, 3), (18, 15, 2)) | path(p, (7, 13, 3), (7, 15, 2)), b)      # legs without knees
    p.paste(q.outline(INK), 0, 0)
    for foot in near:
        p.dot(foot + 2, 22, belly); p.dot(foot, 22, belly)
    return p.paste(Px(p.w, p.h).rows(18, 1, """
        ...YYY.........H....
        ..YOOOYY......HH....
        .YOOROOOY....HHh.H..
        YOOOOOOOOY..HHh.HH..
        YOROOOOLLLLHHh.HHh..
        YOOOOOLBBBBBhLHHh...
        YOOROLBBBBBBBBBh....
        YOOOLBBBBWKBBBBB.H..
        .YOOLBBBBKKBBBBBHH..
        .YOOLBBBBKKBBBBBBBB.
        ..YOdBBPPBBBBBBBBBSS
        ..YYdBBBBBKBBBBBBBSS
        ....ddBBBBBKKKKKKSSs
        .....ddBBBBBBBBBBSs.
        .......dddddddddds..""".split(), dict(L=a, B=b, d=c, Y="#ffe08a", O="#f0a04b", R="#c9603a", H="#fff6e0", h="#d9c9a4", K=INK, W="#ffffff", P="#f49ac0", S="#e9c890", s="#b9925c")).outline(INK), 0, 0)


def flyer(f):
    """Delivers nothing, complains about everything."""
    c = dict(b="#da5c7c", L="#f58ea2", d="#983a62", F="#ffdcae", q="#e9ab7a", u="#c07a4e", S="#ffc857", s="#d98f3a", P="#ffb0b8", W="#ffffff")
    p = art("""
        bb............................bb ................................
        bLb..........................bbb ................................
        bLFb........................bqqb ................................
        bLFFb......................bqqb. ....bbbb................bbb.....
        .bLFFbb..................bbqqqb. ..bbLLLLbbbb..........bbqqqbb...
        .bLFFFFbb..............bbqqqqb.. .bLLFFFFFFFFbb......bbqqqqqqqb..
        ..bLFFFFFbbb.........bbqqqqqqb.. .bLFFFFFFFFFFFbb..bbqqqqqqqqqqb.
        ..bLFFFFFFFFbbb...bbbqqqqqqqb... bLFFFFFFFFFFFFFbbbqqqqqqqqqqqqqb
        ...bLFFFFFFFFFFbbbqqqqqqqqqqb... bLFFFqFFFFFFFFFbbbqqqqqqqqquqqqb
        ....bFFFqFFFFFFFFqqqqqqquqqb.... bFFq..qFFFFFFFFFqqqqqqqqu...uqqb
        .....bFq.qFFFFFFFqqqqqqu.uqb.... bFq.....qFFFFFFFqqqqqqu......uqb
        ......b...qFFq....uqqqu...b..... bq........qFFq...uqqu.........ub
        ...........q.........u.......... b..........................,...b
        ................................ ................................
        ................................ ................................""", f, **c)
    return p.paste(art("""
        YYY................
        .YYYYbbbb..........
        ...yyLLbbbb........
        ....LbbWKbbSS......
        ....LbbKKbbSSSSS...
        ....bPPbbbSSSSSSS..
        ....bbbbbbdsssss...
        ...Lbbbbbbd........
        ...LbTTTbbd........
        ...LbTTTTbd........
        ...bbTTTTbd........
        ....bbTTtd.........
        ....dbbbdd.........
        ....d....d.........""", T="#ffe9b8", t="#e2bd80", **c), 10, 1)


def hatch(f):
    """Occupied."""
    return art("""
        ......WWW... ....WWWW.... ...WWWW.....
        ....WWWWWW.. ...WWWWWW... ..WWWBWWs...
        ...WWWBWWWs. ..WWWBWWWs.. ..WKWWKWs...
        ..WWWBBWWWs. ..WWBBWWWWs. .LLLGGLGGG..
        ..WWWWWWWWs. .WWWWWWWWWs. .LGGGWKGGGG.
        .WWWWWWWWWWs .WKWWWKWWWs. .LGGGKKGGKGg
        .WWBWWWWBWWs WKWKWKWKWKWs .LGPPGGGGGGg
        WWBBWWWBBWWs WWWWKWWWKWKs .LGGGKKKKKK.
        WWWWWWWWWWss WWBWWWWWWWss W.LGGGyyyy.s
        WWWWBWWWWWs. WWBBWWWBWWss WWKGGGGGKWWs
        .WWBBWWWWss. .WWWWWBBWss. WWWKKWKKWWss
        .WWWWWWsss.. ..WWWWWWss.. .WWWWWBBWss.
        ...sssss.... ....ssss.... ..WWWWWsss..""", f, W="#fff3dc", s="#dcc6a0", B="#e58a5a", G="#62b3b0", L="#a3e0d2", g="#418695", P="#f4a08c", y="#f6ecc6")


def fern():
    """Older than the idea of being decorative."""
    return art("""
        ......LLL.......
        .....LE.eL......
        .....E.LEe......
        .LLL.EL.....LLL.
        LEEEL.EELe.LEEEL
        Ee.eEL..LeLEe.eE
        E...eELLLeEe...E
        ..LLLLeELeLLLL..
        .LEEEeELLeeEEEL.
        LEe..eEELeEe..eE
        Ee...e.eLe.e...E
        e......eLe......
        ......nnnnn.....""", L="#a8dc6c", E="#5fb04c", e="#2f7a45")


FIRE = dict(r="#d8452e", o="#ff8a2a", y="#ffd25a", w="#fff6c9")


def volcano(f):
    """It has been clearing its throat for a million years."""
    p = Px(44, 34)
    cone = [(1, 32), (4, 29), (9, 24), (13, 17), (15, 13), (28, 13), (30, 17), (34, 24), (39, 29), (42, 32)]
    for x, y, r, k in ((23, 9, 3, 0), (28, 6, 4.4, 0), (35, 4, 3.6, 1)) if not f else ((22, 8, 3.6, 0), (29, 5, 4.6, 0), (37, 5, 3, 1)):
        q = Px(p.w, p.h)
        skin(q, oval(p, x, y, r * 1.15, r), "#e4dcec", "#bdb2cc", "#8d81a3", 2)
        p.paste(q, 0, 0)
    block(p, cone, ("#b08f86", [(1, 32), (9, 24), (15, 13), (20, 13), (16, 22), (10, 29), (7, 33), (0, 33)]), ("#57415a", [(27, 12), (30, 12), (35, 24), (43, 32), (43, 34), (30, 34), (33, 28), (28, 20)]), base="#836468")
    q = Px(p.w, p.h)                                              # what runs down
    q.rows(17, 14, """
        .rrrrrrrrr.
        rooyyyoooor
        .royyorroyr
        .royor.royr
        .royor.ror.
        rooyr..roor
        royor...roy
        royr....ror
        rooor....r.
        .royor.....
        ..royr.....
        ..royor....
        ...rooor...
        ...royor...
        ....ror....
        ....rr.....""".split(), FIRE)
    p.paste(q, 0, 0)
    p.paste(Px(p.w, p.h).rows(15, 11, [".rrrrrrrrrrrrr.", "roowyyyywyyyoor", ".rroooyyooorrr."], FIRE).outline(INK), 0, 0)
    for x, y, c in ((15, 7, "o"), (12, 4, "y"), (18, 3, "o"), (32, 10, "y")) if not f else ((13, 6, "o"), (16, 2, "y"), (19, 5, "o"), (34, 11, "o")):
        p.rect(x, y, 2, 2, FIRE[c])
    return p


def meteor(f):
    """The dinosaurs would like a word."""
    p = Px(24, 24)
    outer = [[(21, 11), (18, 6), (15, 5), (14, 2), (11, 4), (6, 1), (8, 5), (1, 1), (5, 8), (1, 7), (4, 12), (2, 15), (6, 16), (7, 19), (12, 21)],
             [(21, 11), (18, 7), (17, 3), (13, 4), (9, 1), (9, 5), (3, 2), (6, 6), (1, 4), (4, 10), (1, 11), (5, 14), (4, 18), (8, 18), (12, 21)]][f]
    middle = [[(19, 11), (15, 7), (10, 5), (12, 8), (5, 4), (8, 9), (4, 10), (7, 14), (12, 19)], [(19, 11), (16, 6), (12, 7), (8, 4), (9, 8), (4, 6), (7, 11), (5, 13), (12, 19)]][f]
    inner = [[(17, 11), (12, 9), (7, 7), (10, 11), (8, 13), (12, 17)], [(17, 11), (13, 8), (9, 7), (10, 10), (6, 9), (12, 17)]][f]
    p.poly(outer, FIRE["r"]); p.poly(middle, FIRE["o"]); p.poly(inner, FIRE["y"])
    p.outline(INK)
    skin(p, oval(p, 16.5, 16.5, 5.6, 5.6), "#c09a86", "#8e6c66", "#5b4354")
    for x, y, w, h in ((13, 14, 3, 2), (18, 17, 2, 2), (14, 19, 2, 1), (18, 13, 2, 1)):
        p.rect(x, y, w, h, "#5b4354"); p.rect(x, y + h, w, 1, "#c09a86")
    for i, (x, y) in enumerate(((21, 15), (21, 17), (20, 19), (18, 21), (16, 21), (21, 16), (19, 20), (17, 21))):
        p.dot(x, y, FIRE["y" if (i + f) % 2 else "o"])
    return p


def crater():
    """Still warm."""
    p = Px(32, 15)
    earth = oval(p, 15.5, 7.3, 14, 5.7)
    for x, y, w in ((4, 2, 2), (8, 1, 5), (18, 1, 6), (28, 4, 2), (27, 10, 2), (17, 13, 6), (8, 12, 4), (2, 10, 3)):      # what it threw out
        earth[y, x:x + w] = True
    skin(p, earth, "#d0a273", "#a87850", "#7a5040", 1, line=None)
    glow, pit = oval(p, 15.5, 7.1, 11.2, 4.2), oval(p, 15.5, 7.3, 10, 3.2)
    p.fill(glow, FIRE["o"]); p.fill(glow & ~moved(glow, 0, 1), FIRE["y"]); p.fill(pit, "#8a3a38"); p.fill(pit & oval(p, 15.5, 9.4, 9.8, 3.4), "#4a2438")
    for x in (8, 12, 19, 23):
        p.rect(x, 5, 1, 2, "#b5503c")
    p.outline(INK)
    return p.paste(art("""
        .LLm..
        LmmmmD
        mmDmmD
        .mmDD.""", L="#c09a86", m="#8e6c66", D="#5b4354"), 12, 4)


def mammoth(f):
    """He only came to ask whether anybody has a comb."""
    p = Px(48, 36)
    a, b, c, d, ivory, bone = "#d39a5e", "#a4693f", "#764633", "#4f312e", "#fff1d2", "#d9be8e"
    near, far = ((28, 8), (22, 14)) if not f else ((23, 13), (28, 7))

    def leg(hip, foot, colours):
        on = path(p, (hip, 24, 4), (foot, 31, 3.5)) | path(p, (foot, 33, 3.5), (foot + 1, 33, 3.5))
        on[35:] = False
        skin(p, on, *colours)
        for i in (0, 2, 4):
            p.dot(foot + i, 34, ivory if colours[1] == b else bone)

    def tusk(light, dark, *points):
        skin(p, path(p, *points), light, light, dark, 1)
    for hip, foot in ((25, far[0]), (11, far[1])):
        leg(hip, foot, (c, c, d))
    for hip, foot in ((26, near[0]), (10, near[1])):
        leg(hip, foot, (a, b, c))
    tusk(bone, "#b3905f", (37, 18, 1.4), (41, 22.4, 1.5), (45, 20.4, 1.3), (45.6, 15, .8))
    skin(p, path(p, (33.6, 14, 3.8), (36.8, 19.4, 3.2), (37.6, 25, 2.5), *(((39, 30, 2.1), (42, 30.4, 1.6)) if not f else ((37.4, 30, 2.1), (39.6, 32, 1.6)))), a, b, c)
    for y in (22, 27):
        p.rect(36, y, 3, 1, c)
    q = Px(p.w, p.h)
    on = oval(p, 14.4, 16, 12.4, 9) | oval(p, 20.5, 14.4, 9.6, 10.4) | oval(p, 31, 12, 7.4, 9) | oval(p, 30.6, 6, 5.4, 4.9) | path(p, (3, 13, 1.6), (1.8, 16, 1.2), (1.8, 21, .9))
    for i, x in enumerate(range(4, 31, 3)):                       # the coat hangs down in tufts
        on |= path(p, (x, 19, 2.4), (x - .6, 25.4 + (1, -1, 0)[i % 3] - (3 if x < 5 else 4 if x > 27 else 0), 1))
    skin(q, on, a, b, c, line=None)
    for x, y in ((6, 13), (10, 16), (14, 11), (17, 18), (20, 12), (22, 19), (7, 19), (13, 21), (17, 7), (9, 10)):
        q.rect(x, y, 1, 2, c); q.rect(x - 1, y + 2, 1, 2, c)
    q.rows(25, 1, """
        ...ebbccc...
        ..ebbccccccc
        .cbccccccccc
        .ccdccccdccc
        cccdcccdcccc
        cc.cd.cd.cc.
        .c..c..c..c.""".split(), dict(b=b, c=c, d=d, e=a))
    q.rows(24, 11, [".ccc.", "ccccd", "ccccd", "ccccd", ".cccd", "..dd."], dict(c=c, d=d))
    q.a[~on] = 0
    p.paste(q.outline(INK), 0, 0)
    p.fill(path(p, (33.4, 14, 2.6), (35.2, 17, 2.4)), b)           # head and trunk are one
    p.rect(33, 10, 2, 3, INK); p.dot(33, 10, "#ffffff"); p.rect(31, 14, 2, 1, "#e08a6a")
    tusk(ivory, bone, (33.6, 20, 1.5), (36, 25, 1.7), (40.6, 26, 1.6), (43, 22.4, 1.3), (42.4, 17.6, .8))
    return p


def sabre(f):
    """Two very good reasons to be polite."""
    p = Px(32, 18)
    a, b, c, belly = "#ffcf86", "#eba657", "#b06c35", "#fff0d0"
    near, far = ((17, 3), (12, 8)) if not f else ((13, 7), (18, 3))

    def leg(hip, foot):
        on = path(p, (hip, 10, 2.8), (foot, 14, 1.8)) | path(p, (foot, 15, 1.8), (foot + 1, 15, 1.8))
        on[17:] = False
        return on
    for hip, foot in ((15, far[0]), (5, far[1])):
        skin(p, leg(hip, foot), c, c, "#8a4f2a")
    q = Px(p.w, p.h)
    on = oval(p, 10.5, 8.4, 9, 4.6) | oval(p, 16, 8, 5, 5.4) | path(p, (2.4, 6, 1.5), (1.4, 4, 1.1))
    skin(q, on, a, b, c, line=None)
    for x, y in ((5, 4), (8, 3), (11, 3), (14, 3)):
        q.rows(x, y, ["cc", ".c", ".c"], dict(c=c))
    q.a[~on] = 0
    for hip, foot in ((16, near[0]), (5, near[1])):
        limbed(q, leg(hip, foot), a, b, c)
    p.paste(q.outline(INK), 0, 0)
    return p.paste(Px(p.w, p.h).rows(17, 1, """
        .bb.......bb.
        abPb.....bPbc
        abbbbbbbbbbbc
        abbbcbcbcbbbc
        abbbbbbbbbbbc
        abWKbbbbWKbbc
        abKKbbbbKKbbc
        abbyybnnyybbc
        .byyyyKyyyyc.
        .cyWKKyKKWyc.
        ..yWyyyyyWy..
        ...W.ccc.W...
        ...W.....W...
        ...w.....w...""".split(), dict(a=a, b=b, c=c, y=belly, P="#f49a8c", n="#8a3f3f", K=INK, W="#ffffff", w="#d9e0ef")).outline(INK), 0, 0)


def caveman(f):
    """Rajmi, a few years earlier. No signal here either."""
    return art("""
        ....hhhhh...... ....hhhhh......
        ...hHHhhhh..... .FFFHhhhhh.....
        ..hHhhhhhh.nNn. FFFhhhhhhh.nNn.
        ..hhFFFhFh.nTNn FF.hFFFhFh.nTNn
        ..hFFFFFFh.nnNn FF.FFFFFFh.nnNn
        ...FkFFkF..nTNn FF.FkFFkF..nTNn
        ...FFFFFF..nnNn .FF.FFFFF..nnNn
        ....FffF...nTN. .FFF.FFf...nTN.
        ...OFFFOO...nN. ..FOFFFOO...nN.
        ..FOoOFFOF..nN. ...OoOFFOF..nN.
        .FF.OoOOOFF.nN. ...OOoOOOFF.nN.
        .FF.OOOoO.FFFF. ...OOOOoO.FFFF.
        ..F.OoOOO..FFN. ...OoOOOO..FFN.
        ...OOOOOoO..nN. ...OOOOOoO..nN.
        ...o.OO.oO..... ...o.OO.oO.....
        ...FF..FF...... ...FF..FF......
        ...FFF.FFF..... ...FFF.FFF.....""", f, h="#5a3825", H="#7a4e33", O="#e8ad5c", o="#8a5230", T="#c28d52", n="#a9743f", N="#6b432c", k=INK)


# ---------------------------------------------------------------- when in Rome
def legion(f):
    """They have been marching in step for two thousand years. Somebody forgot to say halt."""
    c = dict(R="#d8413c", r="#9c2b3c", Y="#ffd25a", y="#d99a34", M="#dfe5f0", m="#9aa6c0", n="#8a5a3a", k="#5a3825")
    p = Px(42, 20)
    for x in (7, 15, 23, 31):
        q = Px(p.w, p.h)
        q.rect(x, 3, 1, 9, "#c28d52"); q.rect(x, 1, 1, 2, "#eef1fa")
        p.paste(q.outline(INK), 0, 0)
    for i, x in enumerate((25, 17, 9, 1)):
        p.paste(art("""
            .RRRR.. .RRRR..
            RRMMMR. RRMMMR.
            R.MMMMm R.MMMMm
            .mYYYYY .mYYYYY
            .mMFKFK .mMFKFK
            ..MFFFF ..MFFFF
            YRRRRYr YRRRRYr
            RRRRRRr RRRRRRr
            RRYYRRr RRYYRRr
            RRYyRRr RRYyRRr
            RRRRRRr RRRRRRr
            YRRRRYr YRRRRYr
            .FF.FF. ..FFF..
            .nn.nn. ..nnn..""", (f + i) % 2, **c), x - 1, 4)
    return p.paste(art("""
        ....YyY. ....YyY.
        ...Y...Y ...Y...Y
        ...y...y ...y...y
        ...Y...Y ...Y...Y
        ....YyY. ....YyY.
        ..nnnY.. ..nnnY..
        .nnnnnY. .nnnnnY.
        .nFKFKY. .nFKFKY.
        .nFFFFY. .nFFFFY.
        ..WWWWFF ..WWWWFF
        .RWWWWFF .RWWWWFF
        .RRWWWY. .RRWWWY.
        .RRnnnY. .RRnnnY.
        .RRWWWY. .RRWWWY.
        .RrWWWY. .RrWWWY.
        ...WWWY. ...WWWY.
        ..FF.FY. ...FFFY.
        ..nn.nn. ...nnn..""", f, **c), 32, 0)


def chariot(f):
    """One horse power."""
    c = dict(R="#d8413c", r="#9c2b3c", Y="#ffd25a", y="#c98a3a", W="#ffffff", w="#ccd6ea", n="#8a5a3a", N="#5a3825", m="#8a5a3a", k="#3a2c44")
    p = Px(36, 19)
    p.rect(11, 11, 12, 3, INK); p.rect(11, 12, 12, 1, c["n"])
    p.paste(art("""
        ..........mW..... .................
        .........mmWWW... ..........mW.....
        ........mmWWKWW.. .........mmWWW...
        .......mmWWWWWWW. ........mmWWKWW..
        .......mWWWWwwWWn .......mmWWWWWWW.
        m.....mWWWWw..ww. .......mWWWWwwWWn
        mm.WWWRWWWWw..... mm....mWWWWw..ww.
        .mWWWWRWWWWWw.... .mWWWWRWWWWw.....
        .mWWWWRWWWWWw.... .mWWWWRWWWWWw....
        ..WWWwRwwWWWw.... ..WWWWRWWWWWw....
        .WWW......WWWW... ..wWWWRwwWWw.....
        WWw.........wWW.. ...wWWwwwWW......
        N.............N.. .....NN.NN.......""", f, **c), 17, 4)
    p.paste(art("""
        ....nnnn...... ....nnnn......
        ...nnnnnn..... ...nnnnnn.....
        ...nFKFKn..... ...nFKFKn.....
        ...nFFFFn..... ...nFFFFn.....
        RR..FFFf...... ....FFFf......
        RRRWWWWW...... .RRWWWWW......
        .RRWWWWWFFF... RRRWWWWWFFF...
        ..RWWWWW...... RRRWWWWW......
        ..YYYYYYYYYYYY ..YYYYYYYYYYYY
        ...RRRRRRRRRY. ...RRRRRRRRRY.
        ...rRRYRRYRRR. ...rRRYRRYRRR.
        ....rRRRRRRR.. ....rRRRRRRR..""", f, **c), 0, 0)
    p.paste(art("""
        ..yyy.. ..yyy..
        .YkYkY. .ykkky.
        ykkYkky yYkkkYy
        yYYYYYy ykkYkky
        ykkYkky yYkkkYy
        .YkYkY. .ykkky.
        ..yyy.. ..yyy..""", f, **c), 4, 10)
    p.line(12, 7, 24, 8 + f, INK)
    return p


def consul():
    """He has a speech ready. It is long."""
    return art("""
        ...........FF
        ...nnnnn...FF
        ..EnnnnnE..FF
        .EeLnnnLeE.WF
        ..nFFFFFFn.WW
        ..nFkFFkFn.WW
        ...FFFFFF.WWW
        ...FFffFF.WWw
        ..WWRFFRWWWw.
        .WWWWRRWWWw..
        .WWwWWRRWWw..
        .FWWwWWRRWw..
        .FFWWwWWRRw..
        ..WWWWwWWRR..
        ..WWWWWwWWR..
        ..WwWWwWWWw..
        ...FF..FF....
        ...nn..nn....""", n="#7a5238", R="#b8324a", E="#4fa64a", e="#2f7a45", L="#9bd45e", k=INK, w="#cfdaec")


def sprites():
    o = {f"titan{'' if pose == 'stand' else pose}": titan(pose) for pose in ("stand", "up", "hit", "oops", "fix")}
    o.update(plaster=plaster(), fern=fern(), crater=crater(), consul=consul())
    for draw, frames in ((longneck, 2), (rex, 2), (threehorn, 2), (flyer, 2), (hatch, 3), (volcano, 2), (meteor, 2), (mammoth, 2), (sabre, 2), (caveman, 2), (legion, 2), (chariot, 2)):
        o.update({f"{draw.__name__}{f}": draw(f) for f in range(frames)})
    return o
