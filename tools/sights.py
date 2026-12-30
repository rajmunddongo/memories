"""The sights on the map of Budapest. Larger than the towns on the map of Hungary, and with their lights on at night."""
from pixelkit import Px
from towns import (BROWN, COPPER, CREAM, DEEP, DOOR, FRESH, GLINT, GOLD, GRASS, INK, LAWN, PATH, PAVING, RED, SLATE, SNOWY, STONE, WATER, WHITE, arch, cap, clock, ground, panes, pennant, wall)

GLASS, NIGHT = "#4f5a80", "#3a3f63"


def taller(p, n):
    """The same drawing with n empty rows above it, so that nothing touches the edge."""
    q = Px(p.w, p.h + n)
    return q.paste(p, 0, n)


HONEY = ("#f7d98c", "#cfa04f", "#ffeeb8")                 # the yellow of old Pest
BRICK = ("#c9654a", "#94423a", "#e58a66")


def parliament():
    """the Parliament, with its feet in the Danube"""
    p = Px(66, 45)
    wall(p, 1, 25, 64, 13, WHITE); p.rect(2, 21, 62, 4, BROWN[1]); p.rect(2, 21, 62, 1, BROWN[0]); p.rect(2, 24, 62, 1, BROWN[2])
    for x in (5, 49):                                     # the two chambers
        wall(p, x, 18, 12, 20, WHITE, 2); cap(p, x + 6, 11, [3, 5, 7, 9, 9, 11, 11], BROWN); panes(p, range(x + 1, x + 11, 2), (19,), 1, 3, GLASS)
        for i in (x, x + 11):
            p.rect(i, 9, 1, 4, BROWN[1]); p.rect(i, 13, 1, 9, WHITE[i > x])
    wall(p, 21, 23, 24, 15, WHITE); wall(p, 24, 18, 18, 6, WHITE, 3); p.rect(24, 18, 18, 1, SNOWY); panes(p, range(26, 40, 2), (20,), 1, 3, GLASS)
    p.rows(25, 5, ["......lccd......", ".....llccrd.....", "....llrccrdd....", "...llrrccrrdd...", "..llrcrrrrcrdd..", "..lrrcrrrrcrdd..", ".llrrcrrrrcrrdd.", ".lrrcrrrrrrcrdd.", "llrrcrrrrrrcrrdd", "lrrrcrrrrrrcrrdd", "lrrcrrrrrrrrcrdd", "lrrcrrrrrrrrcrdd", "lrrcrrrrrrrrcrdd"], dict(l=BROWN[0], r=BROWN[1], d=BROWN[2], c="#ffeed6"))
    p.rect(32, 1, 2, 4, GOLD); p.dot(33, 0, GOLD)
    for x in (19, 46):                                    # white needles
        p.rect(x, 3, 1, 8, SNOWY); wall(p, x - 1, 11, 3, 27, WHITE); panes(p, (x,), (13, 18), 1, 3, GLASS)
    for x in (1, 23, 42, 64):
        p.rect(x, 15, 1, 10, WHITE[x > 40]); p.rect(x, 13, 1, 2, BROWN[1])
    p.rect(1, 31, 64, 1, WHITE[1]); p.rect(1, 25, 64, 1, SNOWY)
    for x in (*range(2, 19, 2), *range(22, 45, 2), *range(48, 64, 2)):
        p.rect(x, 27, 1, 3, GLASS); p.dot(x, 26, "#b3a9bd"); p.dot(x, 32, "#b3a9bd"); p.rect(x, 33, 1, 3, GLASS)
    p.rect(1, 37, 64, 1, "#ece0cc"); p.rect(1, 38, 64, 2, "#d0c0a6"); panes(p, range(3, 64, 4), (38,), 2, 2, "#a8967c"); p.rect(1, 40, 64, 4, WATER)
    for x, y, w in ((4, 41, 9), (20, 42, 12), (38, 41, 8), (52, 43, 9), (27, 43, 5), (10, 43, 6)):
        p.rect(x, y, w, 1, GLINT)
    return taller(p, 1).outline(INK)


