"""The list of all postcard pictures. Landscape 128 x 96, upright 96 x 128. Each one is a function in one of the cards_*.py files.

    python3 cards.py               draws all of them
    python3 cards.py paris london  draws only these
"""
from pathlib import Path

from cards_album import big_palm, carriage_ride, dolphin_statue
from cards_cities import cruise, london, neuschwanstein, prague, stockholm, tenerife
from cards_crete import amsterdam, crete_sunset, lasithi, paris, spinalonga
from cards_emirates import burj_khalifa, desert, emirates_palace, etihad_towers, grand_mosque, museum_of_the_future
from cards_later import bari, berlin, krakow, murau, orava, reynisfjara, schneeberg
from cards_north import crayfish_party, hohe_wand, illusion
from cards_sea import es_cubells, gala_night, photo_night, portofino, sa_caleta, santa_margherita

ROOT = Path(__file__).resolve().parent.parent

PICTURES = {"tunisia-carriage": carriage_ride, "tunisia-dolphin": dolphin_statue, "tunisia-palm": big_palm, "illusion-museum": illusion, "linkoping": crayfish_party, "hohe-wand": hohe_wand,
            "portofino": portofino, "santa-margherita": santa_margherita, "photo-night": photo_night, "sa-caleta": sa_caleta, "es-cubells": es_cubells, "gala-night": gala_night,
            "etihad-towers": etihad_towers, "emirates-palace": emirates_palace, "grand-mosque": grand_mosque, "burj-khalifa": burj_khalifa, "museum-of-the-future": museum_of_the_future, "al-badayer": desert,
            "reynisfjara": reynisfjara, "bari": bari, "schneeberg": schneeberg, "orava": orava, "krakow": krakow, "berlin": berlin, "murau": murau,
            "crete-sunset": crete_sunset, "spinalonga": spinalonga, "lasithi": lasithi, "amsterdam": amsterdam, "paris": paris, "prague": prague,
            "stockholm": stockholm, "tenerife": tenerife, "london": london, "cruise": cruise, "neuschwanstein": neuschwanstein}


def build(names=None):
    for n in names or PICTURES:
        p = PICTURES[n]()
        assert (p.w, p.h) in ((128, 96), (96, 128)) and (p.a[..., 3] == 255).all(), f"{n}: wrong size, or part of the picture is empty"
        p.save(ROOT / "img" / "postcards" / f"{n}.png")
    print("postcards", *(names or PICTURES))


if __name__ == "__main__":
    import sys
    build(sys.argv[1:])
