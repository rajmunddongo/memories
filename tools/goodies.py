"""Small surprises on the map of Hungary: food, customs and sayings that answer when somebody taps them.

A name that ends in 0 or 1 is one of two frames of the same drawing. Everything stands on its bottom row.
"""
from pixelkit import Px

INK = "#23204a"
P = dict(K=INK, k="#2b2836", W="#ffffff", w="#dbe6f4", s="#b4c7e0", M="#c9ccd8", g="#a9b0ca", G="#6e7699", D="#3a3560", R="#e2483d", r="#a92f3f", H="#ff8a6b", O="#f28a3c", o="#c9662a", Y="#ffd25a", y="#fff0b3",
         A="#eeb04f", a="#c47a2c", T="#e0b070", t="#c28d52", n="#8a5a3a", N="#5a3825", S="#f3dfb0", B="#3d8bd4", b="#2a5c9e", C="#a5e6ee", c="#74d3e0", E="#4fa64a", e="#2f7a45", L="#9bd45e", V="#9a6bd0", v="#6b3fa0", F="#f3b98d", f="#d98f6a", P="#ffc2d6")


def art(text, line=True, **more):
    """A drawing from a text: one letter is one pixel, one word is one row."""
    rows = text.split()
    p = Px(max(map(len, rows)) + 2, len(rows) + 2).rows(1, 1, rows, {**P, **more})
    return p.outline(INK) if line else p


# ---------------------------------------------------------------- food and drink
def langos():
    p = art("""
        .BBWWBBWWBBWWBBWWBB.
        .BBWWBBWWBBWWBBWWBB.
        BBBWWBBWWBBWWBBWWBBB
        BBBWWBBWWBBWWBBWWBBB
        bbb..bb..bb..bb..bbb
        ..DDDDDDDDDDDDDDDD..
        ..DWWWDDDDDDDDDDDD..
        ..WWWWWDDDDDDDDDDD..
        ..DFFFDDDDDDDDDDDD..
        ..DKFKDDDDDDDDDDDD..
        ..DFFFDDDDDDDDDDDD..
        ..RRRRRDDDDDDDDDDD..
        TTTTTTTTTTTTTTTTTTT.
        .tnttnttnttnttnttnt.
        .tnttnttnttnttnttnt.
        .tnttnttnttnttnttnt.
        .tnttnttnttnttnttnt.
        .tnttnttnttnttnttnt.""")
    return p.paste(art("""
        ...aAAAAa...
        .aAAAAWWAAa.
        .AAWWWWWYAAa
        aAWWYWWYWWAA
        AAWYWWYWWWWA
        AWWWWWWWYWAA
        AAWYWWWYWWAa
        aAWWYWWWWWAa
        .AAWWYWYWAA.
        .aAAWWWAAAa.
        ...aAAAaa..."""), 8, 5)


def chimneycake():
    p = art("""
        ..................
        ..................
        ...........AAAA...
        ..........ANNNNA..
        ..........YaNNaa..
        .RRWWRRW..nYAAAa..
        RRWWRRWW.YAnnAAAa.
        RRWWRRWW.YYAAnnna.
        R.WW.RR...nYAAAa..
        .SDDDDS..YAnnAAAa.
        .SDDDDS..YYAAnnna.
        .SDOODS...nYAAAa..
        .SOYYOS..YAnnAAAa.
        nnnnnnnnnnnnnnnnnn
        nttttttttttttttttn
        nnnnnnnnnnnnnnnnnn
        ..kMk........kMk..
        ..kkk........kkk..""")
    return p.rows(11, 0, ["..W..W", ".W..W.", "..W..."], P)


