"""Animals and folk-tale wonders for the map of Hungary: small surprises, each with a story of its own."""
import math

from pixelkit import Px
from seasons import P, art

INK = "#23204a"


# ---------------------------------------------------------------- out of the fairy tales
def palace(f):
    """It spins on a duck's leg: the golden tower is the axis, the red ones ride around it, and the foot stays put."""
    c = {**P, "u": "#dd9a2e", "w": "#cdd6ea", "O": "#ffab3d", "o": "#d2612a", "D": "#34406e"}
    foot = ["..........Oo..........", "..........Oo..........", ".........OOoo.........", "..........Oo..........", ".........OOOo.........", "........OoOOoO........", "......OOooOOooOO......", "....OOooooOOooooOO....", "..OOOooooOOOOooooOOO..", "..OOOo..oOOOOo..oOOO.."]
    red = [["...nYYY", "...nYY.", "...n..."], ["...nYY.", "...nYYY", "...n..."]][f % 2] + ["...R...", "..RRr..", "..RRr..", ".RRRrr.", ".RRRrr.", "RRRRrrr", ".WWWww.", ".WDWww.", ".WDWww.", ".WWWww.", ".WWWww.", ".WDWww.", ".WDWww.", ".WWWww."]
    gold = [["....nRRRR", "....nWWWW", "....nEEEE", "...Yu...."], ["....nRR..", "....nWWRR", "....nEEWW", "...Yu..EE"]][f % 2] + ["...Yu...", "..YYuu..", "..YYuu..", ".YYYuuu.", "YYYYuuuu", ".WWWWww.", ".WDWDww.", ".WDWDww.", ".WWWWww."]
    hall = [["RRRRRRRYYRRRRRrr", "RRRRRRYWWYRRRrrr", "WWWWWYWNNWYWWWww", "WWWWWWNNNNWWWWww", "WWWWWWNNNNWWWWww", "WWWWWWNNNNWWWWww"],
            [".RRRRRRRRRRRRrr.", ".RRRRRRRRRRRYrr.", ".WWWWWWWWWwYNYw.", ".WWDWWDWWWwNNww.", ".WWDWWDWWWwNNww.", ".WWWWWWWWWwNNww."],
            ["RRRRRRRRRRRRRRrr", "RRRRRRRRRRRRRrrr", "WWWWWWWWWWWWWWww", "WWDWWDWWDWWDWWww", "WWDWWDWWDWWDWWww", "WWWWWWWWWWWWWWww"],
            [".RRRRRRRRRRRRrr.", ".RRYRRRRRRRRRrr.", ".WYNYWwwwwwwwww.", ".WWNNWwwDwwDwww.", ".WWNNWwwDwwDwww.", ".WWNNWwwwwwwwww."]][f]
    behind, before = [((), (1, 16)), ((13,), (4,)), ((), (1, 16)), ((4,), (13,))][f]
    p = Px(24, 32).rows(1, 21, foot, c)
    for x in behind:
        p.rows(x, 2, red, c)
    p.rows(8, 0, gold, c).rows(4, 13, hall, c)
    for x in before:
        p.rows(x, 3 + f % 2, red[:17 - f % 2], c)
    p.rect(2, 19, 20, 1, c["Y"]); p.rect(15, 19, 7, 1, c["u"]); p.rect(4, 20, 16, 1, c["u"])
    return p.outline(INK)


HEADS = [  # where it is, the way its neck takes, and what is on its mind
    (21, 1, [(30, 14), (27, 10), (25, 5)], [".y.y..", ".GGGG.", "gGGWKG", "gGGGGG", ".gYYY."]),
    (19, 21, [(30, 16), (26, 20), (25, 23)], ["....y.y.", "...GGGG.", "..GGGGGg", "CCGKKGGg", "CW.YYYg."]),
    (13, 1, [(30, 14), (23, 11), (18, 6)], [".RRR..", ".rrr..", "RRRRR.", ".GGGG.", "GKWGGg", "GGGGGg", ".YYYg."]),
    (13, 20, [(30, 16), (22, 18), (17, 22)], ["..y.y.", ".GGGG.", "GKWGGg", "GGGGGg", "mmmGg.", ".YYg.."]),
    (6, 4, [(30, 15), (20, 12), (11, 7)], ["..y.y.", ".GGGG.", "GKWGGg", "GGGGGg", "PPYYg.", "P....."]),
    (1, 17, [(30, 15), (19, 15), (13, 17), (10, 19)], ["......y.y.", ".....GGGG.", "....GKWGGg", ".O..GGGGGg", "OYYO.YYYg.", ".OO......."]),
    (3, 13, [(30, 15), (18, 13), (6, 12)], []),
    (2, 10, [], ["y....y", "GGGGGG", "GKGGKG", "GGGGGG", ".mmmm.", "..YY.."])]


