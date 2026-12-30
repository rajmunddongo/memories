# Memories

A little pixel world. The countries I have been to are in colour, the rest are still in shadow. Every landmark holds a postcard: turn it over to read it, or see the photo behind the drawing.

![The map](tools/preview.png)

- Drag, pinch or scroll the map. Tap a landmark, a flag, the ship, the sea.
- The cruise sails its real route, one day at a time.
- The passport collects a stamp from every country.
- Day and night, English and Hungarian, phone and desktop.

## See it

Open `index.html` in a browser. There is nothing to install or build.

To put it online with GitHub Pages: Settings, Pages, Deploy from a branch, choose the branch and `/ (root)`.

## Add a memory

Everything lives in [`js/places.js`](js/places.js).

`name` at the top is the name written in the passport.

**A country without a photo.** Add one line to `countries`. It lights up, gets a flag and counts in the passport:

```js
{ id: "norway", map: "Norway", name: { en: "Norway", hu: "Norvégia" }, at: [8.5, 61] },
```

`map` is the English name used on the map (all of them are listed at the top of `js/world.js`), `at` is longitude and latitude.

**A postcard.** Add it to `postcards`, with the picture in `img/postcards/<id>.png` (128 x 96 pixels, or 96 x 128 when `upright` is `true`). Nothing to say? Leave `text` empty and the postcard is just its picture. If the place has no landmark yet, add one to `landmarks`; `sprite` is any name from `js/sprites.js`.

`date` only puts the cards in order and dates the passport stamp; the cards themselves show no date. Leave it empty (`""`) when you don't know it: those cards come first.

**The original photo.** This removes the location and camera data and crops the photo to the shape of the card:

```sh
cd tools
pip install -r requirements.txt
python3 photo.py IMG_1234.heic paris
```

It writes `photos/paris.jpg`. The "See the photo" button shows up as soon as that file is there.

## The drawings

All pictures are drawn by the Python scripts in `tools/`: the map (`world.py`), the landmarks and flags (`sprites.py`), the postcards (`cards.py` lists them, each scene is a function in one of the `cards_*.py` files, the people are in `hero.py` and `poses.py`), the stamps (`stamps.py`). `python3 build.py` draws everything again.

Country shapes are from [Natural Earth](https://www.naturalearthdata.com/) (public domain). The fonts are under the SIL Open Font License, see [`fonts/LICENSE.txt`](fonts/LICENSE.txt).
