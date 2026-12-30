"""More figures for the postcards: company, childhood, and poses other than standing still."""
import numpy as np

from hero import BLACK, HAIR, HEAD, JEANS, SKIN, SNEAKERS, WHITE, Px, also, hero, open_jacket, shoes, tones, trousers
from pixelkit import dither, noise2, rgb
from scenery import pick

LONG_HAIR = dict(h="#2a1a1c", H="#4a2c26", L="#744a34")
TAN = dict(s="#efb48c", S="#cd8b68", t="#fdd2ac", e="#2a1a24", b="#4a2c26", m="#a8463f", w="#fff8f0", p="#f0a08c", r="#d9606c", B="#8a5a44")

HER = [                                    # long hair, a wide smile; the last rows lie on the shoulders
    "....hhhhhhhh....",
    "..hhHHHHHHhhhh..",
    ".hHHLLHHHHHhhhh.",
    ".hHLLHHHHHHHhhh.",
    "hHLLHHHHhHHHHhhh",
    "hHLHHHHsshHHHHhh",
    "hHHHHhssssshHHhh",
    "hHHhtssssssshHhh",
    "hHhtsBBssBBsShhh",
    "hHhtsessssesShhh",
    "hHhtsessssesShhh",
    "hHhttssstsssShhh",
    "hHhtprwwwwrpShhh",
    "hHhhtsrrrrsShhhh",
    "hHHhhtssssShhhhh",
    "hHHhhhsssShhhhhh",
    "hHHh.SsssS.Hhhhh",
    "hHHh.......Hhhh.",
    ".hHh........Hhh.",
    ".hHh........hhh.",
    "..hh.........h..",
]


def shades_on(p, x, y):
    """sunglasses over the eyes of a head whose corner is at x, y"""
    p.rect(x + 2, y + 9, 10, 1, "#1c1620")
    p.rect(x + 3, y + 9, 3, 3, "#1c1620"); p.rect(x + 8, y + 9, 3, 3, "#1c1620")
    p.dot(x + 4, y + 10, "#5c6f95"); p.dot(x + 9, y + 10, "#5c6f95")


# ---------------------------------------------------------------- the clothes of the new trips
NAVY = tones("#25284c", "#171936", "#3a3f6d", "#101227")
DENIM = trousers("#7fa3d0", "#587bab", "#b3cdec")
WINE = tones("#8c2338", "#5f1428", "#ab3b4d", "#480e1e")
TAUPE = trousers("#b7a793", "#8c7d6c", "#d3c5b0")
CHINO = trousers("#cbb48c", "#9f8961", "#e4d2ae")
SAND = trousers("#dcc8a4", "#b39d77", "#f1e2c4")
COAL = tones("#1d1e2c", "#11111b", "#343649", "#0a0a12")
INKY = trousers("#1d1e2c", "#11111b", "#343649")
WHITES = shoes("#ffffff", "#b4bace")
SANDALS = shoes("#b08a62", "#6f5138")


def little_palms(p, x, y):
    """the pale palm trees printed on the navy shirt"""
    for i, j in [(5, 2), (12, 2), (8, 4), (14, 4), (3, 4), (6, 6), (11, 6), (9, 8), (5, 9), (13, 9), (1, 3), (16, 3), (8, 11), (11, 11)]:
        if p.a[y + j, x + i, 3] and tuple(p.a[y + j, x + i, :3]) in {(37, 40, 76), (23, 25, 54), (58, 63, 109)}:
            p.dot(x + i, y + j, "#d7cfc0")


def collar(light, shade, button=None):
    def draw(p, x, y):
        p.rect(x + 6, y, 2, 1, light); p.rect(x + 10, y, 2, 1, shade); p.dot(x + 7, y + 1, light); p.dot(x + 10, y + 1, shade)
        if button:
            p.dot(x + 9, y + 2, button); p.dot(x + 9, y + 4, button)
    return draw


def bow_tie(p, x, y):
    """a dinner jacket: white shirt front, lapels, bow tie, a folded handkerchief"""
    for j in range(0, 11):
        half = [2, 2, 3, 3, 3, 2, 2, 2, 1, 1, 0][j]
        for i in range(9 - half - 1, 9 + half + 1):
            p.dot(x + i, y + j, "#d5dbea" if i >= 9 + half - 1 else "#ffffff")
        p.dot(x + 9 - half - 2, y + j, "#3d4056"); p.dot(x + 9 + half + 1, y + j, "#0a0a12")
    p.rect(x + 5, y, 3, 3, "#0a0a12"); p.rect(x + 10, y, 3, 3, "#0a0a12"); p.rect(x + 8, y + 1, 2, 1, "#2f3144"); p.dot(x + 6, y, "#2f3144"); p.dot(x + 11, y, "#2f3144")
    p.dot(x + 8, y + 4, "#5a86b8"); p.dot(x + 8, y + 7, "#5a86b8")
    p.rect(x + 13, y + 4, 2, 1, "#ffffff"); p.dot(x + 14, y + 3, "#ffffff")
    p.dot(x + 8, y + 11, "#3d4056")


OUTFITS = {
    "portofino": lambda: hero(NAVY, DENIM, WHITES, shorts=True, straps=True, short_sleeves=True, belt="#587bab", over=little_palms),
    "margherita": lambda: hero(NAVY, DENIM, WHITES, shorts=True, straps=True, shades=True, short_sleeves=True, belt="#587bab", over=little_palms),
    "gala": lambda: hero(COAL, INKY, shoes("#2b2c3a", "#0a0a12"), belt="#0a0a12", over=bow_tie),
    "ibiza": lambda: hero(WINE, TAUPE, SANDALS, short_sleeves=True, belt="#8c7d6c"),
    "abu-dhabi": lambda: hero(WHITE, CHINO, WHITES, short_sleeves=True, belt="#9f8961", over=collar("#ffffff", "#c2c8dc", "#5b6484")),
    "palace": lambda: hero(WHITE, CHINO, WHITES, short_sleeves=True, straps=("#17181f", "#3a3c49", "#2b2d38", "#17181f", "#23252f", "#101117"), belt="#9f8961", over=collar("#ffffff", "#c2c8dc", "#5b6484")),
    "mosque": lambda: hero(WHITE, CHINO, WHITES, short_sleeves=True, belt="#9f8961", head="side", over=collar("#ffffff", "#c2c8dc", "#5b6484")),
    "burj": lambda: hero(COAL, CHINO, WHITES, short_sleeves=True, belt="#0a0a12", head="side", over=collar("#343649", "#11111b")),
}


