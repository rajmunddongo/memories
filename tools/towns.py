"""The sights on the map of Hungary, each on its own piece of ground."""
from pixelkit import Px

INK = "#23204a"
CREAM, WHITE, STONE = ("#fff3d6", "#dfc79a"), ("#fffaf0", "#dcd3cb"), ("#e6dcc4", "#b9aa8c", "#f4ecd8")      # walls: plain, shaded, and the lit edge
BROWN, RED = ("#b5604f", "#8c443c", "#632f35"), ("#e87a55", "#cc5238", "#983529")                                # roofs: lit, plain, shaded
COPPER, SLATE = ("#8fdcc0", "#56b59a", "#378a7c"), ("#7f95b5", "#566a8c", "#3d4c6c")
WATER, GLINT, LAWN, DEEP, FRESH = "#3d8bd4", "#74d3e0", "#4fa64a", "#2f7a45", "#9bd45e"
GOLD, DOOR, PATH, SNOWY = "#ffd25a", "#7a4a34", "#e3d2ae", "#ffffff"
GRASS, PAVING = (FRESH, LAWN, DEEP), ("#e8ddd0", "#c4b6ac", "#a99a92")


def wall(p, x, y, w, h, tones, k=1):
    """A wall, k columns of it in the shade; a third tone lights its left edge."""
    p.rect(x, y, w, h, tones[0]); p.rect(x + w - k, y, k, h, tones[1])
    if len(tones) > 2:
        p.rect(x, y, 1, h, tones[2])


