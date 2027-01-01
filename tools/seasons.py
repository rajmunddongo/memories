"""What the seasons bring to the map: snow on the roofs, animals, a few surprises.

A drawing called "winter:paris" takes the place of "paris" in winter. Everything else is placed in js/seasons.js.
"""
import math

import numpy as np

from pixelkit import Px, rgb

INK = "#23204a"
P = dict(K=INK, W="#ffffff", w="#dbe6f4", s="#b4c7e0", R="#e2483d", r="#a92f3f", O="#f28a3c", o="#c9662a", Y="#ffd25a", y="#fff0b3", B="#3d8bd4", b="#2a5c9e", C="#a5e6ee", E="#4fa64a", e="#2f7a45", L="#9bd45e",
         N="#5a3825", n="#8a5a3a", T="#e0b070", t="#c28d52", S="#f3dfb0", P="#ffc2d6", p="#ee8fb2", V="#9a6bd0", v="#6b3fa0", G="#6e7699", g="#a9b0ca", M="#c9ccd8", F="#f3b98d", f="#d98f6a", k="#2b2836", H="#ff8a6b")


def art(rows, line=True, **more):
    p = Px(max(map(len, rows)) + 2, len(rows) + 2).rows(1, 1, rows, {**P, **more})
    return p.outline(INK) if line else p


def recoloured(p, change):
    q = Px(p.w, p.h)
    q.a = p.a.copy()
    for a, b in change.items():
        q.a[(p.a[..., :3] == rgb(a)).all(2) & (p.a[..., 3] > 0), :3] = rgb(b)
    return q


def lit(p, colours, box=None):
    """Only what shines by itself: drawn once more on top of the night."""
    q = Px(p.w, p.h)
    on = np.zeros((p.h, p.w), bool)
    for c in colours:
        on |= (p.a[..., :3] == rgb(c)).all(2) & (p.a[..., 3] > 0)
    if box:
        x, y, w, h = box
        inside = np.zeros_like(on)
        inside[y:y + h, x:x + w] = True
        on &= inside
    q.a[on] = p.a[on]
    return q


BULBS = ["#ff5d50", "#ffd84d", "#58c8ff", "#6fe08a", "#ff9ad0", "#fff6d8"]


# ---------------------------------------------------------------- winter
def snowed(p, deep=2, floor=True):
    """The same drawing after a night of snow: it stays on everything that is open to the sky."""
    q = Px(p.w, p.h)
    q.a = p.a.copy()
    on = p.a[..., 3] > 0
    top = np.where(on.any(0), on.argmax(0), p.h)
    ink = (p.a[..., :3] == rgb(INK)).all(2) & on
    for x in range(p.w):
        y = top[x]
        near = [abs(int(top[i]) - int(y)) for i in (x - 1, x + 1) if 0 <= i < p.w]
        if y >= p.h or len(near) < 2 or min(near) > 2:     # masts and spires stay clean
            continue
        y0 = y + (1 if ink[y, x] else 0)
        n = deep + (1 if (x * 7) % 5 < 2 else 0) - (1 if max(near) > 1 else 0)
        for j in range(n):
            if y0 + j < p.h and on[y0 + j, x] and not ink[y0 + j, x]:
                q.dot(x, y0 + j, P["W"] if j < n - 1 or n == 1 else P["w"])
    if floor:                                              # lawns and hills
        a = q.a[..., :3].astype(int)
        green = on & (a[..., 1] > a[..., 0] + 12) & (a[..., 1] > a[..., 2] + 18)
        light = a[..., 1] > 130
        rows = np.arange(p.h)[:, None] >= p.h - 7
        q.a[green & rows & light, :3] = rgb("#eef4fb")
        q.a[green & rows & ~light, :3] = rgb(P["s"])
    return q


def turned(p):
    """The same drawing with an autumn lawn."""
    q = Px(p.w, p.h)
    q.a = p.a.copy()
    a = p.a[..., :3].astype(int)
    green = (p.a[..., 3] > 0) & (a[..., 1] > a[..., 0] + 12) & (a[..., 1] > a[..., 2] + 18) & (np.arange(p.h)[:, None] >= p.h - 7)
    q.a[green & (a[..., 1] > 130), :3] = rgb("#c9b04e")
    q.a[green & (a[..., 1] <= 130), :3] = rgb("#94863c")
    return q


def snowman(f, sand=False):
    arms = [("n.........n", ".n.......n."), ("..........n", "nn.......n.")][f]
    rows = ["...KKKKK...", "...KKKKK...", "...RRRRR...", ".KKKKKKKKK.", "...WWWWw...", "..WKWWKWw..", "..WWWOOOw..", "..wWWWWww..", "...RRRRRr..", "..WWWRRWw..", ".WWKWWRWWw.", ".WWWWWWWWw.", ".WWKWWWWWw.", ".wWWWWWWww.", "..wwwwwww.."]
    p = Px(13, 17).rows(1, 9, arms, P).outline(INK).paste(art(rows), 0, 0)
    if not sand:
        return p
    p = recoloured(p, {P["W"]: "#f2da98", P["w"]: "#dcb868", P["R"]: "#3d8bd4", P["r"]: "#2a5c9e", "#8a5a3a": "#6b4a2f"})
    p.a[:5, :, 3] = 0
    p.paste(art(["..SSSSS..", "..SSSSS..", "..RRRRR..", "SSSSSSSSS"]), 1, 0)
    p.rect(4, 6, 5, 1, INK); p.dot(4, 7, INK); p.dot(8, 7, INK)      # sunglasses
    return p