def dragon(f):
    """Seven heads, seven opinions."""
    c = {**P, "G": "#4fa850", "g": "#2f7a45", "Y": "#ffd766", "u": "#e0a13a", "P": "#ff8fb0", "m": "#7a2438"}

    def way(q, points):
        for a, b in zip(points, points[1:]):
            q.line(*a, *b, c["G"], 2)
        return q
    p = way(Px(46, 28), [(37, 17), (41, 18), (43, 16), (43, 13)]).rows(41, 9, ["..O.", ".OOo", "OOOo", ".OO."], c)
    p.ellipse(33, 15, 6.5, 5.2, c["g"]); p.rect(31, 20, 2, 2, c["G"]); p.rect(35, 20, 2, 2, c["g"]); p.outline(INK)
    for x, y, neck, head in HEADS:
        p.paste(way(Px(46, 28), neck).rows(x, y, head, c).outline(INK), 0, 0)
    p.ellipse(32.6, 14.4, 5.6, 4.4, c["G"]); p.ellipse(32, 17, 4, 2.8, c["Y"]); p.rect(29, 17, 6, 1, c["u"])
    wing = [["...oo......", "..oOOoo....", "..oOOOOoo..", ".oOOOOOOOoo", ".oOOOOOOO..", ".oOOOOOOOO.", "oOOOOOO....", "oOOOOOOO...", "oOOOO......"], ["oOOOOOO...", "oOOOOOOOoo", ".oOOOOOO..", ".oOOOOOOO.", "..oOOOO...", "..oOOOOO..", "...oOO....", "...oO....."]][f]
    return p.paste(art(wing), *((30, 0), (31, 12))[f])


def stag(f):
    """The Wondrous Stag: whoever follows him founds a country."""
    c = dict(W="#ffffff", w="#d9e0ef", s="#b4bfd8", Y="#ffd25a", u="#dd9a2e", y="#fff6c9", K=INK)
    sky = [["........Y.......Y.....", "......Y.YKKKyKKKY.Y...", "......YYYKyKKKKKYYY...", "........YKKKYKKyY.....", "......Y.YKKYWYKKY.Y...", "......YYYuKKYKKuYYY...", ".........YuyKKuY......", "..........Yu.uY......."],
           ["........Y.......Y.....", "......Y.YKyKKKKKY.Y...", "......YYYKKKYKKyYYY...", "........YKKYWYKKY.....", "......Y.YKKKYKKKY.Y...", "......YYYuyKKKKuYYY...", ".........YuKKyuY......", "..........Yu.uY......."]][f]
    legs = [["..WWWWWWWWWWWWWYY.....", ".WWWwwwwwWWWwWWWYY....", "YWWw........ww...YY...", "YWw..........YY.......", "YY.............YY.....", "Y....................."],
            ["..WWWWWWWWWWWWw.......", "..WWwwwwwwWWWw........", "..WWw......WWW........", "...WWw......WWw.......", "....WWY....YY.........", "......YY.YY..........."]][f]
    return art(sky + ["............WW........", "..........WWWWWw......", "............WKWWW.....", "...........WWWWWs.....", ".W.WWWWWWWWWWWw.......", "..WWWWWWWWWWWWw......."] + legs, **c)


# ---------------------------------------------------------------- the farmyard
def cattle(f):
    """Hungarian grey: mostly horns."""
    c = dict(M="#e3e5ee", m="#b9bdcd", d="#868ba6", D="#676b88", n="#4c4a63", H="#fff3d6", h="#d9c194", k="#3a3448")
    return art([[".....k..........k.", ".....H..........H.", ".....Hh........hH.", "......HH......HH..", ".......HHhddhHH...", ".MMMMMm.MMMMMM....", "MMMMMMmDMMMMMMd...", "MMMMMMmddKMMKMd...", "MMMMMMmdddnnnn....", "mmMMmmddddnnnn....", "mm.mm..dd..dd.....", "m..m...d...d......", "k..k...k...k......"],
                ["..................", "..................", "..................", ".....k..........k.", ".....H..........H.", ".MMMdHhdd......hH.", "MMMMMdHHdd....HH..", "MMMMMmdHHhddhHH...", "MMMMMmdDMMMMMMd...", "mmMMmmdddKMMKM....", "mm.mm..d.MMMMM....", "m..m...d..nnnn....", "k..k...k..nnnn...."]][f], **c)


