"""Hungarian folk figures and small scenes for the map of Hungary: tap them and they say something."""
from pixelkit import Px

INK = "#23204a"
P = dict(K=INK, k="#33304a", W="#ffffff", w="#cfdaec", G="#6e7699", g="#a9b0ca", S="#fff1d2", s="#e3c790", R="#e2483d", r="#a92f3f", O="#f28a3c", o="#d99a34", Y="#ffd25a", y="#c98e2a", B="#3d8bd4", b="#2a5c9e",
         C="#a5e6ee", c="#5cc0e6", E="#4fa64a", e="#2f7a45", N="#5a3825", n="#8a5a3a", T="#e0b070", t="#b98a4e", F="#f3b98d", f="#d98f6a", P="#ee6f7f")


def art(film, f=0, **more):
    """A drawing as text, one character per pixel, '.' is empty. The frames stand next to each other like on a film."""
    rows = [r.split()[f] for r in film.strip().splitlines()]
    return Px(len(rows[0]) + 2, len(rows) + 2).rows(1, 1, rows, {**P, **more}).outline(INK)


def buso(f):
    """He scares the winter away, and everybody else too."""
    return art("""
        ................ ..h.......h..TTT
        ..h.......h..... .hh.......hh.TKt
        .hh.......hh.... .HH.......HH.TKt
        .HH.......HH.... .HHHSSSSSHHH.ttt
        .HHHSSSSSHHH.... ..HHsSsSsHH...n.
        ..HHsSsSsHH..TTT FF.sRsRsRsS...n.
        .SSsRsRsRsS..TKt FF.kkRRRkkS..FF.
        .SskkRRRkkS..TKt SS.RkkRkkrsS.FFs
        SsSRkkRkkrSs.ttt SSsRWWRWWrsSSSSS
        SsSRWWRWWrSsS.n. SSSRWKRKWrSsSSs.
        .SsRWKRWKrsSs.n. .SsRRooorrsSSs..
        SSsRRooorrsSs.n. .SSWWWWWWWSSS...
        sSSWRRRRrWSSsFF. ..skKPPPKksS....
        sSsWWWWWWWsSsFF. ..SkKPPPKkSS....
        .SSkKWKWKkSSs.n. .SsWKWKWKWsS....
        SSsSkkkkkSsSS... sSSskkkkkSSsSs..
        SsSSsSsSSsSSsS.. .sWWw.S.WWws....
        .s.WWWw.WWWws... .kkk.....kkk....
        ...kkkk.kkkk.... ................""", f, R="#c5382f", r="#8f2430", o="#ea7257", H="#7d6a5a", h="#e6dabd", k="#2b2836")


def locsolo(f):
    """Easter Monday: whoever is not watered will wither."""
    return art("""
        ..kkkRR................. ..kkkRR.....CCCCC.......
        .kkkkRY.........RRRR.... .kkkkRY...CCcccccCC.....
        kkkkkkkk.......RRRRRR... kkkkkkkk.Ccc..C..ccC.W..
        .NNFFFF.......RnnnnRRr.. .NNFFFF.nc....RRCRCCR...
        .NFKFKF.......RFFFFFRr.. .NFKFKFTnC....RnnnnRRr..
        .FFFFFF.......RKFKFFRr.. .FFFFFFnTn...FRFFFFFRr..
        ..FFfF........RFFFFRr... ..FFfFWFn....FRKFKFFRr.F
        .WkWkW.........FrrFr.... .WkWkWWW.....WRFFFFRr.WF
        WWkkkWW........WRRWW.... .WkkkWW......WWFrrFr.WW.
        WWkRkWWF......WWWWWWW... .WkRkW........WWWRRWWWW.
        wWkkkwwnCCCn..WFWWWFW... .wkkkw.........WWWWWWW..
        ..RRR.FTnTnT...bbbbb.... ..RRR..........bbbbb....
        .WWWWW.GGGGG..BBBBBBb... .WWWWW........BBBBBBb...
        .WWWWW.TnTnT.BYBRBYBRb.. .WWWWW.......BYBRBYBRb..
        .WWwWW..nTn..BBBBBBBBb.. .WWwWW.......BBBBBBBBb..
        .WW.WW......RRRRRRRRRr.. .WW.WW......RRRRRRRRRr..
        .kk.kk.......WwWwWwWw... .kk.kk.......WwWwWwWw...
        .kk.kk........kk.kk..... .kk.kk........kk.kk.....""", f)