def her(outfit, shades=None, kick=False):
    """her, 26 x 44: 'summer' in a crochet top and a short skirt, 'shawl' in a long white dress"""
    p = Px(26, 45)
    c = dict(TAN, q="#f6ead2", Q="#cbb088", z="#fffaf0", v="#fbf8f4", V="#d3d2de", U="#b3b4c8", o="#d09a52", O="#8f5d2c", i="#8a4f2c", x="#6b5140", X="#46342b",
             k="#c49a68", K="#94683f", R="#b5443c", N="#40333a", j="#dfc094")
    y = 16
    if outfit == "summer":
        p.rows(4, y, [
            "......ssssSS......",
            "...qtsssssssSQ....",
            "..ttqqsssssQQSS...",
            ".tttqzqqzqqzQsSS..",
            ".ttsqqzqqzqqQsSS..",
            ".tssqzqqzqqzQsSS..",
            ".tssqqzqqzqqQsSS..",
            ".tssQqQqQqQqQsSS..",
            ".tssvvvvvvvvVsSS..",
            ".ttsvvvvvvvVVsSS..",
            "..tsvvvvvvvVVsS...",
            "..tsvvVvvVvvVVS...",
            "...vvvVvvVvvVUV...",
            "...vvvVvvVvvVUV...",
            "..vvvVvvVvvVvVUV..",
            "..vvvVvvVvvVvVUV..",
            "..VVVUVVUVVUVUUU..",
            ".....tssS.tssS....",
            ".....tssS.tssS....",
            ".....tssS.tssS....",
            ".....tssS.tssS....",
            ".....tssS.tssS....",
            ".....tss...ssS....",
            ".....tss...ssS....",
            ".....xxx...xxx....",
            "....xxsx..xxsx....",
            "....XXXX..XXXX....",
        ], c)
        for j in range(8):                 # the strap of the bag, and the bag
            p.dot(4 + 13 - j * .55, y + 1 + j, c["i"])
        p.rect(4 + 9, y + 9, 6, 5, c["o"]); p.rect(4 + 9, y + 9, 6, 1, c["i"]); p.rect(4 + 14, y + 10, 1, 4, c["O"]); p.rect(4 + 9, y + 13, 6, 1, c["O"]); p.dot(4 + 11, y + 10, c["i"]); p.dot(4 + 12, y + 10, "#f2dca0")
        if kick:
            p.a[y + 17:y + 27, 13:] = 0
            for i, j, w, h, q in [(12, 17, 4, 2, "s"), (14, 18, 4, 2, "s"), (16, 19, 5, 2, "s"), (19, 17, 3, 3, "s"), (12, 19, 3, 1, "S"), (15, 20, 4, 1, "S"), (18, 21, 3, 1, "S"), (21, 14, 3, 4, "x"), (24, 15, 1, 4, "X"), (22, 18, 3, 1, "X"), (22, 15, 1, 1, "s")]:
                p.rect(i, y + j, w, h, c[q])
    else:
        p.rows(4, y, [
            "......ssssSS......",
            "....kkksssKkK.....",
            "..kkkkjkkkKkkKK...",
            ".kkkNkkkkkkNkkKK..",
            ".kjkNkkRkkkNkkKK..",
            "kkkkNkkkNkkNkRkKK.",
            "kkRkkkNkkkKKkkkKK.",
            ".kkkvvNkkkvVVkKK..",
            "..tsvvkNkvvVVsS...",
            "..tsvvkkNvvVVsS...",
            "..tssvvkkvvVsSS...",
            "...tssvvkvssSS....",
            "...vvtsssssSVV....",
            "...vvvtssSvvVV....",
            "...vvvvoOvvVvV....",
            "..vvvVvovOvVvVV...",
            "..vvvVoooooOvVV...",
            "..vvvVooooOOvVV...",
            "..vvvVvoooOvvVUV..",
            "..vvvVvvvVvvvVUV..",
            "..vvvVvvvVvvvVUV..",
            "..VVVUVVVUVVVUUU..",
            ".....tss..ssS.....",
            ".....tss..ssS.....",
            ".....kss..ksS.....",
            "....KksK.KksK.....",
            "....KKKK.KKKK.....",
        ], c)
    p.rows(4, 0, HER, {**LONG_HAIR, **TAN})
    if shades == "on":
        p.rect(7, 9, 10, 1, "#2a1a24"); p.rect(8, 9, 3, 3, "#5a2a34"); p.rect(13, 9, 3, 3, "#5a2a34"); p.dot(8, 9, "#b06a70"); p.dot(13, 9, "#b06a70")
    elif shades == "up":
        p.rect(8, 3, 9, 1, "#c98f7c"); p.rect(8, 2, 3, 2, "#8a5a5c"); p.rect(14, 2, 3, 2, "#8a5a5c"); p.dot(9, 2, "#e8c0b0"); p.dot(15, 2, "#e8c0b0")
    return p


def leaning():
    """leaning back on a rail with both elbows, one foot crossed over the other"""
    p = Px(36, 48)
    c = dict(SKIN, w="#eef0f6", W="#c2c8dc", l="#ffffff", d="#9fa8c6", k="#dcc8a4", K="#b39d77", j="#f1e2c4", x="#ffffff", X="#b4bace", a="#4fb0c8", n="#23262f")
    p.rows(3, 19, [
        ".........llw..wwWW............",
        "......lllwwwssswwwWWW.........",
        ".....llwwwwwwwwwwwwwWWW.......",
        "....llwwwwwwwwwwwwwwwWWW......",
        "...llwwWwwwwwwwwwwwwdWWWW.....",
        "..tllw.Wwwwwwwwwwwwwd.WWSS....",
        ".tts...Wwwwwwwwwwwwwd...sSS...",
        "tts....Wwwwwwwwwwwwwd....sSS..",
        "ttss...Wwwwwwwwwwwwwd...ssSS..",
        ".tss...Wwwwwwwwwwwwwd...ssS...",
        ".aaa...Wwwwwwwwwwwwwd...nnn...",
        ".tss...Wwwwwwwwwwwwwd...tsS...",
        ".tss...WWwwwwwwwwwwWd...tsS...",
        "..ts....jkkkkkkkkkkK.....sS...",
        "........jkkkkkkkkkkK..........",
        "........jkkkkkKkkkkK..........",
        "........jkkkkK.kkkkKK.........",
        "........jkkkK..jkkkkK.........",
        "........jkkkK...jkkkKK........",
        ".........tssS....tssSS........",
        ".........tssS...tssSS.........",
        ".........tssS..tssSS..........",
        ".........tssS.tssSS...........",
        "..........tssStsSS............",
        "..........tssSxxS.............",
        "..........tssSxxxX............",
        "..........xxxX.xxxX...........",
        ".........xxxxX..XXXX..........",
        ".........XXXXX................",
    ], c)
    for i, j, q in [(10, 3, "#8a5a2c"), (11, 3, "#8a5a2c"), (9, 4, "#e2483d"), (10, 4, "#ffd25a"), (11, 4, "#3d8bd4"), (12, 4, "#4fa64a"), (9, 5, "#3d8bd4"), (10, 5, "#4fa64a"), (11, 5, "#e2483d"), (12, 5, "#ffd25a"),      # a splash of colour on the shirt
                    (9, 6, "#ffd25a"), (10, 6, "#e2483d"), (11, 6, "#4fa64a"), (12, 6, "#3d8bd4"), (10, 7, "#b9c0d2"), (11, 7, "#b9c0d2"), (10, 9, "#8d95ad"), (11, 9, "#8d95ad"), (12, 9, "#8d95ad"), (9, 9, "#8d95ad")]:
        p.dot(3 + i + 3, 19 + j + 1, q)
    p.rows(9, 1, HEAD, {**HAIR, **SKIN})
    return p