def bogracs(f):
    p = art("""
        ......n...t......
        .......n.t.......
        ........n........
        .......tgn.......
        ......t.g.n......
        ......t.g.n......
        .....t.ggg.n.....
        .....tg...gn.....
        ....RRORRRROR....
        ...GgggggggggG...
        ...DGDDDDDDDDD...
        ...DGGDDDDDDDD...
        ...tDDDDDDDDDn...
        ..t..DDDDDDD..n..
        .t.............n.
        .t.............n.
        t...............n""")
    p.paste(art("...SS ...ST ..T.. .T... T...."), 12, 3)
    p.paste(art(["..O.... ..YO.O. .OYYOO. OOyyYOO .nTnnT.", "...O... .O.YO.. .OYYOO. OYyyYOO .nTnnT."][f]), 5, 12)
    return p.rows(1, 0, ["..W. .W.. .W.. ..W. ..W. .W..".split(), ".W.. ..W. ..W. .W.. .W.. ..W.".split()][f], P)


def halaszle(f):
    p = Px(21, 18).paste(art("""
        Bb.....bB...
        BBb...bBB...
        .BBb.bBB....
        .CBBbBBb....
        ..CBBBb.....
        ...CBb......
        .RRCBBbRRR..
        Gggggggggg..
        kGkkkkkkkk..
        kGkkkkkkkk..
        kkkkkkkkkk..
        .kkkkkkkk...
        ..k....k....
        ..k....k....
        ............
        ............"""), 0, 0)
    fire = [".O..O. OYOYYO OYyyYO nTnnTn", "..O..O OYYOYO OYyyYO nTnnTn"][f]
    p.paste(art(fire), 1, 12)
    return p.paste(art("""
        ....M.M.M
        ....MMMMM
        ..SSSMMM.
        .StStSMS.
        StStStStS
        StStStStS
        BSBtBSBBS
        BSBBBSBBB
        .BBBBSBb.
        ..bbbbb..""", S="#fffaf0", t="#d9a55f"), 10, 6)


def cook(f):
    return art([
        """
        ..WWW.WWW....
        .WWWWWWWWW...
        .WWWWWWWWw.M.
        ..WWWWWWw.WMM
        ..wwwwwww.MMM
        ..kFFFFFk.MMG
        ..FkFFFkF..G.
        ..FKFFFKF..G.
        .k.FFFFF.k.G.
        .kkkkFkkkk.G.
        ...FffFF...G.
        .RRWWWWWRR.G.
        RRRWWWWWRRRF.
        R.RWWWWWR.RF.
        .FRWWWWWR....
        ..WWWWWWW....
        ..GG...GG....
        ..kk...kk....""",
        """
        ..WW.WWW..WMM
        .WWWWWWWW.MMM
        .WWWWWWWw.MMG
        ..WWWWWW...G.
        F.wwwwwww..G.
        F.kFFFFFk..F.
        R.WWFFFWW..R.
        R.WKFFFKW..R.
        RkkkkFkkkk.R.
        RkFrrrrFk.RR.
        RRFrrrrFRRRR.
        .RRWWWWWRRR..
        ..RWWWWWR....
        ..RWWWWWR....
        ..RWWWWWR....
        ..WWWWWWW....
        ..GG...GG....
        ..kk...kk...."""][f])


def paprika():
    return art("""
        .................nn...
        ......nnnnnnnnnnnnW...
        .....tTTTtTTtTTTtTt...
        ....tTTTTtTTTtTTTTTt..
        ....tTtTTTTTTTTtTTTt..
        ...tTTtTTTtTTTTtTTtTt.
        ..tTTTTTtTTTtTTTTTtTt.
        .tTtTTTTtTTTtTTTtTTTTt
        ttttttttttttttttttttnn
        .RrWRrWRrWeeeeWRrWRrW.
        .rRWrRWrRWeEEeWrRWrRW.
        .RRWRRWRRWeEEeWRRWRRW.
        .RrWRrWRrWeEEeWRrWRrW.
        .rRWrRWrRWeEYeWrRWrRW.
        .RRWRRWRRWeEEeWRRWRRW.
        .RrWRrWRrWeEEeWRrWRrW.
        .WRWWRWWRWeEEeWWRWWRW.
        .bbbbbbbbbeEEebbbbbbb.""")