def horse(f, coat, front=False):
    """front: only what looks out from behind the next horse"""
    A, a, M = coat
    p = art("""
        ...........M.A. ...........M.A.
        ..........MMAAa ..........MMAAa
        .........MMAKAA .........MMAKAA
        ........MMAAAAA ........MMAAAAA
        M......MMAAA.aa .......MMAAA.aa
        MM.AAAAAAAAA... MM.AAAAAAAAA...
        .MAAAAAAAAAAa.. MMAAAAAAAAAAa..
        ..AAAAAAAAAAaa. ..AAAAAAAAAAa..
        ..AAaaaaaaAa.k. ..aAAaaaaaAAa..
        .AA.........Aa. ....AAa.aAAa...
        kA...........k. ....kA...Ak....""", f, A=A, a=a, M=M)
    if front:
        p.a[:, :8] = 0
    return p


def csikos(f):
    """The puszta five: one man, five horses, a foot on each of the last two."""
    bay, dark, light = ("#b5703f", "#8c4e2d", "#3a2430"), ("#935837", "#6f3e29", "#33212e"), ("#d39a62", "#aa7042", "#6b4229")
    p = Px(42, 24).paste(horse(f, light, True), 25, 8)
    p.line(11, 9, 35, 12, P["n"])
    p.paste(horse(1 - f, dark, True), 21, 9)
    p.line(11, 9, 26, 15, P["n"])
    p.paste(horse(f, bay), 17, 11).paste(horse(1 - f, dark, True), 4, 8)
    p.rect(4, 14, 9, 3, dark[0])
    p.paste(horse(f, bay), 0, 11).paste(art("""
        ...kkkk.W...
        ...kkkkkW...
        .kkkkkkkkk..
        ...NKFKF....
        ...FNNNF...F
        ....FFF...BB
        .BBkkkBBBBB.
        BBBkkkBBBB..
        .bBkkkbBBF..
        ..RRRR......
        .BBBBBBBB...
        .BBBbbBkk...
        BBBB..kkkk..
        BBBB........
        .kk.........
        .kkk........"""), 0, 0)
    whip = [(14, 3), (16, 1), (18, 0), (21, 0), (24, 1), (27, 3), (29, 3), (32, 1)]
    for a, b in zip(whip, whip[1:]):
        p.line(*a, *b, INK)
    p.line(13, 4, 15, 2, P["n"])
    return p


def dancers(f):
    """Csárdás: one full turn, he and she change sides."""
    return art("""
        ...kkkkR........... .......kkkk........ ...........Rkkkk... .......kkkk........
        ...kkkkk........... .......kkkkR....... ...........kkkkk... .......kkkkR.......
        .kkkkkkkk.......... .....kkkkkkkk...... ..........kkkkkkkk. .....kkkkkkkk......
        ...NFFFF........... .......NNNN........ ...........FFFFN... ......NFFFFN.......
        ...NKFKF...HHHH.... .......NNNN........ ....HHHH...FKFKN... ......FKFFKF.......
        ....FFFF..HHHHHH... .......FFFF........ ...HHHHHH..FFFF.... ......FKKKKF.......
        ..WkWkWW..FFFFHHH.. .....WWkkkkWW...... ..HHHFFFF..WWkWkW.. .....KKHHHHKK......
        .WWkkkWW..FKFKHHRR. ....WWkkkkkkWW..... .RRHHKFKF..WWkkkWW. .....KHHHHHHK......
        .WWkRkWWF.FFFFH.HH. ....WWkkRRkkWW..... .HH.HFFFF.FWWkRkWW. ....WKHHHHHHKW.....
        .wWkkkWFFWWFFWW.H.. ....WWkRYYRkWW..... ..H.WWFFWWFFWkkkWw. ....WWWHHHHWWW.....
        ..wkkkwwFFWWWWWWR.. .....FkkRRkkF...... ..RWWWWWWFFwwkkkw.. ....FWWWRRWWWF.....
        ...RRRR....WWWW.... .....RkkkkkkR...... ....WWWW....RRRR... .....FWWHHWWF......
        ...bbbb....RRRR.... ....RRRRRRRRRR..... ....RRRR....bbbb... ......RRHHRR.......
        ...bbbb...RRRRRR... ...RRRbbbbbbRRR.... ...RRRRRR...bbbb... .....RRRRRRRR......
        ...bbbb..RRRRRRRR.. ..RRRRbbbbbbRRRR... ..RRRRRRRR..bbbb... ...RRRRRRRRRRRR....
        ...kk.kkRRRrRRrRRRR .RRRrRbb..bbRrRRR.. RRRRrRRrRRRkk.kk... ..RRRrRRRRRRrRRR...
        ...kk.kkWWWWWWWWWWW WWWWWWkk..kkWWWWWW. WWWWWWWWWWWkk.kk... .WWWWWWWWWWWWWWWW..
        ...kk.kk...rr.rr... .wWwW.kk..kk.WwWw.. ...rr.rr...kk.kk... ..wWwW.rr.rr.WwWw..
        ...kk.kk...rr.rr... ......kkk.kkk...... ...rr.rr...kk.kk... .......rr.rr.......""", f, H="#b5743c")