def racka(f):
    """A Racka sheep with two corkscrews and nothing to open."""
    c = dict(S="#fdf3de", s="#dcc49b", n="#96623f", N="#6d432c", H="#fbe7b6", h="#a87c48")
    return art(["H..........H", "hH........Hh", ".hH......Hh.", "..hH....Hh..", "...hH..Hh...", "....hnnh....", ".SSSnnnnnn..", ("SSSSnKnKn...", "SSSSnNnNn...")[f], "SsSSsnnnS...", "SsSsSNNNs...", "SsSsSsSsS...", "s.sNs.sNs...", "..N.N..N.N.."], **c)


def puli(f):
    """A mop with a tongue."""
    c = dict(k="#2b2839", a="#6f6b90", b="#4a4665", P="#ff8fb0")
    return art([["......aak..", "ak...aakak.", "kaaaaakkakk", "aakaakakkak", "akkakkakkPP", "akkakkbkkPk", "bkkbkkbkkkk", "bkkbkkbkkbk", "k.kk.kk.k.k"],
                [".......aak.", ".a...aakakk", "kkaaaakkakk", "kakaakakkPP", "akakkakkkPk", "ak.kakkbkkb", "b.kbk.kb.kb", "..k.b.k..b.", "..........."]][f], **c)


def martin(f):
    """Saint Martin's goose. In November she had better keep quiet, but no."""
    return art([["...WWW........", "..WWWWW.......", "..WKWWw.......", "OOOWWWw.......", ".OO.WWw.......", "....WWw.....WW", "....WWwWWWWWW.", "..WWWWWWWWWWw.", ".WWWWsWWWWssw.", ".WWWWWssssWWw.", ".WWWWWWWWWWw..", "..wWWWWWWww...", ".....OO.OO...."],
                ["...WWW...W.W.W", "OO.WWWW..WWWWW", ".OOKWWw.WWWWWw", ".RRWWWw.WWWWww", ".OO.WWw.WWWww.", "OO..WWw..WWw..", "....WWwWWwWWWW", "..WWWWWWWWWWw.", ".WWWWWWWWWWWw.", ".WWWWWWWWWWWw.", ".WWWWWWWWWWw..", "..wWWWWWWww...", ".....OO.OO...."]][f], O="#ff9f3a", w="#d9e2f0")


def pig(f):
    """Pig-killing day? He has booked a train."""
    c = dict(P="#ffb3c8", p="#ff8fb0", q="#c9476f", n="#a8642f", N="#7c4524", k="#8a3f58")
    head = [".....PP....PP....", ".....qPPPPPPq....", ".....PPPPPPPP....", ".....KKKKKKKKK...", ".....PKCKPKCKP...", ".....PPKPPPKPP...", ".....PPpqpqpP...."]
    return art(head + [["..nn..PpppppPPP..", ".n..nPPPPPPP..k..", "nnnnnn.PPPPPP....", "nYnnYn.PPPP.PP...", "nnnnnn.PP...k....", "NNNNNN..k........"], ["......PpppppP.P..", "..nnPPPPPPPPPPk..", ".n..n..PPPPPP....", "nnnnnn.PPPPPP....", "nYnnYn..P.PP.....", "nnnnnn..k..k....."]][f], **c)


def storkbaby(f):
    """Express delivery."""
    c = {**P, "w": "#cfdaec", "F": "#ffcfa8", "f": "#ef9f86", "B": "#7cc4ee", "h": "#8a5a3a"}
    wing = [[".......kk.................", ".......kkk................", "........kkWk..............", "........WWWWW.............", ".........WWWWw............", "..........WWWw..WWW......."], [".........................."] * 5 + ["................WWW......."]][f]
    low = [[".......wwwwww......", "..................W", "..................W", "..................W", "...................", "...................."], ["......WWWWWWww.....", "......WWWWWw......W", ".......WWWWw......W", ".......kWWk.......W", ".......kkk.........", "........kk.........."]][f]
    child = ["WWWWW..", "WhhFWW.", "FKFKFW.", "fFBFfw.", "WFFFw..", "www..."]
    return art(wing + ["....kkWWWWWWWWWWWKWRRRRR..", "..kkkWWWWWWWWWWWWWw..W....", "RRRRR.wWWWWWWWww....WWW..."] + [a + b for a, b in zip(low, child)] + [".........................."], **c)