def foot_up():
    """one foot up on a suitcase, arms folded over the knee, in a loud holiday shirt"""
    p = Px(32, 50)
    c = dict(SKIN, **{"1": "#d92f3f", "2": "#9c1c30", "3": "#f0525a", "5": "#c93a3f", "6": "#96252f"}, w="#ffffff", d="#c2c8dc", c="#ffe08a", g="#5fae4a", x="#ffffff", X="#b4bace", n="#2a1a24")
    p.rows(1, 18, [
        "..........333ss1122...........",
        "........33311ww112222.........",
        ".......3331c1www1122222.......",
        "......3331g11www1c1222222.....",
        "......33c1111www11g12c222.....",
        ".....333111c1www111c112g22....",
        ".....33g1111wwww11111.2222....",
        ".....33c1111wdwd.1111..222....",
        ".....t311g1.wwww.111c..2SS....",
        "....tts1c11.wwww.1g11..sSS....",
        "....ttssssssssssssssssssSS....",
        "....tsssssssssssssssssnsSs....",
        ".....tss1111.SSSSS.111.sss....",
        "......111c11tsssssS1111.......",
        "......311111tsssssS1122.......",
        "......5111c1tsssssS6622.......",
        "......555555ttssssS6666.......",
        ".......55555ttsssSS666........",
        ".......55555.tssssS.6.........",
        ".......55555.tsssS............",
        ".......tsss..tsssS............",
        ".......tsss..tsssS............",
        ".......tsss..tsssS............",
        ".......tsss..tssS.............",
        ".......tsss..tssS.............",
        ".......tsss..tssS.............",
        ".......tsss..xxxx.............",
        ".......tss...xgxxX............",
        ".......tss..xxxxxX............",
        ".......tss..XXXXXX............",
    ], c)
    p.rows(9, 0, HEAD, {**HAIR, **SKIN})
    return p


def on_the_wall():
    """half sitting on a low wall, one hand on the rail behind"""
    p = Px(34, 54)
    c = dict(SKIN, **{"1": "#8c2338", "2": "#5f1428", "3": "#ab3b4d", "4": "#480e1e", "5": "#b7a793", "6": "#8c7d6c", "7": "#d3c5b0"}, x="#b08a62", X="#6f5138", n="#23262f", a="#dfe5ec")
    p.rows(0, 18, [
        "..............33ss12..............",
        "...........333111111222...........",
        "..........33111111111122..........",
        ".........3331111111111222.........",
        ".........33311111111112222........",
        "........3331111111111412222.......",
        "........332111111111142222........",
        "........ts211111111114.tSS........",
        ".......tts211111111114..sSS.......",
        ".......tss211111111114..sSS.......",
        ".......ts.211111111114..sSS.......",
        "......tts.211111111114.ssS........",
        "......tss.211111111114.ssS........",
        "......nn..22111111112.anaS........",
        ".....tss..7755555555566sss........",
        ".....tss.775555555555566sS........",
        ".....tS..7555555665555566.........",
        ".........7555555.65555566.........",
        ".........7555556..65555566........",
        ".........7555556...7555556........",
        ".........755556....7555556........",
        "..........75556.....755556........",
        "..........75556.....7555566.......",
        "..........77566......755556.......",
        "..........tssS.......755556.......",
        ".........xsssX.......7555566......",
        ".........xxxXX........755556......",
        ".........XXXX.........755556......",
        "......................7555566.....",
        ".......................755556.....",
        ".......................777666.....",
        ".......................tssS.......",
        "......................xxssX.......",
        ".....................xxxxXX.......",
        ".....................XXXXX........",
    ], c)
    p.rows(9, 1, HEAD, {**HAIR, **SKIN})
    return p


STRAW = dict(T="#e6d4a2", j="#f7ecca", J="#c4ab74", Z="#8a744a", B="#2c3f78", N="#1f2c58")
BROWN = dict(h="#3a2420", H="#5a3828", L="#80553a")
SUNNY = dict(s="#e9aa7e", S="#c17f5a", t="#fbcb9f", e="#2a1a24", b="#c08358", m="#a8463f", w="#fff8f0", p="#e8927a")


def on_the_box():
    """a boy in a big straw hat on the driver's seat, looking to the right"""
    p = Px(26, 38)
    c = dict(SUNNY, **STRAW, **BROWN, **{"1": "#f2f3f8", "2": "#c4cadd", "3": "#ffffff", "5": "#3f5fa8", "6": "#2a3f78", "7": "#9fb4e0"}, d="#8d95ad", x="#2b2836", X="#15131c", a="#7fd0e0")
    p.rows(0, 0, [
        ".........jjTTTJ...........",
        "........jTTTTTTJ..........",
        "........jTTTTTTJJ.........",
        "........TTTTTTTTJ.........",
        "........BBBBBBBBN.........",
        ".ZjjTTTTTTTTTTTTTTTTJJZ...",
        "...ZZJJJJJJJJJJJJJJZZ.....",
        "........hhsssssss.........",
        ".......hhhssbbsbbs........",
        ".......hShssessess........",
        ".......hShssessesst.......",
        "........Sssssssss.........",
        "........Sssspsmms.........",
        ".........Sssssmms.........",
        "..........SSsss...........",
        ".......333ss1122..........",
        "......33111111112222......",
        ".....3311dd1d111112222....",
        ".....3311d1dd1d111222.....",
        ".....ts111d1dd1111.sS.....",
        ".....ts1111d111111.sS.....",
        ".....tss1111111112.sS.....",
        "......tss111111112ssS.....",
        ".......tss1111111ssS......",
        ".......5tssssssssss6......",
        "......5575assss7ssss66....",
        "......757575757575tsS6....",
        "......5575557555755556....",
        ".......555755575555566....",
        "...............5tssS......",
        "...............tssS.......",
        "...............tssS.......",
        "...............tssS.......",
        "...............tssS.......",
        "...............tssS.......",
        "...............tssS.......",
        "...............tsssS......",
        "...............xxxxxX.....",
    ], c)
    return p


def in_the_back():
    """a grown-up under the canopy: straw hat, dark glasses, orange vest"""
    p = Px(22, 25)
    c = dict(SUNNY, T="#c9a56a", j="#e3c78f", J="#94753f", B="#5a4326", h="#3a2420", K="#1c1620", o="#eda12f", O="#b8711c", k="#2b2836", u="#d9c8a6", U="#a8946e")
    p.rows(0, 0, [
        "......jjTTTJ..........",
        ".....jTTTTTTJ.........",
        ".....TTTTTTTTJ........",
        ".....BBBBBBBBB........",
        "..jjTTTTTTTTTTTJJ.....",
        "...JJJJJJJJJJJJJ......",
        "......hssssssS........",
        "......KKKKKKKK........",
        "......sKKssKKS........",
        "......ssssssSS........",
        ".......ssmmsS.........",
        "........sssS..........",
        "......ooossSooO.......",
        "....ttsooooooookSS....",
        "...ttssoooooookOsSS...",
        "...tss.ooooookoO.sSS..",
        "...tss.oooookooO..sSS.",
        "...tss.ooookoooO..sSS.",
        "...tss.oookooooO.sSS..",
        "...tsssookoooooO.sS...",
        "....tssssssoooOssS....",
        ".....uuuuusssssuuU....",
        ".....uuuuuuuuuuuuUU...",
        ".....uuuuuuuuuuuuUU...",
        "......tsS....tsS......",
    ], c)
    return p