def matyas(f):
    """The king among his people, disguised. More or less."""
    return art("""
        ....Y.Y.Y...RRR. ....Y.Y.Y...RRR.
        ....YYYYY..RWRRR ....YYYYY..RWRRR
        ....YRYBY..RRRWr ....YRYBY..RRRWr
        ...HHHHHHH.RWRRr ...HHHHHHH.RWRRr
        ..HHFFFFFHH.rrr. ..HHFFFFFHH.rrr.
        ..HHFKFKFHH..T.. ..HHFKFKFHH..T..
        ..HHFFFFFHH..T.. ..HHFFFFFHH..T..
        ..HHFFmFFHH..T.. ..HHFFmFFHH..T..
        ..hHAFFFAHh..T.. ..hHAFFFAHh..T..
        ...AAAFAAA...T.. ...AAAFAAA...T..
        ..AAAAAAAAAAFF.. ..AAAAAAAAAAFF..
        ..AAAAAAAAAaFF.. ..AAAAAAAAAaFF..
        ..AaAOOAAAa..T.. ..AaAOOAAAa..T..
        ..FFAOOAAAa..T.. ..FFAOOAAAa..T..
        ....SSSSSS...T.. ....SSSSSS...T..
        ....AAAAAa...T.. ....AAAAAa...T..
        ...AAAAAAAa..T.. ...AAAAAAAa..T..
        ...AAAAAAAa..T.. ...AAAAAAAa..T..
        ....nn..nn...T.. .....nnnn....T..
        ....nn..nnn..T.. .....nnnnn...T..""", f, A="#a88a68", a="#7d6349", H="#7a4a2a", h="#5a3420", m="#c0604a", O="#c9713e")


def krampusz(f):
    return art("""
        h......h.... h......h.Y.Y
        hh....hhY.Y. hh....hh.YoY
        .hrrrrh.Y.YY .hrrrrh.YoYo
        .RRRRRRroYoY .RRRRRR.YoYo
        .RWKRWKroYoY .RWKRWKroYo.
        .RRRRRRr.YoY .RRRRRRrxxx.
        .RWkkWRr.xxx .RWkkWRrYo..
        .rRPPRr..oYo RrRPPRrFF...
        ..kPPkk..FF. kkkPPkkkk...
        .kkPPkkkkk.. .kkPPkkk....
        kkkkPkkkk... ..kkPkd.....
        k.kkkkd....r ..kkkkd...r.
        R.kqkqkd..rr .kkqkqkd.rrr
        .kkkqkkd...r ..kkqkkd..r.
        ..kkkkdrrrr. ..kkkkdrrrr.
        .kkk.kkd.... .kkk.kkd....
        .ddd..ddd... .ddd..ddd...""", f, R="#bf3a40", r="#83243a", k="#4a3f5e", d="#352c48", q="#7a6c94", x="#e2483d", h="#e6dabd")


def mikulas():
    return art("""
        .....R.......
        ....RYR...yYY
        ...RRYRR..Y.Y
        ...RYYYr..Y.Y
        ...RRYRr....Y
        ...YYYYy...yY
        ...FFFFF...Y.
        ...FKFKF...Y.
        ..WWFFFWW..Y.
        ..WWWWWWW..Y.
        .RWWWWWWWRRF.
        RRWWWWWWwRRF.
        RRRWWWWwrR.Y.
        FRRRWWwRRr.Y.
        .tRRRWRRRr.Y.
        tTTRRRRRrr.Y.
        TTtRRRRRrr.Y.
        TTtWWWWWWw.Y.
        .tt.kk.kk..Y.""")


def goose(f):
    return art("""
        ..WWW. ..WWW.
        ..WKWO ..WKWO
        ..WWW. ..WWW.
        ..WW.. ..WW..
        W.WWW. W.WWW.
        WWWWWw WWWWWw
        .WWWw. .WWWw.
        ..O.O. .O..O.""", f)


