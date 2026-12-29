"""Draws everything again: python3 build.py

Run it after changing the drawings. Adding a country, a photo or a text in
js/places.js does not need it.
"""
import cards
import scenes
import sprites
import stamps
import world

# where markers stand: longitude, latitude, half width, height (art pixels)
KEEP_CLEAR = [
    (24.9, 35.2, 14, 25), (4.9, 52.3, 14, 25), (2.35, 48.7, 14, 27), (14.42, 50.05, 17, 24), (18.9, 59.2, 17, 28), (-16.55, 28.2, 15, 25), (-.5, 51.4, 16, 29),
    (10.75, 47.4, 16, 30), (19.7, 46.95, 14, 27), (-20.5, 64.55, 14, 22), (-18, 65.15, 9, 24), (-8.1, 40, 14, 22), (-8.9, 38.65, 10, 13), (-3.7, 40.4, 14, 22), (-4.9, 38.4, 11, 23),
    (20, 52, 14, 22), (22.2, 52.3, 8, 14), (17.7, 48.72, 14, 22), (20.9, 49, 14, 22), (15.6, 48.25, 14, 22), (14.8, 46.08, 14, 22), (16.6, 43.75, 14, 22), (17.4, 42.2, 13, 19),
    (25.3, 45.95, 14, 22), (23.2, 45.5, 13, 26), (12.6, 42.7, 14, 22), (10.5, 43.6, 8, 25), (9.4, 34.9, 14, 22), (9.3, 33, 8, 12), (32, 39.6, 14, 22), (52.6, 23.9, 14, 22), (55.2, 25.1, 15, 32),
    (15.3, 62.7, 8, 14),
]

if __name__ == "__main__":
    drawn = sprites.build()
    stamps.build(drawn)
    scenes.build()
    cards.build()
    world.build(KEEP_CLEAR)