def boy_with_hat():
    """the same hat, a blue vest, one arm out to the side"""
    p = Px(30, 46)
    c = dict(SUNNY, **STRAW, **BROWN, **{"1": "#4f9fe6", "2": "#2f78c0", "3": "#8cc6f5", "5": "#23305c", "6": "#161f40", "7": "#3f5088"}, x="#6b5140", X="#46342b", a="#ffffff")
    p.rows(2, 0, [
        "......jjTTTTJ.............",
        ".....jTTTTTTTJ............",
        ".....jTTTTTTTJJ...........",
        ".....TTTTTTTTTJ...........",
        ".....BBBBBBBBBN...........",
        "ZjjTTBBBBBBBBNTTTJZ.......",
        ".ZZJTTTTTTTTTTTJJZ........",
        "....hhssssssshh...........",
        "....hsssssssssh...........",
        "....tsbbsssbbsS...........",
        "....tssesssessS...........",
        ".....tsesssesS............",
        ".....tsssSsssS............",
        ".....tspwwwpsS............",
        "......tssmssS.............",
        ".......SsssS..............",
        ".....331sss112............",
        "....t3111111112SS.........",
        "...tt3111111112sSS........",
        "...tss311111112.sSS.......",
        "...ts.311111112..sSS......",
        "...ts.311111112...sSS.....",
        "...ts.311111112....sSS....",
        "...ts.311111112....tsS....",
        "...ts.311111112....tsS....",
        "...ts.331111122....aaa....",
        "...sS.755555556....tssS...",
        "......755555556....ts.....",
        "......755555556...........",
        "......755565556...........",
        "......7555.5556...........",
        "......7555.5556...........",
        ".......tss..ssS...........",
        ".......tss..ssS...........",
        ".......tss..ssS...........",
        ".......tss..ssS...........",
        ".......tss..ssS...........",
        ".......xxx..xxX...........",
        "......xxxX..xxxX..........",
    ], c)
    p.dot(17, 9, "#2a1a24"); p.line(17, 10, 15, 17, "#2b2836"); p.dot(14, 19, "#2b2836")      # the string of the hat
    return p


def little_sister():
    """an orange sun hat and a purple summer dress"""
    p = Px(22, 38)
    c = dict(SUNNY, o="#f08a34", O="#c25f1c", l="#ffb86a", v="#7d62b8", V="#56428c", q="#e0709c", Q="#b04a78", W="#cfc0f0", h="#8a5a3a", a="#ffffff", r="#d9606c")
    p.rows(0, 0, [
        "......oooooooo........",
        ".....olloooooOO.......",
        ".....oloooooooO.......",
        ".....oooooooooO.......",
        ".....OOOOOOOOOO.......",
        "..ooolloooooooooOO....",
        ".oolloooooooooooooO...",
        ".OOOOOOOOOOOOOOOOOO...",
        "...OhhssssssshhO......",
        "....hssssssssSh.......",
        "....hsbbssbbsSh.......",
        "....tssessessS........",
        "....tssessessS........",
        "....tpsstssspS........",
        ".....tssrrssS.........",
        "......tsssSS..........",
        ".......sssS...........",
        ".....vssssssVS........",
        "....tsvqqqqVssS.......",
        "...tsaqqqqqqQ.sS......",
        "...tssvWvvvWV.sS......",
        "....tsvvWvWvV..sS.....",
        ".....sqqqqqqQ..sS.....",
        ".....qqqWqqqQ..sS.....",
        ".....vvvvvvvV..sS.....",
        "....vWvvWvvvVV.ts.....",
        "....qqqqqqqqqQ........",
        "....qqWqqqWqqQ........",
        "...vvvvvvvvvvVV.......",
        "...vvWvvvWvvvVV.......",
        "...VVVVVVVVVVVV.......",
        "......tss..ssS........",
        "......tss..ssS........",
        "......tss..ssS........",
        "......tss..ssS........",
        "......tss..ssS........",
        "......ooo..ooO........",
        ".....oooO..oooO.......",
    ], c)
    return p


def ta_da():
    """a boy in swimming shorts showing off what stands next to him"""
    p = Px(28, 42)
    c = dict(SUNNY, **BROWN, W="#e9edf5", B="#2f9ad0", K="#20222e", k="#363a4c", x="#2b2836", X="#15131c")
    p.rows(0, 0, [
        "......hhhhhh................",
        "....hhHHHHHhhh..............",
        "...hHLLHHHHHhhh.............",
        "...hHLHHHHHHhhh.............",
        "...hHHhhshHhhhh.............",
        "...hhsssssssshh.............",
        "...htsbbssbbsSh.............",
        "...tssssssssSS..............",
        "...tssesssesSS..............",
        "....tsesssesS...............",
        "....tsssSsssS...............",
        "....tspwwwpsS...............",
        ".....tssmssS................",
        "......SsssS.................",
        ".....ttssssSS...............",
        "...tttssssssssSS............",
        "..ttsstsssssssSSS...........",
        "..tss.tsssssS..sSSS.........",
        "..tss.tsssssS....sSSSsss....",
        "..tss.tsssssS......ssssst...",
        "...tsssssssssss.............",
        "....tssssssssst.............",
        "......tsssssS...............",
        ".....WWWWWWWWW..............",
        ".....WBkKKKKBW..............",
        ".....WBkKKKKBB..............",
        ".....WBkKKKKKB..............",
        ".....WBkKKKKKB..............",
        ".....WBkKKKKKB..............",
        ".....WBkKK.KKB..............",
        ".....WBkKK.KKB..............",
        ".....BBkKK.KKB..............",
        "......tssS.tssS.............",
        "......tssS.tssS.............",
        "......tssS.tssS.............",
        "......tssS.tssS.............",
        "......tss...ssS.............",
        "......tss...ssS.............",
        ".....xxxX...xxxX............",
        ".....XXXX...XXXX............",
    ], c)
    return p


def kneeling():
    """down on one knee, head bowed, seen half from behind"""
    p = Px(32, 40)
    c = dict(SKIN, **HAIR, **{"1": "#eef0f6", "2": "#c2c8dc", "3": "#ffffff", "4": "#a3acc8", "5": "#d9c7a2", "6": "#b09a74", "7": "#f0e2c2"}, x="#ffffff", X="#b4bace", g="#2f8a5a", n="#7d8597")
    p.rows(0, 0, [
        "...............hhhhhh...........",
        ".............hhHHHHHhhh.........",
        "............hHLLHHHHHHhh........",
        "............hHLHHHHHHHHhh.......",
        "............hHHHHHHHHHHhhh......",
        "............hHHHHHHHHHhhhh......",
        "............hHHtSHHHhhhhh.......",
        ".............hHtShHhsssss.......",
        ".............hHssShssbsss.......",
        "..............SsssssSessst......",
        "..............SSssssssssst......",
        ".........3333..SSsssssms........",
        "......333311133.SSSsss..........",
        "....3331111113333SSS............",
        "...3331111111111332.............",
        "...3311111111111122.............",
        "..33111111111111222.............",
        "..331111111111112222............",
        "..3311141111111112222...........",
        "..3311114111111111222...........",
        ".33111111411111111.ssS..........",
        ".331111111141111112tsS..........",
        ".331111111111111112tsS..........",
        ".331111111111111122.tsS.........",
        ".33111111111111112..tnn.........",
        ".3311111111111112...tsS.........",
        "..33111111111112.77.tssS........",
        "..3331111111112775555ssS........",
        "...333311111227755555555........",
        "...7772222227755555555556.......",
        "...77755555555555555555566......",
        "....7755555555555555555666......",
        ".....775555555666666ttssSS......",
        "....xx.77555666ttsssssssSS......",
        "...xxxX.tttsssssssssssSS........",
        "...xgxXtssssssSSSSSSSS..........",
        "...xxxX.SSSS....................",
        "..xxxxX.........................",
        "..xxxX..........................",
        "..XXX...........................",
    ], c)
    return p


