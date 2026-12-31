"""Everybody who takes part in the events (js/events.js), on one sheet of their own: img/events.png.

The browser only fetches it when something happens. The drawings are in events_beasts.py (animals and monsters), events_shows.py
(sports and shows), events_past.py (giants, dinosaurs, Romans) and events_wonders.py (Japan, embroidery, the sky-high tree and
whatever else turns the map upside down). Whoever looks to the right is mirrored by the page when he walks to the left.
"""
import json
from pathlib import Path

import events_beasts
import events_past
import events_shows
import events_wonders
import tales
from pixelkit import Px

ROOT = Path(__file__).resolve().parent.parent
WIDTH = 512


def all_sprites():
    flying = tales.sprites()
    s = {n: flying[n] for n in ("dragon0", "dragon1")}
    for part in (events_beasts, events_shows, events_past, events_wonders):
        new = {n: p for n, p in part.sprites().items() if n not in ("riderR", "riderG", "riderB", "riderW")}      # only the numbered frames are used
        assert not set(new) & set(s), (part.__name__, set(new) & set(s))
        s.update(new)
    return s


def build():
    s = all_sprites()
    x = y = shelf = 0
    spots = {}
    for n in sorted(s, key=lambda n: (-s[n].h, n)):
        if x + s[n].w + 1 > WIDTH:
            x, y, shelf = 0, y + shelf + 1, 0
        spots[n] = (x, y)
        x += s[n].w + 1
        shelf = max(shelf, s[n].h)
    sheet = Px(WIDTH, y + shelf)
    for n, (sx, sy) in spots.items():
        sheet.paste(s[n], sx, sy)
    sheet.save_sheet(ROOT / "img" / "events.png")
    atlas = {n: [*spots[n], s[n].w, s[n].h] for n in s}
    (ROOT / "js" / "props.js").write_text("// Made by tools/events.py. Do not edit by hand. name: [x, y, width, height] in img/events.png\nwindow.PROPS = " + json.dumps(atlas, separators=(",", ":")) + ";\n")
    print("events", len(s), sheet.w, sheet.h)
    return s


if __name__ == "__main__":
    build()