def sausage():
    return art("""
        ...HHHRRRRR.....S.
        .HHRRRSRRRRRr..S.S
        .HRRrrrrrrRRRr..SS
        HRRr......RRSr.HRr
        HRr..HHRR..RRr.HRr
        HSr.SRRSRRRRRr.HSr
        HRr..rrrrrrrr.HRRr
        HRRr.........HRRRr
        .HRRHHRRSRRHHRRRr.
        .rRRRSRRRRRRRRSr..
        ...rrrrrrrrrrrr...""", r="#7c2230", R="#b03a3a", S="#ffe3cf", H="#d4604e")


def bullwine(f):
    p = art("""
        ....S.......S......wwww.
        ....SS.....SS.....wrrrrw
        ....SSHHHHHSS.....wrrrrw
        ..QQqHHHHHHHq.....wrrrrw
        .QQQHHKHHHKHH......wrrw.
        QQQQqHHHHHHHq.......ww..
        QQQQQ.FFFFF.........ww..
        qQQQQFFKFKFF......wwwwww
        qQQQQFFYFYFF.....tttttt.
        qQQQQQ.YYY......gggggggg
        qQQQQQQQQQQQ....TnTTnTTn
        qQQQQQQQQQQQ....TnTTnTTn
        .QQQqqqqQQqq....gggggggg
        .QQ.qq..QQ.q....TnTTnTTn
        .kk.kk..kk.k.....nnnnnn.""", Q="#a84a2a", q="#7f3722", H="#c25f38")
    if f:
        p.rect(6, 5, 3, 1, INK); p.rows(14, 7, [".WW", "WWW", ".Ww"], P)
    return p


def still(f):
    p = art("""
        ....xXXXXXXXXXx....
        ....XXx......xXx...
        ...ZXXXx......Xx...
        ..ZXXXXXx.....Xx...
        ...XXXXx......Xx...
        .yyyyyyyy..........
        .ZXXXXXXx..........
        ZZZXXXXXXx.........
        ZWZXXXXXXx...TTTn..
        ZZXXXXXXXx....Tn.n.
        XXXXXXXXxx...TTTn.n
        XXXXXXXXxx..TTTTTn.
        .XXXXXXxx...TBTBTn.
        ..xxxxxx....TTTTTn.
        ..kk..kk.....tttn..""", X="#d9773a", x="#a64e26", Z="#ffb27a")
    p.paste(art("..uU. ..UU. .KKKK uUKuU UUKUU", U="#4a4fb0", u="#8f9be8"), 5, 9)
    if f:
        p.rect(16, 7, 1, 2, "#ffffff")
    return p


def siphon(f):
    p = art("""
        .............
        ..MMMMggg....
        .WMMMMgggg...
        .WMMg...gg...
        ..MM....Gg...
        ..GG.........
        .Cccccc......
        Cccgcccb.....
        Cgcccgcb.....
        Ccgcgccb.....
        Cccgcccb.....
        Ccgcgcb.C...C
        Cgcccgb.C...C
        Ccgcgcb.CyyyC
        Cccgccb.CyyyC
        Ccccccb..yyy.
        bcccccb...C..
        .bbbbb...CCC.""", c="#58b8b0", C="#d6f3f0", b="#2f7f84", y="#f3e06a")
    p.paste(art(["gggg ....", ".ggg g..."][f]), 0, f)
    if f:
        p.rows(8, 6, "..W... ..W... ..CW.. ...W.. C..W.C .C.W.. ..WWWC ..WyW.".split(), P)
    return p


