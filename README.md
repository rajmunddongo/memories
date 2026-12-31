# Memories

A little pixel world. The countries I have been to are in colour, the rest are still in shadow. Every landmark holds a postcard: turn it over to read it, or see the photo behind the drawing.

![The map](tools/preview.png)

- Drag, pinch or scroll the map. Tap a landmark, a flag, the ship, the sea.
- The latest postcard waits at the bottom. Close it or pull it down to see more of the map; it comes back when there is a newer one.
- The cruise sails its real route, one day at a time.
- The passport collects a stamp from every country.
- Tap Hungary and it opens: a map of its own, with sixteen towns and 55 things to find. Tap everybody: they have something to say, and their name shows up under the counter for a moment. Some of them only come out in winter, some only at night.
- On that map, tap Budapest and the city opens (the button in the corner leads back out): sixteen sights that talk back and 71 more things to find. When it rains, the Chain Bridge is kept in the tunnel. Everybody in Budapest knows that.
- Somebody left a backpack in the corner of that map. Open it to find out who made all this. The dog next to the house is Cody.
- The map follows the seasons: snow, blossoms, sunflowers, falling leaves. The date decides. Hold the moon (or the sun) and pick another one, or tap whoever stands in front of the house. In Hungary that is somebody in Mohács, in Budapest the big hourglass.
- There is something to find in every season. Santa, for one, loses things.
- Tap the moon and the lamps go on one after the other, beginning at our house. The stars lie in the sea and over the countries still in shadow. Catch a shooting star and you may make a wish.
- Sometimes something happens: a giant tears the continent in two, Cody steals the sausages, the map turns into neon. See [What happens now and then](#what-happens-now-and-then).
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

## What happens now and then

Every visit rolls the dice, and at most one thing happens. Nobody's first visit is disturbed, except on the real days. **To see one right away, add its name to the address: `?event=ragnarok`.** With `?event=none` nothing happens. Hold the passport button for five seconds and a hidden page lists them all, ready to be started, with the easter eggs on its second tab. And there is another secret: tap the title seven times, and one of the mythic ones comes at once.

| `?event=` | When | What happens |
|---|---|---|
| **Real days of 2027** | | *every second visit; always on a single day* |
| `unix` | 15 January | Computers count their 1,800,000,000th second (9:00 in Hungary). The map turns into an old terminal |
| `falun` | 24 February to 7 March | Nordic skiing world championships in Falun. Every jump goes a bit further, the last one to Finland. Tap the jumper |
| `puskas` | 1 April | Ferenc Puskás was born 100 years ago. Kick the golden ball into the goal, three times (map of Hungary) |
| `burgas` | 11 to 15 May | The song contest in Burgas. A random landmark gets twelve points |
| `danube` | 26 June to 18 July | World swimming championships in Budapest: a race down the Danube, and divers on the bridges |
| `cyclists` | 2 to 25 July | The Tour starts in Edinburgh. One rider is lost at our house: show him the way |
| `race` | 30 July to 1 August | Formula 1 at the Hungaroring. A car is stuck behind the late train (map of Hungary) |
| `eclipse` | 2 August | Solar eclipse, total in southern Spain and parts of Tunisia, almost half in Budapest |
| `asteroid` | 7 August | 1999 AN10 passes about as far away as the moon. It is very sorry |
| `friday13` | 13 August | The only Friday the 13th of the year. Everything is a bit wrong until somebody strokes the cat |
| `handball` | 30 November to 19 December | Women's handball world championship in Hungary: two towns throw goals. Tap the ball to save it |
| **Common** | 1 visit in 5 | |
| `fog` | | Wipe it away with a finger |
| `sheep` | | They stand on the rails. Shoo them, one of them twice |
| `sausage` | | Cody has the sausages. Catch him three times |
| **Rare** | 1 in 20 | |
| `powercut` | | All lamps go out. The fuses are in the house: three taps |
| `oops` | | "Country not found" |
| `giant` | | Cody strolls across Europe. Tap him |
| `dragon` | | The seven-headed dragon of the tales lands on Orava Castle. One tap for each head |
| **Legendary** | 1 in 100 | |
| `ufo` | | It borrows a landmark and puts it back in the wrong place, for the whole visit |
| **Mythic** | 1 in 250 | *the whole map changes* |
| `ragnarok` | | A giant splits the continent. Then he notices that he has the wrong address |
| `starstorm` | | Hundreds of shooting stars. Tap them or wipe over them; the comet counts 20 |
| `dinosaurs` | | 66 million years ago, until the meteorites come. Somebody stays |
| `iceage` | | Ice down to the Alps, mammoths in Berlin. Rub the sticks: five taps |
| `flood` | | Three taps turn off the giant tap |
| `rome` | | A mosaic, and all roads lead to Rome. Three taps on the consul end it |
| `skytree` | | The sky-high tree of the Hungarian tale. Shake down three golden apples |
| `embroidery` | | Grandma has embroidered the map. Talk to her, she has a lot to say |
| `japan` | | A woodblock print. Tap the gate for a haiku, three times to go home |
| `neon` | | Neon night, with a beat |
| `film` | | A silent film of 1927. Catch the hat |
| `handheld` | | Four shades of green. Tap the four batteries and Rajmi fetches them (or use the arrow keys) |
| `pieces` | | The map falls to pieces. Tap two of them and they change places |
| `weightless` | | No gravity. Everything can be pushed |
| `oldmap` | | Anno 1527, with sea monsters. The compass leads back |

The list with its dates and chances is at the top of [`js/events.js`](js/events.js). What they do is in [`js/happenings.js`](js/happenings.js) and, for the mythic ones, [`js/wonders.js`](js/wonders.js). All of that is only fetched when something happens. The real days belong to 2027; for the next year, change the dates or take a line out. People who have asked their device for less motion only get the quiet ones.

### All the easter eggs

Spoilers!

<details><summary>On the big map</summary>

Tap everybody and see what they say. All year round:

- Iceland: Whoosh!
- Portugal: Ding ding!
- Spain: Not a giant. Really.
- Croatia: Mind the dragons.
- Romania: No garlic, please.
- Italy: I'm fine. Really.
- Malta: Ahoy!
- Tunisia: Need a lift?
- Sweden: Hej!
- Hungary: Woof!
- The North Atlantic: a whale comes up near Iceland, and something with a long neck east of Scotland. Balloons rise over Turkey
- A tickled cloud rains. Whoever pulls the map to and fro makes it snow
- Hold the moon: the four seasons. In spring six painted eggs are hidden for the bunny
- Our house leads to Hungary, the Parliament there to Budapest, and the backpack in the corner to the bag

*Winter:* Winter! / Happy New Year! / Again! Again! / I meant to do that. / You've got mail. / Murau! Fresh snow, first run. / Murau! My legs say stop, the lift says one more. / Murau! Where are the brakes on these? / Careful, they're hot! / They suit me. / Who needs snow? / Nice and cool. / Excuse me, which way is south? / Ho ho ho!

*Spring:* Spring! / Seen my eggs? There are six. / Baa! / Special delivery!

*Summer:* Summer! / Marshmallow? / Lovely weather today. / One scoop or two? / “Wish you were here. Bring sunscreen.” / Wheee! / We're just looking for a campsite.

*Autumn:* Autumn! / Hold on tight! / Five more minutes… / Not for soup! / Mine. / Cheers! / Boo! / Hee hee hee! / Meow?!

</details>

<details><summary>On the map of Hungary (55 to find)</summary>

- **Busó of Mohács** (winter): Boo! I scare the winter away.
- **Maypole** (spring): Spring! And who gets the May tree?
- **New bread, 20 August** (summer): Summer! Fresh bread for everyone.
- **Saint Martin's goose** (autumn): Honk! Autumn! I'm away in November.
- **Chain Bridge, Budapest**: We do have tongues! You just can't see them from down there.
- **Yellow tram, Budapest**: Please mind the doors!
- **Chess at the Széchenyi Baths**: Check. Same game for thirty years.
- **Balaton hake** (spring, summer, autumn): Famous Balaton hake. Born in the Atlantic.
- **Bather in Lake Balaton** (summer): Been walking for half an hour. Still waist-deep.
- **Lángos stand** (spring, summer, autumn): With cheese and sour cream?
- **The echo of Tihany**: Hello! … ello! … lo!
- **Storm light** (summer): Storm warning! Out of the water!
- **Off to Lake Balaton** (summer): Are we there yet?
- **Fakutya, a wooden ice sled** (winter): Laughing like a wooden dog. It's a Hungarian thing.
- **The bell of Kőszeg**: Ding dong! It's always eleven o'clock here.
- **The iron rooster of Győr**: Cock-a-doodle-doo! Told you I could.
- **The foal's egg of Rátót**: A foal's egg! And there goes the foal!
- **Via ferrata in the Bakony**: Click, click. Always two carabiners.
- **Soda siphon and spritzer**: Wine and soda. There are a dozen ways to mix it.
- **King Matthias in disguise**: I'm just a poor traveller. What crown?
- **Grape harvest** (autumn): One basket for the barrel, one for me.
- **Mikulás, Saint Nicholas** (winter): Did you clean your boots?
- **Krampus** (winter): Have you been good? Are you sure?
- **Kékestető, the highest peak**: The top of Hungary. Only 1,014 metres, but it's ours.
- **Bull's Blood of Eger**: It's wine, not blood. Calm down.
- **The frog in the Miskolc jelly**: Blinking like the frog in the Miskolc jelly. That's me.
- **Dripstone cave, Aggtelek**: Drip. Drip. Ten thousand years and it's done.
- **Easter sprinkling** (spring): I walked in a green wood… May I water you?
- **Palace on a duck's leg**: Yes, I spin on a duck's leg. No, I'm not dizzy.
- **Puszta five**: Five horses, two legs, no brakes.
- **Nine-holed Bridge, Hortobágy**: Nine holes. Go on, count them!
- **Shadoof well**: Fresh water! No gym membership needed.
- **Hungarian grey cattle**: Moo. Wide load.
- **Racka sheep**: Baa. No, they're not corkscrews.
- **Puli, a sheepdog**: This is my front. I think.
- **Goulash in a cauldron**: A bit more paprika?
- **Chimney cake**: Careful, it's hot! And hollow.
- **Csárdás dancers**: Faster! Faster!
- **Paprika from Kalocsa**: Sweet or hot?
- **Fish soup from Baja**: Fish soup with noodles. End of discussion.
- **The cook from Szeged**: Noodles? In fish soup?!
- **Makó, far from Jerusalem**: Jerusalem? That's quite far from here.
- **Attila's grave in the Tisza**: Attila's golden coffin? Never heard of it.
- **Angler on the Tisza**: It was this big! I swear!
- **Csaba sausage**: Hot stuff. Got some bread?
- **Apples from Szabolcs**: The apple never falls far from the tree.
- **Pálinka still**: Pálinka before breakfast. For the health.
- **Watermelons** (summer): Melons! Shall I cut you a piece to try?
- **Mayflies on the Tisza** (summer): Today is our day. Literally.
- **Matyi the goose boy** (autumn): I'll pay you back for this. Three times!
- **Pig on the run** (winter): Sausage season? I was never here.
- **The Wondrous Stag** (at night): Follow me! It worked out once before.
- **The late train**: This train is about 40 minutes late. We apologise for the inconvenience.
- **Santa's sleigh** flies over in winter: Ho ho ho! Loses: A lost present
- **Stork with a baby** flies over in spring: Boy or girl? It's a secret.
- **Summer in the air** flies over in summer: Wheee!
- **Visitors from far away** flies over in summer: We're just looking for a campsite.
- **Seven-headed dragon** flies over in autumn: Left! No, right! Seven heads, every single time.

</details>

<details><summary>On the map of Budapest (71 to find)</summary>

- **Lush, Fashion Street**: Lush has the best perfumes!
- **The big hourglass**: Winter! Even the sand is frozen.
- **The Tunnel**: Is it raining? Then the bridge has to come in.
- **The Chain Bridge**: Rain! Into the tunnel, before I rust!
- **Margaret Bridge**: I'm not crooked. I'm looking at the island.
- **Elizabeth Bridge**: No lions, no golden birds. Just good lines.
- **Liberty Bridge**: Room for one more up here? We've got pretzel sticks.
- **Petőfi Bridge**: Nobody ever takes my picture. Thank you!
- **Megyeri Bridge**: They let the internet vote on my name. Never again.
- **Kayaker** (spring, summer, autumn): Left. Right. Left. Duck!
- **Water polo player**: Nine Olympic golds. The water is still cold.
- **High water on the lower quay** (spring): Quay closed. Today the Danube is driving.
- **Rock star on the festival island** (summer): Hello, Bucharest!
- **The last tent on the festival island** (autumn, winter, spring): Is the festival over already?
- **The Musical Fountain**: Any requests? I know everything with splashing in it.
- **Runner on Margaret Island**: One lap is over five kilometres. I'm taking the short cut.
- **Summer on the Roman Beach** (summer): Feet in the Danube, spritzer in hand. Do not disturb.
- **Guard of the Fisherman's Bastion**: A hundred years up here, and all I've caught is this boot.
- **King Matthias's raven**: What ring? I haven't got any… oops.
- **The Turul**: Not an eagle. Definitely not a pigeon.
- **The Castle Hill Funicular**: The ride: ninety-five metres. The queue: longer.
- **The count from the labyrinth** (at night): Good morning! Is there any tomato juice?
- **Blossom on Castle Hill** (spring): Everybody takes the same photo here. Go on, you too.
- **Saint Gellért's barrel**: Next time I'm taking the stairs.
- **Witches over Gellért Hill** (at night): The only free parking in Buda.
- **The Zugliget chairlift**: Who has just lost a shoe? Again?
- **The Cogwheel Railway**: On paper I'm tram number 60. Don't tell the real trams.
- **The strudel hut at Normafa** (spring, summer): Cherry, poppy seed or cottage cheese? Yes.
- **A heap of leaves at Normafa** (autumn): Nobody here. Only leaves.
- **Skier at Normafa** (winter): Two centimetres of snow! Skis on!
- **Wild boars in the 2nd district**: We've just moved here. Good schools, delicious gardens.
- **Gül Baba, father of roses**: A rose? A coffee? One hill, two hobbies.
- **A Roman in Aquincum**: I came, I saw, I took a bath.
- **A block of flats**: Tenth floor. The lift is having a rest.
- **Vizsla with a ball**: Throw it! No, don't take it! Throw it!
- **The Holy Crown**: The cross was always like this. I swear.
- **City pigeon**: Is that your scone? It was.
- **The Ferris wheel**: Faster? You did finish your lángos first?
- **Two beers**: We don't clink. Not since 1849.
- **Ticket inspector**: Tickets, please! Didn't see me, did you?
- **The little underground**: Running since 1896. Tall people, mind your heads.
- **Kakaós csiga, a cocoa snail**: I'm fresh. I never said I was fast.
- **Dobos cake** (autumn): Six layers, and a lid of caramel. Say hello to your dentist.
- **Rose-shaped ice cream** (summer): Take the photo quickly. I'm melting.
- **The Christmas fair** (winter): The lángos costs more than your flight. But look at the lights!
- **The lady on the first floor**: I saw who came home at three this morning.
- **Chimney sweep** (winter): Quick, grab a button! I bring luck.
- **Trolleybus**: Hang on, the poles have come off again.
- **Bendy bus**: Mind the middle. It plays the accordion.
- **Ruin bar**: That's not a bathtub, that's the sofa.
- **Escape artist**: I was born here. Then I escaped.
- **Gyros at three in the morning** (at night): With everything? Of course with everything.
- **Stag night** (at night): His last night of freedom. The third one this month.
- **Liszt Ferenc at the piano**: Don't clap yet. Nine more minutes.
- **Marbles on the empty lot**: The big one is mine. The small ones are mine too.
- **Doctor Semmelweis**: Washed your hands? With soap?
- **The Ecseri flea market**: A real antique! Since Tuesday.
- **At the airport**: Your bag is two centimetres too big.
- **Taxi**: Taxi, my friend? Special price, only today!
- **Metro line 5, under construction**: Nearly finished. Ask my grandchildren.
- **HÉV, the suburban train**: I go to the end of the world. And two stops further.
- **Anonymus, the nameless chronicler**: Touch my pen and you'll pass the exam. Studying helps too.
- **Elephant in the zoo**: I live in a palace. Next door there's a spa.
- **The balloon over City Park**: A hundred and fifty metres up. My knees stayed down there.
- **Rowing on the park lake** (spring, summer, autumn): We're not lost. It's a very small lake.
- **The City Park Ice Rink** (winter): Skating here since 1870. Falling, too.
- **The first of May in the park** (spring): A sausage, mustard, a balloon. That's the whole programme.
- **The Children's Railway**: The conductor is eleven. Behave yourselves.
- **Tram 4-6**: Still passing. Please be patient.
- **Sightseeing boat**: The Parliament is on your left. On the way back, on your right.
- **Santa's sleigh** flies over in winter: Ho ho ho! Loses: A lost present
- **The flight to Budapest. Nearly.** flies over in winter: Welcome to Bucharest! … Sorry. Wrong button. Loses: Lost luggage
- **The flight to Budapest. Nearly.** flies over in spring: Welcome to Bucharest! … Sorry. Wrong button. Loses: Lost luggage
- **Summer in the air** flies over in summer: Wheee!
- **Visitors from far away** flies over in summer: We're just looking for a campsite.
- **The flight to Budapest. Nearly.** flies over in summer: Welcome to Bucharest! … Sorry. Wrong button. Loses: Lost luggage
- **The flight to Budapest. Nearly.** flies over in autumn: Welcome to Bucharest! … Sorry. Wrong button. Loses: Lost luggage

</details>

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

All pictures are drawn by the Python scripts in `tools/`: the map (`world.py`), the landmarks and flags (`sprites.py`), everything the seasons bring (`seasons.py`), the lamplight on the buildings (`night.py`; a new building needs its name in the list there), Hungary (`hungary.py` paints the land; the towns are in `towns.py`, the people in `folk.py`, the animals and tales in `tales.py`, the food and everything else in `goodies.py`), Budapest (`budapest.py` paints the land; the sights and bridges are in `sights.py`, everything that rolls, floats or flies in `rides.py`, the people, animals and food in `pesti.py`), the postcards (`cards.py` lists them, each scene is a function in one of the `cards_*.py` files, the people are in `hero.py` and `poses.py`), the stamps (`stamps.py`), the backpack, Cody and the front door (`backpack.py`), everybody who takes part in the events (`events.py` packs them; `events_beasts.py`, `events_shows.py`, `events_past.py`, `events_wonders.py`). `python3 build.py` draws everything again.

Country shapes are from [Natural Earth](https://www.naturalearthdata.com/) (public domain). The fonts are under the SIL Open Font License, see [`fonts/LICENSE.txt`](fonts/LICENSE.txt).