def climber():
    """sitting on a ledge: sun hat, harness, helmet beside him, a thumb up"""
    p = Px(42, 50)
    c = dict(SKIN, **HAIR, **{"1": "#6d7aa0", "2": "#4c577c", "3": "#8f9cc0", "4": "#384264", "5": "#23242e", "6": "#14151c", "7": "#3a3c4a"}, q="#5a5058", Q="#3d353e", l="#7d7078", T="#3fb0a8", U="#23807c", V="#e09a3a",
             y="#e8f02c", Y="#b9c418", W="#fbff8a", o="#9aa0b0", O="#6d7384", x="#2b2f48", X="#171a2a", r="#e0506a", w="#e9edf5")
    p.rows(0, 0, [
        "...........qqqqqq.........................",
        "..........qllqqqqq........................",
        ".........qllqqqqqqq.......................",
        ".........qlqqqqqqqQ.......................",
        ".........qqqqqqqqqQ.......................",
        "........qqqqqqqqqqqQQ.....................",
        "......qqqqqqqqqqqqqqqQQ...................",
        ".....qqQQQQQQQQQQQQQQQQQ..................",
        ".....QQ.hhsssssssssS..QQ..................",
        "........hSssssssssss......................",
        "........hSssessssesS......................",
        "........SSssessssesS......................",
        ".........SsssssSsssS......................",
        ".........SssmssssmsS......................",
        "..........SsswwwwsS.......................",
        "...........SSsssSS........................",
        "............SSsS..........................",
        "........3333ssS11.........................",
        "......33311111111122......................",
        ".....33111111111111222...............ss...",
        ".....311111111111112222..............ts...",
        "....3311111111111112222ssssss........tss..",
        "....33111111111111122ssssssssssssss..tsss.",
        "....331111111111111224sssssssssssssssssssS",
        "....33111111111111112.SSSSSSssssssssssssSS",
        "....331111111111111124.......SSSSSS..SSSS.",
        "....33111111111111112.....................",
        "....33111111111111112.......sss...........",
        "....3311111111111112....sssssssss.........",
        "....33111111111111124.sssssssssssS........",
        "....33111111111111124555tsssssssSSS.......",
        "....2221111111122TT555555ssss.ssssS.......",
        ".....TTTUTTTTTTTTUU55555V.sss.tssss.......",
        ".....UUUVUUUUUUUVU5555555Usss.tssss.......",
        "......5555yyyyyyy55555555Usss..tssS.......",
        "......555yWWyyyyyyy555666.sss..tssS.......",
        ".......5yWWyyyyyyyyY5666.ssss..tssS.......",
        "........yWyyyyyKKyyY666..sss...tssS.......",
        "........yyyyyyKKKyyYY6..ssss...tssS.......",
        "........yyyyyyyyyKKYY..ssss....tssS.......",
        "........yyyyyyyyyyyYY.xxsss....oooO.......",
        ".........yyyyyyyyyYYxxxxxs.....oooO.......",
        ".........YYyyyyyYYYxrxxxxx.....oooO.......",
        "...........YYYYYYYXXXXXXXX....xxxoO.......",
        "..............................xrxxxx......",
        "..............................xxxxxxxx....",
        "..............................wwwwwwwX....",
    ], dict(c, K="#4a5a10"))
    return p


def at_the_party():
    """head and shoulders behind a table, in a paper hat printed with crayfish"""
    p = Px(40, 58)
    c = dict(SKIN, **HAIR, **{"1": "#1f2130", "2": "#12131d", "3": "#363a50", "4": "#0a0a12"}, W="#ffffff", w="#d9dfee")
    y = 36
    p.rows(6, y - 1, [
        "............ssSS...........",
        ".........33.WWWw.22........",
        ".......3331.WWWw.1222......",
        ".....333111.WWWw.1112222...",
        "....33111111WWWw11111222...",
        "...331111111WWWw111111222..",
        "...331111111WWWw111111222..",
        "..3311111111WWWw1111111222.",
        "..331111111 WWWw1111111222.".replace(" ", "1"),
        "..33141111111WWw1111141222.",
        "..33141111111WWw1111141222.",
        "..331411111111Ww1111141222.",
        "..331411111111Ww1111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
        "..331411111111111111141222.",
    ], c)
    p.rows(12, y - 18, HEAD, {**HAIR, **SKIN})
    # a white paper cone, a little crooked, printed with crayfish
    p.rows(11, 0, [
        "............w.....",
        "...........wW.....",
        "...........wWs....",
        "..........wRWR....",
        "..........wRRRs...",
        ".........wWWRWs...",
        ".........wWWRWs...",
        "........wWWWWWss..",
        "........wWWWWWss..",
        ".......wRWWWWWRs..",
        ".......wRRWWWRRs..",
        "......wWWRWRWRWss.",
        "......wWWWRRRWWssR",
        ".....wWWWRRRRRWsRR",
        ".....wWWWWRrRWWssR",
        "....RWWWWRRRRRWWss",
        "....RRWWWWRrRWWWss",
        "...wRWWWWWRRRWWWss",
        "...wWWWWWWRrRWWWss",
        "..wWWWWWWRRWRRWWss",
        "..dwWWWWWWWWWWWsd.",
        "....dwWWWWWWWWsd..",
        "......dddwwwdd....",
    ], dict(w="#ffffff", W="#fbf4ea", s="#d6c8bc", d="#9c8b80", R="#e0362f", r="#a92420"))
    return p