def castle():
    """Buda Castle, green dome and all"""
    p = Px(62, 40)
    wall(p, 1, 20, 60, 13, CREAM); p.rect(1, 17, 60, 3, COPPER[1]); p.rect(1, 17, 60, 1, COPPER[0]); p.rect(1, 20, 60, 1, "#fffaf0")
    for x in (1, 48):                                     # the end pavilions
        wall(p, x, 16, 13, 17, CREAM, 2); p.poly([(x - 1, 16), (x + 2, 11), (x + 10, 11), (x + 14, 16)], COPPER[1]); p.rect(x + 2, 11, 9, 1, COPPER[0]); p.rect(x + 9, 12, 3, 4, COPPER[2]); panes(p, range(x + 2, x + 12, 3), (19, 25), 2, 3, GLASS)
    wall(p, 21, 16, 20, 17, CREAM, 2); p.rect(21, 15, 20, 1, "#fffaf0"); p.rect(23, 12, 16, 3, CREAM[0]); p.rect(37, 12, 2, 3, CREAM[1]); panes(p, range(25, 38, 3), (13,), 1, 2, GLASS)
    cap(p, 31, 3, [3, 7, 11, 13, 15, 15, 17, 17, 17], COPPER); p.rect(30, 1, 3, 2, CREAM[0]); p.dot(31, 0, GOLD); p.dot(31, 1, GLASS)
    for x in range(23, 41, 3):                            # columns along the front
        p.rect(x, 18, 1, 14, "#fffaf0"); p.rect(x + 1, 18, 1, 14, CREAM[1])
    panes(p, range(25, 40, 3), (20, 26), 1, 3, GLASS); panes(p, (*range(15, 21, 3), *range(42, 48, 3)), (22, 27), 2, 3, GLASS)
    p.rect(1, 33, 60, 1, "#fffaf0"); p.rect(1, 34, 60, 5, STONE[0]); p.rect(1, 38, 60, 1, STONE[1])
    for y in (35, 37):
        panes(p, range(3 + y % 4, 59, 6), (y,), 3, 1, STONE[1])
    arch(p, 28, 34, 7, 5, STONE[2]); arch(p, 29, 35, 5, 4, "#5a4a44")
    for x in (6, 17, 43, 55):
        p.rect(x - 1, 32, 3, 2, LAWN); p.dot(x, 31, FRESH)
    return p.outline(INK)


def bastion():
    """Matthias Church and the white towers of the Fisherman's Bastion"""
    p = Px(50, 46)
    pale, side, roof = "#fffaf0", "#d8d0ca", ("#eae4dc", "#cbc2bd", "#a69da0")
    p.poly([(15, 25), (19, 14), (37, 14), (41, 25)], "#d9772f")            # the coloured tiles
    for y in range(15, 25):
        for x in range(15, 42):
            if p.a[y, x, 3] and (x + y) % 6 == 0:
                p.dot(x, y, "#3f8f6a")
            elif p.a[y, x, 3] and (x - y) % 6 == 0:
                p.dot(x, y, "#fff0c8")
    wall(p, 15, 24, 26, 16, (pale, side), 3); panes(p, range(18, 38, 4), (27,), 2, 6, GLASS); panes(p, range(18, 38, 4), (26,), 2, 1, side)
    wall(p, 8, 14, 8, 26, (pale, side, SNOWY), 2)                           # the bell tower
    for x in (8, 15):
        p.rect(x, 10, 1, 4, side)
    cap(p, 12, 2, [1, 1, 1, 3, 3, 3, 5, 5, 5, 7, 7, 7], roof); p.dot(12, 1, GOLD); panes(p, (10, 13), (17, 24), 1, 5, GLASS); clock(p, 12, 31)
    cap(p, 38, 9, [1, 1, 3, 3, 3], ("#8fdcc0", "#56b59a", "#378a7c"))
    wall(p, 1, 38, 48, 6, (pale, side), 2); p.rect(1, 38, 48, 1, SNOWY)     # the arcades
    for x in range(8, 44, 4):
        arch(p, x, 40, 3, 4, "#7d7690")
    for x, y, w in ((4, 29, 7), (23, 32, 7), (45, 27, 7)):                  # and their pointed hats
        wall(p, x - 3, y + 7, w, 44 - y - 7, (pale, side, SNOWY), 2); cap(p, x, y - 2, [1, 1, 3, 3, 5, 5, 7, 7, 9], roof); panes(p, (x - 1, x + 1), (y + 9,), 1, 2, GLASS)
    p.rect(1, 44, 48, 1, "#bdb3ad")
    return p.outline(INK)