def matyi(f):
    """Ludas Matyi pays everything back, three times."""
    p = Px(27, 18)
    for x, g in ((19, f), (14, 1 - f), (9, f)):
        p.paste(goose(g), x, 8)
    p.line(9, 10, 16, 3, P["n"])
    return p.paste(art("""
        ..eeee.. ..eeee..
        .eeeeeeR .eeeeeeR
        .YYYYYY. .YYYYYY.
        .YFFFFY. .YFFFFY.
        .YFKFKF. .YFKFKF.
        ..FFFFF. ..FFFFF.
        ..WnnWW. ..WnnWW.
        .WWnEnWW .WWnEnWW
        .WWnnnWF .WWnnnWF
        .F.nTn.. .F.nTn..
        ..bbbb.. ..bbbb..
        ..bbYb.. ..bbYb..
        ..bbbb.. ..bbbb..
        ..F..F.. ...FF...
        ..F..F.. ...FF...
        ..FF.FF. ...FFF..""", f), 0, 0)


def swimmer(f):
    """Lake Balaton: he has been walking in for half an hour."""
    p = Px(20, 19).paste(art("""
        ......TTTTT....... ......TTTTT.......
        ......TTTTT....... ......TTTTT...F...
        ......RRRRR....... ......RRRRR..FF...
        ...TTTTTTTTTTT.... ...TTTTTTTTTTTF...
        .....FFFFFFF...... .....FFFFFFF..F...
        .....FkkFkkF...... .....FkkFkkF..F...
        .....FFFFFFF...... .....FFFFFFF.FF...
        .....FFrrFFF...... .....FFrrrFF.F....
        ...AAAAFFFAAAA.... ...AAAAFFFAAAA....
        ..AAAAAAAAAAAAA... ..AAAAAAAAAAA.....
        ..AA.AAAAAAA.AA... ..AA.AAAAAAA......
        ..FF.AaAAAaA.FF... ..FF.AaAAAaA......
        .RRWWWRRRWWWRRR... .RRWWWRRRWWWRRR...
        RRRWWWRRRWWWRRRW.. RRRWWWRRRWWWRRRW..
        .rRwwwRRRwwwRrr... .rRwwwRRRwwwRrr...""", f, A="#f0816a", a="#cf5f4e", T="#ecd9a4"), 0, 0)
    p.rect(1, 16, 18, 1, "#e6fbf6"); p.rect(0, 17, 20, 2, "#8adccb"); p.rect(2 + f, 17, 6, 1, "#e6fbf6"); p.rect(11 - f, 18, 6, 1, "#e6fbf6")
    return p


def angler(f):
    """It was this big. The fish begs to differ."""
    p = Px(24, 18).paste(art("""
        .......eeee....... .......eeee.......
        ......eeeeee...... ......eeeeee......
        ....eeeeeeeeee.... ....eeeeeeeeee....
        ......NFFFFN...... ......NFFFFN......
        ......NKFFKF...... ......NKFFKF......
        ......FNNNNF...... F.....FNNNNF.....F
        .....OOFFFOO...... FFOOOO.FrrF.OOOOFF
        ....OOOeeOOOFF.... .OOOOOOOeeOOOOOOO.
        ....OOOeeOOFF..... .....OOOeeOOO.....""", f), 0, 0)
    if f:
        p.paste(art("""
            .gg.g
            gKgg.
            .WW.g"""), 17, 11)
    else:
        p.line(14, 7, 21, 0, P["n"]); p.rect(21, 13, 2, 1, P["R"]); p.rect(21, 14, 2, 2, "#ffffff")
        for y in range(1, 13, 2):
            p.dot(22, y, "#ffffff")
    p.paste(art("""
        .TTTTTTTTTTTTTT.
        .nnnnnnnnnnnnnN.
        ..NNNNNNNNNNNN..
        ...NNNNNNNNNN..."""), 0, 10)
    p.rect(0, 16, 24, 2, P["B"]); p.rect(3 + f, 16, 6, 1, P["C"]); p.rect(12 - f, 17, 7, 1, P["C"])
    return p