def melon(f):
    p = Px(24, 16).paste(art("""
        ....RWWWR....
        ..RRWWWWWRR..
        .RRRWWWWWRRR.
        RRRWWWWWWWRRR
        R.RR.WWW.RR.R"""), 0, 0)
    whole = art(".eEeEeE. eELeLeLE eELeLeLE eELeLeLE .eEeEeE.")
    p.paste(whole, 0, 9); p.paste(whole, 7, 9); p.paste(whole, 3, 4)
    p.paste(art("""
        .EEEEEEEE.
        EWRRRRRRWE
        EWRkRRkRWE
        EWRRRRRRWE
        .EWkRRkWE.
        ..EEEEEE.."""), 12, 8)
    if f:
        p.rows(6, 5, ["rrrr", ".rr.", ".rr."], P)
        p.paste(art("eEEEe WRRRW .RkR. ..R.."), 15, 1)
    return p


def appletree(f):
    p = art("""
        .....EEEEE.....
        ...EELLLEEEe...
        ..ELLLEEEEEEe..
        .ELLEEEEEEEEEe.
        .ELEEEEEEEEEEe.
        EEEEEEEEEEEEEee
        EEEEEEEEEEEEEee
        EEEEEEEEEEEEeee
        .EEEEEEEEEEeee.
        .eEEEEEEEEeeee.
        ..eeEEEeeeeee..
        ....eennNe.....
        ......nnN......
        ......nnN......
        ......nnN......
        ......nnN......
        .....nnnN......
        .....n.nNN.....""")
    for x, y in ((4, 6), (9, 3), (12, 7), (8, 8), (4, 10))[f:]:
        p.rows(x, y, ["HR", "Rr"], P)
    return p.paste(art("HR Rr"), 11, 16) if f else p


def newbread():
    p = Px(21, 15)
    p.ellipse(10, 7.4, 7.6, 6.3, "#a4602a"); p.ellipse(9.5, 6.8, 6.9, 5.5, "#cf8a3e")
    on = p.a[..., 3] > 0
    for y in range(15):
        for i, c in enumerate("RRWWEE"):
            if 0 <= 14 + i - y < 21 and on[y, 14 + i - y]:
                p.dot(14 + i - y, y, P[c])
    for x, y in ((5, 5), (6, 4), (7, 3), (13, 9), (14, 8), (15, 7)):
        p.dot(x, y, P["S"]); p.dot(x + 1, y + 1, "#a4602a")
    p.outline(INK)
    ear = art("""
        Y.Y......
        YYY.Y....
        .AYYY.Y..
        ..AAYYYY.
        ....AAYYt
        ......AAt""")
    return p.paste(ear, 0, 7).paste(ear.flipped(), 10, 7)


def harvest(f):
    return art([
        """
        .....................
        .....................
        .....................
        ..VvVv...............
        .vVvVVv...tttt.......
        .TnTnTn.tttttttt.....
        .TnTnTnTFFFFF........
        ..TnTnTnFFKFK..R...R.
        ..TnTnTWFFFFF.RrR.RrR
        ...TnTnWWkkk..rRO.OrR
        ....nnWWWWWFFF.VrRVr.
        ......bEEEE...vVvRvVv
        ......bEEEb...RvVRVvR
        ......bbEbb....RnORn.
        ......bb.bb.....n..n.
        ......bb.bb.....n..n.
        .....kkk.kkk....n..n.""",
        """
        ......tttt...........
        ....tttttttt.........
        VvVv.FFFFF...........
        vVvVvFFKFK...........
        TnTnTFFFFF...........
        TnTnT.kkkk...........
        TnTnTWWEEW...........
        TnTnTWWEEWW....R...R.
        .TnTnWWEEWFF..RrR.RrR
        .TnTn.WEEW....rRO.OrR
        ..nnn.EEEE.....VrRVr.
        ......EEEE....vVvRvVv
        ......bEEb....RvVRVvR
        ......bb.bb....RnORn.
        ......bb.bb.....n..n.
        ......bb.bb.....n..n.
        .....kkk.kkk....n..n."""][f])


