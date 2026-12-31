# Memories

A little pixel world. The countries I have been to are in colour, the rest are still in shadow. Every landmark holds a postcard: turn it over to read it, or see the photo behind the drawing.

![The map](tools/preview.png)

- Drag, pinch or scroll the map. Tap a landmark, a flag, the ship, the sea.
- The latest postcard waits at the bottom. Close it or pull it down to see more of the map; it comes back when there is a newer one.
- The cruise sails its real route, one day at a time.
- The passport collects a stamp from every country.
- Tap Hungary and it opens: a map of its own, with sixteen towns and 55 things to find. Tap everybody: they have something to say, and their name shows up under the counter for a moment. Some of them only come out in winter, some only at night.
- On that map, tap Budapest and the city opens (the button in the corner leads back out): sixteen sights that talk back and 70 more things to find. When it rains, the Chain Bridge is kept in the tunnel. Everybody in Budapest knows that.
- Somebody left a backpack in the corner of that map. Open it to find out who made all this. The dog next to the house is Cody.
- The map follows the seasons: snow, blossoms, sunflowers, falling leaves. The date decides. Hold the moon (or the sun) and pick another one, or tap whoever stands in front of the house. In Hungary that is somebody in Mohács, in Budapest the big hourglass.
- There is something to find in every season. Santa, for one, loses things.
- Tap the moon and the lamps go on one after the other, beginning at our house. The stars lie in the sea and over the countries still in shadow. Catch a shooting star and you may make a wish.
- English and Hungarian, phone and desktop.

![The map of Hungary](tools/hungary.png)

![The map of Budapest](tools/budapest.png)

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

**A postcard from Hungary.** It works like any other. Its `landmark` is one of the towns under `hungary`, and then it lives on the map of Hungary:

```js
{ id: "eger-castle", landmark: "eger", place: { en: "Eger", hu: "Eger" }, ... },
```

A new town is one line in `hungary`. It gets a little church until there is a drawing for it in `tools/towns.py`:

```js
{ id: "veszprem", name: "Veszprém", at: [17.91, 47.09] },
```

All the jokes between the towns are listed in [`js/magyar.js`](js/magyar.js), with their place, their season and what they say. After moving something, run `python3 hungary.py` in `tools/`, so that no tree or mountain grows in front of it.

**A postcard from Budapest.** The same once more: its `landmark` is one of the sights under `budapest`, for example `"orszaghaz"` for the Parliament or `"halaszbastya"` for the Fisherman's Bastion. It then lives on the map of the city. A new sight is one line as well. This is no street map, so `at` counts pixels from the left and the top of `img/budapest/land-summer.png`, and `say` is what it says when somebody taps it:

```js
{ id: "arpad-hid", name: { en: "Árpád Bridge", hu: "Árpád híd" }, at: [466, 226], say: { en: "Hello!", hu: "Szia!" } },
```

The jokes of the city are in [`js/pesti.js`](js/pesti.js); after moving something, run `python3 budapest.py` in `tools/`.

The house on the big map stands in the middle of the country on purpose, and there is none on the maps of Hungary and Budapest. This page is public, so please keep it that way.

**The backpack.** `backpack` holds one line for every thing in it, with its name and its note in both languages, and a link if it needs one. Take a line out and that thing stays at home. With `season` it is there for a part of the year only: the skis in winter, the via ferrata set from spring to autumn. A new thing needs a drawing with the same name in `tools/backpack.py`.

**The seasons.** They change by themselves on the first of December, March, June and September. `season` at the top of `js/places.js` keeps the map in one of them. What each season brings, who flies over and what they say is listed in [`js/seasons.js`](js/seasons.js), together with the special days: Christmas, New Year's Eve, Valentine's Day, Easter, the 20th of August, Halloween. To look at another season or day, add `?season=spring` or `?day=12-31` to the address.

**The original photo.** This removes the location and camera data and crops the photo to the shape of the card:

```sh
cd tools
pip install -r requirements.txt
python3 photo.py IMG_1234.heic paris
```

It writes `photos/paris.jpg`. The "See the photo" button shows up as soon as that file is there.

## Tests

They open the site in a real browser and try everything on it: the map, every postcard, the passport, the backpack, Hungary, Budapest, all four seasons and their surprises, on eight screens from the smallest phone to a very wide monitor. They also look for missing pictures and translations, and for location data in the photos. The clock of the page runs in fast motion, so all of it takes less than a minute.

```sh
npm install
npm run quick                             # only what belongs to the files you have changed
npm test                                  # everything
npm run look -- "?season=winter#budapest" # no test, just one picture of the page on three screens: look.png
```

This needs [Node.js](https://nodejs.org) and Chrome. Without Chrome, run `npx playwright install chromium` once. GitHub runs everything by itself after every push, see [`.github/workflows/tests.yml`](.github/workflows/tests.yml).

## The drawings

All pictures are drawn by the Python scripts in `tools/`: the map (`world.py`), the landmarks and flags (`sprites.py`), everything the seasons bring (`seasons.py`), the lamplight on the buildings (`night.py`; a new building needs its name in the list there), Hungary (`hungary.py` paints the land; the towns are in `towns.py`, the people in `folk.py`, the animals and tales in `tales.py`, the food and everything else in `goodies.py`), Budapest (`budapest.py` paints the land; the sights and bridges are in `sights.py`, everything that rolls, floats or flies in `rides.py`, the people, animals and food in `pesti.py`), the postcards (`cards.py` lists them, each scene is a function in one of the `cards_*.py` files, the people are in `hero.py` and `poses.py`), the stamps (`stamps.py`), the backpack, Cody and the front door (`backpack.py`). `python3 build.py` draws everything again.

Country shapes are from [Natural Earth](https://www.naturalearthdata.com/) (public domain). The fonts are under the SIL Open Font License, see [`fonts/LICENSE.txt`](fonts/LICENSE.txt).