def climber(f):
    """Clipped in and smiling."""
    p = Px(19, 27)
    p.poly([(1, 25), (1, 17), (3, 15), (3, 9), (5, 7), (6, 3), (8, 1), (13, 1), (14, 5), (16, 8), (16, 13), (17, 15), (17, 25)], "#a9afc4")
    p.poly([(1, 25), (1, 17), (3, 15), (3, 9), (5, 7), (6, 3), (8, 1), (10, 1), (8, 6), (7, 14), (5, 25)], "#dfe3f0")
    p.poly([(13, 1), (14, 5), (16, 8), (16, 13), (17, 15), (17, 25), (13, 25), (12, 17), (13, 10), (11, 4)], "#7f87a5")
    p.outline(INK)
    for y in range(3, 25):
        p.dot(15, y, "#f4f6fc" if y % 7 else INK)
    p.line(10, 17, 14, 13, P["Y"]); p.line(10, 17, 14, 19, P["Y"])
    return p.paste(art("""
        .........F. .F.........
        ...OOO...F. .F.OOO.....
        ..OOOOO.RR. .ROOOOO....
        .OOOOOOORR. .ROOOOOO...
        .NNFFFF.R.. .RNFFFF....
        .NFKFKF.R.. .RFKFKF.F..
        ..FrrFFRR.. .RFrrFF.F..
        .nFFFFRRR.. .RFFFFRRR..
        nnRRRRRR... nRRRRRRRR..
        nnRRRRR.... nnRRRRR....
        FFRRRRR.... nnRRRRR....
        .kkykky.... .kkykky....
        ..bbbbbb... .bbbbbb....
        ..bbb.bb... .bb.bbb....
        ..bb..kkk.. .kkk.bb....
        ..bb....... .....bb....
        ..kkk...... .....kkk...""", f, b="#3f5f94", k="#2b2836", y="#ffd25a"), 2, 6)


def echo(f):
    """Tihany answers. Well, it used to."""
    p = Px(20, 20).paste(art("""
        ....RRRRR.....
        ...RRRRRRR....
        ...RRRRRRRRr..
        ...NNFFFFF....
        ...NFKFFKF....
        ...FFFFFFF....
        ..FFFFKKFFFF..
        ..fFFFmmFFFf..
        ...WFFFFFFW...
        ..WWbbbbbbWW..
        ..bbWWWWWWbb..
        ....bbbbbb....
        ....WWWWWW....
        ....TTTTTT....
        ....TT..TT....
        ....FF..FF....
        ....WW..WW....
        ...RRR..RRR...""", m="#a3323f"), 0, 0)
    if f:
        p.rows(15, 4, ["W....", ".W.W.", ".W..W", ".W..W", ".W.W.", "W...."], P)
    return p


def chess(f):
    """Nobody has won since 1978."""
    p = Px(32, 15)
    for x, y, w, h in (((11, 3, 3, 2), (13, 1, 2, 2), (18, 4, 2, 1), (19, 2, 3, 2)) if f else ((12, 4, 2, 1), (11, 2, 3, 2), (18, 3, 3, 2), (17, 1, 2, 2))):
        p.rect(x, y, w, h, "#eef1fa")
    p.paste(art("""
        ..FFFFF..
        .FFFFFFF.
        .FFFFFFF.
        .WFFKFKF.
        .WFFFFFF.
        .fFWWWWW.
        ..FWFFFW.
        .FFFFFFF.
        FFFFFFFFF
        FFFFFFFFF"""), 0, 2)
    p.paste(art("""
        ..WWWWW..
        WWWWWWWWW
        WFFFFFFWW
        .FKFKFFW.
        .FFFFFF..
        .FFrrFf..
        ..FFFFf..
        .FFFFFFf.
        FFFFFFFFf
        FFFFFFFFf"""), 21, 2)
    p.paste(art("""
        .W.W...k.k.. ...WW..k.k..
        .W.WW.kk.kk. .W.WF.kk.kk.
        SnSnSnSnSnSn SnSnSnSnSnSn
        nSnSnSnSnSnS nSnSnSnSnSnS
        NNNNNNNNNNNN NNNNNNNNNNNN""", f), 9, 6)
    if f:
        p.line(8, 9, 13, 8, P["F"])
    p.rect(1, 12, 30, 1, "#4fb9ae"); p.rect(0, 13, 32, 1, "#4fb9ae"); p.rect(1, 14, 30, 1, "#3a9c98")
    for x, y, w in ((2, 12, 8), (22, 12, 8), (11, 13, 6), (4, 14, 4), (20, 14, 6)):
        p.rect(x + f, y, w, 1, "#a8ebdf")
    return p


def sprites():
    films = dict(buso=(buso, 2), locsolo=(locsolo, 2), csikos=(csikos, 2), dancers=(dancers, 4), matyas=(matyas, 2), krampusz=(krampusz, 2), matyi=(matyi, 2), swimmer=(swimmer, 2), angler=(angler, 2), climber=(climber, 2), echo=(echo, 2), chess=(chess, 2))
    return {"mikulas": mikulas(), **{f"{n}{i}": draw(i) for n, (draw, frames) in films.items() for i in range(frames)}}