# ---------------------------------------------------------------- things that stand about
def bell(f):
    p = art("""
        .....nn.....
        .....tn.....
        ....tnnn....
        ...tnntnn...
        ..tnntnnnn..
        .tnntnnntnn.
        tnnntnnntnnn
        NNNNNNNNNNNN
        .T........n.
        .T........n.
        .T........n.
        .T........n.
        .T........n.
        .T........n.
        .T........n.
        .T........n.
        TTTTTTTTTTnn
        nnnnnnnnnnnn""")
    swing = ["""
        .....gg...
        ....yYAa..
        ...yYYAa..
        ...yYYAAa.
        ..yYYAAa..
        ..yYYAAa..
        yYYYAAAa..
        oooYYAAaa.
        .GGooooo..""", """
        ...gg.....
        ..yYAa....
        ..yYAAa...
        .yYYAAa...
        ..yYYAAa..
        ..yYYAAa..
        ..yYYAAAaa
        .yYYAAaooo
        ..oooooGG."""][f]
    return p.paste(art(swing), [0, 2][f], 7)


def kekes():
    return art("""
        ............R....
        ............R....
        ............W....
        ............W....
        ............R....
        ............R....
        ...........WWw...
        ...........WWw...
        ...........RRr...
        ...........RRr...
        ..........WWWww..
        ..........GGGGG..
        ..........WWWww..
        ..........GGGGG..
        ...........WWw...
        ...gggg....WWw...
        ..gRRRRg...WWw...
        .gRRRRRRr..WWw...
        gRRRRRRRRr.WWw...
        gWWWWWWWWw.WWw...
        gWWWWWWWWwGWWw...
        gEEEEEEEEeGWWw...
        gEEEEEEEEeGWWww..
        gggEEEEEeGGWWww..
        ggggggGGGGGGGGG..""")


def cave(f):
    p = art("""
        ......LLLLL............
        ....LLEEEEELLL..LLL....
        ..LLEEggEEEEEELLEEEL...
        .LEEgggggEEggEEEEggEEL.
        .EggggkkkkkkkkgggggGEEL
        ggggkkSkkkSkSkkkgggGGE.
        gggkkkSkSkSkSkSkkggGGG.
        gggkkkSkSkkkSkSkkkgGGG.
        ggkkkkkkS111kkSkkkgGGGG
        ggkkkkk1112111kkkkggGGG
        ggkkkkk11222211kkkkgGGG
        ggkkSkk11233221kSkkgGGG
        gGkkSkk12233321kSkkgGGG
        gGkSSkk122333221SSkgGGG
        GGkSSSk1233333SSSSkGGGG
        GGSSSSS1233333SSSSSGGGG""", **{"k": "#2b2440", "1": "#6b3f3f", "2": "#c27a3c", "3": "#ffd27a"})
    if f:
        p.rect(9, 10, 1, 2, P["C"])
        for x, y in ((3, 8), (16, 8)):
            p.rows(x, y, ["v..v", "vvvv", "YvYv", ".vv."], P)
    return p


def makosign():
    p = art("""
        ........nn.....
        nnnnnnnnnnnn...
        TTTTYTTTEETn...
        TTTYYYTETTETn..
        TTYyYYYTEEETnn.
        TTBBBBBETnTETnn
        TTBWBWBTTnTTn..
        TTTTTTTTnTTn...
        nnnnnnnnnnnn...
        ........nn.....
        ........nn.....
        ........nn.....
        ........nn.....
        ........nn.....
        ........nn.....
        ........nn.....
        ........nn.....""")
    onion = art(".S. OAA Aao", O="#ffcf7a")
    for x, y in ((3, 14), (0, 12), (3, 10), (0, 8)):
        p.paste(onion, x, y)
    return p


