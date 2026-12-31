"""Draws everything again: python3 build.py

Run it after changing the drawings. Adding a country, a photo or a text in
js/places.js does not need it.
"""
import backpack
import budapest
import cards
import events
import hungary
import scenes
import sights
import sprites
import stamps
import towns
import world

# where markers stand: longitude, latitude, half width, height (art pixels)
KEEP_CLEAR = [
    (24.9, 35.2, 14, 25), (4.9, 52.3, 14, 25), (2.35, 48.7, 14, 27), (14.42, 50.05, 17, 24), (18.9, 59.2, 17, 28), (-16.55, 28.2, 15, 25), (-.5, 51.4, 16, 29),
    (10.75, 47.4, 16, 30), (13.4, 52.4, 18, 28), (19.5, 47.16, 14, 27), (-19.8, 63.95, 17, 28), (-16.3, 65.3, 9, 24), (-8.1, 40, 14, 22), (-8.9, 38.65, 10, 13), (-3.7, 40.4, 14, 22), (-4.9, 38.4, 11, 23),
    (21.2, 51.2, 14, 38), (18.8, 48.8, 16, 34), (14.8, 46.08, 14, 22), (16.6, 43.75, 14, 22), (17.4, 42.2, 13, 19),
    (25.3, 45.95, 14, 22), (23.2, 45.5, 13, 26), (16.6, 41.1, 14, 30), (11.1, 43.0, 8, 25), (9.4, 34.9, 14, 22), (9.3, 33, 8, 12), (32, 39.6, 14, 22), (52.6, 23.9, 14, 22), (55.2, 25.1, 15, 32),
    (15.3, 62.7, 8, 14), (9.9, 35.2, 19, 20), (15.64, 58.3, 14, 22), (8.7, 45.2, 17, 26), (15.7, 48.15, 10, 18), (52.2, 23.6, 19, 30), (1.4, 39.5, 15, 24), (17.1, 47.0, 9, 12),
    # and what the seasons bring, see js/seasons.js
    (17.9, 45.7, 8, 16), (8.3, 50.7, 13, 24), (18.2, 53.1, 13, 12), (-2.8, 54, 8, 17), (13.3, 42.05, 9, 15), (.9, 46, 10, 13), (24.8, 44.6, 9, 11), (9.6, 31.3, 7, 14),
    (-8, 37.35, 9, 13), (22, 37.3, 9, 13), (28, 44.3, 8, 13), (30.8, 37, 9, 13), (17.4, 54.4, 9, 13), (22.9, 53, 6, 8),
]

if __name__ == "__main__":
    drawn = sprites.build()
    stamps.build({**drawn, **towns.sprites(), **sights.sprites()})
    scenes.build()
    cards.build()
    backpack.build()
    world.build(KEEP_CLEAR)
    hungary.build()
    budapest.build()
    events.build()