def basilica():
    """St Stephen's Basilica"""
    p = Px(40, 45)
    wall(p, 3, 22, 34, 19, CREAM, 3); p.rect(3, 22, 34, 1, SNOWY)
    cap(p, 20, 8, [7, 11, 13, 15, 17, 17, 17], ("#9fb0c8", "#71839f", "#536481")); p.rect(18, 4, 5, 4, CREAM[0]); p.rect(21, 4, 2, 4, CREAM[1]); p.dot(20, 5, GLASS); p.rect(19, 3, 3, 1, "#71839f"); p.rect(20, 0, 1, 3, GOLD); p.rect(19, 1, 3, 1, GOLD)
    wall(p, 12, 15, 17, 7, CREAM, 3); p.rect(12, 15, 17, 1, SNOWY); panes(p, range(14, 28, 3), (17,), 1, 4, GLASS)
    for x in (6, 34):                                     # the two bell towers
        wall(p, x - 4, 17, 9, 24, CREAM, 2); cap(p, x, 12, [3, 5, 7, 7, 9], ("#9fb0c8", "#71839f", "#536481")); p.rect(x, 9, 1, 3, GOLD); arch(p, x - 1, 19, 3, 5, GLASS); clock(p, x, 28); arch(p, x - 1, 33, 3, 5, GLASS)
    p.poly([(11, 27), (20, 21), (29, 27)], SNOWY); p.poly([(14, 26), (20, 22), (26, 26)], HONEY[0]); p.rect(11, 27, 19, 2, CREAM[0]); p.rect(11, 28, 19, 1, CREAM[1])
    arch(p, 16, 29, 9, 12, "#8a5a3a"); arch(p, 17, 30, 7, 11, DOOR); p.rect(20, 31, 1, 10, "#5a3a30")
    for x in (12, 14, 26, 28):
        p.rect(x, 29, 1, 12, SNOWY); p.rect(x + 1, 29, 1, 12, CREAM[1])
    p.rect(1, 41, 38, 1, SNOWY); p.rect(1, 42, 38, 2, PAVING[1]); panes(p, range(4, 36, 7), (43,), 3, 1, PAVING[2])
    return p.outline(INK)


def opera():
    """the Opera House"""
    p = Px(42, 31)
    stone, dark = ("#eedfbe", "#bfa679", "#fff6dc"), "#6a4a44"
    wall(p, 1, 12, 40, 15, stone, 2); p.rect(1, 12, 40, 1, SNOWY); wall(p, 9, 7, 24, 6, stone, 2); p.rect(8, 6, 26, 1, SNOWY)
    p.poly([(11, 6), (14, 2), (28, 2), (31, 6)], SLATE[1]); p.rect(14, 2, 15, 1, SLATE[0])
    for x in (3, 7, 12, 17, 24, 29, 34, 38):              # composers on the roof, waiting for applause
        y = 4 if 10 < x < 31 else 10
        p.rect(x, y, 1, 2, SNOWY); p.dot(x, y - 1, "#e5d3c4")
    panes(p, range(12, 31, 4), (8,), 2, 3, GLASS)
    for x in range(10, 32, 5):                            # the balcony
        arch(p, x, 13, 4, 6, HONEY[0]); arch(p, x + 1, 14, 2, 5, GLASS); arch(p, x, 21, 4, 6, dark)
    p.rect(9, 19, 24, 1, SNOWY); p.rect(9, 20, 24, 1, stone[1])
    for x in (2, 5, 35, 38):
        arch(p, x, 14, 2, 4, GLASS); arch(p, x, 21, 2, 5, dark)
    p.rect(17, 22, 8, 6, "#c23a44"); p.rect(17, 22, 8, 1, "#e8636a"); p.rect(19, 23, 4, 5, dark)
    p.rect(1, 27, 40, 1, SNOWY); p.rect(1, 28, 40, 2, PAVING[1]); p.rect(19, 28, 4, 2, "#c23a44")
    return p.outline(INK)


def heroes():
    """Heroes' Square: seven chieftains, fourteen kings and an archangel"""
    p = Px(58, 40)
    green = ("#9fd9c0", "#5fa78c", "#3f7a68")
    for a, b in ((1, 23), (35, 57)):                      # the two colonnades
        for x in range(a + 1, b - 1, 4):
            p.rect(x, 21, 2, 12, "#fff6e0"); p.rect(x + 1, 21, 1, 12, "#cbb994")
            if x + 3 < b - 1:
                p.rect(x + 2, 25, 2, 6, green[1]); p.dot(x + 2, 24, green[0]); p.rect(x + 2, 31, 2, 2, "#d9c8a4")
        p.rect(a, 18, b - a, 3, "#f1e4c4"); p.rect(a, 18, b - a, 1, SNOWY); p.rect(a, 20, b - a, 1, "#cbb994"); p.rect(a, 33, b - a, 2, "#d9c8a4")
    for x in (3, 21, 37, 54):                             # chariots on the corners
        p.rect(x - 1, 15, 3, 3, green[1]); p.rect(x, 13, 1, 2, green[0]); p.dot(x + 1, 15, green[0])
    p.rect(28, 9, 3, 20, "#fff6e0"); p.rect(30, 9, 1, 20, "#cbb994"); p.rect(27, 8, 5, 2, "#f1e4c4"); p.rect(28, 6, 3, 2, "#d9c8a4")
    p.rows(25, 0, ["...g.g..", ".g.gYg.g", ".gggGggg", "..gGGGg.", "...GGG..", "...GGG.."], dict(g=green[1], G=green[0], Y=GOLD))
    p.rect(23, 29, 13, 4, "#e2d3b0"); p.rect(23, 29, 13, 1, SNOWY)
    p.rows(22, 25, ["..G...G...G....", ".gGg.gGg.gGg...", "ggggggggggggg..", "g.g.g.g.g.g.g.."], dict(g=green[1], G=green[2]))      # Árpád and his horsemen
    p.rect(1, 35, 56, 1, "#fffaf0"); p.rect(1, 36, 56, 3, PAVING[1]); panes(p, range(3, 55, 8), (37,), 5, 1, PAVING[0]); panes(p, range(7, 55, 8), (38,), 4, 1, PAVING[2])
    return p.outline(INK)