# ---------------------------------------------------------------- tall stories
def frog(f):
    """Blinking like the frog in the aspic of Miskolc, as they say."""
    c = dict(J="#ffc94f", j="#ffe08c", d="#e0982e", G="#4fae4a", g="#2f7f45", L="#a6dc62", K=INK, W="#ffffff", s="#cbd4e8", m="#7a2f3a")
    return art([[".....jjJJJJJ.....", "...jjJJJJJJJJd...", "..jJJGGJJJGGJJd..", "..jJGWKGGGWKGJd..", ".jJJGGGGGGGGgJJd.", ".jJJGmGGGGGmgJJd.", ".jJJLGmmmmmGLJJd.", ".jJJGLLLLLLLgJJd."],
                [".................", "....jjJJJJJJd....", "..jjJGGJJJGGJJd..", ".jJJGGGGGGGGGJJd.", ".jJJGKKGGGKKgJJd.", "jJJJGmGGGGGmgJJJd", "jJJJLGmmmmmGLJJJd", "jJJJGLLLLLLLgJJJd"]][f] + ["WWWWWWWWWWWWWWWWs", ".ssWWWWWWWWWWsss."], **c)


def rooster(f):
    """The Turks would hold Győr until the iron rooster crowed. So he crowed."""
    c = dict(D="#4f536e", a="#8a90ad", d="#363950", S="#ece4d0", s="#c2b79c", T="#a3987f")
    return art([["..........a.D..", ".........aDDDD.", ".........DDKD..", "..aDD....DDDDDD", ".aDDDD...aDDD..", "aDD.DDD.aDDDD..", "aD.DDDDaDDDDD..", "D..DDDDaaaDDd..", "D.DD.DDDaaDDd..", "...D..DDDDDd...", ".......DDDd....", "........D......", "........D......", ".aD.....D...a..", "..aDDDDDDDDDDD.", ".aD.....D...D..", "........D......"],
                [".......a.D...DD", "......aDDDD.DD.", "......DDKDDDD..", "..aD..DDDDDD...", ".aDDD.aDDDDDD..", "aDD.DDaDDDD.DD.", "aD.DDDaDDDD..DD", "D..DDDaaDDd....", "D.D.DDDaDDd....", "..D..DDDDd.....", "......DDDd.....", ".......D.......", ".......D.......", "...aD..D...a...", "....aDDDDDDDD..", "...aD..D...D...", ".......D......."]][f]
               + [".....SSSSSSs...", "......SSSSs....", "......TSSTT....", "......SSSSs....", "......STTSs....", ".....SSSSSSs...", "....SSSSSSSSs.."], **c)


def foalegg(f):
    """The foal's egg of Rátót. The foal had surprisingly long ears."""
    c = dict(O="#f59433", o="#cf6424", l="#ffb75e", E="#4fa64a", e="#2f7a45", Y="#ffd766", y="#fff0b0", t="#cf9a36", n="#b07a45", N="#7c4e2b", T="#f7e2c0", K=INK, W="#ffffff", P="#ff9fb4")
    return art([["..........ee......", ".........Ee.......", ".....lOoOEoOOo....", "....lOoOOOOOoOo...", "...lOoOOOOOOOoOo..", "...lOoOOOOOOOoOo..", "...OOoOOOOOOOoOo..", "...OOoOOOOOOOoOo..", ".y.YOOoOOOOOoOoY.y", "..YyYOoOOOOOoOYyt.", "yYtYYyYYtYYyYYtYYt", ".YYyYtYYyYYtYYyYt.", "..tYYyYYtYYyYYtY.."],
                ["........n.n.......", "........n.n.......", "........nNn.......", "........nnnnn.....", "........nnKnnP....", ".......nnnnnT.....", "......nnnnnnnn....", "..lO.nnnnTn..nn...", ".lOoOKnnnnKOO.....", ".lOoOOKnnKOOoOo...", "yOOoOOKKKOOOoOoY.y", "YyYOoOOKKOOoOYyYt.", ".YtYyYYtYYyYYtYY.."]][f], **c)


