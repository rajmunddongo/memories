/* The four seasons on the map. The date decides: winter from December, spring from March, summer from June, autumn from September.
 * To stay in one of them, write its name after "season" in js/places.js. To look at one, open the page with ?season=spring;
 * to look at a day, with ?day=12-31.
 *
 * What a season brings to the map:
 *   c        the country it belongs to (it wakes up with it); at sea there is none
 *   at       longitude, latitude
 *   f, ms    its drawings in js/sprites.js, and how long each one stays
 *   go       how it moves, see MOVES in js/map.js
 *   say      what it says when somebody taps it
 *   burst    what flies up then: snow, petals, leaves, hearts, sparks
 *   up       the drawing it shows for a moment after the tap; night: the one it shows at night
 *   glow     it shines at night
 *   when     only on some days, see DAYS below
 *   pass     the tap also counts for the country it stands in
 *   instead  it takes the place of this drawing
 *   front    it is drawn as if it stood that much closer
 *   late     how much later than the others it sets off (0 to 1)
 *   still    for people who want no motion: the moment of its way in which it stays
 *
 * GUESTS fly over the map now and then, the way they look (v: art pixels in a second, to the left below zero).
 *   dark     true: only at night, false: only by day
 *   often    on these days they come all the time
 *   drop     what they lose when somebody taps them, and what is written on it
 */