def vajdahunyad():
    """Vajdahunyad Castle: a bit of every century, by the lake"""
    p = Px(46, 40)
    grey, ochre = ("#d9d2c6", "#a59b90", "#f3ede2"), HONEY
    wall(p, 26, 19, 18, 14, ochre, 3); p.poly([(25, 19), (28, 13), (41, 13), (45, 19)], RED[1]); p.rect(28, 13, 14, 1, RED[0]); panes(p, range(28, 41, 4), (22, 27), 2, 3, GLASS); p.rect(26, 25, 18, 1, ochre[1])
    cap(p, 35, 8, [1, 3, 5, 5], COPPER); p.rect(33, 12, 5, 3, ochre[0]); p.dot(35, 13, GLASS); p.dot(35, 7, GOLD)
    wall(p, 9, 18, 17, 15, grey, 3); p.poly([(8, 18), (12, 11), (22, 11), (26, 18)], BROWN[1]); p.rect(12, 11, 11, 1, BROWN[0])
    for x in (12, 17, 22):
        arch(p, x, 20, 3, 6, GLASS); p.rect(x + 1, 20, 1, 6, grey[2])
    for x, y, w in ((5, 14, 7), (24, 9, 5)):              # one fat tower, one thin
        wall(p, x - w // 2, y, w, 33 - y, grey, 2); cap(p, x, y - 9, [1, 1, 3, 3, 5, 5, w, w, w + 2], BROWN); p.dot(x, y - 10, GOLD); panes(p, (x,), (y + 3, y + 9), 1, 3, GLASS)
    arch(p, 14, 27, 6, 6, grey[2]); arch(p, 15, 28, 4, 5, "#5a4238")
    p.rect(1, 33, 44, 2, LAWN); p.rect(1, 33, 44, 1, FRESH); p.rect(14, 33, 6, 2, PATH); p.rect(1, 35, 44, 4, "#3dbccf")
    for x, y, w in ((4, 36, 8), (18, 37, 10), (34, 36, 7), (9, 38, 6)):
        p.rect(x, y, w, 1, "#a5ecec")
    p.rect(39, 32, 4, 2, DEEP); p.rect(40, 30, 2, 2, LAWN)
    return p.outline(INK)


def baths():
    """the Széchenyi Baths, steam included"""
    p = Px(56, 34)
    wall(p, 1, 13, 54, 11, HONEY, 2); p.rect(1, 13, 54, 1, "#fff6d2"); p.rect(1, 12, 54, 1, SNOWY)
    for x in (9, 46):
        wall(p, x - 6, 9, 13, 15, HONEY, 2); cap(p, x, 4, [3, 7, 9, 11, 13], COPPER); p.rect(x, 2, 1, 2, GOLD); arch(p, x - 2, 12, 5, 7, SNOWY); arch(p, x - 1, 13, 3, 6, GLASS)
    wall(p, 19, 9, 18, 15, HONEY, 2); p.rect(18, 8, 20, 1, SNOWY); cap(p, 28, 1, [3, 7, 11, 13, 15, 17, 17], COPPER); p.rect(28, 0, 1, 1, GOLD)
    for x in (21, 26, 31):
        arch(p, x, 12, 4, 7, SNOWY); arch(p, x + 1, 13, 2, 6, GLASS)
    panes(p, (*range(16, 19, 3), 38), (15,), 2, 4, GLASS); p.rect(1, 21, 54, 1, HONEY[1]); panes(p, range(4, 53, 4), (22,), 2, 2, "#8a6a4a")
    p.rect(1, 24, 54, 1, SNOWY); p.rect(1, 25, 54, 7, "#4fc3d9"); p.rect(1, 25, 54, 1, "#2f9ab8"); p.rect(1, 32, 54, 1, "#e8ddd0")
    for x, y, w in ((4, 27, 7), (16, 29, 9), (31, 27, 8), (43, 30, 8), (25, 31, 6), (8, 31, 5)):
        p.rect(x, y, w, 1, "#b8f2f2")
    for x, y, c in ((12, 28, "#f3b98d"), (22, 27, "#e8a67e"), (40, 28, "#f3b98d"), (48, 28, "#d98f6a")):          # heads, just heads
        p.rect(x, y, 2, 2, c); p.rect(x, y - 1, 2, 1, ["#5a3825", "#eef1fa", "#2b2836", "#c23a44"][x % 4])
    return p.outline(INK)


def synagogue():
    """the Great Synagogue in Dohány Street"""
    p = Px(36, 43)
    sand, band = ("#f0cf94", "#c39a5c", "#fbe6b8"), "#c0573f"
    wall(p, 8, 20, 20, 20, sand, 2)
    for x in (6, 29):                                     # two towers with onions of black and gold
        wall(p, x - 4, 12, 9, 28, sand, 2); cap(p, x, 4, [3, 5, 7, 7, 7, 5, 7], ("#8a90a8", "#4a4e68", "#33364c")); p.rect(x - 3, 7, 7, 1, GOLD); p.rect(x, 1, 1, 3, GOLD); p.rect(x - 4, 11, 9, 1, SNOWY)
        arch(p, x - 2, 14, 5, 6, SNOWY); arch(p, x - 1, 15, 3, 5, GLASS); clock(p, x, 24); panes(p, (x - 2, x + 1), (30,), 2, 6, GLASS)
    for y in range(13, 40, 3):                            # brick in stripes
        for x0, w in ((2, 9), (25, 9)):
            for x in range(x0, x0 + w):
                if tuple(p.a[y, x, :3]) == (240, 207, 148):
                    p.dot(x, y, band)
        if y > 20:
            for x in range(11, 25):
                p.dot(x, y, band)
    p.rect(9, 18, 18, 2, sand[2]); panes(p, range(10, 27, 3), (17,), 1, 1, sand[0])
    p.ellipse(17.5, 25, 4.4, 4.4, SNOWY); p.ellipse(17.5, 25, 3.2, 3.2, GLASS); p.rect(17, 22, 1, 7, "#ffd98a"); p.rect(14, 25, 7, 1, "#ffd98a")
    for x in (12, 16, 21):
        arch(p, x, 32, 3, 8, DOOR)
    p.rect(1, 40, 34, 1, SNOWY); p.rect(1, 41, 34, 1, PAVING[1])
    return p.outline(INK)


def market():
    """the Great Market Hall"""
    p = Px(46, 34)
    p.poly([(6, 14), (13, 5), (33, 5), (40, 14)], "#e0a63a")
    for y in range(5, 14):
        for x in range(6, 41):
            if p.a[y, x, 3]:
                k = (x + y) % 6, (x - y) % 6
                if k[0] == 0:
                    p.dot(x, y, "#3f8f6a")
                elif k[1] == 0:
                    p.dot(x, y, "#a8432f")
    p.rect(13, 4, 21, 1, "#3f8f6a")
    wall(p, 4, 14, 38, 16, BRICK, 2); p.rect(4, 14, 38, 1, "#f6e3c0"); p.rect(4, 20, 38, 1, "#f6e3c0")
    arch(p, 15, 11, 16, 14, "#f6e3c0"); arch(p, 16, 12, 14, 13, GLASS); panes(p, (19, 22, 26), (12,), 1, 13, "#f6e3c0"); p.rect(16, 17, 14, 1, "#f6e3c0"); p.poly([(13, 12), (23, 5), (32, 12)], BRICK[0]); p.poly([(15, 12), (23, 7), (30, 12)], "#f6e3c0"); p.rect(20, 10, 6, 2, BRICK[0])
    for x in (4, 41):                                     # the corner towers
        wall(p, x - 3, 10, 7, 20, BRICK, 2); cap(p, x, 3, [1, 3, 3, 5, 5, 7, 7], ("#f0c95a", "#e0a63a", "#a87a2a")); p.dot(x, 2, GOLD); p.rect(x - 3, 10, 7, 1, "#f6e3c0"); panes(p, (x - 1, x + 1), (13, 22), 1, 4, GLASS)
    panes(p, (9, 12, 33, 36), (16, 23), 2, 3, GLASS)
    for x in (15, 20, 26):
        arch(p, x, 25, 5, 5, DOOR)
    p.rect(1, 30, 44, 1, SNOWY); p.rect(1, 31, 44, 2, PAVING[1]); panes(p, range(4, 42, 9), (32,), 4, 1, PAVING[2])
    return p.outline(INK)


def keleti():
    """Keleti Station"""
    p = Px(46, 36)
    sand = ("#f1ddb0", "#c2a36a", "#fff3d2")
    wall(p, 1, 17, 44, 15, sand, 2); p.rect(1, 17, 44, 1, SNOWY)
    for x in (4, 41):
        wall(p, x - 3, 12, 7, 20, sand, 2); p.rect(x - 4, 11, 9, 1, SNOWY); cap(p, x, 8, [3, 5, 7], SLATE); panes(p, (x - 1, x + 1), (14, 21), 1, 4, GLASS)
    wall(p, 10, 9, 26, 23, sand, 2); p.poly([(9, 9), (23, 2), (36, 9)], sand[0]); p.poly([(12, 8), (23, 3), (33, 8)], "#d9c08a"); p.line(9, 9, 23, 2, SNOWY); p.line(23, 2, 36, 9, SNOWY)
    p.rect(20, 1, 6, 2, "#5fa78c"); p.rect(22, 0, 2, 2, "#9fd9c0"); p.dot(19, 2, "#3f7a68"); p.dot(26, 2, "#3f7a68")
    p.ellipse(22.5, 20, 9.4, 9, SNOWY); p.rect(13, 20, 20, 12, SNOWY); p.ellipse(22.5, 20, 7.8, 7.6, "#8fb4d6"); p.rect(15, 20, 16, 12, "#8fb4d6")      # the great window
    for x in (18, 22, 23, 27):
        p.rect(x, 13, 1, 15, "#e9f1fa")
    p.rect(15, 18, 16, 1, "#e9f1fa"); p.rect(15, 23, 16, 1, "#e9f1fa"); clock(p, 23, 16, GOLD)
    for x in (15, 21, 27):
        arch(p, x, 27, 4, 5, DOOR)
    for x in (9, 36):                                     # a gentleman on each side
        p.rect(x - 1, 19, 3, 3, "#d9c08a"); p.rect(x, 15, 1, 4, "#8a90a8"); p.dot(x, 14, "#b4bad0")
    p.rect(1, 32, 44, 1, SNOWY); p.rect(1, 33, 44, 2, PAVING[1]); panes(p, range(4, 42, 9), (34,), 4, 1, PAVING[2])
    return taller(p, 1).outline(INK)


def gellert():
    """the Gellért Baths at the foot of the hill"""
    p = Px(44, 33)
    wall(p, 1, 14, 42, 13, WHITE, 2); p.poly([(1, 14), (4, 9), (40, 9), (43, 14)], RED[2]); p.rect(4, 9, 37, 1, RED[1])
    for x, w in ((8, 9), (36, 9)):
        wall(p, x - 4, 11, w, 16, WHITE, 2); cap(p, x, 4, [1, 3, 5, 7, 7, 9, 9], ("#f6e7b0", "#d9b45a", "#a8823a")); p.dot(x, 3, GOLD); arch(p, x - 2, 13, 5, 7, "#d9b45a"); arch(p, x - 1, 14, 3, 6, GLASS)
    wall(p, 16, 8, 13, 19, WHITE, 2); cap(p, 22, 1, [3, 7, 9, 11, 13, 13, 13], ("#f6e7b0", "#d9b45a", "#a8823a")); p.dot(22, 0, GOLD)
    arch(p, 18, 11, 9, 9, "#d9b45a"); arch(p, 19, 12, 7, 8, "#6fc0d6"); p.rect(22, 12, 1, 8, "#d9b45a")
    panes(p, (14, 30), (16, 21), 1, 3, GLASS); p.rect(1, 20, 42, 1, WHITE[1]); arch(p, 19, 22, 7, 5, DOOR); panes(p, (4, 8, 11, 33, 36, 39), (22,), 2, 3, GLASS)
    p.rect(1, 27, 42, 1, SNOWY); p.rect(1, 28, 42, 4, "#4fc3d9")
    for x in range(1, 43, 6):                             # the famous waves
        p.rows(x, 28, ["..ww..", ".w..w.", "w....w"], dict(w="#d8fbfa"))
    return p.outline(INK)


def citadella():
    """the old fortress on Gellért Hill, with the waterfall under it"""
    p = Px(60, 42)
    stone, rock = ("#d8cbb4", "#a3957f", "#f1e8d6"), ("#cfc3b4", "#a19589", "#7d7371")
    for y in range(13, 41):                               # the hill: grass on the left, cliffs towards the river
        q = (y - 13) / 27
        a, b = round(17 - 16 * q ** .8), round(44 + 14 * q ** 1.25)
        p.rect(a, y, b - a, 1, LAWN); p.rect(a, y, max(1, round((b - a) * (.34 - .2 * q))), 1, FRESH)
        for x in range(a, b):
            if x > 36 + (y * 5 % 7) - q * 3 and (y // 4 + x // 6) % 3:
                p.dot(x, y, rock[(x + y // 2) % 6 > 3] if (x * 3 + y * 5) % 11 else rock[2])
        p.rect(b - 1, y, 1, 1, rock[2])
    wall(p, 14, 9, 32, 7, stone, 3); p.rect(14, 9, 32, 1, stone[2])
    for x in (14, 42):
        wall(p, x - 3, 6, 9, 11, stone, 3); panes(p, range(x - 3, x + 6, 3), (5,), 2, 1, stone[0]); panes(p, (x - 1, x + 2), (9,), 1, 3, "#5a4a44")
    panes(p, range(21, 40, 4), (11,), 2, 2, "#5a4a44"); panes(p, range(20, 39, 3), (8,), 2, 1, stone[0])
    p.rect(30, 1, 1, 8, "#6b4a3a"); p.rect(31, 1, 6, 1, "#e2483d"); p.rect(31, 2, 6, 1, SNOWY); p.rect(31, 3, 6, 1, "#3f9a45")
    p.rect(46, 25, 3, 15, "#8fd6ea"); p.rect(47, 25, 1, 15, "#eefaff"); p.rect(44, 38, 7, 2, "#8fd6ea"); p.rect(45, 38, 5, 1, "#eefaff")      # the waterfall
    p.rect(43, 24, 9, 1, "#f6efe2"); p.rect(44, 21, 1, 3, "#f6efe2"); p.rect(47, 20, 1, 4, "#f6efe2"); p.rect(50, 21, 1, 3, "#f6efe2")
    p.line(8, 37, 22, 30, "#ead9b4"); p.line(22, 30, 14, 25, "#ead9b4"); p.line(14, 25, 26, 19, "#ead9b4")                                     # the way up
    for x, y in ((9, 31), (21, 24), (28, 27), (33, 34), (17, 36), (27, 38), (6, 39), (37, 22), (24, 33)):
        p.rect(x, y, 3, 2, DEEP); p.rect(x, y - 1, 2, 1, "#6fc050"); p.dot(x + 1, y + 2, "#5a4030")
    return p.outline(INK)


def watertower():
    """the water tower on Margaret Island"""
    p = Px(18, 40)
    stone = ("#efe2c8", "#b9a684", "#fff6e2")
    p.rect(6, 12, 6, 22, stone[0]); p.rect(10, 12, 2, 22, stone[1]); p.rect(6, 12, 1, 22, stone[2])
    for y in (16, 21, 26, 31):
        p.rect(5, y, 8, 1, stone[2]); panes(p, (8,), (y + 2,), 1, 2, GLASS)
    wall(p, 3, 6, 12, 7, stone, 3); p.rect(3, 6, 12, 1, SNOWY); p.rect(3, 12, 12, 1, stone[1]); panes(p, range(5, 13, 2), (8,), 1, 3, GLASS)
    cap(p, 9, 2, [3, 7, 11, 13], COPPER); p.rect(9, 0, 1, 2, GOLD)
    p.rect(1, 34, 16, 5, LAWN); p.rect(1, 34, 16, 1, FRESH)
    for x, y in ((3, 33), (14, 34), (13, 31)):
        p.rect(x - 1, y - 2, 4, 4, DEEP); p.rect(x - 1, y - 3, 2, 2, "#6fc050")
    return p.outline(INK)


def lookout():
    """the Elizabeth Lookout, the highest point of the city"""
    p = Px(28, 38)
    stone = ("#fffaf0", "#cfc6bd", SNOWY)
    p.poly([(1, 36), (6, 30), (22, 30), (27, 36)], LAWN); p.poly([(1, 36), (6, 30), (12, 30), (6, 36)], FRESH)
    for x, y, w, h, n in ((6, 24, 17, 9, 4), (8, 16, 13, 8, 3), (10, 9, 9, 7, 2)):
        wall(p, x, y, w, h, stone, 3); p.rect(x - 1, y, w + 2, 1, SNOWY); p.rect(x - 1, y + 1, w + 2, 1, stone[1])
        for i in range(n):
            arch(p, x + 1 + i * 4, y + 3, 3, h - 3, "#6d7391")
    wall(p, 12, 5, 5, 4, stone); cap(p, 14, 2, [1, 3, 5], RED); p.rect(14, 0, 1, 2, GOLD); p.dot(14, 6, GLASS)
    for x, y in ((3, 34), (23, 34), (20, 36)):
        p.rect(x, y - 2, 4, 3, DEEP); p.rect(x, y - 3, 2, 1, "#6fc050")
    return p.outline(INK)


def cafe():
    """the New York Palace: the most beautiful coffee in the world, or the most expensive one"""
    p = Px(34, 40)
    wall(p, 1, 17, 32, 19, HONEY, 2); p.rect(1, 17, 32, 1, SNOWY); p.poly([(1, 17), (4, 12), (30, 12), (33, 17)], SLATE[1]); p.rect(4, 12, 27, 1, SLATE[0]); panes(p, range(5, 30, 6), (14,), 2, 2, HONEY[0])
    wall(p, 12, 9, 10, 27, HONEY, 2); cap(p, 17, 1, [1, 1, 3, 3, 5, 5, 9, 9], SLATE); p.dot(17, 0, GOLD); p.rect(11, 9, 12, 1, SNOWY); clock(p, 17, 13, GOLD)
    panes(p, (3, 6, 9, 24, 27, 30), (19, 24), 1, 3, GLASS); panes(p, (14, 19), (18, 23), 2, 4, GLASS); p.rect(1, 23, 32, 1, HONEY[1]); p.rect(1, 28, 32, 1, SNOWY)
    for x in (2, 7, 23, 28):                              # the café windows
        arch(p, x, 29, 4, 7, "#ffd98a"); p.rect(x + 1, 31, 1, 2, "#8a4a3a"); p.dot(x + 2, 34, "#8a4a3a")
    arch(p, 14, 28, 7, 8, "#ffd98a"); arch(p, 15, 29, 5, 7, DOOR)
    p.rect(1, 36, 32, 1, SNOWY); p.rect(1, 37, 32, 2, PAVING[1]); panes(p, range(4, 30, 8), (38,), 4, 1, PAVING[2])
    return p.outline(INK)


# ---------------------------------------------------------------- the bridges
def margaret():
    """Margaret Bridge, bent in the middle"""
    p = Px(50, 13)
    p.rows(1, 1, ["y..y..y..y..y..y..y..y..y..y..y..y..y..y..y..y..", "YYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY", "yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy"], dict(Y="#f3d98a", y="#c79f4a"))
    for x in (1, 13, 23, 34, 45):
        wall(p, x, 4, 4, 8, STONE); p.rect(x, 4, 4, 1, SNOWY)
    for a, b in ((5, 13), (17, 23), (27, 34), (38, 45)):
        p.rect(a, 4, b - a, 1, "#a98a4a"); p.dot(a, 5, "#a98a4a"); p.dot(b - 1, 5, "#a98a4a")
    return p.outline(INK)


def elizabeth():
    """Elizabeth Bridge, slim and white"""
    p = Px(44, 21)
    for x in (10, 32):
        p.rect(x, 1, 1, 18, SNOWY); p.rect(x + 2, 1, 1, 18, "#cfd6e4"); p.rect(x, 1, 3, 1, SNOWY)
    for i in range(1, 43):                                # the cables hang
        x = abs(i - 21.5)
        y = round(2 + 11 * (1 - (x / 10.5) ** 2)) if x < 10.5 else round(2 + (x - 10.5) * 1.05)
        p.dot(i, min(13, y), "#e9eef7")
        if i % 3 == 0 and y < 13:
            p.rect(i, y, 1, 14 - y, "#cfd6e4")
    p.rect(1, 14, 42, 2, SNOWY); p.rect(1, 16, 42, 1, "#aeb8cc")
    return p.outline(INK)


def liberty():
    """Liberty Bridge, green, with a golden bird on every top"""
    p = Px(44, 19)
    g, d, l = "#4f9a72", "#2f6b52", "#8fcfa4"
    for x in (11, 32):
        p.rect(x - 1, 4, 3, 13, g); p.rect(x + 1, 4, 1, 13, d); p.rect(x - 1, 3, 3, 1, l); p.rect(x - 1, 1, 3, 1, GOLD); p.dot(x, 2, GOLD)
    for i in range(1, 43):
        x = min(abs(i - 11), abs(i - 32))
        y = 5 + round(x * (.75 if 11 < i < 32 else .7))
        p.dot(i, y, l); p.rect(i, y + 1, 1, max(0, 13 - y), g if i % 3 == 0 else (0, 0, 0, 0)) if i % 3 == 0 else None
    p.rect(1, 13, 42, 1, l); p.rect(1, 14, 42, 1, g); p.rect(1, 15, 42, 1, d)
    return p.outline(INK)


BRIDGES = dict(margaretbridge=margaret, elizabethbridge=elizabeth, libertybridge=liberty)
SIGHTS = dict(bigparliament=parliament, budacastle=castle, bastion=bastion, basilica=basilica, opera=opera, heroes=heroes, vajdahunyad=vajdahunyad, baths=baths, synagogue=synagogue, market=market, keleti=keleti, gellert=gellert, citadella=citadella, watertower=watertower, lookout=lookout, cafe=cafe)


def sprites():
    return {n: f() for n, f in {**SIGHTS, **BRIDGES}.items()}