def fir(f):
    """The big Christmas tree, its lights take turns."""
    p = Px(21, 29)
    p.rect(9, 24, 3, 4, P["n"]); p.rect(11, 24, 1, 4, P["N"])
    for y0, h, half in ((4, 7, 5), (9, 8, 7), (15, 10, 9)):
        for j in range(h):
            k = half * (j + 1) / h
            for i in range(-9, 10):
                if abs(i) <= k + .2 and not (j == h - 1 and i % 3 == 0):
                    p.dot(10 + i, y0 + j, "#2f8a52" if i < k * .25 - 1 else "#1f6644")
        for i in range(-half, half + 1):
            if (i + half) % 3 and abs(i) > half - 5:
                p.dot(10 + i, y0 + h - 2 + (abs(i) == half), "#eef4fb")
    p.outline(INK)
    n = 0
    for y in (8, 12, 15, 19, 22):
        k = (y - 3) * .42
        for i in np.arange(-k + 1, k, 3.0):
            x = int(round(10 + i + y % 2))
            if p.a[y, x, 3] and abs(x - 10) < k:
                p.dot(x, y, (("#c23a4a", "#b98a3a", "#3b7fb8", "#b9628f") if (n + f) % 3 == 0 else ("#ff5d50", "#ffd84d", "#58c8ff", "#ff9ad0"))[n % 4])
                if (n + f) % 3:
                    p.dot(x, y - 1, "#fff6d8")
                n += 1
    return p.paste(Px(21, 29).rows(8, 0, ["..Y..", ".YyY.", "YyWyY", ".YYY.", ".Y.Y."], P).outline(INK), 0, 0)


def hill():
    """A hill for the sledge, which is a drawing of its own."""
    p = Px(26, 14)
    Y, X = np.mgrid[0:14, 0:26]
    top = np.round(12 - 9.5 / (1 + np.exp((X - 11) / 3.2)))
    top = np.where(X < 4, np.maximum(top, np.round(2 + (4 - X) * 1.6)), top)
    for deep, c in ((0, P["W"]), (2, P["w"]), (5, P["s"])):
        p.fill((Y >= top + deep) & (Y < 13), c)
    return p.outline(INK)


def rider(f):
    return art([["..RR...", ".RRRR..", ".FFFF..", ".BBBB..", "BBBBBnn", "nnnnnn.", ".n..n.."], ["RR.....", "RRR....", "FFF....", "BBBB...", "BBBBnn.", "nnnnnn.", ".n..n.."]][f])


