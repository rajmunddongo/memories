"""What the lamps do to a building at night.

They stand at its foot: below, the walls are warm and bright, the roofs keep the blue of the night, and there is light in the
windows. A drawing called "lit:paris" holds nothing but that light; the page lays it over "paris" once it is dark.
"""
import numpy as np

from pixelkit import B4, Px, rgb

PANE = "#ffe282"
# everything that stands in lamplight, with the colours that have light behind them: windows, doors, the face of a clock
PANES = dict(
    piste=[],
    lush=["#dff5c8", "#ffe0a3"],
    home=[], cody=[], snowman=[], stork=[], sunflower=[], scarecrow=[], camp=[], chestnuts=[], icecream=[], crete=[], tenerife=[], basalt=[], peak=[], pisa=[], caleche=[], crayfish=[],
    amsterdam=["#ffe9a8", "#bfe3f0"], paris=["#6b4a3a"], prague=["#ffe08a"], vasa=["#ffe08a", "#2b1c22"], london=["#cdeaf4", "#fff3d6", "#8f6c38"], castle=["#e8a84c", "#8a4a3a"], portofino=["#2f5a6a"],
    ibiza=["#3d8bd4", "#2a5c9e"], mosque=["#6f7fb0"], hohewand=["#e8f02c", "#fbff8a"], bari=["#e0a845", "#ecd2a2"], orava=["#9b2f38", "#3a3040", "#2b2836"], krakow=["#ffd84d", "#33405e", "#2b2836"],
    brandenburg=["#ffd98a"], dubai=["#eafaff", "#7a5a40"], church=["#fff0b3"], hillcastle=["#4a4458"], chapel=["#7c4b35"], lakechurch=["#7c4b35", "#5a4030"], walled=["#6b4a3a"], bran=["#3a2f3f"],
    mancha=["#2f6fb8"], dutchmill=["#4a2c2a"], liner=["#3a5f94", "#8fd0e8"], tram=["#74d3e0"], carriage=["#74d3e0", "#a5e6ee"], engine=["#74d3e0"],
    parliament=["#5a5478"], tihany=["#5a3a30"], eger=["#4a2f34"], debrecen=["#5a4a4a"], szeged=["#4a2a33", "#8fb4d8"], pecs=["#5f6c9c", "#4a3448"], gyor=["#5b6a90"], sopron=["#5a5670", "#4a3034"],
    esztergom=["#5c607c"], diosgyor=["#4a4458", "#4a2f34"], holloko=["#4a3440"], keszthely=["#66799c"], gyula=["#4a2a33"], kecskemet=["#46508a"], tokaj=["#6b3f2a"], bory=["#4a4458", "#4a78b8"],
)


def base(name):
    """winter:mancha1 is a mancha, too"""
    return name.split(":")[-1].replace("-left", "").replace("-right", "").rstrip("0123456789")


def rooms(on):
    """the panes one by one: cells that touch belong to the same window"""
    todo = {(int(y), int(x)) for y, x in zip(*np.where(on))}
    while todo:
        room, edge = [], [min(todo)]
        todo.discard(edge[0])
        while edge:
            y, x = edge.pop()
            room.append((y, x))
            for q in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if q in todo:
                    todo.discard(q)
                    edge.append(q)
        yield room


def lamplight(p, panes=()):
    q = Px(p.w, p.h)
    c, on = p.a[..., :3].astype(float), p.a[..., 3] > 0
    ink = (c[..., 0] < 60) & (c[..., 1] < 60) & (c[..., 2] < 95)       # outlines stay dark, or nobody could tell one thing from the other
    y, x = np.mgrid[0:p.h, 0:p.w]
    k = np.clip(np.rint(np.clip(y / p.h * 1.5 - .05, 0, 1) * 4 + B4[y % 4, x % 4] - .5), 0, 4) / 4
    blue = (c[..., 2] > c[..., 0] + 34)[..., None]                      # water and blue roofs do not turn green
    warm = np.where(blue, c * [1, .95, .88], np.clip(c * [1.06, .88, .6] + [10, 4, 0], 0, 255))
    lit = on & ~ink & (k > 0)
    q.a[lit, :3] = warm[lit]
    q.a[lit, 3] = np.rint(k[lit] * 245)
    glass = np.zeros_like(on)
    for colour in panes:
        glass |= on & (c == rgb(colour)).all(2)
    beside = (np.roll(glass, 1, 1) | np.roll(glass, -1, 1)) & on & ~glass & ~ink
    pale = beside.any() and c[beside].max(1).mean() > 215               # on bright walls it is the dark windows that one sees
    for room in rooms(glass):
        top, left = min(room)
        if (left * 7 + top * 5) % 9 < (3 if pale else 7):               # the others are asleep already
            for v, u in room:
                q.a[v, u] = [*rgb(PANE).astype(int), 255]
    return q


def lamps(s):
    """The light for all of them, in every season they have been drawn in. What shines by itself keeps its own colours."""
    out = {}
    for n, p in s.items():
        if not n.startswith("lit:") and base(n) in PANES:
            q, own = lamplight(p, PANES[base(n)]), s.get("lit:" + n)
            out["lit:" + n] = q.paste(own, 0, 0) if own else q
    return out