def in_the_sand():
    """sitting on a dune, seen from behind: a red and white scarf around the head, both hands in the sand"""
    p = Px(52, 48)
    yy, xx = np.mgrid[0:48, 0:52].astype(float)
    LINEN = ["#8f98b8", "#bcc4d8", "#e4e8f2", "#fdfdff"]
    n = noise2(48, 52, 2.4, 3.6, 5)

    def limb(points, w0, w1, ramp, base):
        for k in range(61):
            f = k / 60 * (len(points) - 1)
            i = min(len(points) - 2, int(f))
            g = f - i
            cx, cy = points[i][0] * (1 - g) + points[i + 1][0] * g, points[i][1] * (1 - g) + points[i + 1][1] * g
            r = (w0 + (w1 - w0) * k / 60) / 2
            for y in range(int(cy - r - 1), int(cy + r + 2)):
                for x in range(int(cx - r - 1), int(cx + r + 2)):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + .2 and 0 <= x < 52 and 0 <= y < 48:
                        p.dot(x, y, pick(ramp, base - (x - cx) / r * .20 + (n[y, x] - .5) * .5, x, y))
    limb([(36, 31), (39, 27), (38, 23)], 6, 5, ["#6b5a3c", "#9f8961", "#cbb48c"], .5)                    # a knee
    limb([(16, 18), (9, 28), (3, 39)], 7, 5, LINEN, .62)
    limb([(33, 18), (39, 28), (46, 38)], 7, 5, LINEN, .56)
    p.rect(0, 40, 5, 3, "#efb48c"); p.rect(0, 40, 5, 1, "#fdd2ac"); p.rect(46, 39, 3, 3, "#cd8b68"); p.rect(47, 41, 5, 2, "#efb48c"); p.rect(48, 41, 4, 1, "#fdd2ac")
    m = np.zeros((48, 52), bool)
    left = np.interp(np.arange(48), [13, 15, 18, 26, 38, 43], [20, 15, 13.5, 14, 13, 15.5])
    right = np.interp(np.arange(48), [13, 15, 18, 26, 38, 43], [29, 34, 35.5, 35, 36, 33.5])
    for y in range(13, 44):
        m[y] = (np.arange(52) >= round(left[y])) & (np.arange(52) <= round(right[y]))
    t = .70 - (xx - 24) / 34 - (yy - 13) / 130 + (n - .5) * .55
    p.fill(m, dither(t, LINEN, 2.4))
    p.rect(14, 19, 21, 1, "#bcc4d8"); p.rect(15, 43, 18, 1, "#8f98b8")
    for a, b in [((17, 24), (19, 36)), ((31, 22), (29, 34)), ((22, 36), (31, 40)), ((15, 38), (22, 41))]:
        p.line(*a, *b, "#bcc4d8")
    # the scarf
    e = ((xx - 24.5) / 7.6) ** 2 + ((yy - 7) / 7.4) ** 2 <= 1
    check = (xx.astype(int) + yy.astype(int)) % 2 == 0
    p.fill(e, "#b52a40"); p.fill(e & check & (yy > 1), "#e9a7a8"); p.fill(e & (xx < 21) & check, "#f7d3ce"); p.fill(e & (xx > 28), "#8f1d33"); p.fill(e & (xx > 28) & check, "#c4505e")
    p.rect(17, 9, 15, 1, "#8f1d33"); p.rect(17, 10, 15, 2, "#c8324a")
    for x in range(18, 32, 2):
        p.dot(x, 10, "#f7d3ce")
    p.rect(20, 13, 9, 2, "#cd8b68")
    p.poly([(25, 9), (32, 8), (34, 17), (35, 23), (30, 26), (26, 33), (24, 33), (26, 20)], "#c8324a")      # its loose end
    end = np.all(p.a[..., :3] == rgb("#c8324a").astype(np.uint8), -1) & (yy > 11) & (xx > 22)
    p.fill(end & ((xx.astype(int) * 2 + yy.astype(int)) % 4 < 2), "#f2c4c0"); p.fill(end & (xx > 32), "#a02338")
    for x, y in [(35, 24), (33, 25), (31, 27), (29, 29), (27, 32), (24, 34), (25, 35), (23, 35)]:
        p.rect(x, y, 2, 2, "#e02a34"); p.dot(x, y + 2, "#a3172a")
    return p


if __name__ == "__main__":
    k = 9
    figs = [f() for f in OUTFITS.values()] + [her("summer", "up"), her("shawl", "on"), her("shawl"), leaning(), foot_up(), on_the_wall(), her("summer", "up", True), in_the_sand()]
    figs = [kneeling(), climber(), at_the_party()]
    sheet = Px(sum(f.w + 2 for f in figs), 62, "#8cc4e0")
    x = 1
    for f in figs:
        sheet.paste(f, x, 61 - f.h); x += f.w + 2
    sheet.image(k).convert("RGB").save("/home/claude/out/poses.png")


GRIN = HEAD[:14] + ["..tsswwwwsSS.."] + HEAD[15:]
LOCKS = [                                  # dark wavy hair down to the collar
    ".....hhhhhh.....",
    "...hhHHHHHhhh...",
    "..hHLLHHHHHhhh..",
    "..hLLHHHHHHhhh..",
    ".hHLLHHhHHHHhhh.",
    ".hHLHhhsshhHHhh.",
    ".hHHhtssssshhhh.",
    ".hHhttssssssshh.",
    ".hhtbbbssbbbShh.",
    ".hhtstsssstsShh.",
    ".hhtssessesSShh.",
    ".hHttsessesSShh.",
    "hHhttssSSssSShhh",
    "hhhttsmssmsSShh.",
    ".hhjtssmmssSjhhh",
    "..h.jjsssjjj.hh.",
    "......jjjj...h..",
    "......SSsSS.....",
]
TIED = [                                   # the same friend with his hair tied back
    "....hhhhhh....",
    "..hhHHHHHhhh..",
    ".hHLLHHHHHhhh.",
    ".hLLHHHHHHhhh.",
    "hHLHHhhhhHHhhh",
    "hHHhhsssshHhhh",
    "hHhtssssssshhh",
    "hhttsssssssshh",
    "hstbbbssbbbsSh",
    "tstststssststS",
    "tsstessssetsSS",
    "httsessssessSh",
    "httsssSSsssSSh",
    "hhtsmssssmSShh",
    "h.jtssmmmsSj.h",
    "...jjsssjjj...",
    "....jjjjjj....",
    "....SSsSSS....",
]
PARTING = [                                # straight dark hair, combed to one side
    "....hhhhhh....",
    "..hhHHHHHHhh..",
    ".hHHLLLHHHHhh.",
    ".hHLLLHHHHHHhh",
    "hHHLHHHHHHHHhh",
    "hHHHHHHHHHhhhh",
    "hHHHHhhhsssshh",
    "hHhhtssssssshh",
]
RAVEN = dict(h="#15131a", H="#26232e", L="#423e4c", j="#cf977a")
CHESTNUT = dict(h="#5a3a28", H="#7a5236", L="#9c6e48")


def spectacles(p, x, y, top="#6b5a5e", side="#6b5a5e", low="#6b5a5e"):
    """thin round glasses; x, y is the corner of the head"""
    for a in (2, 7):
        for i, j in [(1, 0), (2, 0), (3, 0), (0, 1), (0, 2), (4, 1), (4, 2), (1, 3), (2, 3), (3, 3)]:
            p.dot(x + a + i, y + 9 + j, top if j == 0 else low if j == 3 else side)
        for i in (1, 2, 3):
            for j in (1, 2):
                p.dot(x + a + i, y + 9 + j, "#ffe3c8" if i == 1 else "#f6c6a2")
        p.dot(x + a + 2, y + 10, SKIN["e"]); p.dot(x + a + 2, y + 11, SKIN["e"])