def hekk(f):
    """A fish from the sea who swears he was born in Lake Balaton."""
    c = dict(G="#a9b4cc", g="#7886a8", W="#f4f7fc", l="#d3dbea", T="#ffe08c", t="#dba643", R="#e2483d", K=INK, m="#5f2a3c", C="#d6f2fb", c="#8fd6ee")
    return art([["......TTT.....", "......RRR.....", "....TTTTTTt...", ".....lGGGg....", "....lKGGKGg...", "....lGGGGGg...", "....GmmmmGg...", "...gGWWWWGgg..", "..gg.WWWG.gg..", ".....GWWGg....", ".C...GWWg...C.", "..CC.cWGc.CC..", ".CWcCCWCCWcWC."],
                ["......TTT.....", "......RRR.....", "....TTTTTTt...", ".....GGGGGg...", "g..lGGKGGKGg..", "gg.GGGGGGGGGg.", ".ggGGmmmmmmGg.", ".ggGGWWWWWWGg.", "gg..GWWWWWGg..", "g....gGGGgg...", "......gg.gg...", "..............", ".............."],
                ["....gg.gg.....", ".....ggg......", ".....lGg......", "....lGGGg.....", "..gglGGGggg...", "...gGGGGGg....", "....GWWWWg....", "....GmmmmGg...", "....lGGGGGg...", "....lKGGKGg...", ".....lGGGg....", "....TTTTTTt...", "......RRR....."]][f], **c)


# ---------------------------------------------------------------- along the road
def mayflies(f):
    """The Tisza is in bloom."""
    p = Px(20, 14)
    for i, (x, y) in enumerate(((0, 0), (7, 1), (14, 0), (3, 5), (10, 5), (17, 5), (0, 9), (7, 9), (13, 9))):
        p.rows(x, y, [["W.W", "WWW", ".Y.", ".Y.", "y.y"], ["...", "WYW", "WYW", ".Y.", "y.y"]][(i + f) % 2], dict(W="#ffffff", Y="#ffb52e", y="#ffe9a0"))
    return p


def maypole(f):
    """Put up at night under somebody's window."""
    c = {**P, "P": "#ff9ab8", "T": "#f6e3b8", "t": "#cfa76c"}
    p = Px(17, 28)
    for x, colours in ((1, "PWR"), (11, "YWB")):
        band = Px(17, 28)
        for i, colour in enumerate(colours):
            for y in range(14 - i * 5 % 3):
                band.dot(x + i + round(1.1 * math.sin(y / 2.5 + x + f * math.pi)), 6 + y, c[colour])
        p.paste(band.outline(INK), 0, 0)
    p.paste(art(["Tt"] * 21, **c), 6, 5)
    p.paste(art(["...L...", "..LEe..", "..EEe..", ".LEEEe.", ".EELEe.", "LEEEEee", ".eEeEe."]), 4, 0)
    return p.paste(art([".LEYE.", "ER..WE", "LE..eE", "YE..Re", "eWeEPe", ".eYee."], **c), 4, 10)


def well(f):
    """A sweep well: the weight goes up, the bucket goes down."""
    c = dict(n="#a8713f", N="#7c4e2b", l="#c98f56", S="#d9d3c6", s="#a9a294", d="#7d7768", B="#3d8bd4", C="#a5e6ee")
    x0, y0, x1, y1 = [(1, 18, 24, 2), (1, 10, 24, 14)][f]
    p = Px(28, 26).paste(art(["nBCBBBn", "NnnnnnN", ".N...N."], **c), 11, 21)
    rod = Px(28, 26); rod.line(x1, y1, x1, (12, 19)[f], c["l"]); p.paste(rod.outline(INK), 0, 0)
    if f == 0:
        p.paste(art([".nNn.", "N...N", "lnnnN", "lnnnN", ".nnN."], **c), 21, 10)
    p.paste(art([".SSSSS.", "SdddddS", "SSsSSss", "SsSSsSs", "SSsSSss", ".SSsSs."], **c), 19, 17)
    p.paste(art(["l....N", "ln..nN", ".lnnN."] + ["..nN.."] * 14, **c), 6, 7)
    beam = Px(28, 26); beam.line(x0, y0, x1, y1, c["l"]); beam.line(x0, y0 + 1, x1, y1 + 1, c["N"]); beam.rows(x0, y0 - 1, ["SSSs", "SSSs", "Ssss", "ssss"], c)
    return p.paste(beam.outline(INK), 0, 0)


FRAMES = dict(palace=4, dragon=2, stag=2, cattle=2, racka=2, puli=2, martin=2, pig=2, frog=2, rooster=2, foalegg=2, storkbaby=2, hekk=3, mayflies=2, maypole=2, well=2)


def sprites():
    return {f"{n}{f}": globals()[n](f) for n, frames in FRAMES.items() for f in range(frames)}