(function () {
  "use strict";

  const asked = (k) => {
    try {
      return new URLSearchParams(location.search).get(k) || "";
    } catch (_) {
      return "";
    }
  };
  const now = new Date(), wish = /^(?:(\d{4})-)?(\d\d)-(\d\d)$/.exec(asked("day"));
  const year = wish && wish[1] ? +wish[1] : now.getFullYear(), month = wish ? +wish[2] : now.getMonth() + 1, day = wish ? +wish[3] : now.getDate();
  const ALL = ["winter", "spring", "summer", "autumn"];
  const today = month * 100 + day;
  const from = (a, b) => (a <= b ? today >= a && today <= b : today >= a || today <= b);

  /* Easter Sunday, by the anonymous Gregorian rule */
  function easter(y) {
    const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = b >> 2, e = b % 4, g = Math.floor((8 * b + 13) / 25), h = (19 * a + b - d - g + 15) % 30, i = c >> 2, k = c % 4;
    const l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451), n = h + l - 7 * m + 114;
    return new Date(y, Math.floor(n / 31) - 1, (n % 31) + 1);
  }
  const toEaster = Math.round((new Date(year, month - 1, day) - easter(year)) / 864e5);

  const DAYS = {
    christmas: from(1201, 106), // the tree, the lights on the house, the moose
    presents: from(1205, 1206) || from(1224, 1226),
    fireworks: from(1231, 101) || from(820, 820),
    hearts: from(214, 214),
    halloween: from(1024, 1102),
    stars: from(810, 814), // the Perseids
    // only on the map of Hungary, see js/magyar.js
    busos: toEaster >= -52 && toEaster <= -47, // carnival in Mohács, until Shrove Tuesday
    march: from(315, 315),
    luca: from(1213, 1224),
  };
  const HELLO = [
    [from(1231, 1231), { en: "Happy New Year!", hu: "Boldog új évet!" }],
    [from(101, 101), { en: "Happy New Year!", hu: "Boldog új évet!" }],
    [from(1205, 1205), { en: "Boots on the window sill!", hu: "Ki a csizmákat az ablakba!" }],
    [from(1224, 1226), { en: "Merry Christmas!", hu: "Boldog karácsonyt!" }],
    [DAYS.busos, { en: "Carnival in Mohács!", hu: "Busójárás van Mohácson!" }],
    [DAYS.march, { en: "Happy 15th of March!", hu: "Éljen a magyar szabadság!" }],
    [toEaster >= 0 && toEaster <= 1, { en: "Happy Easter!", hu: "Kellemes húsvétot!" }],
    [from(820, 820), { en: "Fireworks tonight!", hu: "Ma este tűzijáték!" }],
    [from(1031, 1031), { en: "Trick or treat!", hu: "Csokit vagy csalunk!" }],
  ];

  /* whoever stands in front of the house turns the year */
  const keeper = (f, ms, burst, say) => ({ c: "Hungary", at: [17.9, 45.7], f, ms, burst, turns: true, say });

  const SCENERY = {
    winter: [
      keeper(["snowman0", "snowman0", "snowman0", "snowman1"], 420, "snow", { en: "Winter!", hu: "Tél!" }),
      { c: "Germany", at: [8.3, 50.7], f: ["fir0", "fir1", "fir2"], ms: 520, when: "christmas", glow: true, burst: "sparks", say: from(1201, 1226) ? { en: "Merry Christmas!", hu: "Boldog karácsonyt!" } : { en: "Happy New Year!", hu: "Boldog új évet!" } },
      { c: "Germany", at: [8.3, 50.7], f: ["hill"], when: "ordinary" },
      { c: "Germany", at: [8.3, 50.69], f: ["rider0"], go: "slide", when: "ordinary", burst: "snow", up: "rider1", say: { en: "Again! Again!", hu: "Még egyszer!" } },
      { c: "Poland", at: [18.2, 53.1], f: ["pond"] },
      { c: "Poland", at: [18.2, 52.95], f: ["skater"], go: "skate", burst: "snow", say: { en: "I meant to do that.", hu: "Ez direkt volt." } },
      { c: "United Kingdom", at: [-2.8, 54], f: ["robin0", "robin0", "robin0", "robin1", "robin1"], ms: 700, burst: "hearts", say: { en: "You've got mail.", hu: "Leveled jött." } },
      { c: "Austria", at: [13.62, 48.57], f: ["piste"], burst: "snow", say: { en: "Murau! Fresh snow, first run.", hu: "Murau! Friss hó, első csúszás." } },
      { c: "Austria", at: [13.62, 48.57], f: ["ski-me0", "ski-me1"], ms: 420, go: "ski", late: 0, still: 780, front: 1, burst: "snow", say: { en: "Murau! My legs say stop, the lift says one more.", hu: "Murau! A lábam szerint elég volt, a lift szerint még egy kör." } },
      { c: "Austria", at: [13.62, 48.57], f: ["ski-green0", "ski-green1"], ms: 300, go: "ski", late: 0.5, still: 5260, front: 1, burst: "snow", say: { en: "Murau! Where are the brakes on these?", hu: "Murau! Hol van ezeken a fék?" } },
      { c: "Italy", at: [13.3, 42.05], f: ["chestnuts"], glow: true, burst: "sparks", say: { en: "Careful, they're hot!", hu: "Vigyázz, forró!" } },
      { c: "Sweden", at: [15.3, 62.7], f: ["xmoose0", "xmoose1", "xmoose2"], ms: 380, when: "christmas", instead: "moose", burst: "sparks", say: { en: "They suit me.", hu: "Jól áll, nem?" } },
      { c: "Tunisia", at: [9.6, 31.3], f: ["sandman0", "sandman0", "sandman0", "sandman1"], ms: 420, burst: "sand", say: { en: "Who needs snow?", hu: "Kinek kell ide hó?" } },
      { at: [1.8, 67.1], f: ["bear0", "bear0", "bear0", "bear1", "bear1"], ms: 900, go: "drift", burst: "snow", say: { en: "Nice and cool.", hu: "Jó hűvös van." } },
      { at: [-9.4, 66.7], f: ["penguin0", "penguin0", "penguin1"], ms: 640, go: "drift", burst: "snow", say: { en: "Excuse me, which way is south?", hu: "Elnézést, merre van dél?" } },
    ],
    spring: [
      keeper(["stork0", "stork0", "stork0", "stork0", "stork0", "stork1", "stork0", "stork1"], 260, "petals", { en: "Spring!", hu: "Tavasz!" }),
      { c: "Germany", at: [8.3, 50.7], f: ["cherry"], burst: "petals" },
      { c: "Poland", at: [18.2, 53.1], f: ["bunny-right0"], go: "hop", burst: "hearts", say: { en: "Seen my eggs? There are six.", hu: "Nem láttad a tojásaimat? Hat van." } },
      { c: "United Kingdom", at: [-3.4, 54.1], f: ["lamb0", "lamb0", "lamb1", "lamb1", "lamb1"], ms: 620, burst: "hearts", say: { en: "Baa!", hu: "Bee!" } },
      { c: "United Kingdom", at: [-2.1, 53.3], f: ["lamb1", "lamb1", "lamb0"], ms: 760, burst: "hearts", say: { en: "Baa!", hu: "Bee!" } },
      { c: "Iceland", at: [-17.2, 65.7], f: ["egg0"], egg: 0, burst: "petals" },
      { c: "Spain", at: [-7.2, 42.75], f: ["egg1"], egg: 1, burst: "petals" },
      { c: "Turkey", at: [40.4, 38.9], f: ["egg2"], egg: 2, burst: "petals" },
      { c: "Sweden", at: [21.4, 66.9], f: ["egg3"], egg: 3, burst: "petals" },
      { c: "Italy", at: [9, 40], f: ["egg4"], egg: 4, burst: "petals" },
      { c: "Romania", at: [26.6, 44.5], f: ["egg5"], egg: 5, burst: "petals" },
    ],
    summer: [
      keeper(["sunflower0", "sunflower1"], 700, "sparks", { en: "Summer!", hu: "Nyár!" }),
      { c: "Germany", at: [8.3, 50.7], f: ["camp0", "camp1"], ms: 240, glow: true, burst: "sparks", say: { en: "Marshmallow?", hu: "Süssünk szalonnát?" } },
      { c: "United Kingdom", at: [-2.8, 54], f: ["holiday"], burst: "rain", say: { en: "Lovely weather today.", hu: "Tipikus angol nyár." } },
      { c: "Italy", at: [13.3, 42.05], f: ["icecream"], burst: "hearts", say: { en: "One scoop or two?", hu: "Egy gombóc vagy kettő?" } },
      { c: "Portugal", at: [-8, 37.35], f: ["beachR"], burst: "sand" },
      { c: "Greece", at: [22, 37.3], f: ["beachB"], burst: "sand" },
      { c: "Romania", at: [28, 44.3], f: ["beachY"], burst: "sand" },
      { c: "Turkey", at: [30.8, 37], f: ["beachR"], burst: "sand" },
      { c: "Poland", at: [17.4, 54.4], f: ["beachB"], burst: "sand" },
      { at: [6.2, 40.3], f: ["dolphin0"], go: "leap", burst: "rain" },
      { at: [19.4, 37.9], f: ["dolphin0"], go: "leap", burst: "rain" },
      { at: [29.4, 34.7], f: ["dolphin0"], go: "leap", burst: "rain" },
      { at: [-13.4, 44.6], f: ["bottle0", "bottle1"], ms: 900, go: "drift", burst: "rain", say: { en: "“Wish you were here. Bring sunscreen.”", hu: "„Bárcsak itt lennél. Naptejet is hozz!”" } },
    ],
    autumn: [
      keeper(["scarecrow0", "scarecrow0", "scarecrow0", "scarecrow0", "scarecrow0", "scarecrow1", "scarecrow0", "scarecrow1"], 230, "leaves", { en: "Autumn!", hu: "Ősz!" }),
      { c: "Germany", at: [8.3, 50.7], f: ["kite"], go: "fly", burst: "sparks", say: { en: "Hold on tight!", hu: "Kapaszkodj!" } },
      { c: "Poland", at: [18.2, 53.1], f: ["hedgehog0", "hedgehog0", "hedgehog0", "hedgehog0", "hedgehog1"], ms: 800, up: "hedgehog2", burst: "leaves", say: { en: "Five more minutes…", hu: "Még öt percet…" } },
      { c: "Poland", at: [22.9, 53], f: ["mushrooms"], burst: "leaves", say: { en: "Not for soup!", hu: "Ne tedd a levesbe!" } },
      { c: "United Kingdom", at: [-2.8, 54], f: ["squirrel0", "squirrel0", "squirrel1"], ms: 460, burst: "leaves", say: { en: "Mine.", hu: "Az enyém." } },
      { c: "France", at: [0.9, 46], f: ["barrel"], burst: "hearts", say: { en: "Cheers!", hu: "Egészségedre!" } },
      { c: "Romania", at: [24.8, 44.6], f: ["pumpkin0"], night: "pumpkin1", up: "pumpkin1", glow: true, burst: "sparks", say: { en: "Boo!", hu: "Bú!" } },
    ],
  };
  const GUESTS = {
    winter: [{ f: ["sleigh0", "sleigh1"], ms: 170, v: -34, often: "presents", glow: true, burst: "snow", name: { en: "Santa's sleigh", hu: "A Mikulás szánja" }, say: { en: "Ho ho ho!", hu: "Hó hó hó!" }, drop: { f: "gift", burst: "sparks", name: { en: "A lost present", hu: "Elveszett ajándék" }, say: { en: "Socks. Again.", hu: "Zokni. Megint." } } }],
    spring: [{ f: ["postbird0", "postbird1"], ms: 230, v: 30, burst: "petals", say: { en: "Special delivery!", hu: "Expressz küldemény!" }, drop: { f: "letter", burst: "petals", say: { en: "“Pack your bag. Yours, Spring”", hu: "„Pakolj, indulunk! Üdv: a Tavasz”" } } }],
    summer: [
      { f: ["banner0", "banner1"], ms: 150, v: 31, dark: false, lang: true, burst: "sparks", name: { en: "Summer in the air", hu: "Itt a nyár" }, say: { en: "Wheee!", hu: "Juhúúú!" } },
      { f: ["ufo0", "ufo1"], ms: 260, v: 26, dark: true, beam: true, glow: true, burst: "sparks", name: { en: "Visitors from far away", hu: "Vendégek messziről" }, say: { en: "We're just looking for a campsite.", hu: "Csak egy kempinget keresünk." } },
    ],
    autumn: [
      { f: ["witch0", "witch1"], ms: 200, v: 38, often: "halloween", burst: "sparks", say: { en: "Hee hee hee!", hu: "Hihihi!" } },
      { f: ["umbrella0", "umbrella1"], ms: 330, v: 24, not: "halloween", burst: "leaves", say: { en: "Meow?!", hu: "Miáú?!" } },
    ],
  };
  DAYS.ordinary = !DAYS.christmas;

  const kept = (window.MEMORIES || {}).season, one = (s) => (ALL.includes(s) ? s : "");
  const season = one(asked("season")) || (wish ? "" : one(kept)) || ALL[Math.floor((month % 12) / 3)];
  const two = (n) => String(n).padStart(2, "0");
  window.SEASONS = { all: ALL, now: season, date: [year, two(month), two(day)].join("-"), days: DAYS, hello: (HELLO.find((h) => h[0]) || [])[1], scenery: SCENERY, guests: GUESTS, sea: { winter: "#1c4f7c", spring: "#1f6790", summer: "#1c5f86", autumn: "#1f5676" } };
  document.documentElement.dataset.season = season;
})();