def thumbs():
    """a winter jacket worn open, a thick scarf, a woollen hat, both thumbs up"""
    p = Px(24, 54)
    c = dict(SKIN, **HAIR, **{"1": "#2b2c38", "2": "#1a1a24", "3": "#4c4e62", "4": "#0f0f17", "5": "#4b5069", "6": "#33374d", "7": "#6a7090"},
             a="#a4a5ae", c="#7f808b", d="#5b5c68", g="#39424c", G="#262d36", x="#3a3a44", X="#15151d")
    p.rows(1, 23, [
        "......33accccd22......",
        "....3331aacccdd1222...",
        "..3331111aaccdg111222.",
        ".3331114accdgG4111222.",
        ".3311114acddgG4111222.",
        "33311tt4accdgG4ts11222",
        "33111tt4acddgG4ts11222",
        "3311tsssaccdgGtsss1222",
        "3311tSSSacddgGtSSS1222",
        "3311tsssaccdgGtsss1222",
        ".311tSSSacddgGtSSS122.",
        ".3311111accdgG4111122.",
        "..331111acddgG411122..",
        "...31114gggggG411112..",
        "...31114775566411112..",
        "...31114775566411112..",
        "...3111475556641112...",
        "...3444475.5664442....",
        "......7555.65566......",
        "......7556..5566......",
        "......7556..5566......",
        "......7556..5566......",
        "......7556..5566......",
        "......7556..5566......",
        "......7556..5566......",
        "......7556..5566......",
        "......xxxX..xxxX......",
        ".....xxxxX..xxxxX.....",
        ".....XXXXX..XXXXX.....",
    ], c)
    p.rows(5, 5, GRIN, c)
    p.rows(6, 21, ["..accccccd..", ".aacccccdcdd", "..aaccccddd."], c)
    p.a[:12] = 0
    p.rows(5, 1, [
        ".....nnnn.....",
        "....nnkknn....",
        "....nnnnnn....",
        "...nwnnwwnn...",
        "..nwwwnwwwnn..",
        ".nwwwwwwnwwnn.",
        ".wwnwwwwwwnwn.",
        "nwnnwwnwwnnwwn",
        "nnnnnwnnnnnnnn",
        "nknknknknknknn",
        "nknknknknknknn",
        "nnnnnnnnnnnnnn",
    ], dict(n="#1c1c26", k="#34364a", w="#eef1f8"))
    return p


def hug():
    """she throws both arms around his neck, one heel in the air"""
    p = Px(46, 51)
    c = dict(TAN, **{"1": "#24252f", "2": "#15151d", "3": "#3f4152", "4": "#0c0c13"}, q="#fbf3df", Q="#d8c9a8", z="#fffdf4", b="#3f5fae", y="#e2b04a", k="#e6d6b4", K="#bfa87e", j="#f7ebcf",
             i="#8a4f2c", o="#d9a85a", O="#a8763a", u="#f0cf8a", x="#ffffff", X="#b4bace", n="#9aa2b2", N="#e4e9f2", a="#7a4a2c", B="#8a5a44")
    me = dict(SKIN)
    m = lambda x, y, rows: p.rows(x, y, rows, {**c, **{q: me[q] for q in "sSt"}})
    # him: a black t-shirt, pale shorts, white shoes, his free hand on the hip
    m(18, 19, [
        ".......1ss1122........",
        "......111111122222....",
        ".....11111111112222...",
        ".....111111111112222..",
        ".....1111111111142222.",
        ".....11111111111.2222.",
        ".....11111111111..tsSS",
        ".....11111111112...tsS",
        ".....11111111112...tsS",
        ".....11111111112..nNn.",
        ".....11111111112.tsS..",
        ".....1111111111tssS...",
        ".....jkkkkkkkktssS....",
        ".....jkkkkkkkkkkK.....",
        ".....jkkkkkKkkkkK.....",
        ".....jkkkkKKkkkkKK....",
        ".....jkkkkK.kkkkkK....",
        ".....jkkkK..jkkkkK....",
        "......kkkK..jkkkkKK...",
        "......tssS...tssS.....",
        "......tssS...tssS.....",
        "......tssS....tssS....",
        "......tssS....tssS....",
        "......tssS....tssS....",
        "......tssS.....tssS...",
        "......tss......tssS...",
        "......xxxX.....xxxx...",
        ".....xxxxX.....xxxxX..",
        ".....XXXXX.....XXXXXX.",
    ])
    # her: a long cream dress with a blue print
    p.rows(0, 21, [
        "..........ssssss........",
        ".........tsssssss.......",
        ".........tqqqqqqqQ......",
        ".........qbqqqbqqQ......",
        ".........qqqbqqqbQ......",
        ".........qbqqqyqqQ......",
        ".........qqqbqqqQ.......",
        ".........qqqqqbqQ.......",
        "........zqbqqqqqqQ......",
        "........zqqqybqqbQ......",
        ".......zqqbqqqqqqqQ.....",
        ".......zqqqqqbqqyqQ.....",
        "......zqbqqbqqqbqqqQ....",
        "......zqqqqqqqqqqbqQ....",
        "......zqqyqqbqqbqqqqQ...",
        ".....zqbqqqqqqqqqqbqQ...",
        ".....zqqqqbqqyqqbqqqQ...",
        ".....zqqbqqqqqbqqqqqQ...",
        ".....QqqqqqbqqqqqqbqQ...",
        "......QQqqqqqQqqqqqQ....",
        "........QQQQQQQQQQQ.....",
        "............tsS.........",
        "............tsS.........",
        "............tsS.........",
        "............tsS.........",
        "............aaa.........",
        "...........tssa.........",
        "...........aaaaa........",
    ], c)
    # the heel in the air
    p.rows(0, 35, [
        "aa......",
        "ata.....",
        "assa....",
        ".ssss...",
        ".assss..",
        "..Ssss..",
        "....SS..",
    ], c)
    # the bag
    p.line(10, 24, 17, 32, c["i"])
    p.rows(14, 31, [
        ".iiiiii.",
        "oouuuooO",
        "ouuouuoO",
        "oouuuooO",
        ".oououO.",
        ".O.O.O..",
    ], c)
    # his hand on her back
    p.rows(6, 27, ["..tsS", ".tsss", ".Ssss", "..SSS"], {**c, **me})
    p.rows(22, 1, HEAD, {**HAIR, **me, "b": "#3a2422", "m": "#a14c40"})
    # her arms, across his collar and round his neck
    p.rows(14, 19, [
        "..................tss.",
        "..............ttssssss",
        ".......ttttssssssssssS",
        ".ttttssssssssssssSSSS.",
        "ssssssssssssSSSSS.....",
        "sssssSSSSS............",
    ], c)
    p.rows(12, 19, ["tsssS", "tsssS"], c)
    she = HER[:9] + ["hHhtssssssssShhh", "hHhtseesseesShhh"] + HER[11:17]      # eyes shut with laughing
    p.rows(7, 4, she, {**LONG_HAIR, **TAN})
    p.rows(6, 20, [
        "hHh..",
        "hHHh.",
        "hHHh.",
        ".hHh.",
        ".hHh.",
        "..hh.",
    ], LONG_HAIR)
    return p


def hanging(skin=SKIN):
    """his right arm simply hangs down"""
    def draw(p, x, y):
        p.a[y + 6:y + 13, x:x + 4] = 0
        p.rows(x, y + 5, ["333", "tss", "tss", "tss", "tss", "tsS", "tsS", "tss", "tss", ".sS"], {"3": "#5f80bd", **skin})
    return draw


def with_head(figure, rows, hair=HAIR, over=None):
    """the same clothes, another head"""
    figure.a[1:19] = 0
    x = 6 - (len(rows[0]) - 14) // 2
    figure.rows(x, 1, rows, {**SKIN, **hair})
    if over:
        over(figure, 6, 1)
    return figure