def piste(season="winter"):
    """The slope at Murau, next to the Austrian mountain. MOVES.ski in js/map.js knows the same curve. Without snow a cow lives there."""
    W, w, s = dict(winter=(P["W"], P["w"], P["s"]), spring=("#c3e683", "#93cb5b", "#6bab42"), summer=("#a3d660", "#79ba47", "#589838"), autumn=("#e6bd62", "#ca9643", "#a67533"))[season]
    p = Px(28, 17)
    top = lambda x: 15 - 8 * ((min(max(x, 1), 26) - 1) / 25) ** 1.15
    for x in range(1, 27):
        y = round(top(x)) - (2 if x in (13, 14) else 1 if x in (15, 16) else 0)      # with a little jump
        p.rect(x, y, 1, 16 - y, W); p.rect(x, y + 3 + x % 3 // 2, 1, max(0, 13 - y - x % 3 // 2), w); p.rect(x, y + 6, 1, max(0, 10 - y), s)
    p.outline(INK)
    if season != "winter":
        p.rows(14, 2, ["......b.b", ".wwbbwwww", "bwwbbwwKw", ".wwwwwwpp", ".K.K..K.K"], {"w": "#ffffff", "b": "#8a5a3c", "K": INK, "p": "#f0a58e"})
        return p
    for x, c in ((20, "R"), (8, "B")):                    # two gates, too thin for an outline
        y = round(top(x))
        p.rect(x, y - 6, 1, 6, INK); p.rect(x + 1, y - 6, 3, 2, P[c]); p.rect(x + 1, y - 4, 2, 1, P[c])
    return p


def ski(who, f):
    """me: he can really do it; green: she has just started. Both go down to the left."""
    a, b, c = dict(me=("N", "k", "R"), green=("W", "E", "Y"))[who]
    return art([["..HHH....", ".HHHHH...", ".CFFF....", "..JJJ....", ".JJJJJF..", "F.JJJ..G.", "G.bbb...G", "G.b.bbSS.", ".GbSSS...", "SSSS....."],
                [".........", "..HHH....", ".HHHHH...", ".CFFF....", ".JJJJJ...", "FJJJJJFG.", "..bbbb..G", "..b.bbSS.", "..bSSS...", "SSSS....."]][f], H=P[a], J=P[b], S=P[c], b="#3a4a7a")


def pond():
    p = Px(26, 11)
    p.ellipse(12.5, 5, 12, 4.6, "#eef4fb"); p.ellipse(12.5, 5, 10.6, 3.6, "#9fd3ea"); p.ellipse(12.5, 4.6, 10, 3, "#c4e8f5")
    for x, y, w in ((5, 4, 4), (12, 3, 5), (15, 6, 5), (8, 6, 3)):
        p.rect(x, y, w, 1, "#ffffff")
    return p


def skater():
    return art(["..RR...", ".RRRR..", ".kFFF..", "..YYY..", ".VVVVF.", "FVVV...", "..vv...", ".vv.vv.", "GG...GG"])


def robin(f):
    bird = [["..nnn..", ".nKnn..", "ORRRnn.", ".RRRnnn", ".WRnn..", "..k.k.."], ["..nnn..", "..nnKn.", ".nnRRRO", "nnnRRR.", "..nnRW.", "..k.k.."]][f]
    box = ["..WWWW..", ".WWWWWW.", "WWWWWWWW", "wRRRRRRr", ".RRRRRr.", ".RkkkRr.", ".RRRRRr.", ".RWWRRr.", ".RWWRRr.", ".RRRRRr.", ".RRRRRr.", ".RRRRRr.", ".kkkkkk."]
    return Px(12, 21).paste(art(box), 1, 6).paste(art(bird), 1, 0)


def floe(w, h=6):
    p = Px(w, h)
    Y, X = np.mgrid[0:h, 0:w]
    r = np.random.default_rng(w)
    edge = (np.abs(X - (w - 1) / 2) <= (w - 1) / 2 - np.abs(Y - 1.2) * 1.3)
    p.fill(edge & (Y < h - 2), "#ffffff"); p.fill(edge & (Y == h - 3), "#dbe6f4"); p.fill(edge & (Y >= h - 2), "#8fb9d6")
    for _ in range(w // 5):
        p.rect(int(r.integers(3, w - 5)), int(r.integers(0, h - 3)), 3, 1, "#dbe6f4")
    return p


def penguin(f):
    """Lost, but he brought his suitcase."""
    p = Px(20, 17).paste(floe(20, 6), 0, 11)
    q = art([".kkk..", "kkkkk.", "kWkWk.", "kWOOk.", "kWWWk.", "kWWWkk", "kWWWkk", "kWWWk.", ".O.O.."] if not f else [".kkk..", "kkkkk.", "kWkWk.", "kWOOk.", "kWWWkk", "kWWWk.", "kWWWk.", "kWWWk.", ".O.O.."])
    p.paste(q, 4, 3)
    return p.paste(art([".kk.", "nnnn", "nTTn", "nnnn"]), 11, 8)


def bear(f):
    p = Px(26, 18).paste(floe(26, 7), 0, 11)
    head = ["............", "...........W", ".........WWWW", ".WWWWWWWWWKWWk", "WWWWWWWWWWWWWW", "WWWWWWWWWWwww.", "WWWWWWWWWW....", "wWWWwwwWWW....", "WWw...wWWw....", "WWw...wWW....."]
    if f:
        head = [".............", ".............", "..............", ".WWWWWWWW.W...", "WWWWWWWWWWWWW.", "WWWWWWWWWWWKWk", "WWWWWWWWWWWWWW", "wWWWwwwWWWwww.", "WWw...wWWw....", "WWw...wWW....."]
    return p.paste(art([r.ljust(14, ".") for r in head], W="#fffdf4", w="#dcdccb"), 5, 1)


def sleigh(f):
    """Two reindeer and a full sleigh. Only seen on a few nights of the year."""
    deer = art(["n.n.....", ".nn.....", "..Tn....", "RTTT....", "..TTTTT.", "..TTTTT.", "..T...T.", (".T...T..", "...T...T")[f]], T="#b9774a")
    p = Px(44, 16).paste(deer, 0, 4).paste(deer, 11, 4)
    p.paste(art(["......RR....", ".....RRRW...", "Y....FFF.nnn", "Y....WWWnnnn", "RY...RRRnnnn", "RRRRRRRRRRRR", ".RRRRRRRRRR.", "..Y....Y....", "YYYYYYYYYYY."]), 26, 2)
    p.line(10, 9, 27, 8, "#ffd25a")
    return p


def lit_moose(f, moose):
    """Somebody hung lights in his antlers."""
    p = Px(moose.w, moose.h + 1).paste(moose, 0, 1)
    for i, (x, y) in enumerate(((1, 1), (3, 1), (9, 1), (11, 1), (2, 3), (10, 3))):
        p.dot(x, y, ("#ff5d50", "#ffd84d", "#58c8ff")[(i + f) % 3])
    return p


def scarfed_camel(camel):
    """It gets down to 12 degrees in the Sahara."""
    p = Px(camel.w, camel.h)
    p.a = camel.a.copy()
    p.rect(10, 4, 2, 1, P["R"]); p.rect(10, 5, 1, 3, P["r"]); p.rect(9, 4, 1, 1, P["R"])
    return p


# ---------------------------------------------------------------- spring
def stork(f):
    """Back from Africa; now and then he throws his head back and clatters."""
    return art([["..WWW.....", "..WKWW....", "RRRRWW....", "....WW....", "....WWWW..", "....WWWWk.", "....WWWkkk", ".....WWkk.", "......R...", "......R...", "......R...", ".....RR..."],
                [".....R....", ".....R....", "....WRW...", "....WWWW..", "......WW..", "....WWWW..", "...WWWWWk.", "...WWWWkkk", "....WWWkk.", "......R...", "......R...", ".....RR..."]][f])


def cherry():
    p = Px(25, 25)
    p.poly([(11, 24), (10, 15), (7, 11), (9, 10), (12, 14), (15, 9), (17, 10), (14, 15), (14, 24)], P["n"]); p.rect(13, 15, 1, 9, P["N"])
    r = np.random.default_rng(6)
    q = Px(25, 25)
    for x, y, k in ((12, 6, 6), (6, 10, 5), (18, 9, 5.4), (12, 11, 5), (8, 6, 4), (17, 5, 4)):
        q.ellipse(x, y, k, k * .8, P["P"])
    m = q.a[..., 3] > 0
    Y, X = np.mgrid[0:25, 0:25]
    q.fill(m & ((X - 12) * .5 + (Y - 8) > 2.4), P["p"])
    for _ in range(80):
        x, y = int(r.integers(1, 24)), int(r.integers(0, 17))
        if m[y, x]:
            q.dot(x, y, "#ffffff" if r.random() < .55 else "#ffd9e4" if r.random() < .5 else "#d96c98")
    p.outline(INK); q.outline(INK)
    p.paste(q, 0, 1)
    for x, y in ((3, 23), (6, 24), (8, 22), (16, 24), (18, 23), (21, 24), (20, 21)):   # what has fallen already
        p.dot(x, y, P["P"] if x % 2 else P["p"])
    return p


def bunny(f):
    return art(["n.n....", "n.n....", "nnn....", "KnnTT..", "PnnTTT.", ".TTTTTW", ".TT.TT."] if not f else ["nn.....", ".nn....", "KnnTTT.", "PnnTTTW", ".TTTTT.", "T....TT", "......."], n="#c9a07a", T="#c9a07a")


def lamb(f):
    return art([".....WWW.", "kk.WWWWWW", "Fk.WWWWWW", "kkWWWWWWw", "..WWWWWww", "...k..k..", "...k..k.."] if not f else [".....WWW.", "...WWWWWW", "...WWWWWW", "kkWWWWWWw", "KkWWWWWww", "kk.k..k..", "...k..k.."])


EGGS = [("#e2483d", "#ffd25a"), ("#3d8bd4", "#ffffff"), ("#ffd25a", "#e2483d"), ("#9a6bd0", "#ffc2d6"), ("#4fa64a", "#fff0b3"), ("#f28a3c", "#a5e6ee")]


def egg(i):
    a, b = EGGS[i]
    return art([".aa.", "aaaa", "baba", "abab", "aaaa", ".aa."], a=a, b=b)


# ---------------------------------------------------------------- summer
def sunflower(f):
    p = Px(15, 18)
    p.rect(7, 10, 1, 7, P["E"]); p.rect(6, 10, 1, 7, P["e"]); p.rows(2, 13, ["EE...", ".EEE.", "..eE."], P); p.rows(8, 14, ["..EE", "EEe."], P)
    p.outline(INK)
    head = Px(15, 18)
    for i in range(12):
        a = i * math.pi / 6 + (.2 if f else 0)
        head.ellipse(7 + math.cos(a) * 4.5, 6 + math.sin(a) * 4.5, 1.5, 1.5, "#ffd23a" if i % 2 else "#f2b02a")
    head.ellipse(7, 6, 3.7, 3.7, "#a8702a")
    head.outline(INK)
    head.rect(3, 4, 9, 1, INK); head.rect(4, 5, 3, 1, INK); head.rect(8, 5, 3, 1, INK); head.dot(5, 5, "#a5e6ee"); head.dot(9, 5, "#a5e6ee"); head.rect(5, 8, 5, 1, "#ffffff"); head.dot(5, 7, INK); head.dot(9, 7, INK)
    return p.paste(head, 0, 0)


def camp(f):
    p = Px(29, 17)
    tent = Px(29, 17)
    tent.poly([(1, 14), (9, 2), (17, 14)], "#f28a3c"); tent.poly([(9, 2), (12, 2), (20, 14), (17, 14)], "#c9662a"); tent.poly([(6, 14), (9, 7), (12, 14)], "#5a3825"); tent.poly([(9, 7), (12, 14), (10, 14)], "#8a5a3a"); tent.line(9, 1, 11, 1, P["n"])
    p.paste(tent.outline(INK), 0, 0)
    fire = [["...Y..", "..YO..", ".OYYO.", ".OYyO.", "OYyyYO", "nTnnTn"], ["..Y...", "..OY.O", ".YYOY.", "OYyYO.", "OYyyYO", "nTnnTn"]][f]
    return p.paste(art(fire), 21, 8)


def beach(c, towel=True):
    a, b = dict(R=("#e2483d", "#a92f3f"), B=("#3d8bd4", "#2a5c9e"), Y=("#f2b02a", "#c9862a"))[c]
    p = Px(19, 15)
    p.rect(6, 5, 1, 9, "#fff6df"); p.rect(7, 5, 1, 9, "#8a5a3a")
    if towel:
        p.rows(9, 10, [".ccWWcc", "ccWWcc.", "cWWcc.."], dict(W="#ffffff", c=a))
        p.paste(art(["Rw", "wB"]), 1, 11)
    return p.paste(art(["....aWa....", "..aaWWWbb..", ".aaaWWWbbb.", "aaaWWWWWbbb", "a..W...W..b"], a=a, b=b), 1, 0)


def dolphin(f):
    """0 on the way up, 1 at the top, 2 on the way down."""
    rows = [["........DD.", "......DDKDD", ".....DDDDDD", "..d.DDDDWW.", "..dDDDDWW..", "..DDDDWW...", ".DDDWW.....", "DDDW.......", "DDD........", "D.D........"],
            [".....dd......", "....dDDDD....", "..DDDDDDDDD..", ".DDDDDDDDKDD.", "DDDDWWWWWDDDD", "DDW.....WWW..", "DDD..........", "D.D.........."],
            ["D.D........", "DDD........", "DDDW.......", ".DDDWW.....", "..DDDDWW...", "..dDDDDWW..", "..d.DDDDWW.", ".....DDDDDD", "......DDKDD", "........DD."]][f]
    return art(rows, D="#5f86b8", d="#456a9c", W="#e8f1fb")


def bottle(f):
    """Somebody has written."""
    p = art([".CCCCCC....", "CSSSSSCCCnn", "CTSTSSCCCnn", "cccccccc..."], C="#a8e6d0", c="#6fbfa8", S="#fff6df", T="#b98a5a")
    q = Px(17, 8).paste(p, 2, 1 - f)
    q.rect(0, 6, 17, 2, "#8adccb"); q.rect(3 + 2 * f, 7, 8, 1, "#e6fbf6"); q.dot(0, 6, "#e6fbf6"); q.dot(16, 6, "#e6fbf6")
    return q


def cart(kind):
    """An ice cream cart in summer, roasted chestnuts in winter."""
    p = Px(19, 19)
    ice = kind == "ice"
    p.rect(3, 4, 1, 7, "#fff6df"); p.rect(15, 4, 1, 7, "#fff6df"); p.rect(2, 10, 15, 5, "#fff3d6" if ice else "#8a5a3a"); p.rect(2, 13, 15, 2, "#a5e6ee" if ice else "#5a3825"); p.outline(INK)
    p.ellipse(5, 15.5, 2.1, 2.1, INK); p.ellipse(13, 15.5, 2.1, 2.1, INK); p.dot(5, 15, "#c9ccd8"); p.dot(13, 15, "#c9ccd8"); p.dot(5, 16, "#c9ccd8"); p.dot(13, 16, "#c9ccd8")
    a, b = ("#f49aa8", "#ffffff") if ice else ("#e2483d", "#fff3d6")
    roof = Px(19, 19)
    for x in range(17):
        roof.rect(1 + x, 2 if 1 < x < 15 else 3, 1, 4 if (x // 2) % 2 else 3, a if (x // 2) % 2 == 0 else b)
    p.paste(roof.outline(INK), 0, 0)
    if ice:
        for x, c in ((6, "#f49aa8"), (9, "#fff3d6"), (12, "#8a5a3a")):
            p.rect(x, 8, 2, 2, c)
        p.rows(7, 11, [".P.", "TTT", ".T."], P)
    else:
        p.rect(6, 8, 8, 2, "#3a3560"); p.rect(7, 7, 2, 1, "#6b3f24"); p.rect(10, 7, 2, 1, "#6b3f24"); p.dot(8, 11, "#ffd25a"); p.dot(10, 11, "#f28a3c")
    return p


def holiday():
    """An English summer: it rains, and only the duck does not mind."""
    p = Px(24, 17)
    p.ellipse(15, 14, 7.5, 2.2, "#7fc4de"); p.rect(10, 14, 4, 1, "#d6f2fb"); p.rect(17, 15, 4, 1, "#d6f2fb")
    return p.paste(beach("Y", False), 0, 0).paste(art([".YY..", "OYKY.", ".YYYY", "YYYYY", ".YYY."]), 13, 8)


# ---------------------------------------------------------------- autumn
def scarecrow(f):
    p = Px(19, 18)
    p.rect(8, 9, 2, 8, P["n"]); p.rect(1, 7, 16, 1, P["n"]); p.outline(INK)
    p.paste(art(["...TTTT...", "TTTTTTTTTT", "..SKSSKS..", "..SSSSSS..", "...SrrS...", "YRRRRRRRRY", "..RrRRrR..", "..RRYRRR..", "..BBBBBB..", "..BB..BB..", "..YY..YY.."]), 3, 2)
    return p.paste(art(["k...k", ".kkk.", "Okkk.", "..k.."] if f else [".kk..", "Okkk.", ".kkkk", "..k.."]), 12, 0 if f else 2)     # the crow is not impressed


def leaves(p, x0, w, y, h, seed=1, n=70):
    """A heap of leaves."""
    r = np.random.default_rng(seed)
    q = Px(p.w, p.h)
    for _ in range(n):
        u = r.random()
        k = h * math.sin(math.pi * u) ** .7
        q.rect(int(x0 + u * (w - 2)), int(y - r.random() * k), 2, 1 + int(r.random() < .3), ["#e8812f", "#f0a637", "#d24a30", "#e9c23f", "#b9551f"][int(r.integers(0, 5))])
    q.a[y + 1:] = 0
    return p.paste(q.outline(INK), 0, 0)


def hedgehog(f):
    """0 asleep under the leaves, 1 almost awake, 2 awake."""
    p = Px(20, 13)
    if f:
        p.paste(art(["...n.n.n..", ".nnNnNnNn.", "nNnNnNnNnn", "FFnnNnNnNn", "KFFnNnNnnn", "FFFFnnnnn."]), 2, 3 if f == 1 else 1)
    return leaves(p, 1, 18, 11, 6 if f < 2 else 3.4, 4)


def squirrel(f):
    return art([".oo........", "oOOo...o.o.", "oOOOo..OOO.", ".oOOO..OKOO", "..OOO..OOO.", ".oOOo.OOTT.", (".oOOOOOOTnN", ".oOOOOOOTT.")[f], ("..OOOOOOTnN", "..OOOOOOnN.")[f], "...OOOOTT..", "...OO.OOO.."], O="#d9682c", o="#a8481f", T="#ffe2bd", n="#c28d52")


def barrel():
    p = Px(21, 15)
    q = art([".nnnnnnnn.", "GGGGGGGGGG", "nTnnTnnTnN", "nTnnTnnTnN", "nTnnTnnTnN", "GGGGGGGGGG", "nTnnTnnTnN", ".nTnnTnnN."])
    p.paste(q, 0, 3)
    g = art(["...e...", ".E.eEE.", "VvVvVv.", ".VvVvV.", ".vVvVv.", "..VvV..", "...v..."])
    return p.paste(g, 11, 4)


def pumpkin(f):
    """f: with a candle inside."""
    p = Px(18, 13).paste(art(["....ee.....", "....e......", ".OOoOOoOO..", "OOoOOOOoOO.", "OOoOOOOoOo.", "OOoOOOOoOo.", "OOoOOOOoOo.", ".OoOOOOoo.."]), 0, 2)
    p.rows(2, 6, ["#...#", ".....", "#.#.#", ".###."], {"#": "#fff0b3" if f else "#5a2a18"})
    return p.paste(art([".e...", "OoOo.", "OoOOo", "OoOo."]), 10, 6)


def bat(f):
    return art(["k...k...k", "kk.kkk.kk", "kkkkkkkkk", ".kk.k.kk.", ".k.....k."] if not f else ["...k.k...", "...kkk...", ".kkkkkkk.", "kk.kkk.kk", "k...k...k"], False, k="#2b2440")


def kite():
    p = Px(13, 15)
    p.poly([(6, 1), (11, 6), (6, 13), (1, 6)], "#e2483d"); p.poly([(6, 1), (11, 6), (6, 6)], "#ffd25a"); p.poly([(1, 6), (6, 6), (6, 13)], "#3d8bd4"); p.line(6, 1, 6, 13, "#fff6df"); p.line(1, 6, 11, 6, "#fff6df")
    return p.outline(INK)


def mushrooms():
    return art([".RRR.....", "RWRRR....", "RRRWR.RR.", ".SSS.RWRR", ".SS..RRRR", ".SS...SS.", ".SS...SS."])


# ---------------------------------------------------------------- guests: they fly over the map now and then
def postbird(f):
    """The stork again, this time at work."""
    up = ["......kk............", "......kWk...........", ".......WWk..........", ".......WWWk.........", "........WWW.........", "........WWW..WWW....", ".kWWWWWWWWWWWWKWRRR.", "kkkWWWWWWWWWWW...yyy", "RRRR..WWWW......yRRy", "................yyyy"]
    down = ["....................", "....................", "....................", "....................", "....................", ".............WWW....", ".kWWWWWWWWWWWWKWRRR.", "kkkWWWWWWWWWWW...yyy", "RRRR.WWWWW......yRRy", "......WWWW......yyyy", "......WWWk..........", "......WWk...........", "......kk............"]
    rows = down if f else up + ["...................."] * 3
    return art(rows)


TINY = {  # letters for the banner, as low as they get
    "A": "010101111101101", "E": "111100110100111", "H": "101101111101101", "L": "100100100100111", "O": "111101101101111", "R": "110101110101101", "S": "011100010001110", "U": "101101101101111",
    "Y": "101101010010010", "!": "11101", "M": "1000111011101011000110001", "N": "10011101101110011001", " ": "00000"}


def written(text):
    """A text as dots, each with the middle of its letter; accents stand above the letters."""
    out, x = [], 0
    for ch in text:
        plain = {"Á": "A", "Ó": "O"}.get(ch, ch)
        bits = TINY[plain]
        w = len(bits) // 5
        out += [(x + i % w, 2 + i // w, x + w // 2) for i, b in enumerate(bits) if b == "1"]
        if plain != ch:
            out += [(x + 2, 0, x + w // 2), (x + 1, 1, x + w // 2)]
        x += w + 1
    return out, x - 1


def biplane(f, text):
    dots, w = written(text)
    p = Px(w + 32, 17)
    cloth = Px(w + 32, 17)
    wave = lambda x: round(1.1 * math.sin((x + f * 7) / 4.6))
    for x in range(w + 6):
        cloth.rect(1 + x, 4 + wave(x), 1, 10, "#fff6df")
    cloth.outline(INK)
    for x, y, middle in dots:
        cloth.dot(4 + x, 5 + y + wave(middle + 3), "#e2483d")
    p.paste(cloth, 0, 0)
    for x in range(w + 8, w + 15):
        p.dot(x, 9 + wave(x) // 2, "#fff6df")
    body = [".....RRRRRRRR....", ".......n..n......", "R......nFkn......", "RR...RRRRRRRR....", "RRRRRRRRRRRRRRY..", ".WWrrrrrrrrrrrY..", ".....n....n......", ".....RRRRRRRR....", "......kk.kk......"]
    p.paste(art(body), w + 13, 3)
    for y in range(4 if f else 5, 14 if f else 12):
        p.dot(w + 30, y, "#dbe6f4" if f else "#a9b0ca")
    return p


def ufo(f):
    return art([".......CCCCC.......", "......CCEKECC......", ".....CCCEEECCC.....", "...ggggggggggggg...", ".ggggggggggggggggg.", "GG1GG2GG1GG2GG1GG2G", "..GGGGGGGGGGGGGGG..", "......GGGGGGG......"], **{"1": "#ffd25a" if f else "#e2483d", "2": "#e2483d" if f else "#ffd25a", "E": "#9bd45e"})


def witch(f):
    rows = ["......kk...........", ".....kkk...........", ".....vvvv..........", "...kkkkkkkk........", "....OOEEEE.........", "...OOOEKEE.........", "..OO..EEEEE........", "....kkkkk..........", "...kkkkkkkEE.......", "..kkkkkkk..........", "TT.nnnnnnnnnnnnnnnn", "TTTTkkkk...........", "TT...RR............" if f else "TT..RR............."]
    return art(rows, E="#9bd45e", k="#3a3560")


def umbrella(f):
    """Somebody's cat, gone with the wind."""
    rows = ["......K......", "....RRYRR....", "..RRRRYRRRR..", ".RRRRYYYRRRR.", "RRRRRYYYRRRRR", "R..R..n..R..R", "......n......", "....O.n.O....", "....OOnOO....", "....OOOOO....", "....OKOKO....", "....OOPOO....", ".....OOO.....", ".....OoO..O..", ".....OOOOO...", "....OO.OO....", "....O...O...."] if not f else \
           ["......K......", "....RRYRR....", "..RRRRYRRRR..", ".RRRRYYYRRRR.", "RRRRRYYYRRRRR", "R..R..n..R..R", "......n......", "....O.n.O....", "....OOnOO....", "....OOOOO....", "....OKOKO....", "....OOPOO....", ".....OOO.....", "..O..OoO.....", "...OOOOO.....", "....OO.OO....", ".....O..O...."]
    return art(rows)


def chute():
    q = Px(11, 9).paste(art(["...RWR...", ".RRRWWWR.", "RRRWWWRRR"]), 0, 0)
    for i in range(4):
        q.dot(1 + i, 5 + i, INK); q.dot(9 - i, 5 + i, INK)
    return q


def gift():
    return art([".YY.YY.", "..YYY..", "BBBYBBB", "BBBYBBB", "YYYYYYY", "bbbYbbb", "bbbYbbb"])


def letter():
    return art(["WWWWWWWWW", "WgWWWWWgW", "WWgWWWgWW", "WWWgRgWWW", "WWWWWWWWW", "wwwwwwwww"])


# ---------------------------------------------------------------- all year
def heart():
    return art([".R.R.", "RHRRR", "RRRRR", ".RRR.", "..R.."])


def sign(season):
    """The four buttons of the hidden menu."""
    if season == "winter":
        return art([".....B.....", "...B.B.B...", "....BBB....", ".B...B...B.", "..B..B..B..", "BBBBBCBBBBB", "..B..B..B..", ".B...B...B.", "....BBB....", "...B.B.B...", ".....B....."], False, B="#3f86c6", C="#a5e6ee")
    return art({"spring": ["...PPP...", ".PPPpPPP.", "PPPPpPPPP", "PPPpYpPPP", ".PpYYYpP.", "..PpYpP..", ".PPPpPPP.", ".PPP.PPP.", "..P...P.."],
                "summer": ["RRRRRRRRRRR", "RRkRRRRRkRR", "WRRRRkRRRRW", "EWRRRRRRRWE", ".EWRRRRRWE.", "..EWWWWWE..", "...EEEEE..."],
                "autumn": ["....O....", "...OOO...", ".O.OoO.O.", "OOOOoOOOO", ".OOOoOOO.", "..OOoOO..", ".OOOoOOO.", "..O.o.O..", "....n....", "....n...."]}[season])


def house(home, season, f, lights=0):
    """Our house with the season on it."""
    p = Px(home.w, home.h)
    p.a = home.a.copy()
    if season == "winter":
        p = snowed(p, 3, False)
        for x in range(1, 25):                             # the lawn
            for y in (24, 25):
                if p.a[y, x, 3]:
                    p.dot(x, y, "#ffffff" if y == 24 else P["s"])
        for x, y in ((3, 23), (22, 23), (23, 22)):
            p.dot(x, y, "#ffffff")
        for x, y, c in ((8, 15, "#2a5c9e"), (9, 14, "#e2483d")):      # the skis, ready next to the door
            p.rect(x, y, 1, 24 - y, c)
        for x in range(3, 23, 1):                          # icicles, or lights on the days around Christmas
            if lights:
                if x % 2:
                    p.dot(x, 14, ["#ff5d50", "#ffd84d", "#58c8ff", "#6fe08a"][(x // 2 + lights) % 4])
            elif x % 3 == 0:
                p.dot(x, 14, "#ffffff"); p.dot(x, 15, "#cfe4f6") if x % 2 else None
    if season == "spring":
        p.paste(art(["WW....", "RW....", "WWWW..", "nTnTnT", ".nTnT."] if f else ["WW....", "WR....", "WWWW..", "nTnTnT", ".nTnT."]), 5, 1)     # somebody moved in on the roof
        for i, x in enumerate(range(5, 8)):
            p.dot(x, 20, ("#f48fb4", "#ffffff", "#ffd23a")[i]); p.dot(x + 11, 20, ("#ffd23a", "#f48fb4", "#ffffff")[i])
        for x, c in ((2, "#f48fb4"), (4, "#ffd23a"), (15, "#ffffff"), (21, "#e2483d"), (23, "#f48fb4")):
            p.dot(x, 23, c)
    if season == "autumn":
        for x, y in ((4, 13), (4, 14), (5, 15), (4, 16), (4, 18), (4, 19), (4, 21), (5, 22), (6, 13), (8, 15), (7, 14), (9, 14)):
            p.dot(x, y, "#d24a30" if (x + y) % 2 else "#e8812f")
        for x in range(1, 25):
            if p.a[24, x, 3]:
                p.dot(x, 24, "#c9b04e" if x % 4 else "#e8812f"); p.dot(x, 25, "#94863c")
        p.rows(5, 21, ["Oo", "OO"], P)
    return p


SNOWED = ["amsterdam", "brandenburg", "paris", "prague", "vasa", "london", "castle", "church", "hillcastle", "chapel", "lakechurch", "bran", "orava", "krakow", "crayfish", "peak", "basalt", "moose", "engine", "engine-right", "carriage", "dutchmill0", "dutchmill1", "portofino"]


def sprites(s):
    """s: the drawings there already are."""
    o = {}
    for n in SNOWED:
        o["winter:" + n] = snowed(s[n], 1 if s[n].h < 12 else 2)
    for n in ("orava", "bran", "peak", "castle", "hillcastle", "lakechurch", "hohewand"):
        o["autumn:" + n] = turned(s[n])
    for i in range(2):
        o[f"snowman{i}"], o[f"sandman{i}"] = snowman(i), snowman(i, True)
        o[f"robin{i}"], o[f"penguin{i}"], o[f"bear{i}"], o[f"sleigh{i}"], o[f"rider{i}"] = robin(i), penguin(i), bear(i), sleigh(i), rider(i)
        o[f"stork{i}"], o[f"bunny{i}"], o[f"lamb{i}"] = stork(i), bunny(i), lamb(i)
        o[f"sunflower{i}"], o[f"camp{i}"], o[f"bottle{i}"] = sunflower(i), camp(i), bottle(i)
        o[f"scarecrow{i}"], o[f"squirrel{i}"], o[f"pumpkin{i}"], o[f"bat{i}"] = scarecrow(i), squirrel(i), pumpkin(i), bat(i)
        for q in ("winter", "spring", "autumn"):
            o[f"{q}:home{i}"] = house(s[f"home{i}"], q, i)
        o[f"xmas:home{i}"] = house(s[f"home{i}"], "winter", i, 1 + i)
    for i in range(3):
        o[f"fir{i}"], o[f"xmoose{i}"], o[f"dolphin{i}"], o[f"hedgehog{i}"] = fir(i), lit_moose(i, s["moose"]), dolphin(i), hedgehog(i)
    o["bunny-left0"], o["bunny-left1"] = o["bunny0"], o["bunny1"]
    o["bunny-right0"], o["bunny-right1"] = o.pop("bunny0").flipped(), o.pop("bunny1").flipped()
    o["piste"] = piste()
    for when in ("spring", "summer", "autumn"):
        o[when + ":piste"] = piste(when)
    for i in range(2):
        o[f"ski-me{i}"], o[f"ski-green{i}"] = ski("me", i), ski("green", i)
    o["skater"], o["pond"], o["hill"], o["chestnuts"] = skater(), pond(), hill(), cart("nuts")
    o["skater-left"] = o["skater"].flipped()
    o["winter:camel"] = scarfed_camel(s["camel"])
    o["cherry"], o["icecream"], o["holiday"], o["barrel"], o["kite"], o["mushrooms"], o["heart"] = cherry(), cart("ice"), holiday(), barrel(), kite(), mushrooms(), heart()
    for i in range(2):
        o[f"postbird{i}"], o[f"ufo{i}"], o[f"witch{i}"], o[f"umbrella{i}"] = postbird(i), ufo(i), witch(i), umbrella(i)
        o[f"banner{i}:en"], o[f"banner{i}:hu"] = biplane(i, "HELLO SUMMER!"), biplane(i, "HELLÓ NYÁR!")
    o["chute"], o["gift"], o["letter"] = chute(), gift(), letter()
    for q in ("winter", "spring", "summer", "autumn"):
        o["season:" + q] = sign(q)
    for c in "RBY":
        o["beach" + c] = beach(c)
    for i in range(6):
        o[f"egg{i}"] = egg(i)
    # what shines at night
    for i in range(3):
        o[f"lit:fir{i}"], o[f"lit:xmoose{i}"] = lit(o[f"fir{i}"], BULBS + [P["Y"], P["y"], P["W"]], None), lit(o[f"xmoose{i}"], BULBS)
        o[f"lit:fir{i}"].a[7:][(o[f"lit:fir{i}"].a[7:, :, :3] == rgb(P["W"])).all(2)] = 0      # but not the snow
    for i in range(2):
        o[f"lit:camp{i}"], o[f"nightbat{i}"] = lit(o[f"camp{i}"], [P["Y"], P["y"], P["O"]], (21, 0, 8, 17)), recoloured(o[f"bat{i}"], {"#2b2440": "#8a7bd0"})
        for n in ("home", "winter:home", "spring:home", "autumn:home", "xmas:home"):
            h = o.get(f"{n}{i}", s.get(f"{n}{i}"))
            q = lit(h, BULBS) if n == "xmas:home" else Px(h.w, h.h)
            for x in (5, 16):                              # somebody is home
                q.rect(x, 17, 3, 3, "#ffc860"); q.rect(x + 1, 17, 1, 3, "#fff0b3")
            o[f"lit:{n}{i}"] = q
    o["lit:pumpkin1"], o["lit:chestnuts"] = lit(o["pumpkin1"], ["#fff0b3", P["O"]]), lit(o["chestnuts"], [P["Y"], P["O"]])
    return o


if __name__ == "__main__":
    from sprites import all_sprites
    o = sprites(all_sprites())
    print(len(o), "drawings for the seasons")