def chainbridge():
    p = Px(44, 17)
    a, b = "#f4ecd8", "#c9b896"
    p.rect(1, 12, 42, 1, "#a9b89a"); p.rect(1, 13, 42, 1, "#5f7364")
    for x in (10, 29):
        p.rect(x, 2, 5, 10, a); p.rect(x + 4, 2, 1, 10, b); p.rect(x - 1, 1, 7, 1, a); p.dot(x + 5, 1, b); p.rect(x - 1, 14, 7, 2, a); p.rect(x + 4, 14, 2, 2, b)
        p.rect(x + 1, 6, 3, 6, "#4a4a66"); p.dot(x + 2, 5, "#4a4a66")
    lion = Px(7, 7).rows(0, 0, "..bbb.. .baabb. aaKabb. .aaabb. ..aabaa ..a.aaa .aa.aaa".split(), dict(a=a, b="#c9a878", K=INK))
    p.paste(lion, 1, 5); p.paste(lion.flipped(), 36, 5)
    p.outline(INK)
    for i, y in enumerate((3, 5, 7, 8, 9, 9)):
        for x in (16 + i, 27 - i):
            p.rect(x, y, 1, 2 if i < 2 else 1, INK)
            if i % 2:
                p.rect(x, y + 1, 1, 10 - y, "#6e7699")
    p.line(8, 3, 7, 6, INK); p.line(35, 3, 36, 6, INK)
    return p


def citytram():
    p = art("""
        ......................
        ......................
        ......................
        ..gggggggggggggggggg..
        .WWWWWWWWWWWWWWWWWWWW.
        WkkWkkWkkWDWkkWkkWkkkW
        WkkWkkWkkWDWkkWkkWkkkW
        YYYYYYYYYYDYYYYYYYYYYY
        YYYYYYYYYYDYYYYYYYYYyY
        OOOOOOOOOODOOOOOOOOOOO
        ..kk.kk..kkk..kk.kk...""")
    return p.rows(6, 0, ["KKKKKKK", "..K.K..", ".K...K.", "..K.K.."], P)


def ninehole():
    p = Px(40, 11)
    for x in range(1, 39):
        top = 1 + round(3 * abs((x - 19.5) / 18.5) ** 1.7)
        p.rect(x, top, 1, 10 - top, "#ffffff"); p.dot(x, top + 1, "#c9ccd8")
    p.outline(INK)
    for i in range(9):
        x, y = 2 + 4 * i, 5 + abs(i - 4) // 2
        p.a[y:, x:x + 3] = 0; p.dot(x + 1, y - 1, INK); p.dot(x, y, INK); p.dot(x + 2, y, INK); p.rect(x, y + 1, 1, 9 - y, "#b4c7e0")
    return p


def attila(f):
    p = Px(20, 14)
    if f:
        p.paste(art("""
            ...yyyy.......
            ..yYYoYyyy....
            .yYYYoYYYYoY..
            yYRYYoYHRYoYYo
            yYYYYoYRRYoYRo
            KKKKKKYYYYoYYo
            yYRYYYyyyKKKKK
            yYYYYYyKyYYYYo
            .YYYYYYKyYYRYo"""), 2, 0)
        p.rows(17, 0, [".W.", "WWW", ".W."], P)
    else:
        p.rows(5, 4, ".CC. C..C C..C .CC.".split(), P); p.rows(12, 6, ["CC", "CC"], P)
    return p.rows(0, 10, ".WWWWWWCCCCWWWWWWW.. CC..WWWWWWWWCC..CCCC ....CCCCCC...WWWW... .......WWWWCC.......".split(), P)