def cap(p, x, y, widths, tones):
    """Rows of these widths around column x, from the top down: domes, spires, pointed roofs."""
    lit, plain, shade = tones
    for j, w in enumerate(widths):
        a = x - w // 2
        p.rect(a, y + j, w, 1, plain); p.rect(a, y + j, (w + 1) // 5, 1, lit)
        if w > 2:
            p.rect(a + w - (w + 1) // 3, y + j, (w + 1) // 3, 1, shade)


def panes(p, xs, ys, w, h, c):
    """The same window, or stripe, many times."""
    for y in ys:
        for x in xs:
            p.rect(x, y, w, h, c)


def arch(p, x, y, w, h, c):
    """A door or a window with a round top."""
    p.rect(x + 1, y, w - 2, 1, c); p.rect(x, y + 1, w, h - 1, c)


def clock(p, x, y, rim=None):
    """A round white face, x and y are its middle; with a rim it is two pixels larger and has hands."""
    if rim:
        p.rect(x - 1, y - 2, 3, 5, rim); p.rect(x - 2, y - 1, 5, 3, rim); p.rect(x - 1, y - 1, 3, 3, SNOWY); p.dot(x, y - 1, INK); p.dot(x + 1, y, INK)
    else:
        p.rect(x - 1, y - 1, 3, 3, "#c3cce0"); p.rect(x, y - 1, 1, 3, SNOWY); p.rect(x - 1, y, 3, 1, SNOWY)
    p.dot(x, y, INK)


def pennant(p, x, h, c):
    """A pole from the top edge down, the cloth blows to the right."""
    p.rect(x, 1, 1, h, "#6b4a3a"); p.rect(x + 1, 1, 3, 1, c); p.rect(x + 1, 2, 2, 1, c)


def ground(p, y, tones):
    """Lawn or paving from row y down: a light edge, a few darker spots."""
    p.rect(1, y, p.w - 2, p.h - 1 - y, tones[1]); p.rect(1, y, p.w - 2, 1, tones[0]); panes(p, range(4, p.w - 5, 9), (p.h - 2,), 3, 1, tones[2])


def parliament():
    """the Parliament, seen from the Danube"""
    p = Px(45, 31)
    dark, tip = "#5a5478", "#b3a9bd"
    wall(p, 1, 17, 43, 9, WHITE); p.rect(2, 14, 41, 3, BROWN[1]); p.rect(2, 16, 41, 1, BROWN[2])
    for x in (3, 35):                                     # the two chambers, a steep roof between white turrets
        wall(p, x, 12, 7, 14, WHITE); cap(p, x + 3, 8, [3, 5, 5, 5], BROWN); panes(p, (x + 1, x + 3, x + 5), (13,), 1, 2, dark)
        for i in (x, x + 6):
            p.rect(i, 6, 1, 3, BROWN[1]); p.rect(i, 9, 1, 8, WHITE[i > x])
    wall(p, 14, 16, 17, 10, WHITE); wall(p, 16, 13, 13, 4, WHITE, 2); p.rect(16, 13, 13, 1, SNOWY); panes(p, range(18, 27, 2), (14,), 1, 2, dark)
    p.rows(17, 4, ["....lcd....", "...llcrd...", "..lrrcrdd..", ".lrcrcrcdd.", ".lrcrcrcdd.", "lrcrrcrrcdd", "lrcrrcrrcdd", "lrcrrcrrcdd", "lrcrrcrrcdd"], dict(l=BROWN[0], r=BROWN[1], d=BROWN[2], c="#ffeed6"))
    p.rect(22, 1, 1, 3, GOLD)
    for x in (12, 32):                                    # two white needles
        p.rect(x, 4, 1, 5, SNOWY); wall(p, x - 1, 9, 3, 17, WHITE); panes(p, (x,), (10, 14), 1, 2, dark)
    for x in (1, 16, 28, 43):
        p.rect(x, 12, 1, 5, WHITE[x > 28])
    p.rect(1, 21, 43, 1, WHITE[1])
    for x in (*range(2, 13, 2), *range(16, 29, 2), *range(32, 43, 2)):      # pointed windows, the tall ones in the middle
        p.rect(x, 18, 1, 2, dark); p.dot(x, 22, tip); p.rect(x, 23, 1, 2, dark)
        if 14 < x < 30:
            p.dot(x, 17, tip); p.dot(x, 20, dark)
    p.rect(1, 26, 43, 1, "#ece0cc"); p.rect(1, 27, 43, 1, "#c4b39b"); p.rect(1, 28, 43, 2, WATER)
    for x, y, w in ((4, 28, 6), (17, 29, 8), (31, 28, 7)):
        p.rect(x, y, w, 1, GLINT)
    return p.outline(INK)


def tihany():
    """the abbey high above Lake Balaton"""
    p = Px(28, 27)
    wood = "#8a5a3a"
    p.poly([(1, 23), (2, 20), (4, 15), (5, 14), (23, 14), (24, 16), (25, 20), (26, 23)], LAWN); p.poly([(1, 23), (2, 20), (4, 15), (8, 15), (7, 19), (5, 23)], FRESH); p.poly([(21, 14), (23, 14), (25, 20), (26, 23), (18, 23), (20, 19)], DEEP)
    for x, y in ((9, 17), (3, 20), (14, 20), (8, 22)):    # trees on the slope
        p.rect(x, y, 3, 2, DEEP); p.rect(x, y - 1, 2, 1, FRESH if x > 8 else LAWN)
    wall(p, 4, 15, 20, 1, STONE, 5)
    wall(p, 17, 10, 7, 5, CREAM); p.poly([(16, 10), (18, 7), (22, 7), (24, 10)], RED[1]); p.rect(18, 7, 5, 1, RED[0]); panes(p, (18, 20, 22), (12,), 1, 2, wood)
    p.rect(9, 9, 3, 6, CREAM[0]); p.dot(10, 8, CREAM[0]); p.dot(10, 9, wood)
    for x in (6, 14):
        wall(p, x - 2, 8, 5, 7, CREAM); cap(p, x, 2, [1, 3, 5, 5, 3, 5], BROWN); p.dot(x, 1, GOLD); panes(p, (x,), (9, 12), 1, 2, wood)
    p.rect(4, 11, 13, 1, CREAM[1]); p.rect(10, 12, 1, 3, "#5a3a30")
    p.rect(1, 24, 26, 2, "#3dbccf"); p.rect(4, 24, 6, 1, "#a5ecec"); p.rect(16, 25, 7, 1, "#a5ecec")
    return p.outline(INK)


def eger():
    """the castle wall and the minaret"""
    p = Px(32, 29)
    ochre, sand, dark = ("#f0c27a", "#c98f4c"), ("#f7e2ae", "#e3c386", "#b48a56"), "#4a2f34"
    ground(p, 26, GRASS)
    wall(p, 4, 12, 10, 5, ochre); p.poly([(3, 12), (5, 8), (12, 8), (14, 12)], RED[1]); p.rect(5, 8, 8, 1, RED[0]); panes(p, (5, 7, 9, 11), (14,), 1, 2, "#7a5040"); panes(p, (7, 11), (7,), 1, 1, ochre[1])
    wall(p, 15, 11, 5, 7, ("#d98f66", "#a9604a"), 2); cap(p, 17, 6, [1, 3, 5, 7, 7], BROWN); p.rect(17, 13, 1, 2, dark)      # the round tower on the bastion
    wall(p, 1, 17, 20, 9, STONE, 3); p.rect(1, 17, 20, 1, STONE[2])
    for x, y in ((3, 19), (14, 19), (4, 23), (14, 23), (16, 21)):
        p.rect(x, y, 2, 1, STONE[1])
    arch(p, 7, 19, 6, 7, STONE[2]); arch(p, 8, 20, 4, 6, dark); p.rect(8, 26, 4, 2, PATH)
    cap(p, 26, 2, [1, 1, 3, 3], ("#b8a28e", "#8a7466", "#63504c")); p.dot(26, 1, GOLD)
    for x, y, w, h in ((25, 6, 3, 15), (24, 10, 5, 1), (24, 21, 5, 5)):
        p.rect(x, y, w, h, sand[1]); p.rect(x, y, 1, h, sand[0]); p.rect(x + w - w // 2, y, w // 2, h, sand[2])
    p.rect(24, 11, 5, 1, sand[2]); p.rect(26, 8, 1, 2, dark); panes(p, (26,), (14, 18), 1, 1, "#8a6a48")
    return p.outline(INK)


def debrecen():
    """the Great Reformed Church"""
    p = Px(31, 29)
    ochre, light, dark, lead = ("#f6c652", "#cf9733", "#ffdf85"), "#fff6dc", "#5a4a4a", ("#7f9a8c", "#56706a", "#3a4f50")
    ground(p, 25, PAVING)
    p.rect(8, 11, 15, 4, ochre[0]); p.rect(8, 11, 15, 1, ochre[2]); panes(p, (10, 20), (10,), 1, 1, light)
    for x in (5, 25):
        wall(p, x - 3, 8, 7, 8, ochre, 2); p.rect(x - 4, 7, 9, 1, ochre[2]); cap(p, x, 2, [1, 5, 7, 7, 7], lead); p.dot(x, 1, GOLD)
        p.rows(x - 1, 4, [".a.", "aba", ".a."], dict(a=GOLD, b=light)); p.rect(x, 10, 1, 3, dark); p.dot(x, 9, light)      # a golden clock
    p.rect(1, 15, 29, 10, ochre[0]); p.rect(1, 15, 29, 1, ochre[2])
    p.poly([(7, 15), (15, 9), (23, 15)], light); p.poly([(10, 14), (15, 11), (20, 14)], ochre[0]); p.dot(15, 13, SNOWY)
    panes(p, range(1, 30, 4), (16,), 1, 9, light); panes(p, range(3, 29, 4), (17, 22), 1, 3, dark); p.rect(14, 21, 3, 4, DOOR); p.rect(15, 22, 1, 3, "#5a3a30")
    return p.outline(INK)


def szeged():
    """the Votive Church"""
    p = Px(25, 37)
    brick, light, dark = ("#ad4e3a", "#77322f", "#cb6a4d"), "#fff0dc", "#4a2a33"
    ground(p, 34, PAVING)
    cap(p, 12, 11, [1, 3, 5, 7, 9, 11, 11, 11, 11], ("#f28a5c", "#dd6a43", "#ab4634"))
    p.rect(6, 20, 13, 4, brick[1]); p.rect(6, 24, 13, 10, brick[0])
    p.poly([(5, 24), (12, 17), (19, 24)], light); p.poly([(7, 24), (12, 19), (17, 24)], brick[0])
    p.rect(11, 21, 3, 5, light); p.rect(10, 22, 5, 3, light); p.rect(11, 22, 3, 3, dark); p.dot(12, 23, "#8fb4d8")      # the rose window
    p.rect(6, 27, 13, 1, light); panes(p, range(7, 18, 2), (28,), 1, 2, light)
    p.rect(10, 30, 5, 4, light); p.rect(11, 31, 3, 3, dark); panes(p, (7, 16), (31,), 2, 3, dark)
    for x in (3, 21):
        wall(p, x - 2, 11, 5, 23, brick); cap(p, x, 4, [1, 1, 3, 3, 3, 5, 5], ("#cf6d4c", "#9f4636", "#6d2d2e")); p.rect(x, 1, 1, 3, GOLD); p.rect(x - 1, 2, 3, 1, GOLD)
        panes(p, (x - 2,), (11, 14), 5, 1, light); panes(p, (x - 1, x + 1), (12,), 1, 2, dark); clock(p, x, 17)
        panes(p, (x - 1, x + 1), (20, 25), 1, 4, light); panes(p, (x,), (21, 26), 1, 2, dark); p.dot(x, 31, light)
    return p.outline(INK)


def pecs():
    """the mosque of Pasha Qasim: a cross stands on the crescent now"""
    p = Px(27, 27)
    stone, brick, glass, dark, edge = ("#ecdcb8", "#c4a77c", "#f8edd0"), "#c0634a", "#5f6c9c", "#4a3448", "#fff6de"
    ground(p, 23, PAVING); p.rect(1, 24, 25, 1, "#d8ccc2")
    cap(p, 13, 6, [7, 11, 13, 15, 17, 17, 17], COPPER); p.rows(11, 1, ["..Y..", ".YYY.", "..Y..", "Y.Y.Y", ".YYY."], dict(Y=GOLD))
    wall(p, 4, 13, 19, 3, stone, 5); p.rect(4, 13, 5, 3, stone[2]); p.rect(4, 13, 19, 1, edge); panes(p, (6, 13, 20), (14,), 1, 2, dark)      # eight sides, three of them seen
    wall(p, 1, 16, 25, 7, stone, 2); p.rect(1, 16, 25, 1, edge); panes(p, (1,), (18, 21), 25, 1, "#dc9a70")
    for x in (3, 11, 19):
        arch(p, x, 17, 5, 6, brick); arch(p, x + 1, 18, 3, 4, glass)
    arch(p, 12, 18, 3, 5, dark)
    return p.outline(INK)


def gyor():
    """the City Hall"""
    p = Px(31, 29)
    glass, green = "#5b6a90", ("#78ad9c", "#457d70", "#2f5d58")
    ground(p, 26, PAVING)
    wall(p, 13, 8, 5, 8, WHITE); p.rect(12, 7, 7, 1, SNOWY); cap(p, 15, 2, [1, 3, 5, 3, 5], green); p.dot(15, 1, GOLD); clock(p, 15, 10, "#d9a441")
    p.poly([(8, 17), (11, 14), (19, 14), (22, 17)], BROWN[1]); p.rect(11, 14, 9, 1, BROWN[0])
    for x in (1, 24):
        p.rect(x, 14, 6, 3, BROWN[1]); p.rect(x, 14, 6, 1, BROWN[0])
    wall(p, 1, 17, 29, 9, WHITE); p.rect(1, 17, 29, 1, SNOWY); p.rect(1, 21, 29, 1, WHITE[1]); p.poly([(13, 17), (15, 15), (17, 17)], WHITE[0])
    panes(p, (2, 4, 6, 24, 26, 28), (18, 23), 1, 2, glass); panes(p, (10, 12, 18, 20), (23,), 1, 3, glass); arch(p, 14, 22, 3, 4, DOOR)
    for x in (10, 14, 18):                                # three great windows over the entrance
        arch(p, x, 17, 3, 4, glass); p.rect(x, 18, 1, 2, "#a9bcd8")
    for x in (8, 22):
        wall(p, x - 1, 12, 3, 14, WHITE); cap(p, x, 8, [1, 1, 3, 3], green); p.dot(x, 7, GOLD); panes(p, (x,), (13, 18, 23), 1, 2, glass)
    return p.outline(INK)


def sopron():
    """the Firewatch Tower"""
    p = Px(17, 37)
    dark, gate = "#5a5670", "#4a3034"
    ground(p, 34, PAVING)
    p.dot(8, 1, GOLD); cap(p, 8, 2, [1, 3, 5, 3], COPPER); p.rect(7, 6, 3, 2, COPPER[0]); p.rect(8, 6, 1, 2, dark)      # a small onion on a lantern
    cap(p, 8, 8, [5, 7, 9, 9], COPPER); p.rect(4, 11, 9, 1, COPPER[2])
    wall(p, 5, 12, 7, 7, WHITE); clock(p, 8, 15, "#d9a441")
    p.rect(3, 19, 11, 1, COPPER[1]); p.rect(3, 19, 3, 1, COPPER[0]); wall(p, 3, 20, 11, 5, WHITE, 2); p.rect(3, 23, 11, 1, SNOWY); p.rect(4, 24, 9, 1, WHITE[1])
    panes(p, (5, 8, 11), (20,), 1, 1, dark); panes(p, (4, 11), (21,), 2, 2, dark); p.rect(7, 21, 3, 2, dark)            # the round balcony
    wall(p, 4, 25, 9, 4, STONE, 3); p.dot(8, 26, dark); wall(p, 2, 29, 13, 5, STONE, 3); p.rect(2, 29, 13, 1, STONE[2])
    p.rect(6, 30, 5, 4, STONE[2]); arch(p, 7, 30, 3, 4, gate)
    return p.outline(INK)


def esztergom():
    """the Basilica on its hill"""
    p = Px(35, 31)
    pale, dark, copper = ("#f7f0dd", "#cfc3aa"), "#5c607c", ("#8fe0d8", "#4fb0b0", "#33808c")
    p.poly([(1, 29), (3, 26), (31, 26), (33, 29)], LAWN); p.rect(3, 26, 29, 1, FRESH); p.rect(1, 28, 33, 2, DEEP); p.rect(15, 27, 5, 3, PATH)
    p.rect(17, 1, 1, 3, GOLD); p.rect(16, 2, 3, 1, GOLD); cap(p, 17, 4, [5, 9, 11, 13, 15, 15, 15], copper)
    wall(p, 9, 11, 17, 6, pale, 4); p.rect(9, 11, 17, 1, SNOWY); panes(p, range(11, 24, 2), (12,), 1, 4, dark)      # the ring of columns
    p.rect(7, 17, 21, 9, pale[1]); panes(p, (7, 26), (22,), 2, 4, dark)
    for x in (4, 30):
        wall(p, x - 2, 14, 5, 12, pale); cap(p, x, 11, [3, 5, 5], copper); p.dot(x, 10, GOLD); panes(p, (x,), (16, 21), 1, 3, dark)
    cap(p, 17, 16, [1, 5, 9, 13, 17], [SNOWY] * 3); cap(p, 17, 17, [1, 5, 9], ["#ebe0c6"] * 3)
    p.rect(9, 21, 17, 5, dark); panes(p, range(9, 26, 2), (21,), 1, 5, "#fff8e8"); p.rect(8, 26, 19, 1, SNOWY)
    return p.outline(INK)


def diosgyor():
    """the castle with four towers"""
    p = Px(29, 27)
    stone, back, dark, gate = ("#e6d9bb", "#b5a27e", "#f7efd8"), ("#cdbd9a", "#9c8a69", "#ded0b0"), "#4a4458", "#4a2f34"
    ground(p, 24, GRASS)
    for x in (8, 16):                                     # the two towers behind
        wall(p, x, 6, 5, 9, back, 2); panes(p, (x, x + 2, x + 4), (5,), 1, 1, back[0]); p.rect(x, 8, 5, 1, back[1]); p.rect(x + 2, 9, 1, 2, dark); pennant(p, x + 2, 5, "#e2483d")
    p.poly([(8, 14), (10, 11), (18, 11), (20, 14)], BROWN[1]); p.rect(10, 11, 9, 1, BROWN[0]); p.rect(8, 14, 13, 1, BROWN[2])
    p.rect(8, 15, 13, 9, stone[0]); p.rect(8, 15, 13, 1, stone[2]); panes(p, (9, 19), (18,), 1, 2, dark)
    p.rect(12, 18, 5, 6, stone[2]); arch(p, 13, 18, 3, 6, gate); p.rect(13, 24, 3, 2, PATH)
    for x in (1, 21):
        wall(p, x, 8, 7, 16, stone, 2); panes(p, range(x, x + 7, 2), (7,), 1, 1, stone[0]); p.rect(x, 10, 7, 1, stone[1]); panes(p, (x + 3,), (12, 18), 1, 2, dark)
        p.rect(x + 1, 16, 2, 1, stone[1]); p.rect(x + 3, 21, 2, 1, stone[1])
    return p.outline(INK)


def holloko():
    """the old village, the castle above it"""
    p = Px(33, 24)
    white, wood, roof, ruin, dark = ("#fffaf0", "#d5cfd2"), "#7a4f38", ("#b07f56", "#855a3e", "#5c3a32"), ("#d9cdb4", "#a89a82"), "#4a3440"
    p.poly([(1, 20), (1, 11), (3, 7), (14, 7), (22, 11), (31, 14), (31, 20)], LAWN); p.poly([(1, 20), (1, 11), (3, 7), (7, 7), (5, 20)], FRESH); p.poly([(14, 7), (22, 11), (31, 14), (31, 20), (18, 20)], DEEP)
    ground(p, 19, GRASS); p.poly([(15, 19), (19, 19), (24, 22), (10, 22)], PATH)
    wall(p, 3, 2, 4, 5, ruin); panes(p, (3, 5), (1,), 1, 1, ruin[0]); p.rect(7, 5, 3, 2, ruin[0]); wall(p, 10, 3, 3, 4, ruin); p.dot(10, 2, ruin[0]); p.dot(4, 4, dark); p.dot(11, 5, dark)
    wall(p, 2, 14, 11, 5, white); p.poly([(1, 13), (4, 9), (10, 9), (13, 13)], roof[1]); p.rect(4, 9, 7, 1, roof[0]); p.poly([(9, 9), (10, 9), (13, 13), (11, 13)], roof[2]); p.rect(1, 13, 13, 1, roof[2])
    panes(p, (3, 8), (14,), 2, 2, dark); panes(p, (1, 6, 11), (14,), 1, 5, wood); p.rect(1, 17, 11, 1, wood)              # the house with the porch
    wall(p, 15, 12, 5, 7, white); cap(p, 17, 4, [1, 1, 3, 5, 3, 3, 3, 5, 7], roof); p.dot(17, 9, "#f3e2b8"); p.rect(17, 15, 1, 4, dark)
    wall(p, 22, 13, 9, 6, white); cap(p, 26, 8, [1, 3, 5, 7, 9, 11], [roof[0]] * 3); cap(p, 26, 10, [1, 3, 5], [roof[2]] * 3); p.rect(21, 13, 11, 1, roof[1]); panes(p, (24, 27), (15,), 1, 2, dark)
    return p.outline(INK)


def keszthely():
    """Festetics Palace and its garden"""
    p = Px(35, 25)
    walls, glass = ("#ffe6a6", "#dfba74"), "#66799c"
    ground(p, 20, GRASS); p.rect(1, 19, 33, 1, "#f0dfb8")
    p.rect(1, 10, 33, 4, SLATE[1]); p.rect(1, 10, 33, 1, SLATE[0]); panes(p, (9, 17, 26), (12,), 1, 1, SNOWY)
    wall(p, 1, 14, 33, 5, walls); p.rect(1, 14, 33, 1, SNOWY)
    for x in (1, 27):                                     # the pavilions at both ends
        wall(p, x, 13, 7, 6, walls); p.rect(x, 13, 7, 1, SNOWY); p.rect(x, 9, 7, 4, SLATE[1]); p.rect(x + 1, 8, 5, 1, SLATE[0]); p.rect(x + 6, 9, 1, 4, SLATE[2]); p.rect(x + 2, 10, 3, 2, SNOWY); p.rect(x + 3, 10, 1, 2, glass)
    for x in (2, 5, 8, 17, 25, 28, 31):
        p.rect(x, 15, 1, 3, SNOWY); p.rect(x + 1, 15, 1, 3, glass)
    wall(p, 11, 8, 5, 11, walls); panes(p, (11,), (7, 12), 5, 1, SNOWY); cap(p, 13, 2, [1, 3, 5, 5, 3], ("#6f7f9c", "#46536f", "#323c57")); p.dot(13, 1, GOLD); panes(p, (13,), (9, 13), 1, 2, glass); p.rect(13, 16, 1, 3, DOOR)
    wall(p, 20, 12, 5, 7, walls); cap(p, 22, 10, [1, 3, 5], [SNOWY] * 3); p.dot(22, 12, glass); p.rect(21, 15, 3, 4, SNOWY); p.rect(22, 15, 1, 4, DOOR)      # the gate
    p.rect(12, 21, 11, 2, DEEP); p.rect(13, 21, 9, 1, "#e0583f"); panes(p, range(14, 22, 2), (21,), 1, 1, "#ffb08e")
    for x in (3, 27):                                     # clipped into balls
        p.rows(x, 18, [".LLe.", "LLeee", "Leeed", "eeedd", ".edd."], dict(L=LAWN, e=DEEP, d="#1f5a3a"))
    return p.outline(INK)


def gyula():
    """the brick castle and its moat"""
    p = Px(30, 23)
    brick, tower, dark = ("#d57a55", "#a84f3c", "#eb9a75"), ("#e08a62", "#b0563f", "#f3a881"), "#4a2a33"
    p.poly([(3, 8), (6, 4), (13, 4), (16, 8)], BROWN[1]); p.rect(6, 4, 8, 1, BROWN[0])
    wall(p, 1, 9, 17, 10, brick); panes(p, range(1, 17, 3), (8,), 2, 1, brick[0]); p.rect(24, 11, 5, 8, brick[1]); panes(p, (24, 27), (10,), 2, 1, brick[1])
    for x, y in ((3, 11), (9, 14), (13, 10), (5, 16), (12, 17)):
        p.rect(x, y, 2, 1, "#efb08a")
    wall(p, 17, 6, 7, 13, tower, 2); p.rect(17, 5, 7, 1, dark); panes(p, (17, 20, 23), (5,), 1, 1, "#c79a6a"); cap(p, 20, 1, [3, 5, 7, 9], BROWN)      # a roof on posts
    panes(p, (4, 8, 12), (12,), 1, 2, dark); p.rect(20, 8, 1, 2, dark); arch(p, 19, 13, 3, 6, dark)
    p.rect(1, 19, 28, 3, WATER); p.rect(1, 19, 28, 1, "#2f6fb8"); p.rect(3, 20, 5, 1, GLINT); p.rect(10, 21, 5, 1, GLINT); p.rect(24, 21, 4, 1, GLINT); p.rect(19, 19, 3, 3, "#b9774a"); p.rect(19, 20, 3, 1, "#7c4b35")
    return p.outline(INK)


def kecskemet():
    """the Cifra Palace"""
    p = Px(27, 27)
    glass, band, cream, red, gold, teal, blue = "#46508a", "#c8553f", "#fff0dc", "#e2483d", "#f2c23e", "#2f9a94", "#3d6fd0"
    ground(p, 24, PAVING)
    for y in range(1, 11):                                # glazed tiles in zigzags
        for x in range(4 - (y + 1) // 3, 23 + (y + 1) // 3):
            p.dot(x, y, (gold, gold, teal, "#2f5f9e")[(y + abs((x + 1) % 6 - 3)) % 4])
    wave = [11, 9, 8, 8, 8, 8, 8, 9, 10, 8, 7, 6, 6, 6, 7, 8, 10, 9, 8, 8, 8, 8, 8, 9, 11]
    for i, y in enumerate(wave):                          # the wavy gable and its red edge
        near = min(y - 1, *wave[max(0, i - 1):i + 2])
        p.rect(1 + i, near, 1, y - near, band); p.rect(1 + i, y, 1, 18 - y, WHITE[i == 24])
    p.rect(1, 18, 25, 6, cream); panes(p, (1,), (18, 20, 22), 25, 1, band)
    for x, y in ((5, 9), (13, 8), (21, 9)):
        arch(p, x - 1, 12, 3, 5, glass); p.rect(x - 1, y, 3, 1, red); p.rect(x, y - 1, 1, 3, red); p.dot(x, y, gold)
    for x in (9, 17):
        p.rect(x - 1, 13, 3, 1, blue); p.rect(x, 12, 1, 3, blue); p.dot(x, 13, gold); p.rect(x, 15, 1, 2, teal); p.dot(x - 1, 15, teal)
    arch(p, 4, 19, 3, 4, glass); arch(p, 20, 19, 3, 4, glass); p.rect(11, 19, 5, 5, cream); arch(p, 12, 19, 3, 5, DOOR)
    return p.outline(INK)


def tokaj():
    """a wine cellar under the vines"""
    p = Px(28, 21)
    stone, light, wood = ("#d9cdb8", "#a99a82"), "#f3ead6", ("#a8683f", "#6b3f2a")
    p.poly([(1, 19), (1, 14), (5, 10), (9, 6), (13, 2), (16, 1), (18, 2), (22, 6), (25, 11), (26, 14), (26, 19)], FRESH)
    hill = p.a[..., 3] > 0
    for y in range(4, 19, 3):                             # rows of vines around the hill
        for x in range(1, 27):
            v = y + round(((x - 15.5) / 8.5) ** 2)
            if v < 19 and hill[v, x] and hill[v - 2, x]:
                p.dot(x, v, DEEP); p.dot(x, v - 1, LAWN if x % 2 else FRESH)
    p.rect(1, 19, 26, 1, PATH)
    p.poly([(3, 18), (3, 13), (6, 10), (11, 10), (14, 13), (14, 18)], stone[0]); p.rect(13, 13, 2, 6, stone[1])
    arch(p, 5, 12, 7, 7, light); arch(p, 6, 13, 5, 6, wood[0]); p.rect(8, 13, 1, 6, wood[1]); p.dot(9, 16, GOLD)
    p.rows(17, 12, [".nnnn.", "GGGGGG", "nTnnTn", "nTnnTn", "GGGGGG", "nTnnTN", ".nnnN."], dict(n=wood[0], N=wood[1], T="#cf9560", G="#5b6078"))
    p.rows(18, 7, [".ee.", "YoYo", "oYoY", ".oY.", ".Y.."], dict(e=DEEP, Y="#ffd84d", o="#d9962c"))
    return p.outline(INK)


def bory():
    """the castle one man built for his wife"""
    p = Px(28, 29)
    stone, brick, keep, dark = ("#e0d5c6", "#aea19a", "#f1e9dc"), ("#d2906f", "#a8674f", "#e6ab8a"), ("#cbc3bb", "#968d90", "#ddd6cd"), "#4a4458"
    ground(p, 26, GRASS)
    wall(p, 15, 6, 5, 8, keep, 2); panes(p, (15, 17, 19), (5,), 1, 1, keep[0]); p.rect(15, 8, 5, 1, keep[1]); p.rect(16, 10, 1, 2, dark); pennant(p, 17, 4, GOLD)
    wall(p, 9, 9, 5, 8, brick, 2); cap(p, 11, 2, [1, 1, 3, 3, 5, 5, 5], RED); p.rect(11, 10, 1, 2, dark)
    p.poly([(9, 16), (12, 12), (21, 12), (21, 16)], RED[1]); p.rect(12, 12, 9, 1, RED[0]); panes(p, (13, 17), (14,), 1, 1, stone[2])
    p.rect(8, 16, 14, 10, stone[0]); panes(p, (8,), (16, 20), 14, 1, stone[2]); p.rect(8, 21, 14, 1, stone[1])
    panes(p, range(10, 21, 2), (17,), 1, 3, dark)         # the arcade
    for x in (10, 14, 18):
        arch(p, x, 22, 3, 4, dark)
    wall(p, 2, 11, 7, 15, stone, 2); p.rect(2, 11, 7, 1, stone[1]); cap(p, 5, 3, [1, 3, 5], RED); p.rect(4, 6, 3, 1, stone[0]); cap(p, 5, 7, [5, 7, 9, 9], RED)
    p.rect(3, 13, 4, 4, "#f2c25a"); p.rect(4, 14, 2, 2, "#4a78b8"); p.rect(4, 19, 1, 2, dark); arch(p, 3, 22, 4, 4, dark)      # a mosaic, a window, a gate
    wall(p, 21, 11, 5, 15, brick, 2); p.rect(21, 11, 5, 1, brick[1]); cap(p, 23, 5, [1, 3, 3, 5, 7, 7], RED); panes(p, (23,), (13, 18), 1, 2, dark)
    return p.outline(INK)


def sprites():
    return {f.__name__: f() for f in (parliament, tihany, eger, debrecen, szeged, pecs, gyor, sopron, esztergom, diosgyor, holloko, keszthely, gyula, kecskemet, tokaj, bory)}