def open_collar(p, x, y):
    """a white shirt, the top button undone"""
    p.rect(x + 8, y, 2, 1, "#f2b78f"); p.dot(x + 8, y + 1, "#f2b78f"); p.dot(x + 9, y + 1, "#cf8a69"); p.dot(x + 9, y + 2, "#cf8a69")
    p.rect(x + 5, y, 3, 1, "#ffffff"); p.rect(x + 10, y, 3, 1, "#d5dbea"); p.dot(x + 7, y + 1, "#ffffff"); p.dot(x + 10, y + 1, "#d5dbea"); p.dot(x + 8, y + 2, "#c2c8dc")
    for j in (4, 6, 8, 10):
        p.dot(x + 9, y + j, "#9fa8c6")


def mushrooms(p, x, y):
    """a black holiday shirt printed all over with pale mushrooms"""
    for i, j, cap in [(5, 2, "#f0eef0"), (12, 1, "#cfcad6"), (2, 3, "#cfcad6"), (15, 4, "#f0eef0"), (9, 5, "#d9b98a"), (6, 7, "#f0eef0"), (13, 7, "#f0eef0"), (1, 7, "#f0eef0"), (4, 10, "#d9b98a"), (10, 9, "#cfcad6"), (14, 10, "#cfcad6"), (16, 8, "#cfcad6"), (7, 11, "#f0eef0")]:
        for a, b, c in [(0, 0, cap), (1, 0, cap), (-1, 1, cap), (2, 1, cap), (0, 1, "#8d8798"), (1, 1, cap), (0, 2, "#a9a3b2")]:
            if p.a[y + j + b, x + i + a, 3] and p.a[y + j + b, x + i + a, 0] < 90:
                p.dot(x + i + a, y + j + b, c)
    p.rect(x + 8, y, 2, 1, "#f2b78f"); p.dot(x + 8, y + 1, "#f2b78f"); p.dot(x + 9, y + 1, "#cf8a69")
    p.rect(x + 9, y + 2, 1, 10, "#4a4658")


def small_print(p, x, y):
    for i, j in [(7, 4), (9, 4), (10, 5), (8, 6), (10, 7), (7, 8), (9, 8), (8, 5)]:
        p.dot(x + i, y + j, "#6d6f7c")


NIGHT = tones("#2c3158", "#1c2040", "#444b7e", "#141730")
SOOT = tones("#22232c", "#14141b", "#393b48", "#0c0c12")
CREAM = tones("#ebe2cf", "#c2b498", "#fbf6e9", "#a09174")
PALE_JEANS = trousers("#9db8d8", "#7391b8", "#c6daf0")
BLACK_SHOES = shoes("#2f2f3a", "#14141b")

OUTFITS.update({
    "summit": lambda: smiling(hero(tones("#41609c", "#2c4474", "#5f80bd", "#22365e"), trousers("#262838", "#171824", "#3b3e54"), shoes("#55504e", "#2b2828"), short_sleeves=True, belt="#1c1d2a", over=hanging())),
    "leather": lambda: hero(BLACK, PALE_JEANS, SNEAKERS, over=also(open_jacket(BLACK, tones("#b4b6c0", "#8e909c", "#d2d4dc")), small_print)),
    "krakow": lambda: smiling(hero(CREAM, CHINO, WHITES, short_sleeves=True, belt="#9f8961", over=collar("#fffaf0", "#cfc2a6", "#6d5f48"))),
})

FRIENDS = {
    "white-shirt": lambda: with_head(hero(WHITE, INKY, BLACK_SHOES, belt="#0c0c12", over=open_collar), TIED, RAVEN),
    "mushrooms": lambda: with_head(hero(SOOT, INKY, BLACK_SHOES, short_sleeves=True, over=mushrooms), LOCKS, RAVEN),
    "navy-shirt": lambda: smiling(hero(NIGHT, trousers("#5b6b88", "#435068", "#7d8daa"), SNEAKERS, short_sleeves=True, head="short", hair=CHESTNUT, belt="#35415a")),
    "white-shirt-arms": lambda: smiling(hero(WHITE, JEANS, SNEAKERS, short_sleeves=True, head="short", hair=CHESTNUT)),
    "glasses": lambda: with_head(hero(SOOT, INKY, BLACK_SHOES, short_sleeves=True, belt="#0c0c12", over=lambda p, x, y: [p.dot(x + i, y + j, "#3f62c4") for i, j in [(11, 4), (12, 4), (11, 5), (12, 6), (13, 5)]]), PARTING + HEAD[8:], RAVEN, spectacles),
}


CURTAINS = [                               # dark brown hair, parted in the middle and tucked behind the ears
    "....hhhhhh....",
    "..hhHHHHHHhh..",
    ".hHHLLHHLLHhh.",
    ".hHLLHhhHLHHhh",
    "hHLLHhsshHHHhh",
    "hHLHhsssshHHhh",
    "hHHhtssssshHhh",
    "hHhtssssssshhh",
    "hhtbbssssbbshh",
]
CROPPED = [                                # hardly any hair, and even less at the sides
    "..............",
    "....hhhhhh....",
    "...hHHHHHHh...",
    "..hHLLHHHHHh..",
    ".ihHLHHHHHHhi.",
    ".ihHHhHHhHhhi.",
    ".iihshhhshhii.",
    ".issssssssssi.",
    "tsbbssssbbssS.",
]
QUIFF = [                                  # combed up and over to one side
    "...hhhhhhh....",
    ".hhHHLLLHHhh..",
    ".hHLLLHHHHHhh.",
    "hHLLHHHHHHHhhh",
    "hHHHHHHHHhhhhh",
    "hHHhhsssssshhh",
    "hHhtssssssssSh",
    "hhttssssssssSh",
    "hstbbssssbbsSh",
]
WALNUT, STUBBLE, UMBER = dict(h="#33211f", H="#54352a", L="#7a5040"), dict(h="#523a2e", H="#6d4f3e", L="#8a6853", i="#a77c62"), dict(h="#1d1416", H="#37241f", L="#553a2e")


def zipped(p, x, y):
    """a dark jacket, closed up to the chin"""
    p.rect(x + 5, y - 1, 8, 3, "#2b2c38"); p.rect(x + 5, y - 1, 8, 1, "#4a4c5e"); p.rect(x + 9, y - 1, 1, 14, "#4a4c5e"); p.dot(x + 9, y + 2, "#8d90a4")


FRIENDS.update({
    "dark-jacket": lambda: smiling(with_head(hero(SOOT, INKY, BLACK_SHOES, belt="#0c0c12", over=zipped), CURTAINS + HEAD[9:], WALNUT)),
    "grey-jumper": lambda: smiling(with_head(hero(SOOT, INKY, BLACK_SHOES, belt="#0c0c12", over=open_jacket(SOOT, tones("#8e9099", "#6d6f7a", "#abadb6"))), CROPPED + HEAD[9:], STUBBLE)),
    "black-jumper": lambda: with_head(hero(SOOT, INKY, BLACK_SHOES, belt="#0c0c12", over=lambda p, x, y: p.rect(x + 11, y + 5, 3, 1, "#c9cfe0")), QUIFF + HEAD[9:], UMBER, lambda p, x, y: spectacles(p, x, y, "#5a4a4e", "#8d7573", "#c99a80")),
})


def smiling(figure, x=6, y=1):
    """a wide smile instead of the quiet one"""
    p = Px(figure.w, figure.h)
    p.a = figure.a.copy()
    p.rect(x + 4, y + 14, 5, 1, SKIN["s"]); p.rect(x + 5, y + 14, 4, 1, SKIN["w"])
    return p
