/* Everything there is to find on the map of Hungary: who, where, when, and what they say.
 *
 *   id       counts for "found"; without one it is only decoration
 *   at       longitude, latitude
 *   f, ms    its drawings (tools/hungary.py packs them), and how long each one stays
 *   s        the seasons in which it is there; without it, all year round
 *   when     only on some days, see DAYS in js/seasons.js
 *   go       how it moves, see MOVES in js/map.js; far, pace: how far to each side and how fast
 *   name     what it is: it stands under the counter for a few seconds after a tap
 *   say      what it says when somebody taps it
 *   up       the drawing it shows for a moment after the tap; whirl: it speeds up instead
 *   burst    what flies up then: snow, petals, leaves, hearts, sparks, sand, rain
 *   glow     it shines at night; dark: it only comes out at night
 *   turns    a tap brings the next season; bye: what it says to the old one
 */
(function () {
  "use strict";

  const WARM = ["spring", "summer", "autumn"], rest = (a, b, n) => [...Array(n).fill(a), b]; // mostly one drawing, now and then the other

  const SCENERY = [
    /* ------------------------------------------------------------------ whoever turns the year stands in Mohács */
    { id: "buso", at: [18.72, 46.02], f: rest("buso0", "buso1", 3), ms: 380, s: ["winter"], turns: true, burst: "snow", up: "buso1", name: { en: "Busó of Mohács", hu: "Mohácsi busó" }, say: { en: "Boo! I scare the winter away.", hu: "Huhúú! Én ijesztem el a telet." }, bye: { en: "Winter, get lost!", hu: "Takarodj, tél!" } },
    { id: "maypole", at: [18.72, 46.02], f: ["maypole0", "maypole1"], ms: 420, s: ["spring"], turns: true, burst: "petals", name: { en: "Maypole", hu: "Májusfa" }, say: { en: "Spring! And who gets the May tree?", hu: "Tavasz! Kinek állítsunk májusfát?" }, bye: { en: "Off to the lake!", hu: "Irány a Balaton!" } },
    { id: "bread", at: [18.72, 46.02], f: ["newbread"], s: ["summer"], turns: true, burst: "sparks", name: { en: "New bread, 20 August", hu: "Új kenyér, augusztus 20." }, say: { en: "Summer! Fresh bread for everyone.", hu: "Nyár! Itt az új kenyér." }, bye: { en: "Time for the grapes!", hu: "Jöhet a szüret!" } },
    { id: "goose", at: [18.72, 46.02], f: rest("martin0", "martin1", 4), ms: 420, s: ["autumn"], turns: true, burst: "leaves", name: { en: "Saint Martin's goose", hu: "Márton-napi liba" }, say: { en: "Honk! Autumn! I'm away in November.", hu: "Gá-gá! Ősz! Novemberben nem vagyok itthon." }, bye: { en: "Honk! Here comes winter!", hu: "Gá-gá! Jön a tél!" } },
    { at: [19.04, 45.99], f: ["buso0", "buso1"], ms: 300, s: ["winter"], when: "busos", go: "stroll", far: 9, pace: 0.012, burst: "snow", name: { en: "Busó of Mohács", hu: "Mohácsi busó" }, say: { en: "Louder! Winter is still here!", hu: "Hangosabban! Még itt a tél!" } },
    { at: [18.44, 46.38], f: ["buso1", "buso0"], ms: 260, s: ["winter"], when: "busos", go: "stroll", far: 11, pace: 0.015, burst: "snow", name: { en: "Busó of Mohács", hu: "Mohácsi busó" }, say: { en: "Six days, no sleep.", hu: "Hat nap, nulla alvás." } },

    /* ------------------------------------------------------------------ Budapest */
    { id: "bridge", at: [18.93, 47.3], f: ["chainbridge"], burst: "sparks", name: { en: "Chain Bridge, Budapest", hu: "Lánchíd" }, say: { en: "We do have tongues! You just can't see them from down there.", hu: "Van nyelvünk! Csak lentről nem látszik." } },
    { id: "tram", at: [19.6, 47.35], f: ["citytram"], ms: 400, go: "stroll", far: 8, pace: 0.012, burst: "sparks", name: { en: "Yellow tram, Budapest", hu: "Sárga villamos" }, say: { en: "Please mind the doors!", hu: "Kérem, vigyázzanak, az ajtók záródnak!" } },
    { id: "chess", at: [18.62, 47.47], f: ["chess0", "chess0", "chess0", "chess1"], ms: 900, burst: "rain", name: { en: "Chess at the Széchenyi Baths", hu: "Sakkozók a Széchenyi fürdőben" }, say: { en: "Check. Same game for thirty years.", hu: "Sakk. Harminc éve ugyanez a parti." } },

    /* ------------------------------------------------------------------ Lake Balaton */
    { id: "hekk", at: [18.13, 46.92], f: ["hekk0"], s: WARM, go: "leap", burst: "rain", name: { en: "Balaton hake", hu: "Balatoni hekk" }, say: { en: "Famous Balaton hake. Born in the Atlantic.", hu: "Balatoni hekk vagyok. Az Atlanti-óceánból." } },
    { id: "swimmer", at: [17.47, 46.76], f: rest("swimmer0", "swimmer1", 3), ms: 600, s: ["summer"], burst: "rain", name: { en: "Bather in Lake Balaton", hu: "Fürdőző a Balatonban" }, say: { en: "Been walking for half an hour. Still waist-deep.", hu: "Fél órája gyalogolok. Még mindig derékig ér." } },
    { id: "langos", at: [17.78, 46.62], f: ["langos"], s: WARM, burst: "hearts", name: { en: "Lángos stand", hu: "Lángosos" }, say: { en: "With cheese and sour cream?", hu: "Sajtos-tejfölös lesz?" } },
    { id: "echo", at: [18.04, 46.72], f: rest("echo0", "echo1", 3), ms: 700, up: "echo1", burst: "sparks", name: { en: "The echo of Tihany", hu: "Tihanyi visszhang" }, say: { en: "Hello! … ello! … lo!", hu: "Halló! … alló! … ló!" } },
    { id: "storm", at: [18.32, 46.86], f: ["stormlight0", "stormlight0", "stormlight1"], ms: 420, s: ["summer"], glow: true, burst: "rain", name: { en: "Storm light", hu: "Viharjelző" }, say: { en: "Storm warning! Out of the water!", hu: "Viharjelzés! Ki a vízből!" } },
    { id: "car", at: [18.66, 46.92], f: ["oldcar0", "oldcar1"], ms: 180, s: ["summer"], go: "stroll", far: 5, pace: 0.014, burst: "sand", name: { en: "Off to Lake Balaton", hu: "Irány a Balaton" }, say: { en: "Are we there yet?", hu: "Mikor érünk már oda?" } },
    { id: "fakutya", at: [17.55, 46.78], f: rest("fakutya0", "fakutya1", 2), ms: 460, s: ["winter"], up: "fakutya1", burst: "snow", name: { en: "Fakutya, a wooden ice sled", hu: "Fakutya" }, say: { en: "Laughing like a wooden dog. It's a Hungarian thing.", hu: "Röhögök, mint a fakutya." } },
    { at: [18.14, 46.93], f: ["skater"], s: ["winter"], go: "skate", burst: "snow", name: { en: "Skater on Lake Balaton", hu: "Korcsolyázó a Balatonon" }, say: { en: "The Hungarian sea. Frozen solid.", hu: "Beállt a magyar tenger." } },

    /* ------------------------------------------------------------------ west of the Danube */
    { id: "bell", at: [16.5, 47.27], f: ["bell0", "bell1"], ms: 520, burst: "sparks", name: { en: "The bell of Kőszeg", hu: "Kőszegi harang" }, say: { en: "Ding dong! It's always eleven o'clock here.", hu: "Bim-bam! Nálunk mindig 11 óra van." } },
    { id: "rooster", at: [17.24, 47.66], f: rest("rooster0", "rooster1", 5), ms: 420, up: "rooster1", burst: "sparks", name: { en: "The iron rooster of Győr", hu: "Győri vaskakas" }, say: { en: "Cock-a-doodle-doo! Told you I could.", hu: "Kukurikú! Na ugye, hogy tudok!" } },
    { id: "foal", at: [17.36, 47.04], f: ["foalegg0"], up: "foalegg1", burst: "sand", name: { en: "The foal's egg of Rátót", hu: "Rátóti csikótojás" }, say: { en: "A foal's egg! And there goes the foal!", hu: "Csikótojás! Ott szalad a csikó!" } },
    { id: "climber", at: [17.84, 47.25], f: ["climber0", "climber1"], ms: 900, burst: "sparks", name: { en: "Via ferrata in the Bakony", hu: "Via ferrata a Bakonyban" }, say: { en: "Click, click. Always two carabiners.", hu: "Katt, katt. Mindig két karabiner." } },
    { id: "siphon", at: [17.32, 46.4], f: ["siphon0"], up: "siphon1", burst: "rain", name: { en: "Soda siphon and spritzer", hu: "Szódásszifon és fröccs" }, say: { en: "Wine and soda. There are a dozen ways to mix it.", hu: "Kisfröccs, nagyfröccs vagy házmester?" } },
    { id: "matthias", at: [18.54, 46.64], f: ["matyas0", "matyas1"], ms: 260, go: "stroll", far: 18, pace: 0.009, burst: "sparks", name: { en: "King Matthias in disguise", hu: "Mátyás király álruhában" }, say: { en: "I'm just a poor traveller. What crown?", hu: "Én csak egy szegény vándor vagyok. Miféle korona?" } },
    { id: "harvest", at: [18.6, 46.33], f: ["harvest0", "harvest1"], ms: 700, s: ["autumn"], burst: "leaves", name: { en: "Grape harvest", hu: "Szüret" }, say: { en: "One basket for the barrel, one for me.", hu: "Egy puttony a hordóba, egy nekem." } },
    { id: "mikulas", at: [17.0, 47.28], f: ["mikulas"], s: ["winter"], burst: "snow", name: { en: "Mikulás, Saint Nicholas", hu: "Mikulás" }, say: { en: "Did you clean your boots?", hu: "Kipucoltad a csizmádat?" } },
    { id: "krampus", at: [17.25, 47.28], f: ["krampusz0", "krampusz1"], ms: 420, s: ["winter"], up: "krampusz1", burst: "sparks", name: { en: "Krampus", hu: "Krampusz" }, say: { en: "Have you been good? Are you sure?", hu: "Jó voltál? Biztos?" } },
    { at: [16.92, 47.02], f: ["lucachair"], s: ["winter"], when: "luca", burst: "sand", name: { en: "Luca's chair", hu: "Luca széke" }, say: { en: "Slowly made, like Luca's chair.", hu: "Lassan készül, mint a Luca széke." } },

    /* ------------------------------------------------------------------ the hills in the north */
    { id: "kekes", at: [20.02, 47.84], f: ["kekes"], burst: "sparks", name: { en: "Kékestető, the highest peak", hu: "Kékestető" }, say: { en: "The top of Hungary. Only 1,014 metres, but it's ours.", hu: "Az ország teteje. 1014 méter, de a miénk." } },
    { id: "bull", at: [20.3, 47.62], f: rest("bullwine0", "bullwine1", 4), ms: 500, up: "bullwine1", burst: "hearts", name: { en: "Bull's Blood of Eger", hu: "Egri bikavér" }, say: { en: "It's wine, not blood. Calm down.", hu: "Ez bor, nem vér. Nyugalom." } },
    { id: "frog", at: [20.98, 47.9], f: rest("frog0", "frog1", 3), ms: 420, up: "frog1", burst: "sparks", name: { en: "The frog in the Miskolc jelly", hu: "Béka a miskolci kocsonyában" }, say: { en: "Blinking like the frog in the Miskolc jelly. That's me.", hu: "Pislogok, mint a miskolci kocsonyában a béka." } },
    { id: "cave", at: [20.55, 48.4], f: rest("cave0", "cave1", 4), ms: 600, glow: true, burst: "rain", name: { en: "Dripstone cave, Aggtelek", hu: "Aggteleki cseppkőbarlang" }, say: { en: "Drip. Drip. Ten thousand years and it's done.", hu: "Csepp. Csepp. Tízezer év, és kész is." } },
    { id: "easter", at: [20.04, 47.42], f: ["locsolo0"], s: ["spring"], up: "locsolo1", burst: "rain", name: { en: "Easter sprinkling", hu: "Húsvéti locsolkodás" }, say: { en: "I walked in a green wood… May I water you?", hu: "Zöld erdőben jártam… Szabad-e locsolni?" } },
    { at: [18.72, 47.1], f: ["kokarda"], s: ["spring"], when: "march", burst: "sparks", name: { en: "Cockade, 15 March", hu: "Kokárda, március 15." }, say: { en: "Happy 15th of March!", hu: "Éljen a haza!" } },

    /* ------------------------------------------------------------------ the Great Plain */
    { id: "palace", at: [19.46, 46.97], f: ["palace0", "palace1", "palace2", "palace3"], ms: 640, whirl: true, burst: "sparks", name: { en: "Palace on a duck's leg", hu: "Kacsalábon forgó palota" }, say: { en: "Yes, I spin on a duck's leg. No, I'm not dizzy.", hu: "Kacsalábon forgok. Nem, nem szédülök." } },
    { id: "five", at: [20.9, 47.34], f: ["csikos0", "csikos1"], ms: 130, go: "stroll", far: 14, pace: 0.034, burst: "sand", name: { en: "Puszta five", hu: "Pusztaötös" }, say: { en: "Five horses, two legs, no brakes.", hu: "Öt ló, két láb, semmi fék." } },
    { id: "ninehole", at: [21.15, 47.6], f: ["ninehole"], burst: "rain", name: { en: "Nine-holed Bridge, Hortobágy", hu: "Kilenclyukú híd" }, say: { en: "Nine holes. Go on, count them!", hu: "Kilenc lyuk. Számold csak meg!" } },
    { id: "well", at: [20.58, 47.04], f: rest("well0", "well1", 2), ms: 1300, burst: "rain", name: { en: "Shadoof well", hu: "Gémeskút" }, say: { en: "Fresh water! No gym membership needed.", hu: "Friss víz! Bérlet sem kell hozzá." } },
    { id: "cattle", at: [20.98, 47.14], f: ["cattle0", "cattle0", "cattle0", "cattle1", "cattle1"], ms: 800, burst: "hearts", name: { en: "Hungarian grey cattle", hu: "Szürkemarha" }, say: { en: "Moo. Wide load.", hu: "Múúú. Széles vagyok, kerülj ki." } },
    { id: "racka", at: [21.28, 47.1], f: rest("racka0", "racka1", 4), ms: 520, burst: "hearts", name: { en: "Racka sheep", hu: "Rackajuh" }, say: { en: "Baa. No, they're not corkscrews.", hu: "Bee. Nem, nem dugóhúzó." } },
    { id: "puli", at: [21.52, 47.18], f: rest("puli0", "puli1", 3), ms: 260, burst: "hearts", name: { en: "Puli, a sheepdog", hu: "Puli" }, say: { en: "This is my front. I think.", hu: "Ez itt az elejem. Azt hiszem." } },
    { id: "goulash", at: [20.46, 46.8], f: ["bogracs0", "bogracs1"], ms: 260, glow: true, burst: "sparks", name: { en: "Goulash in a cauldron", hu: "Bográcsgulyás" }, say: { en: "A bit more paprika?", hu: "Még egy kis paprika?" } },
    { id: "chimney", at: [20.06, 47.16], f: ["chimneycake"], burst: "sparks", name: { en: "Chimney cake", hu: "Kürtőskalács" }, say: { en: "Careful, it's hot! And hollow.", hu: "Vigyázz, forró! És lyukas." } },
    { id: "dancers", at: [19.48, 46.62], f: ["dancers0", "dancers1", "dancers2", "dancers3"], ms: 300, whirl: true, burst: "hearts", name: { en: "Csárdás dancers", hu: "Csárdás" }, say: { en: "Faster! Faster!", hu: "Ihaj, csuhaj!" } },
    { id: "paprika", at: [19.12, 46.47], f: ["paprika"], burst: "sparks", name: { en: "Paprika from Kalocsa", hu: "Kalocsai paprika" }, say: { en: "Sweet or hot?", hu: "Édes vagy csípős?" } },
    { id: "fishsoup", at: [19.14, 46.2], f: ["halaszle0", "halaszle1"], ms: 260, glow: true, burst: "sparks", name: { en: "Fish soup from Baja", hu: "Bajai halászlé" }, say: { en: "Fish soup with noodles. End of discussion.", hu: "Halászlé, gyufatésztával. Nincs vita." } },
    { id: "cook", at: [19.76, 46.24], f: ["cook0"], up: "cook1", burst: "sparks", name: { en: "The cook from Szeged", hu: "Szegedi szakács" }, say: { en: "Noodles? In fish soup?!", hu: "Tésztát? A halászlébe?!" } },
    { id: "jerusalem", at: [20.55, 46.23], f: ["makosign"], burst: "sand", name: { en: "Makó, far from Jerusalem", hu: "Makó, messze Jeruzsálemtől" }, say: { en: "Jerusalem? That's quite far from here.", hu: "Jeruzsálem? Az innen jó messze van." } },
    { id: "attila", at: [20.22, 46.6], f: ["attila0"], up: "attila1", burst: "rain", name: { en: "Attila's grave in the Tisza", hu: "Attila sírja a Tiszában" }, say: { en: "Attila's golden coffin? Never heard of it.", hu: "Attila hármas koporsója? Sose hallottam róla." } },
    { id: "angler", at: [20.68, 47.61], f: ["angler0"], up: "angler1", burst: "rain", name: { en: "Angler on the Tisza", hu: "Horgász a Tiszán" }, say: { en: "It was this big! I swear!", hu: "Ekkora volt! Becsszó!" } },
    { id: "sausage", at: [20.96, 46.82], f: ["sausage"], burst: "sparks", name: { en: "Csaba sausage", hu: "Csabai kolbász" }, say: { en: "Hot stuff. Got some bread?", hu: "Csabai vagyok. Kenyér van?" } },
    { id: "apple", at: [22.08, 47.98], f: ["appletree0"], up: "appletree1", burst: "leaves", name: { en: "Apples from Szabolcs", hu: "Szabolcsi alma" }, say: { en: "The apple never falls far from the tree.", hu: "Az alma nem esik messze a fájától." } },
    { id: "palinka", at: [22.52, 47.86], f: ["still0", "still0", "still1"], ms: 600, burst: "rain", name: { en: "Pálinka still", hu: "Pálinkafőző" }, say: { en: "Pálinka before breakfast. For the health.", hu: "Pálinkás jó reggelt!" } },
    { id: "melon", at: [20.02, 47.43], f: ["melon0"], s: ["summer"], up: "melon1", burst: "hearts", name: { en: "Watermelons", hu: "Görögdinnye" }, say: { en: "Melons! Shall I cut you a piece to try?", hu: "Dinnyét vegyenek! Meglékeljem?" } },
    { id: "mayflies", at: [20.2, 47.0], f: ["mayflies0", "mayflies1"], ms: 110, s: ["summer"], go: "hover", burst: "sparks", name: { en: "Mayflies on the Tisza", hu: "Tiszavirágzás" }, say: { en: "Today is our day. Literally.", hu: "Ma élünk! Szó szerint." } },
    { id: "matyi", at: [20.68, 46.58], f: ["matyi0", "matyi1"], ms: 240, s: ["autumn"], go: "stroll", far: 5, pace: 0.01, burst: "leaves", name: { en: "Matyi the goose boy", hu: "Ludas Matyi" }, say: { en: "I'll pay you back for this. Three times!", hu: "Háromszor veri ezt kenden Ludas Matyi vissza!" } },
    { id: "pig", at: [19.62, 46.45], f: ["pig0", "pig1"], ms: 200, s: ["winter"], go: "stroll", far: 10, pace: 0.013, burst: "snow", name: { en: "Pig on the run", hu: "Szökött disznó" }, say: { en: "Sausage season? I was never here.", hu: "Disznóvágás? Én itt sem vagyok." } },
    { id: "stag", at: [17.95, 46.39], f: ["stag0", "stag1"], ms: 170, dark: true, go: "stroll", far: 18, pace: 0.014, glow: true, burst: "sparks", name: { en: "The Wondrous Stag", hu: "Csodaszarvas" }, say: { en: "Follow me! It worked out once before.", hu: "Gyertek utánam! Egyszer már bejött." } },
  ];

  const YEAR = window.SEASONS.guests;
  const GUESTS = {
    winter: YEAR.winter,
    spring: [{ id: "stork", f: ["storkbaby0", "storkbaby1"], ms: 210, v: 27, burst: "hearts", name: { en: "Stork with a baby", hu: "Gólya kisbabával" }, say: { en: "Boy or girl? It's a secret.", hu: "Fiú vagy lány? Titok." } }],
    summer: YEAR.summer,
    autumn: [{ id: "dragon", f: ["dragon0", "dragon1"], ms: 240, v: -24, burst: "sparks", name: { en: "Seven-headed dragon", hu: "Hétfejű sárkány" }, say: { en: "Left! No, right! Seven heads, every single time.", hu: "Balra! Nem, jobbra! Heten vagyunk, ez mindig így megy." } }],
  };
  const TRAIN = { id: "train", name: { en: "The late train", hu: "Késő vonat" }, say: { en: "This train is about 40 minutes late. We apologise for the inconvenience.", hu: "A vonat előreláthatólag 40 percet késik. Szíves elnézésüket kérjük." } };

  const ids = [...SCENERY, ...Object.values(GUESTS).flat(), TRAIN].filter((q) => q.id && !q.when).map((q) => q.id);
  window.MAGYAR = { scenery: SCENERY, guests: GUESTS, train: TRAIN, all: [...new Set(ids)] };
})();