def stormlight(f):
    p = Px(12, 25)
    p.rect(5, 8, 2, 16, "#ffffff"); p.rect(6, 8, 1, 16, "#b4c7e0"); p.rect(3, 23, 6, 1, "#6e7699"); p.rect(3, 8, 6, 1, "#6e7699")
    p.rect(4, 4, 4, 4, ["#a8683a", "#ff9a2a"][f]); p.rect(4, 3, 4, 1, "#6e7699"); p.rect(4, 5, 1, 2, ["#c98a52", "#fff0b3"][f])
    p.outline(INK)
    for y in range(10, 23):
        p.dot(9, y, INK)
        if y % 2 == 0:
            p.dot(8, y, INK)
    if f:
        p.rect(4, 5, 4, 2, "#ffd25a"); p.rect(5, 5, 2, 2, "#ffffff")
        for x, y in ((1, 5), (0, 5), (10, 5), (11, 5), (1, 2), (0, 1), (10, 2), (11, 1), (1, 8), (0, 9), (10, 8), (11, 9), (5, 0), (6, 0)):
            p.dot(x, y, "#ff9a2a")
    return p


def oldcar(f):
    p = Px(24, 17)
    load = Px(24, 17)
    load.paste(art("WR...... RWWR.... ..RRWW.. ....WRRR"), 0, 1)
    load.paste(art("""
        .cccc...RRWW.......
        .cccc..RRWWBB..OOW.
        nnnnnnnWWWBBYYO...O
        nTnnnTnWWBBYYYW...W
        nTnnnTn.BBYYY.O...O
        nTnnnTn..YYY...WOO.""", c="#3f9f98"), 3, 0)
    load.paste(art("""
        .GGGGGGGGGGGGGGGG.
        ...WWWWWWWWWWW....
        ..XCNNXCCNNXCCX...
        .XXCFFXCCFFXCCXX..
        XXXXXXXXXXXXXXXXXX
        XXXXXXXnXXXXXXXXXy
        xxxxxxxxxxxxxxxxxx
        MMMMMMMMMMMMMMMMMM""", X="#a9d3ec", x="#7ba9cc"), 4, 6)
    p.paste(load, 0, 1 - f)
    for x in (6, 16):
        p.paste(art(".kk. kMMk kMMk .kk."), x, 11)
    return p.rows(0, 11, [["....", ".WW.", "WWWw", ".Ww."], [".W..", "....", "..WW", ".WWw"]][f], P)


def fakutya(f):
    p = art("""
        .....................
        .....................
        tt...................
        tt...................
        tt...................
        tt...................
        tt...................
        tttttttttTTTT........
        ttttttttttTTTTWWWW...
        .n.n...n.nTTTTTTTTt..
        .n.n...n.n..tt.......
        GGGGGGGGGGGGGGGGGG..G
        .GGGGGGGGGGGGGGGGGGG.""")
    return p


def lucachair():
    return art("""
        ........gGG
        .T..T...gGG
        .T..T....A.
        TTTTTTTT.A.
        TTTTTTTT.A.
        nnnnnnnn.A.
        .tt.nn.ttA.
        .tt.nn.ttA.
        tt..nn..ttA
        tt......ttA
        tt.yyy.yttA""")


def kokarda():
    return art("""
        ...RrRrR...
        ..RRRRRRR..
        .RRWWWWWRR.
        RRWWEEEWWRR
        rRWEEEEEWRr
        RRWEEEEEWRR
        rRWWEEEWWRr
        .RRWWWWWRR.
        ..RRRRRRR..
        ...RrRrR...
        ..RWE.RWE..
        .RWE..RWE..
        .RW....WE..""")


def sprites():
    o = dict(langos=langos(), chimneycake=chimneycake(), paprika=paprika(), sausage=sausage(), newbread=newbread(), kekes=kekes(), makosign=makosign(), chainbridge=chainbridge(), citytram=citytram(), ninehole=ninehole(), lucachair=lucachair(), kokarda=kokarda())
    for f in range(2):
        for d in (bogracs, halaszle, cook, bullwine, still, siphon, melon, appletree, harvest, bell, cave, attila, stormlight, oldcar, fakutya):
            o[f"{d.__name__}{f}"] = d(f)
    return o
