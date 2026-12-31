/* The living maps. Draws a pixel world on one small canvas, enlarged so that every
 * art pixel stays a sharp square, and moves everything that lives in it.
 *
 *   const map = createMap(element, { reduced, night, season, onPick, onFind, onCount, onMove });
 *   map.ready.then(() => map.start({ intro: true, then }));
 *
 * The maps lie inside each other. With { land: "hungary" } it is the one behind the house, with { land: "budapest" } the
 * one behind the Parliament: the same life on another piece of land. A marker with a door leads one map
 * further in when somebody taps it. Fingers and the wheel only ever make the map on show larger or smaller.
 *
 * Distances are in art pixels unless a name says otherwise.
 */
(function () {
  "use strict";

  const D = window.MEMORIES;
  const T = window.SEASONS;
  const INK = "#23204a";
  const CREAM = "#fff6df";

  const RAD = Math.PI / 180;
  const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * RAD) / 2)) / RAD;

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => a + (b - a) * t;
  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const easeOut = (t) => 1 - Math.pow(1 - t, 3);
  const seeded = (n) => () => (n = (n * 16807) % 2147483647) / 2147483647;
  const wrap = (v, n) => ((v % n) + n) % n;
  const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

  function makeCanvas(w, h) {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    return c;
  }
  function loadImage(src) {
    return new Promise((ok, no) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = () => no(new Error("Could not load " + src));
      i.src = src;
    });
  }

  /* Scenery that wakes up with its country, all year round: frames, milliseconds per frame, place. js/seasons.js explains the rest and adds more. */
  const SCENERY = [
    { c: "Iceland", at: [-16.3, 65.3], f: ["geyser0", "geyser0", "geyser0", "geyser0", "geyser0", "geyser1", "geyser2", "geyser3", "geyser2", "geyser3", "geyser1"], ms: 170, pass: true, burst: "rain", say: { en: "Whoosh!", hu: "Fssss!" } },
    { c: "Portugal", at: [-8.9, 38.65], f: ["tram"], pass: true, burst: "sparks", say: { en: "Ding ding!", hu: "Csing-csing!" } },
    { c: "Spain", at: [-4.9, 38.4], f: ["mancha0", "mancha1"], ms: 300, pass: true, burst: "sand", say: { en: "Not a giant. Really.", hu: "Nem óriás vagyok." } },
    { c: "Croatia", at: [17.4, 42.2], f: ["walled"], pass: true, burst: "sparks", say: { en: "Mind the dragons.", hu: "Vigyázz, sárkányok!" } },
    { c: "Romania", at: [23.2, 45.5], f: ["bran"], pass: true, burst: "sparks", say: { en: "No garlic, please.", hu: "Fokhagyma nélkül, kérem." } },
    { c: "Italy", at: [11.1, 43.0], f: ["pisa"], pass: true, burst: "sand", say: { en: "I'm fine. Really.", hu: "Jól vagyok. Tényleg." } },
    { c: "Malta", at: [16.6, 35.7], f: ["luzzu"], bob: 1, pass: true, burst: "rain", say: { en: "Ahoy!", hu: "Ahoj!" } },
    { c: "Tunisia", at: [9.3, 33], f: ["camel"], pass: true, burst: "sand", say: { en: "Need a lift?", hu: "Elvigyelek?" } },
    { c: "Sweden", at: [15.3, 62.7], f: ["moose"], pass: true, burst: "leaves", say: { en: "Hej!", hu: "Hej!" } },
    { c: "Hungary", at: [17.1, 47.0], f: ["cody0", "cody0", "cody0", "cody0", "cody0", "cody0", "cody1", "cody0", "cody1"], ms: 240, burst: "hearts", say: { en: "Woof!", hu: "Vau!" } },
  ];
  const RAIN = 6400; // how long a shower lasts
  const STAR = 1200; // and how long a shooting star is to be seen
  /* How scenery moves: time and drawing in, distance from its place and maybe another drawing out. */
  const MOVES = {
    drift: (t, q) => [Math.sin(t * 0.00022 + q.x) * 7, Math.sin(t * 0.0015 + q.x) > 0.2 ? 1 : 0],
    skate: (t) => [Math.sin(t * 0.0011) * 8, Math.sin(t * 0.0022) * 1.4 - 3, Math.cos(t * 0.0011) < 0 ? "skater-left" : "skater"],
    slide(t) {
      const p = (t % 6400) / 6400, e = p < 0.24 ? Math.pow(p / 0.24, 1.7) : p < 0.45 ? 1 : 1 - (p - 0.45) / 0.55, x = -7 + 17 * e; // down in one go, then the long way up again
      return [x, -10.5 / (1 + Math.exp((x + 1.5) / 3.2)) - 0.5, p < 0.24 ? "rider1" : "rider0"];
    },
    /* down the slope at Murau, which knows the same curve (tools/seasons.py): out from behind the mountain, over the little jump, gone behind the castle; the lift takes a while */
    ski(t, q) {
      const p = ((t / 5400 + q.late) % 1) / 0.66, x = 17 - 35 * p;
      if (p > 1) return null;
      return [x, -8 * Math.pow(clamp((x + 9) / 26, 0, 1), 1.15) - (x < 0 && x > -9 ? Math.sin((-x / 9) * Math.PI) * 3 : 0) + Math.max(0, -13 - x) * 1.8];
    },
    hop(t) {
      const p = (t % 9000) / 9000, there = p < 0.5, e = clamp((there ? p : p - 0.5) / 0.3, 0, 1), n = e * 5, f = n % 1; // five hops to the right, a rest, five hops back
      return [(there ? -11 + 22 * e : 11 - 22 * e), e < 1 ? -4 * Math.sin(Math.PI * f) : 0, "bunny-" + (there ? "right" : "left") + (e < 1 && f > 0.15 && f < 0.85 ? 1 : 0)];
    },
    leap(t, q) {
      const p = ((t + q.x * 71) % 7600) / 1500;
      if (p > 1) return null;
      return [-13 + 26 * p, -4 * 15 * p * (1 - p) + 4, q.f[0].slice(0, -1) + (p < 0.34 ? 0 : p < 0.64 ? 1 : 2)];
    },
    fly: (t) => [Math.sin(t * 0.0009) * 5 + 4, Math.sin(t * 0.0017) * 2 - 17],
    /* there and back again: far, how many pixels to each side; pace, how fast; it looks where it goes */
    stroll(t, q) {
      const way = (q.far * 2) / q.pace, p = ((t + q.x * 97) % (way * 2 + 5200)) / way, out = p < 1 + 2600 / way, e = clamp(out ? p : p - 1 - 2600 / way, 0, 1);
      const x = q.far * (out ? -1 + 2 * e : 1 - 2 * e);
      return [x, -x * (q.rise || 0), q.f[e < 1 && q.ms ? Math.floor(t / q.ms) % q.f.length : 0] + (out || q.same ? "" : "-left")];
    },
    /* into the tunnel, until the rain is over */
    tuck(t, q) {
      const s = q.hit == null ? RAIN : t - q.hit;
      return [-46 * (s < 300 ? 0 : s < 1500 ? ease((s - 300) / 1200) : s < RAIN - 1500 ? 1 : s < RAIN ? 1 - ease((s - RAIN + 1500) / 1500) : 0), 0];
    },
    hover: (t, q) => [Math.sin(t * 0.0008 + q.x) * 7, Math.sin(t * 0.0013 + q.y) * 3],
  };
  const BURSTS = {
    snow: ["#ffffff", "#dbe6f4", "#9fc0e2"], petals: ["#ffc2d6", "#ee8fb2", "#ffffff"], leaves: ["#e8812f", "#d24a30", "#f0a637", "#e9c23f"], sparks: ["#ffd25a", "#fff0b3", "#ff8a6b", "#ffffff"],
    sand: ["#f2da98", "#dcb868", "#fff0c8"], rain: ["#a5dcf0", "#e6f6ff", "#5fb4c6"], hearts: ["heart"],
  };
  /* What falls from the sky: how many in a square of 256 pixels, how fast down and sideways, how far they sway, between which latitudes. */
  const SKY = {
    winter: { n: 150, fall: 18, wind: 5, sway: 3 },
    spring: { n: 16, fall: 8, wind: 11, sway: 6, lat: [59, 38], c: ["#ffffff", "#ffc2d6", "#ff9dbf"] },
    summer: { n: 0, fall: -7, wind: 9, sway: 5, lat: [66, 34], c: ["#ffffff", "#fff6df"] }, // dandelion seeds, once somebody shakes the map
    autumn: { n: 26, fall: 13, wind: 10, sway: 7, lat: [64, 38], c: ["#e8562f", "#f7b733", "#c23a2a", "#ffd24a"] },
  };
  const TILE = 256;
  const WISHES = [
    { en: "Make a wish!", hu: "Kívánj valamit!" },
    { en: "Caught another one? Wish again!", hu: "Még egyet elkaptál? Kívánj megint!" },
    { en: "That was number three. Fairy-tale rules: no more wishes!", hu: "Ez volt a harmadik. A mesében sincs több kívánság!" },
  ];

  /* The pieces of land. middle: what the view opens on; turns: where a new season begins; feast: where the fireworks of the 20th of August are;
   * lines: whatever follows a way: which cars, how far apart, how fast (art pixels in a millisecond) */
  const ABROAD = {
    land: window.WORLD, places: D.landmarks, ground: "img/world-", shade: "img/world-shade.png",
    middle: D.home.at, turns: D.home.at, feast: "home", fit: [400, 250], clouds: 11, towns: [900, 11], aurora: true, rain: [-4.7, 56.6], roost: [23.2, 47.2],
    scenery: [...SCENERY, ...T.all.flatMap((s) => T.scenery[s].map((q) => ({ ...q, s })))],
    guests: T.guests,
    snowLine: (lon) => 44.2 + 3.4 * (0.5 - clamp((lon - 8) * 0.035, -0.45, 0.5)), // south of this line it does not snow; tools/world.py paints the snow with the same one
    sails: [[-14.5, 41.5], [-4.6, 45.8], [25.2, 38.2], [19.6, 56.4], [3.4, 60.5], [34, 43.2], [-20, 57], [18.6, 34.4], [29, 32.9], [-9, 61.3]],
    butterflies: [[9.6, 47.9], [17.2, 51.7], [2.6, 46.8], [22.6, 46.6], [-1.6, 52.4], [12.6, 43.6], [25.6, 44.6], [-4.4, 41.6]],
    /* the ones that come and go; drawn and found by the same rule */
    wild(project) {
      const whale = project([-14.2, 62.6]), nessie = project([-1.4, 58.6]), balloons = [[34.6, 38.5], [36.4, 39.4], [35.4, 37.6]].map((p, i) => ({ at: project(p), n: "balloon" + i, p: i * 2.1 }));
      return [
        { c: "Iceland", burst: "rain", say: { en: "Pfffff!", hu: "Pfffff!" }, go: (t) => ((t %= 15000), t < 4000 && ["whale" + (t < 500 || t > 3500 ? 2 : Math.floor(t / 500) % 2), ...whale]) },
        { c: "United Kingdom", burst: "rain", say: { en: "You saw nothing.", hu: "Te nem láttál semmit." }, go: (t) => ((t = (t + 6000) % 19000), t < 6000 && ["nessie" + (Math.floor(t / 625) % 2), nessie[0] + t / 500, nessie[1]]) },
        ...balloons.map((b) => ({ c: "Turkey", burst: "sparks", say: { en: "What a view!", hu: "Micsoda kilátás!" }, go: (t) => [b.n, b.at[0] + Math.sin(t * 0.00018 + b.p) * 7, b.at[1] - 14 + Math.sin(t * 0.0007 + b.p) * 4] })),
      ];
    },
  };
  const RAILWAY = { way: "rail", cars: ["engine", "carriage", "carriage", "carriage"], gap: 11, pace: 0.011, smoke: true };
  const INLAND = window.HUNGARY && {
    land: window.HUNGARY, places: D.hungary, ground: "img/hungary/land-", sheet: "img/hungary/sprites.png",
    middle: [19.25, 47.12], turns: [18.72, 46.02], feast: "budapest", fit: [470, 330], clouds: 5, towns: [170, 14], ice: true, // the lake freezes over
    scenery: window.MAGYAR.scenery,
    guests: window.MAGYAR.guests,
    lines: [{ ...RAILWAY, ...window.MAGYAR.train }],
    sails: [[17.62, 46.8], [18.02, 47.0]],
    butterflies: [[16.9, 47.2], [18.3, 46.6], [19.5, 46.5], [20.9, 47.1], [21.9, 47.8], [20.1, 47.4]],
  };
  const TOWN = window.BUDAPEST && {
    land: window.BUDAPEST, places: D.budapest, ground: "img/budapest/land-", sheet: "img/budapest/sprites.png",
    middle: [432, 356], turns: [538, 274], feast: "orszaghaz", fit: [480, 370], clouds: 4, towns: [420, 9], roost: [311, 342],
    scenery: window.PESTI.scenery,
    guests: window.PESTI.guests,
    lines: window.PESTI.lines,
    sails: [],
    butterflies: [[360, 250], [398, 292], [310, 300], [600, 330], [624, 366], [340, 500], [470, 226]],
  };
  const LANDS = { hungary: INLAND, budapest: TOWN };
  /* a marker that has a map of its own behind it, and all the places whose postcards lie there */
  const DOORS = {};
  if (TOWN && D.budapest) DOORS.budapest = { to: "budapest", places: D.budapest };
  if (INLAND) DOORS.home = { to: "hungary", places: [...(D.hungary || []), ...(DOORS.budapest ? D.budapest : [])] };

  window.createMap = function (host, opts) {
    const { onPick, onFind, onCount, onMove } = opts, inland = !!opts.land;
    const M = inland ? LANDS[opts.land] : ABROAD, W = M.land, S = { ...window.SPRITES, ...W.sprites };
    const NORTH = merc(W.north), project = W.flat ? (p) => [p[0], p[1]] : (p) => [(p[0] - W.west) * W.scale, (NORTH - merc(p[1])) * W.scale];
    let reduced = !!opts.reduced;

    /* ---------------------------------------------------------------- the canvas */
    const view = makeCanvas(1, 1);
    view.className = "world";
    view.setAttribute("aria-hidden", "true");
    const first = host.querySelector(".world"); // a second map lies on top of the first
    if (first) first.after(view);
    else host.prepend(view);
    const ctx = view.getContext("2d", { alpha: false });

    const base = makeCanvas(W.w, W.h); // the ground: shadow, with the visited countries in colour
    const bctx = base.getContext("2d");
    const towns = makeCanvas(W.w, W.h); // their lights at night
    let sheets = [], day, shade, ids, mask, maskData, buckets, veil, settled = false;

    let dpr = 1, vw = 1, vh = 1, minZoom = 1, maxZoom = 6, homeZoom = 2;
    const cam = { x: 0, y: 0, z: 2 };
    const pad = { top: 0, bottom: 0, left: 0, right: 0 };
    let left = 0, top = 0; // art coordinates of the view's corner

    /* ---------------------------------------------------------------- the season */
    let season = opts.season || T.now, turn = null; // turn: the next season on its way over the map, from one point outwards
    const grounds = new Map(); // the painted land; only the season on show is fetched
    function ground(s) {
      if (!grounds.has(s)) grounds.set(s, loadImage(M.ground + s + ".png").catch((e) => (grounds.delete(s), Promise.reject(e))));
      return grounds.get(s);
    }
    const seasonAt = (x, y) => (turn && Math.hypot(x - turn.x, y - turn.y) <= turn.r ? turn.to : season);
    const look = (n, s) => (s === "winter" && T.days.christmas && S["xmas:" + n] ? "xmas:" + n : S[s + ":" + n] ? s + ":" + n : n);
    const scenery = M.scenery.filter((q) => !q.when || T.days[q.when]).map((q) => ({ ...q }));
    scenery.forEach((q) => (q.away = T.all.filter((s) => scenery.some((o) => o.s === s && o.instead === q.f[0])))); // somebody else stands there in these seasons
    const here = (q) => {
      const s = seasonAt(q.x, q.y);
      return q.woke && !q.found && !away(q) && (q.s ? q.s.includes(s) : !q.away.includes(s)) && (!q.c || awake.has(q.c)) && (q.dark == null || q.dark === dark > 0.5) ? s : "";
    };

    /* ---------------------------------------------------------------- places */
    const visited = new Map(); // map name -> country
    if (!inland) D.countries.forEach((c) => c.map && visited.set(c.map, c));
    const awake = new Set([D.home.country, ...visited.keys()]);
    const markers = [];
    const byId = new Map();

    function addMarker(m) {
      [m.x, m.y] = project(m.at).map(Math.round);
      const s = S[m.sprite] || S["flag:any:0"];
      m.w = s[2];
      m.h = s[3];
      m.pop = 0;
      markers.push(m);
      byId.set(m.id, m);
      return m;
    }
    const cardsAt = (id) => D.postcards.filter((p) => p.landmark === id);
    const behind = (id) => (DOORS[id] ? { door: DOORS[id].to, cards: DOORS[id].places.reduce((n, l) => n + cardsAt(l.id).length, 0) } : { cards: 0 });
    (M.places || []).forEach((l) => {
      const c = D.countries.find((q) => q.id === l.country), b = inland ? behind(l.id) : { cards: 0 };
      addMarker({ id: l.id, kind: "landmark", at: l.at, sprite: S[l.sprite] ? l.sprite : "church", country: c && c.map, ...b, cards: b.cards + cardsAt(l.id).length });
    });
    D.countries.forEach((c) => {
      if (inland || !c.at || !c.map) return;
      const here = project(c.at);
      const taken = D.landmarks.some((l) => l.country === c.id && Math.hypot(...project(l.at).map((v, i) => v - here[i])) < 20);
      const flag = S["flag:" + c.map + ":0"] ? "flag:" + c.map : "flag:any";
      if (!taken) addMarker({ id: c.id, kind: "flag", at: c.at, sprite: flag + ":0", flag, country: c.map, cards: 0 });
    });
    // our house stands for the whole country; on the map of Hungary it is not to be seen
    if (!inland) addMarker({ id: "home", kind: "home", at: D.home.at, sprite: "home0", country: D.home.country, ...behind("home") });

    /* ---------------------------------------------------------------- the cruise */
    let ship = null;
    if (D.cruise && !inland) {
      const pts = [], stops = [];
      let len = 0;
      D.cruise.stops.forEach((s) => {
        [...(s.via || []), s.ship || s.at].forEach((p) => {
          const [x, y] = project(p);
          if (pts.length) len += Math.hypot(x - pts[pts.length - 1].x, y - pts[pts.length - 1].y);
          pts.push({ x, y, d: len });
        });
        stops.push(len);
      });
      const at = (d) => {
        d = clamp(d, 0, len);
        let i = 1;
        while (i < pts.length - 1 && pts[i].d < d) i++;
        const a = pts[i - 1], b = pts[i], f = (d - a.d) / Math.max(0.001, b.d - a.d);
        return { x: mix(a.x, b.x, f), y: mix(a.y, b.y, f), dx: b.x - a.x, dy: b.y - a.y };
      };
      ship = { id: D.cruise.id, kind: "cruise", country: null, cards: cardsAt(D.cruise.id).length, d: 0, goal: null, wait: 1500, at, stops, len, face: 1, w: S.liner[2], h: S.liner[3], pop: 0, x: 0, y: 0, moving: false };
      Object.assign(ship, at(0));
      byId.set(ship.id, ship);
      markers.push(ship);
    }

    function moveShip(dt) {
      if (!ship) return;
      ship.moving = false;
      if (ship.goal != null) {
        const step = Math.sign(ship.goal - ship.d) * dt * 0.075;
        if (Math.abs(ship.goal - ship.d) <= Math.abs(step) || reduced) ship.d = ship.goal;
        else {
          ship.d += step;
          ship.moving = true;
        }
      } else if (ship.wait > 0) ship.wait -= dt;
      else if (!reduced) {
        const before = ship.d;
        ship.d += dt * 0.009;
        ship.moving = true;
        if (ship.stops.some((s) => s > before && s <= ship.d)) ship.wait = 2600;
        if (ship.d >= ship.len) ship.d = 0;
      }
      const p = ship.at(ship.d);
      ship.x = p.x;
      ship.y = p.y + 5;
      const dir = ship.goal != null && ship.goal < ship.d ? -1 : 1;
      if (Math.abs(p.dx) > 1.5) ship.face = Math.sign(p.dx) * dir;
    }

    /* ---------------------------------------------------------------- small lives */
    const rnd = seeded(20260);
    const clouds = Array.from({ length: M.clouds }, (_, i) => ({ n: "cloud" + (i % 3), x: rnd() * W.w, y: 20 + rnd() * (W.h - 120), v: 1.1 + rnd() * 1.4 }));
    const sails = M.sails.map(([a, b], i) => {
      const [x, y] = project([a, b]);
      return { x, y, n: "sail" + (i % 2), p: rnd() * 9 };
    });
    const rain = M.rain && project(M.rain), wild = M.wild ? M.wild(project) : [];
    wild.forEach((q) => {
      q.pass = true;
      q.now = () => {
        const p = lit >= STEPS && !reduced && awake.has(q.c) && q.go(clock);
        return p ? { n: p[0], x: p[1] + S[p[0]][2] / 2, y: p[2] + S[p[0]][3] - 1, w: S[p[0]][2], h: S[p[0]][3] } : null;
      };
    });
    /* whatever follows a way: d is where its first car is, dir which way it goes */
    const lines = (M.lines || [RAILWAY]).map((q) => {
      const flat = q.way === "rail" ? W.rail : W.lines[q.way], pts = [];
      for (let i = 0, d = 0; i < flat.length; i += 2) {
        const x = flat[i], y = flat[i + 1];
        if (i) d += Math.hypot(x - flat[i - 2], y - flat[i - 1]);
        pts.push({ x, y, d });
      }
      if (pts.length && !q.back) {
        const a = pts[0], b = pts[pts.length - 1];
        pts.push({ x: a.x, y: a.y, d: b.d + Math.hypot(a.x - b.x, a.y - b.y) });
      }
      const tail = (q.cars.length - 1) * q.gap;
      return { ...q, pts, len: pts.length ? pts[pts.length - 1].d : 0, tail, d: Math.max(40, tail), dir: 1, wait: 0, boost: 0, spoke: 0 };
    }).filter((q) => q.pts.length);
    const onWay = (q, d) => {
      d = q.back ? clamp(d, 0, q.len) : wrap(d, q.len);
      let lo = 1, hi = q.pts.length - 1;
      while (lo < hi) {
        const m = (lo + hi) >> 1;
        if (q.pts[m].d < d) lo = m + 1;
        else hi = m;
      }
      const a = q.pts[lo - 1], b = q.pts[lo], f = (d - a.d) / Math.max(0.001, b.d - a.d);
      return { x: mix(a.x, b.x, f), y: mix(a.y, b.y, f), dx: b.x - a.x };
    };
    /* the first car is the engine on the way there, the last one on the way back */
    function carAt(q, k) {
      const p = onWay(q, q.d - q.dir * k * q.gap), right = p.dx * q.dir > 0, f = q.cars[q.dir > 0 ? k : q.cars.length - 1 - k], g = f + (right ? "-right" : "-left");
      const n = look(S[g] ? g : f, seasonAt(p.x, p.y));
      return { n, x: p.x, y: p.y + 1, w: S[n][2], h: S[n][3], dx: p.dx * q.dir };
    }
    const cars = lines.flatMap((q) => q.cars.map((_, k) => ({ line: q, k, burst: q.burst || "none", now: () => (lit >= STEPS ? carAt(q, k) : null) })));
    lines.forEach((q) => (q.now = () => carAt(q, q.spoke)));
    function runLine(q, dt) {
      q.boost = Math.max(0, q.boost - dt / 1500);
      if (q.wait > 0) return void (q.wait -= dt);
      const before = Math.floor(q.d / 13);
      q.d += q.dir * dt * (q.pace + q.boost * 0.02);
      if (!q.back) q.d = wrap(q.d, q.len);
      else if (q.dir > 0 ? q.d >= q.len : q.d <= 0) {
        // the end of the line: the driver walks to the other end
        q.d = q.dir > 0 ? q.len - q.tail : q.tail;
        q.dir = -q.dir;
        q.spoke = q.cars.length - 1 - q.spoke;
        q.wait = 2600;
      }
      if (q.smoke && lit >= STEPS && Math.floor(q.d / 13) !== before) {
        const p = onWay(q, q.d);
        puffs.push({ x: p.x + (p.dx > 0 ? 3 : -3), y: p.y - 9, t: 0 });
      }
    }
    const puffs = []; // smoke and dust
    const rings = []; // where somebody touched the sea
    const birds = { t: 4000, x: 0, y: 0, v: 0, up: 0 };
    const bits = []; // whatever flies up when something is tapped, and the fireworks
    const flakes = Array.from({ length: 640 }, () => ({ x: rnd() * TILE, y: rnd() * TILE, v: 0.7 + rnd() * 0.7, p: rnd() * 6.283, k: rnd() }));
    const snowTop = Array.from({ length: W.w }, (_, x) => (M.snowLine ? project([0, M.snowLine(W.west + x / W.scale)])[1] : W.h + 99));
    const butterflies = M.butterflies.map((p, i) => ({ at: project(p), p: i * 1.7, c: ["#ffffff", "#ffd23a", "#ff9dbf", "#8fd0ff"][i % 4] }));
    /* a shooting star: it crosses the night, and stops for whoever catches it. v: how fast, and which way */
    const star = {
      t: 2500, x: 0, y: 0, v: 0, life: 0, on: false, wishes: 0, burst: "sparks", name: { en: "A shooting star", hu: "Hullócsillag" },
      get say() {
        return WISHES[clamp(star.wishes, 1, WISHES.length) - 1];
      },
      now: () => star.on && { x: star.x, y: star.y + 5, w: 9, h: 9 },
    };
    const air = { x: 0, y: 0 }; // how far the wind has carried things
    let rockets = 600, flurry = 0; // flurry: somebody shakes the map like a snow globe
    let guest = null, parcel = null, nextGuest = 5000; // whoever flies over, and what he lost
    function burst(kind, x, y, n = 16) {
      const c = BURSTS[kind];
      if (reduced || !c) return;
      if (kind === "hearts") n = Math.ceil(n / 4);
      for (let i = 0; i < n; i++) {
        const a = rnd() * 6.283, v = 8 + rnd() * 24;
        bits.push({ x: x + Math.cos(a) * 3, y: y + Math.sin(a) * 3, vx: Math.cos(a) * v * (kind === "hearts" ? 0.5 : 1), vy: kind === "hearts" ? -12 - rnd() * 10 : Math.sin(a) * v - 16, g: kind === "hearts" ? 0 : 46, c: c[i % c.length], t: 0, life: (kind === "hearts" ? 1300 : 620) + rnd() * 620, big: rnd() < 0.4 });
      }
    }
    function rocket(x, y) {
      const c = [["#ff5d50", "#ffd84d"], ["#58c8ff", "#ffffff"], ["#6fe08a", "#fff0b3"], ["#ff9ad0", "#ffffff"], ["#ffd84d", "#ff8a3c"]][Math.floor(rnd() * 5)];
      bits.push({ x, y, vx: (rnd() - 0.5) * 7, vy: -46 - rnd() * 16, g: 24, c: "#fff0b3", t: 0, life: 720, sky: true, blast: c });
    }

    /* ---------------------------------------------------------------- the traveller */
    const me = { at: "home", x: 0, y: 0, trip: null, trail: [], look: "" };
    const body = (f) => ["me:" + me.look + ":" + f, "me:" + seasonAt(me.x, me.y) + ":" + f].find((n) => S[n]) || "traveller" + f;
    const tall = (n) => (S[n] ? S[n][3] - 1 : 18); // some hats reach higher than others
    const standAt = (m) => (m === ship ? { x: ship.x, y: ship.y } : { x: m.x + Math.round(m.kind === "flag" ? -9 : m.w / 2 + 5), y: m.y + 1 });
    if (inland) me.at = ""; // he comes out of the corner with the backpack as soon as there is somewhere to go
    else Object.assign(me, standAt(byId.get("home")));
    function travelTo(id, look) {
      const m = byId.get(id);
      if (!m) return;
      if (me.at === id && !me.trip) {
        me.look = look || "";
        return;
      }
      if (!me.at && !me.trip) Object.assign(me, toArt(vw - 46, vh - 40));
      const to = standAt(m), dist = Math.hypot(to.x - me.x, to.y - me.y);
      if (reduced || dist < 3) {
        Object.assign(me, to, { at: id, trip: null, look: look || "" });
        return;
      }
      const fly = !inland && (dist > 46 || m === ship || me.at === (ship && ship.id)); // Hungary is small enough to run
      me.trip = { x0: me.x, y0: me.y, to, id, look: look || "", t: 0, fly, ms: fly ? clamp(620 + dist * 7, 900, 2700) : inland ? clamp(dist * 14, 260, 2400) : dist * 34, lift: fly ? clamp(dist * 0.2, 8, 46) : 0 };
      me.trail = [];
      if (fly) puffs.push({ x: me.x, y: me.y - 4, t: 0, big: 1 });
    }
    function tripPoint(q, t) {
      const e = q.fly ? ease(t) : t;
      if (q.id === (ship && ship.id)) q.to = standAt(ship);
      return { x: mix(q.x0, q.to.x, e), y: mix(q.y0, q.to.y, e), up: q.lift * 4 * e * (1 - e) };
    }

    /* ---------------------------------------------------------------- size and camera */
    const snap = (z) => clamp(Math.round(z * dpr), Math.ceil(minZoom * dpr - 0.001), Math.floor(maxZoom * dpr)) / dpr;
    function resize() {
      const r = host.getBoundingClientRect();
      if (!r.width || !r.height) return;
      dpr = window.devicePixelRatio || 1;
      vw = r.width;
      vh = r.height;
      minZoom = Math.max(vw / W.w, vh / W.h);
      const low = Math.ceil(minZoom * dpr) / dpr;
      homeZoom = snap(Math.max(2, low, Math.min(vw / M.fit[0], vh / M.fit[1])));
      maxZoom = Math.max(homeZoom + 2, 6);
      const w = Math.ceil(vw / minZoom) + 2, h = Math.ceil(vh / minZoom) + 2;
      if (view.width !== w || view.height !== h) {
        view.width = w;
        view.height = h;
      }
      ctx.imageSmoothingEnabled = false;
      if (!fly && !gesture) cam.z = snap(cam.z);
      keepInside();
      dirty = true;
    }
    let deep = false, squares = 1; // on the way into another map: closer than fingers can get; the size of the squares in which it comes into focus
    const closest = () => (deep ? 99 : maxZoom);
    function keepInside() {
      cam.z = clamp(cam.z, minZoom, closest());
      const hw = vw / 2 / cam.z, hh = vh / 2 / cam.z;
      cam.x = clamp(cam.x, hw, W.w - hw);
      cam.y = clamp(cam.y, hh, W.h - hh);
    }
    /* where the camera has to be so that a point ends up in the middle of the part no panel covers */
    function aim(x, y, z) {
      const mx = (pad.left + (vw - pad.right)) / 2 - vw / 2, my = (pad.top + (vh - pad.bottom)) / 2 - vh / 2;
      const hw = vw / 2 / z, hh = vh / 2 / z;
      return { x: clamp(x - mx / z, hw, W.w - hw), y: clamp(y - my / z, hh, W.h - hh), z };
    }
    let fly = null, follow = null, dirty = true;
    function flyTo(x, y, z, ms, then) {
      const to = aim(x, y, clamp(z || cam.z, minZoom, closest()));
      if (reduced) {
        Object.assign(cam, to);
        dirty = true;
        fly = null;
        if (then) then();
        return;
      }
      const far = Math.hypot(to.x - cam.x, to.y - cam.y) * cam.z;
      const dip = clamp((far / Math.min(vw, vh) - 0.7) * 0.28, 0, 0.42);
      fly = { from: { ...cam }, to, t: 0, ms: ms || clamp(420 + far * 0.75, 420, 1500), dip, then };
      follow = null;
    }
    function moveCamera(dt) {
      if (fly) {
        fly.t = Math.min(1, fly.t + dt / fly.ms);
        const e = ease(fly.t);
        cam.z = Math.exp(mix(Math.log(fly.from.z), Math.log(fly.to.z), e)) * (1 - fly.dip * Math.sin(Math.PI * fly.t));
        const near = deep ? easeOut(e) : e; // first over the place, then down
        cam.x = mix(fly.from.x, fly.to.x, near);
        cam.y = mix(fly.from.y, fly.to.y, near);
        keepInside();
        if (fly.t === 1) {
          const then = fly.then;
          cam.z = fly.to.z;
          fly = null;
          if (then) then();
        }
        dirty = true;
      } else if (follow) {
        const to = aim(follow.x, follow.y - 6, cam.z), k = 1 - Math.pow(0.004, dt / 1000);
        if (Math.hypot(to.x - cam.x, to.y - cam.y) > 0.4) {
          cam.x = mix(cam.x, to.x, k);
          cam.y = mix(cam.y, to.y, k);
          dirty = true;
        }
      } else if (glide && !gesture) {
        cam.x -= glide.x * dt;
        cam.y -= glide.y * dt;
        const k = Math.pow(0.0022, dt / 1000);
        glide.x *= k;
        glide.y *= k;
        if (Math.hypot(glide.x, glide.y) * cam.z < 0.012) glide = null;
        keepInside();
        dirty = true;
      }
    }

    /* ---------------------------------------------------------------- the opening: light spreads from home */
    const [homeX, homeY] = project(M.middle), turnAt = project(M.turns);
    const STEPS = 640;
    function prepareLight() {
      const c = makeCanvas(W.w, W.h), x = c.getContext("2d", { willReadFrequently: true });
      x.drawImage(ids.image, 0, 0);
      const px = x.getImageData(0, 0, W.w, W.h).data;
      ids.data = new Uint8Array(W.w * W.h);
      const on = W.names.map((n) => n && awake.has(n));
      let far = 0;
      const dist = new Float32Array(W.w * W.h);
      for (let i = 0, y = 0; y < W.h; y++)
        for (let q = 0; q < W.w; q++, i++) {
          const k = px[i * 4];
          ids.data[i] = k;
          if (k && on[k]) far = Math.max(far, (dist[i] = Math.hypot(q - homeX, y - homeY)));
        }
      if (!shade) return void [...scenery, ...markers].forEach((q) => (q.wake = 0)); // nothing is hidden, so there is no light to spread
      buckets = Array.from({ length: STEPS + 1 }, () => []);
      for (let i = 0, y = 0; y < W.h; y++)
        for (let q = 0; q < W.w; q++, i++)
          if (on[ids.data[i]]) buckets[clamp(Math.round((dist[i] / far) * (STEPS - 20) + BAYER[(y & 3) * 4 + (q & 3)] * 1.25), 0, STEPS)].push(i);
      far_ = far;
      scenery.forEach((q) => (q.wake = clamp(Math.hypot(q.x - homeX, q.y - homeY) / far, 0, 1)));
      markers.forEach((m) => (m.wake = m === ship ? 0.62 : clamp(Math.hypot(m.x - homeX, m.y - homeY) / far, 0, 1)));
      mask = makeCanvas(W.w, W.h);
      maskData = mask.getContext("2d").createImageData(W.w, W.h);
    }
    let far_ = 400, lit = 0, opening = null, wave = null;
    const tint = makeCanvas(W.w, W.h);
    /* a season's land, with everything still in shadow on top; the sea is never in shadow */
    function paint(x, img, over) {
      x.drawImage(img, 0, 0);
      if (over) x.drawImage(over, 0, 0);
    }
    /* what stays dark once the light has been everywhere */
    function keepVeil() {
      settled = true;
      if (!shade) return;
      const x = (veil = makeCanvas(W.w, W.h)).getContext("2d");
      x.drawImage(shade, 0, 0);
      x.globalCompositeOperation = "destination-out";
      x.drawImage(mask, 0, 0);
      buckets = maskData = mask = null;
    }
    function light(to) {
      to = clamp(Math.floor(to), 0, STEPS);
      if (to <= lit && lit) return;
      if (!shade) return void (lit = to);
      const d = maskData.data;
      for (let b = lit; b <= to; b++) for (const i of buckets[b]) d[i * 4 + 3] = 255;
      lit = to;
      mask.getContext("2d").putImageData(maskData, 0, 0);
      const t = tint.getContext("2d");
      t.globalCompositeOperation = "copy";
      t.drawImage(mask, 0, 0);
      t.globalCompositeOperation = "source-in";
      t.drawImage(day, 0, 0);
      paint(bctx, day, shade);
      bctx.drawImage(tint, 0, 0);
    }
    function drawFront(ix, iy, w, h) {
      // the bright edge of the light, and a ring of foam where it crosses the sea
      const from = lit, to = Math.min(STEPS, lit + 15);
      for (let b = from; b <= to; b++) {
        ctx.fillStyle = b < from + 6 ? "#fff8d6" : b < from + 11 ? "#ffe08a" : "#ffb45c";
        for (const i of buckets[b]) {
          const x = (i % W.w) - ix, y = ((i / W.w) | 0) - iy;
          if (x >= 0 && y >= 0 && x < w && y < h) ctx.fillRect(x, y, 1, 1);
        }
      }
      const r = (lit / (STEPS - 20)) * far_;
      ctx.fillStyle = "#bff0e4";
      for (let k = 0; k < 3; k++) {
        const q = r - k * 5, n = Math.floor(q * (2.6 - k * 0.7));
        for (let i = 0; i < n; i++) {
          const a = (i / n) * Math.PI * 2, x = Math.round(homeX + Math.cos(a) * q), y = Math.round(homeY + Math.sin(a) * q);
          if (x >= 0 && y >= 0 && x < W.w && y < W.h && !ids.data[y * W.w + x]) ctx.fillRect(x - ix, y - iy, 1, 1);
        }
      }
    }
    function wakeMarkers(p, instant) {
      let n = 0;
      const seen = new Set();
      markers.forEach((m) => {
        if (m.wake <= p + 0.001) {
          if (!m.up) {
            m.up = true;
            m.pop = instant ? 1 : 0.001;
          }
          if (m.country && visited.has(m.country)) seen.add(m.country);
        }
      });
      scenery.forEach((q) => (q.woke = q.woke || q.wake <= p + 0.001));
      n = seen.size;
      if (onCount) onCount(n);
    }
    function finishOpening() {
      if (!opening) return;
      const then = opening.then;
      opening = null;
      light(STEPS);
      wakeMarkers(1, reduced);
      keepVeil();
      if (then) then();
    }
    function runOpening(dt) {
      const o = opening;
      o.t += dt;
      if (o.t < o.hold) return;
      const p = clamp((o.t - o.hold) / o.ms, 0, 1), q = p < 0.5 ? 2 * p * p * 0.92 : mix(0.46, 1, (p - 0.5) * 2);
      light(q * STEPS);
      wakeMarkers(q * (STEPS / (STEPS - 20)) - 0.02);
      if (p === 1) finishOpening();
    }

    /* ---------------------------------------------------------------- one season turns into another */
    function endTurn() {
      bctx.drawImage(turn.next, 0, 0);
      season = turn.to;
      turn = null;
    }
    function change(to, x, y) {
      if (opening || !settled || to === (turn ? turn.to : season)) return Promise.resolve(false);
      if (show && (show.skin || show.land)) drop(); // the seasons only know the usual map
      return ground(to).then((img) => {
        if (opening || to === (turn ? turn.to : season)) return false;
        if (turn) endTurn(); // somebody cannot wait
        dirty = true;
        if (reduced || x == null) {
          paint(bctx, img, veil);
          season = to;
          return true;
        }
        const next = makeCanvas(W.w, W.h);
        paint(next.getContext("2d"), img, veil);
        turn = { to, next, x, y, t: 0, r: 0, far: Math.hypot(Math.max(x, W.w - x), Math.max(y, W.h - y)) + 2 };
        return true;
      });
    }
    function runTurn(dt) {
      const q = turn;
      q.t += dt;
      const p = Math.min(1, q.t / 2800);
      q.r = q.far * Math.pow(p, 1.35);
      bctx.save();
      bctx.beginPath();
      bctx.arc(q.x, q.y, q.r, 0, 6.2832);
      bctx.clip();
      bctx.drawImage(q.next, 0, 0);
      bctx.restore();
      if (p === 1) endTurn();
    }
    function drawTurn(ix, iy, w, h) {
      const c = BURSTS[{ winter: "snow", spring: "petals", summer: "sparks", autumn: "leaves" }[turn.to]], n = Math.floor(turn.r * 2.4);
      for (let i = 0; i < n; i++) {
        const a = (i / n) * 6.2832 + rnd() * 0.05, r = turn.r + rnd() * 7 - 5, x = Math.round(turn.x + Math.cos(a) * r - ix), y = Math.round(turn.y + Math.sin(a) * r - iy), big = i % 3 ? 1 : 2;
        if (x > -2 && y > -2 && x < w && y < h) dots(x, y, big, big, c[i % c.length]);
      }
    }

    /* ---------------------------------------------------------------- night
     * First the ground gets dark, then the lamps shine on it, and only then comes whatever stands there, so that no light
     * ever lies over a building. What stands there is drawn from a dark copy of its sheet, and the light that falls on it
     * ("lit:paris" is the light on "paris", see tools/night.py) goes on top. */
    const EARTH = [66, 82, 158], THINGS = [150, 163, 222]; // what the night leaves of red, green and blue: on the ground, and on everything that stands there
    const EVERYWHERE = 1e5;
    let dark = opts.night ? 1 : 0, darkGoal = dark, mode = dark; // mode: what somebody has chosen; dark: with the shade of whatever is happening
    let reach = dark ? EVERYWHERE : 0, spark = null; // the lamps go on one after the other: how far away from the first one they are burning
    let gloom = 0, lamp = 0; // for whatever is being drawn right now: how dark it is there (never on signs and pointers), and how bright its lamp
    const nights = new Map(), shades = new Map(), lights = new Map(); // made once, when somebody needs them
    function byNight(img) {
      if (!nights.has(img)) {
        const c = makeCanvas(img.width, img.height), x = c.getContext("2d");
        x.drawImage(img, 0, 0);
        x.globalCompositeOperation = "multiply";
        x.fillStyle = `rgb(${THINGS})`;
        x.fillRect(0, 0, c.width, c.height);
        x.globalCompositeOperation = "destination-in";
        x.drawImage(img, 0, 0);
        nights.set(img, c);
      }
      return nights.get(img);
    }
    /* the same for a single colour */
    function darker(c) {
      if (c[0] !== "#") return c;
      const k = Math.round(gloom * 8), id = c + k;
      if (!shades.has(id)) shades.set(id, `rgb(${THINGS.map((v, i) => Math.round(parseInt(c.slice(1 + i * 2, 3 + i * 2), 16) * mix(1, v / 255, k / 8)))})`);
      return shades.get(id);
    }
    function lightOn(n) {
      if (!lights.has(n)) lights.set(n, ["lit:" + n, "lit:" + n.split(":").pop()].find((q) => S[q]));
      return lights.get(n);
    }
    for (const n of Object.keys(S)) if (/^(flag:|me:|traveller|lantern)/.test(n)) S["lit:" + n] = S[n]; // they stand right next to their lamp
    const evening = () => clamp(dark * 1.4 - 0.4, 0, 1);
    /* how bright the lamp at a place is: it flickers before it burns */
    function lampAt(x, y) {
      const s = reach >= EVERYWHERE ? 1 : spark ? (reach - Math.hypot(x - spark.x, y - spark.y)) / 30 : 0;
      return evening() * (s <= 0 ? 0 : s < 0.3 ? 0.8 : s < 0.65 ? 0.15 : Math.min(1, s));
    }
    /* a round patch of light, or a flat one: as if it fell on the ground */
    function makeGlow(rx, ry, stops) {
      const c = makeCanvas(rx * 2, ry * 2), x = c.getContext("2d");
      for (let y = 0; y < ry * 2; y++)
        for (let q = 0; q < rx * 2; q++) {
          const f = 1 - Math.hypot((q + 0.5 - rx) / rx, (y + 0.5 - ry) / ry);
          if (f <= 0) continue;
          const v = f * stops.length + (BAYER[(y & 3) * 4 + (q & 3)] + 0.5) / 16 - 0.5;
          const k = clamp(Math.floor(v), -1, stops.length - 1);
          if (k >= 0) {
            x.fillStyle = stops[k];
            x.fillRect(q, y, 1, 1);
          }
        }
      return c;
    }
    const flash = makeGlow(22, 22, ["rgba(255,170,80,.10)", "rgba(255,180,90,.20)", "rgba(255,196,110,.32)", "rgba(255,220,150,.42)"]), pools = new Map();
    function pool(x, y, wide, k) {
      if (k <= 0) return;
      if (!pools.has(wide)) pools.set(wide, makeGlow(wide, Math.min(9, Math.ceil(wide / 2)), ["rgba(120,72,20,.42)", "rgba(170,106,36,.55)", "rgba(210,140,56,.66)"]));
      const c = pools.get(wide);
      ctx.globalAlpha = k;
      ctx.drawImage(c, Math.round(x) - c.width / 2, Math.round(y) - c.height / 2);
    }
    function prepareNight() {
      spark = byId.get(M.feast);
      const x = towns.getContext("2d"), r = seeded(91), taken = [], [most, apart] = M.towns;
      const crowd = [...markers.filter((m) => m !== ship), ...scenery.map((q) => ({ x: q.x, y: q.y, w: S[q.f[0]][2], h: S[q.f[0]][3] }))];
      for (let i = 0; i < 90000 && taken.length < most; i++) {
        const q = Math.floor(r() * W.w), y = Math.floor(r() * W.h), n = W.names[ids.data[y * W.w + q]];
        if (!n || !awake.has(n) || taken.some((t) => Math.hypot(t[0] - q, t[1] - y) < apart)) continue;
        if (crowd.some((m) => Math.abs(q - m.x) < m.w / 2 + 3 && y < m.y + 3 && y > m.y - m.h - 3)) continue; // no lights where they would only be in the way
        taken.push([q, y]);
        const size = r();
        x.fillStyle = "#7a5a48";
        if (size < 0.45) x.fillRect(q - 1, y, 3, 1), x.fillRect(q, y - 1, 1, 3);
        x.fillStyle = size < 0.45 ? "#ffe9ae" : size < 0.8 ? "#f0b65e" : "#b98748";
        x.fillRect(q, y, 1, 1);
      }
    }
    /* the sky lies in the sea, and over the land that is still asleep. It is far away: it moves only half as fast as the map */
    const heavens = ((r) => Array.from({ length: 120 }, () => ({ x: r() * TILE, y: r() * TILE, v: 0.6 + r(), p: r() * 6.283, k: r() })))(seeded(4242));
    function drawStars(ix, iy, w, h, t) {
      const ice = M.ice && season === "winter", cx = vw / 2 / cam.z - cam.x / 2, cy = vh / 2 / cam.z - cam.y / 2;
      for (const f of heavens) {
        const shine = Math.sin(t * 0.0017 * f.v + f.p), big = f.k > 0.9;
        for (let x = Math.round(wrap(f.x + cx, TILE)); x < w; x += TILE)
          for (let y = Math.round(wrap(f.y + cy, TILE)); y < h; y += TILE) {
            const a = x + ix, b = y + iy, n = a < 0 || b < 0 || a >= W.w || b >= W.h ? 0 : ids.data[b * W.w + a];
            if (n ? awake.has(W.names[n]) : ice) continue;
            if (big && shine > 0.2) (dots(x - 1, y, 3, 1, shine > 0.8 ? "#a9bdf5" : "#5f78c8"), dots(x, y - 1, 1, 3, shine > 0.8 ? "#a9bdf5" : "#5f78c8"));
            dots(x, y, 1, 1, big || shine > 0.6 ? "#ffffff" : shine > -0.5 ? "#a9bdf5" : "#5f78c8");
          }
      }
    }
    function drawNight(ix, iy, w, h, t, solid) {
      const dusk = Math.sin(Math.PI * dark), k = evening(), [r, g, b] = EARTH.map((v) => mix(255, v, dark));
      ctx.globalCompositeOperation = "multiply";
      ctx.fillStyle = `rgb(${[r + dusk * 40, g + dusk * 4, b - dusk * 24].map(Math.round)})`;
      ctx.fillRect(0, 0, w, h);
      ctx.globalCompositeOperation = "source-over";
      if (!k) return;
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, w, h); // light adds up, and outside of the view nobody wipes it away
      ctx.clip();
      ctx.save();
      ctx.globalAlpha = k;
      drawStars(ix, iy, w, h, reduced ? 0 : t);
      if (reach < EVERYWHERE) {
        ctx.beginPath();
        ctx.arc(spark ? spark.x - ix : 0, spark ? spark.y - iy : 0, reach, 0, 6.284);
        ctx.clip();
      }
      if (!alone() && !(show && show.hush)) ctx.drawImage(towns, ix, iy, w, h, 0, 0, w, h);
      ctx.restore();
      ctx.globalCompositeOperation = "lighter";
      if (M.aurora && iy < 150 && !reduced && season !== "summer") {
        // northern lights; in summer the nights up there are too bright for them
        ctx.globalAlpha = k;
        for (let x = -(ix % 3); x < w; x += 3) {
          const q = x + ix, s = Math.sin(q * 0.045 + t * 0.00032) + Math.sin(q * 0.021 - t * 0.0002);
          const y = Math.round(70 + s * 15 - iy), k = 0.55 + 0.45 * Math.sin(q * 0.09 + t * 0.0011), l = Math.round(18 + 14 * k);
          dots(x, y, 3, 5, `rgba(60,220,150,${(0.24 * k).toFixed(3)})`);
          dots(x, y - Math.round(l * 0.5), 3, Math.round(l * 0.5), `rgba(60,200,170,${(0.15 * k).toFixed(3)})`);
          dots(x, y - l, 3, Math.round(l * 0.5), `rgba(140,90,220,${(0.12 * k).toFixed(3)})`);
        }
      }
      for (const m of markers) if (m.up && m.kind !== "flag" && !away(m)) pool(m.x + bent(m.x, m.y, m)[0] - ix, m.y + (show && show.floats ? 0 : bent(m.x, m.y, m)[1]) - iy, Math.round(m.w * 0.78), solid * m.pop * lampAt(m.x, m.y));
      for (const q of scenery) {
        const s = q.glow && here(q), p = s && pose(q, s, t); // the light goes where they go
        if (p) pool(p.x - ix, p.y - iy, 17, solid * lampAt(p.x, p.y));
      }
      if (onFoot() && !away("me")) pool(me.x + bent(me.x, me.y, "me")[0] + 3 - ix, me.y - iy, 15, solid * k);
      ctx.globalAlpha = k;
      if (season === "summer" && !turn && !reduced)
        for (const f of flakes.slice(0, 45)) {
          // fireflies: they stay over the land that is awake
          const on = Math.sin(t * 0.0016 * f.v + f.p * 7);
          if (on < 0.25) continue;
          for (let x = wrap(f.x + Math.sin(t * 0.0005 + f.p) * 9 - ix, TILE); x < w; x += TILE)
            for (let y = wrap(f.y + Math.cos(t * 0.0004 + f.p) * 7 - iy, TILE); y < h; y += TILE) {
              const n = ids.data[clamp(Math.round(y + iy), 0, W.h - 1) * W.w + clamp(Math.round(x + ix), 0, W.w - 1)];
              if (n && awake.has(W.names[n])) dots(x, y, 1, 1, on > 0.7 ? "#f4ff9a" : "#8fae3c");
            }
        }
      ctx.restore();
    }

    /* ---------------------------------------------------------------- drawing */
    /* cut: how many columns on the left are hidden; h: how many rows there are to see */
    function spr(n, x, y, cut = 0, h = 0) {
      const s = S[n];
      if (!s || cut >= s[2]) return;
      const a = ctx.globalAlpha, worn = (k) => (dressed && show.skin.sheet && show.skin.sheet(k)) || sheets[k], from = worn(s[4] || 0);
      const lay = (from, q, k) => {
        ctx.globalAlpha = a * k;
        if (flipped) (ctx.save(), ctx.translate(0, 2 * Math.round(y) + (h || q[3])), ctx.scale(1, -1));
        ctx.drawImage(from, q[0] + cut, q[1], q[2] - cut, h || q[3], Math.round(x) + cut, Math.round(y), q[2] - cut, h || q[3]);
        if (flipped) ctx.restore();
      };
      if (gloom < 1) lay(from, s, 1);
      if (gloom > 0) lay(byNight(from), s, gloom);
      const l = gloom > 0 && lamp > 0 && S[lightOn(n)];
      if (l) lay(worn(l[4] || 0), l, lamp);
      ctx.globalAlpha = a;
    }
    function dots(x, y, w, h, c) {
      const k = dressed && show.skin.dot ? show.skin.dot(c) : c;
      ctx.fillStyle = gloom > 0 ? darker(k) : k;
      ctx.fillRect(Math.round(x), Math.round(y), w, h);
    }
    let selected = null, hovered = null, unread = null, clock = 0;

    /* ---------------------------------------------------------------- what only happens now and then
     * js/events.js says when, js/happenings.js says what. A happening is an object with whatever it needs of the following:
     *   step(dt)            moves everything on; false: it is over            end()   tidies up then
     *   land(ctx, base)     draws the ground itself                           ground()   on the ground, before anything stands there
     *   things(), above()   who takes part, on the ground or over everything: { n, x, y, up, front, tap }
     *   over(ctx, w, h)     at the very end, over the whole picture
     *   tap(p), wipe(a, b)  a tap, a finger that moves; true: it was meant for us
     *   bend(x, y, who)     moves whatever stands there: [to the right, down, turned by]
     *   skin                other clothes for the map: { ground, sheet(k), dot(colour), x, y, r }, all around x, y as far as r, or wherever has(x, y) says so
     *   hides(who)          who is away for a while: a marker, a piece of scenery, "me"; alone: nobody else moves
     *   upside(m)           who stands on his head; shade: how dark it gets by day (0 to 1); blackout: no lamps; hush: no lights of little towns
     *   needs, turn(night)  true: only at night, false: only by day; somebody has switched to day or night
     *   whoever takes part has a glow: 0 as dark as the night, 1 shines by himself */
    let show = null, flipped = false, dressed = false, quake = 0, ox = 0, oy = 0;
    const within = (x, y) => !!(show && show.skin && (show.skin.has ? show.skin.has(x, y) : Math.hypot(x - show.skin.x, y - show.skin.y) < show.skin.r));
    const bent = (x, y, who) => (show && show.bend && show.bend(x, y, who)) || [0, 0, 0];
    const away = (q) => !!(show && show.hides && show.hides(q));
    const alone = () => !!(show && show.alone);
    /* turn: turned by so much; flip: looks the other way; rows: only so much of him has come out of the ground; draw(): he does it himself */
    const nightAt = (x, y) => (show && show.skin && show.skin.own && within(x, y) ? 0 : dark);
    function part(q) {
      const was = [gloom, lamp];
      gloom = nightAt(q.x, q.y) * (1 - (q.glow == null ? 0.35 : q.glow));
      lamp = 0;
      drawPart(q);
      [gloom, lamp] = was;
    }
    function drawPart(q) {
      if (q.draw) return void q.draw();
      const s = S[q.n];
      if (!s) return;
      const x = q.x - ox, y = q.y - oy;
      if (q.up > 2) dots(x - s[2] * 0.3, y - 1, Math.round(s[2] * 0.6), 2, "rgba(18,28,62,.3)"); // the shadow of whoever flies
      ctx.globalAlpha = q.alpha == null ? 1 : q.alpha;
      const rows = q.rows == null ? s[3] : clamp(Math.round(q.rows), 0, s[3]);
      if (!rows) return void (ctx.globalAlpha = 1);
      if (q.turn || q.flip) {
        ctx.save();
        ctx.translate(Math.round(x), Math.round(y - (q.up || 0) - s[3] / 2));
        if (q.flip) ctx.scale(-1, 1);
        if (q.turn) ctx.rotate(q.turn);
        spr(q.n, -s[2] / 2, s[3] / 2 - rows, 0, rows);
        ctx.restore();
      } else spr(q.n, x - s[2] / 2, y - (q.up || 0) - rows + 1, 0, rows);
      ctx.globalAlpha = 1;
    }
    const cast = () => (show ? [...(show.above ? show.above() : []).reverse(), ...(show.things ? show.things() : [])] : []);
    function castAt(px, py) {
      const p = toArt(px, py);
      let best = null, score = 1e9;
      for (const q of cast()) {
        const s = q.tap && S[q.n];
        if (!s) continue;
        const dx = Math.abs(p.x - q.x) / Math.max((q.reach || 22) / cam.z, s[2] / 2 + 1), dy = Math.abs(p.y - q.y + (q.up || 0) + s[3] / 2) / Math.max((q.reach || 22) / cam.z, s[3] / 2 + 1), d = Math.max(dx, dy);
        if (d <= 1 && d < score) [best, score] = [q, d];
      }
      return best;
    }
    function drop() {
      const was = show;
      show = null;
      quake = 0;
      dirty = true;
      if (!was) return;
      if (was.end) was.end();
      if (was.done) was.done();
    }
    /* what a happening may use. Everything counts in pixels of the map */
    const kit = {
      W, S, markers, byId, me, scenery, lines, onWay, clouds, awake, project, base, burst, drop, rnd, reduced: () => reduced,
      ship: () => ship,
      ids: () => ids.data,
      sheet: (k) => sheets[k],
      now: () => clock,
      dark: () => dark,
      lit: (k, f) => ((gloom = dark * (1 - k)), f(), (gloom = 0)),
      season: () => season,
      isNight: () => darkGoal > 0,
      size: (n) => [S[n][2], S[n][3]],
      picture: (n, k) => api.sprite(n, k),
      put: part,
      spark: (x, y, vx, vy, c, life = 500, g = 0) => !reduced && bits.length < 900 && bits.push({ x, y, vx, vy, g, c, t: 0, life, big: true }),
      rocket: (x, y) => !reduced && bits.length < 620 && rocket(x, y),
      ctx,
      corner: () => [ox, oy], // what lies in the upper left corner of the picture
      dots: (x, y, w, h, c) => dots(x - ox, y - oy, w, h, c),
      puff: (x, y, big) => puffs.push({ x, y, t: 0, big }),
      ring: (x, y) => rings.push({ x, y, t: 0 }, { x, y, t: -220 }),
      shake: (ms) => (quake = reduced ? 0 : Math.max(quake, ms)),
      gust: (ms) => (flurry = reduced ? 0 : ms),
      /* the piece of the map on the screen, and the part of it that no panel covers */
      view: () => ({ x: left, y: top, w: vw / cam.z, h: vh / cam.z, z: cam.z, x0: left + (pad.left + 8) / cam.z, y0: top + Math.max(pad.top, 96) / cam.z, x1: left + (vw - pad.right - 8) / cam.z, y1: top + (vh - pad.bottom - 8) / cam.z }),
      look: (x, y, ms, z) => !gesture && flyTo(x, y, z || cam.z, ms),
      wide: () => Math.min(cam.z, homeZoom), // how close the view may be for something large
      follow(x, y, dt) {
        const to = aim(x, y, cam.z), k = 1 - Math.pow(0.02, dt / 1000);
        if (gesture) return;
        fly = glide = null;
        cam.x = mix(cam.x, to.x, k);
        cam.y = mix(cam.y, to.y, k);
        dirty = true;
      },
      pixels: () => bctx.getImageData(0, 0, W.w, W.h).data, // the ground as it is now
      free: (x, y, w, h, but) => ![...markers, ...scenery.filter(here).map((q) => ({ x: q.x, y: q.y, w: S[q.f[0]][2], h: S[q.f[0]][3], up: true })), { x: me.x, y: me.y, w: 12, h: 20, up: true }].some((m) => m !== but && m.up && Math.abs(m.x - x) < (m.w + w) / 2 + 2 && y - h < m.y + 2 && y > m.y - m.h - 2),
    };

    function drawMarker(m, ix, iy, t) {
      const x = m.x - ix, y = m.y - iy;
      if (!m.up) return;
      if (m.pop < 1) m.pop = Math.min(1, m.pop + frameMs / 420);
      const p = m.pop, bounce = p < 1 ? Math.round(-14 * Math.pow(1 - p, 2) * Math.abs(Math.cos(p * 7))) : 0;
      if (m === ship) {
        const bob = Math.sin(t * 0.002) > 0.4 && !reduced ? 1 : 0, l = Math.round(x - m.w / 2);
        if (m.moving) {
          const back = m.face > 0 ? l - 1 : l + m.w;
          for (let i = 0; i < 5; i++) dots(back - m.face * (i * 4 + (t * 0.012) % 4), y - 2 + (i % 2), 2, 1, i < 3 ? "#e6fbf6" : "#8adccb");
        }
        dots(l + 2, y - 1, m.w - 4, 1, "#bff0e4");
        spr(m.face > 0 ? "liner" : "liner-left", l, y - m.h + bob);
      } else if (m.kind === "flag") {
        const wave = Math.floor(t / 420 + m.x) % 2 && !reduced ? ":1" : ":0", h = Math.max(2, Math.round(m.h * easeOut(p)));
        spr(m.flag + wave, x - 3, y - h + 1, 0, h);
      } else {
        const n = m.kind === "home" ? "home" + (Math.floor(t / 600) % 2) : m.sprite;
        spr(look(n, seasonAt(m.x, m.y)), x - m.w / 2, y - m.h + 1 + bounce);
      }
      if (m.pop < 1 && m.pop > 0.35 && m.kind !== "flag" && m !== ship) {
        const n = "puff" + Math.min(2, Math.floor((m.pop - 0.35) * 5));
        spr(n, x - m.w / 2 - 6, y - 7);
        spr(n, x + m.w / 2 - 3, y - 7);
      }
    }
    function drawBadge(m, ix, iy, t) {
      const house = m.kind === "home"; // the smoke over it does not count
      if ((!m.cards && !m.door) || m.pop < 1 || selected === m) return;
      const fresh = unread && unread.has(m.id), hop = fresh && !reduced ? [0, 1, 2, 1, 0, 0, 0, 0][Math.floor(t / 130 + m.x) % 8] : 0;
      const [, , w, h] = S.badge, x = Math.round(m.x - ix - (house && m.cards ? w + 2 : w / 2)), y = Math.round(m.y - iy - m.h - 9 - hop + (m === ship ? 0 : house ? 7 : 1));
      if (m.door) spr("glass", house ? m.x - ix - (m.cards ? 0 : 6) : m.x - ix + m.w / 2 - 15, house ? y - 3 : y); // a whole map behind it
      for (let i = Math.min(3, m.cards) - 1; i >= 0; i--) spr("badge", x + i * 2, y + 8 - h - i * 2);
    }
    function drawCursor(m, ix, iy, t) {
      const k = reduced ? 0 : Math.floor(t / 380) % 2, x0 = Math.round(m.x - ix - (m.kind === "flag" ? 5 : m.w / 2 + 3)) - k, y0 = Math.round(m.y - iy - m.h - 2) - k;
      const w = (m.kind === "flag" ? 20 : m.w + 5) + 2 * k, h = m.h + 5 + 2 * k;
      for (const [cx, cy, sx, sy] of [[x0, y0, 1, 1], [x0 + w, y0, -1, 1], [x0, y0 + h, 1, -1], [x0 + w, y0 + h, -1, -1]]) {
        for (const [o, c] of [[1, INK], [0, CREAM]]) {
          dots(cx - (sx < 0 ? 4 : 0), cy + o, 5, 1, c);
          dots(cx, cy - (sy < 0 ? 4 : 0) + o, 1, 5, c);
        }
      }
      const hop = reduced ? 0 : [0, 1, 2, 3, 2, 1][Math.floor(t / 110) % 6];
      spr("pin", m.x - ix - 5 + (m.kind === "flag" ? 5 : 0), m.y - iy - m.h - 11 - hop);
    }
    function drawRoute(ix, iy, t) {
      if (!ship || !ship.up) return;
      const on = selected === ship, run = reduced ? 0 : (t * 0.006) % 6;
      for (let d = on ? run : 0; d < ship.len; d += 6) {
        const p = ship.at(d);
        if (on) dots(p.x - ix, p.y - iy + 1, 2, 2, "rgba(18,28,62,.35)");
        dots(p.x - ix, p.y - iy, on ? 2 : 1, on ? 2 : 1, on ? "#fff3d6" : "rgba(255,243,214,.62)");
      }
      if (on)
        D.cruise.stops.forEach((s, i) => {
          if (s.sea || i === D.cruise.stops.length - 1) return;
          const p = project(s.at);
          spr("port", p[0] - ix - 3, p[1] - iy - 3);
        });
    }

    /* which drawing, and how far from its place */
    function pose(q, s, t) {
      const time = reduced ? 0 : t, since = q.hit == null ? 1e9 : clock - q.hit;
      const go = q.go && (!reduced || q.still) ? MOVES[q.go](q.still && reduced ? q.still : time, q) : [0, 0];
      if (!go) return null;
      let n = q.f.length > 1 && !reduced ? q.f[Math.floor((t + q.x * 31) / (q.whirl && since < 2600 ? q.ms / 4 : q.ms)) % q.f.length] : q.f[Math.min(q.f.length - 1, q.f.length > 10 ? 6 : 0)];
      if (go[2]) n = go[2];
      if (q.night && dark > 0.5) n = q.night;
      if (q.up && since < 2600) n = q.up;
      const bob = q.bob && !reduced && Math.sin(t * 0.0021) > 0.3 ? 1 : 0, hop = since < 460 && !reduced ? Math.round(Math.sin((since / 460) * Math.PI) * 5) : 0;
      n = look(n, s);
      return { n, x: q.x + go[0], y: q.y + go[1] + bob - hop, w: S[n][2], h: S[n][3] };
    }
    /* he stands or walks there himself: he is not in the plane, not on the ship, and the first light has come */
    const onFoot = () => (me.trip ? !me.trip.fly : me.at && !(ship && me.at === ship.id) && !(opening && opening.t < 200));
    function drawMe(ix, iy, t) {
      const goes = me.trip || me.walk, f = body(goes ? 1 + (Math.floor(t / 130) % 2) : 0), x = me.x - ix, y = me.y - iy - (goes || reduced ? 0 : Math.floor(t / 520) % 2);
      if (!me.trip) dots(x - 4, me.y - iy, 8, 1, "rgba(18,28,62,.3)");
      lamp = evening();
      spr(f, x - 6, y - tall(f));
      if (dark > 0.5) spr("lantern", x + 4, y - 8);
    }
    function drawScenery(q, p, ix, iy, t) {
      if (q.go === "fly") {
        // the string down to whoever holds it, and the tail
        for (let i = 0; i < 20; i++) dots(mix(q.x - 9, p.x, i / 20) - ix, mix(q.y, p.y - p.h / 2, i / 20) + Math.sin((i / 20) * Math.PI) * 3 - iy, 1, 1, "#fff6df");
        for (let i = 1; i < 6; i++) dots(p.x + Math.sin(t * 0.004 + i) * 1.6 + i * 0.5 - ix, p.y + i * 2 - iy, i % 2 ? 2 : 1, 1, i % 2 ? "#ffd25a" : "#fff6df");
      }
      if (q.go === "leap") dots(q.x - 8 - ix, q.y + 3 - iy, 16, 1, "#bff0e4");
      spr(p.n, p.x - ix - p.w / 2, p.y - iy - p.h + 1, hiddenOf(q, p));
    }
    function drawStar(ix, iy, t) {
      if (!star.on) return;
      const x = star.x - ix, y = star.y - iy;
      if (!star.v) {
        const k = star.life < 300 ? 0 : 1 + (Math.floor(t / 140) % 2); // somebody has caught it: it stays and glitters
        dots(x - 2 - k, y, 5 + 2 * k, 1, "#ffd98a");
        dots(x, y - 2 - k, 1, 5 + 2 * k, "#ffd98a");
        dots(x - 1, y - 1, 3, 3, "#fff6d8");
        return;
      }
      const way = Math.sign(star.v), tail = Math.round(Math.min(26, (STAR - star.life) * 0.1, star.life * 0.1));
      for (let i = tail; i >= 0; i--) dots(x - way * i, y - i * 0.5, i < 4 ? 2 : 1, i < 4 ? 2 : 1, i < 4 ? "#ffffff" : i < 9 ? "#fff0b3" : i < 15 ? "#cfe0ff" : i < 21 ? "#8fa6ea" : "#5f78c8");
    }
    const hiddenOf = (q, p) => (q.hide == null ? 0 : Math.max(0, q.hide - Math.round(p.x - p.w / 2)));
    /* a cloud with a shower under it, or with snow */
    function drawShower(x, y, s, t) {
      for (let i = 0; i < 13; i++)
        if (s === "winter") dots(x + ((i * 7 + Math.sin(t * 0.001 + i) * 2) % 24), y + 11 + ((t * 0.008 + i * 5) % 19), 1, 1, i % 3 ? "#ffffff" : "#7f9cc8");
        else dots(x + ((i * 7) % 24), y + 11 + ((t * 0.03 + i * 5) % 19), 1, 2, i % 3 ? "#9fd3ee" : "#e6f6ff");
      spr("raincloud", x - 3, y - 2);
    }
    /* snow, petals, leaves: they belong to the place, not to the screen */
    function drawSky(s, ix, iy, w, h, t) {
      const q = SKY[s];
      const north = q.lat && !W.flat ? project([0, q.lat[0]])[1] : -99, south = W.flat ? W.h + 99 : q.lat && project([0, q.lat[1]])[1];
      const n = Math.round(q.n + Math.min(1, flurry / 1200) * (s === "winter" ? 480 : 170));
      for (let i = 0; i < n; i++) {
        const f = flakes[i], sway = Math.sin(t * 0.0012 * f.v + f.p), X = f.x + air.x * q.wind * f.v + sway * q.sway, Y = f.y + air.y * q.fall * f.v;
        for (let x = Math.round(wrap(X - ix, TILE)); x < w; x += TILE)
          for (let y = Math.round(wrap(Y - iy, TILE)); y < h; y += TILE) {
            const mx = x + ix, my = y + iy, edge = f.k * 22;
            if (q.lat ? my < north + edge || my > south - edge : my > snowTop[clamp(mx, 0, W.w - 1)] + 6 - edge) continue;
            if (turn && seasonAt(mx, my) !== s) continue;
            if (!q.c) {
              if (f.k > 0.82) {
                dots(x + 1, y + 1, 3, 3, "rgba(52,82,142,.55)");
                dots(x, y + 1, 3, 1, "#ffffff");
                dots(x + 1, y, 1, 3, "#ffffff");
              } else {
                const big = f.k > 0.3 ? 2 : 1;
                dots(x + 1, y + 1, big, big, "rgba(52,82,142,.6)");
                dots(x, y, big, big, "#ffffff");
              }
            } else {
              const flat = Math.sin(t * 0.004 * f.v + f.p) > 0;
              dots(x, y, flat ? 2 : 1, flat ? 1 : 2, q.c[i % q.c.length]);
            }
          }
      }
    }
    /* around the castle, on the days around Halloween */
    const roost = project(M.roost || [23.2, 47.2]);
    function drawBats(ix, iy, t) {
      if (!T.days.halloween || season !== "autumn" || turn || reduced || lit < STEPS) return;
      for (let i = 0; i < 5; i++) spr((dark > 0.5 ? "nightbat" : "bat") + (Math.floor(t / 140 + i) % 2), roost[0] + Math.cos(t * 0.0011 + i * 1.3) * (15 + i * 4) - ix - 5, roost[1] + Math.sin(t * 0.0014 + i * 1.3) * (7 + i) - iy);
    }
    function drawBits(sky, ix, iy) {
      for (let i = bits.length - 1; i >= 0; i--) {
        const b = bits[i];
        if (!!b.sky !== sky) continue;
        const d = frameMs / 1000;
        b.t += frameMs;
        b.vy += b.g * d;
        b.x += b.vx * d;
        b.y += b.vy * d;
        if (b.t > b.life) {
          bits.splice(i, 1);
          if (b.blast) {
            const n = 40 + Math.floor(rnd() * 16), v = 30 + rnd() * 18;
            bits.push({ x: b.x, y: b.y, vx: 0, vy: 0, g: 0, c: "flash", t: 0, life: 260, sky: true });
            for (let k = 0; k < n; k++) {
              const a = (k / n) * 6.283, r = v * [1, 0.62, 0.82, 0.3][k % 4];
              bits.push({ x: b.x, y: b.y, vx: Math.cos(a) * r, vy: Math.sin(a) * r, g: 15, c: b.blast[k % 2], t: 0, life: 900 + rnd() * 700, sky: true, big: k % 4 === 0 });
            }
          }
          continue;
        }
        const left = 1 - b.t / b.life;
        if (b.c === "flash") {
          ctx.globalCompositeOperation = "lighter";
          ctx.globalAlpha = left;
          ctx.drawImage(flash, b.x - ix - 22, b.y - iy - 22);
          ctx.globalAlpha = 1;
          ctx.globalCompositeOperation = "source-over";
        } else if (b.c === "heart") spr("heart", b.x - ix - 3, b.y - iy - 3);
        else if (left > 0.25 || i % 2) {
          if (sky && b.t > 90) for (const k of [0.05, 0.1]) dots(b.x - b.vx * k - ix, b.y - b.vy * k - iy, 1, 1, b.c); // rockets and sparks draw a line
          dots(b.x - ix, b.y - iy, b.big || sky ? 2 : 1, b.big || sky ? 2 : 1, left > 0.75 && sky ? "#ffffff" : b.c);
        }
      }
    }

    /* where something is right now, or nothing if it is not there */
    const place = (q) => (q.now ? q.now() : ((s) => s && pose(q, s, clock))(here(q)));

    /* ---------------------------------------------------------------- guests in the sky */
    const pickOne = (list) => list[Math.floor(rnd() * list.length)];
    function invite() {
      const all = M.guests[season].filter((g) => !T.days[g.not] && (g.dark == null || g.dark === dark > 0.5)), g = pickOne(all);
      if (!g) return;
      const aw = vw / cam.z, ah = vh / cam.z;
      const q = { ...g, s: season };
      const n = () => q.f[reduced ? 0 : Math.floor(clock / q.ms) % q.f.length] + (q.lang ? (document.documentElement.lang === "hu" ? ":hu" : ":en") : ""), w = S[n()][2];
      Object.assign(q, { x: q.v > 0 ? left - w / 2 - 6 : left + aw + w / 2 + 6, y: top + (0.37 + rnd() * 0.12) * ah });
      q.now = () => {
        const s = S[n()], since = q.hit == null ? 1e9 : clock - q.hit, hop = since < 900 ? Math.sin((since / 900) * Math.PI) * 12 : 0;
        return { n: n(), x: q.x, y: q.y + Math.sin(clock * 0.0019) * 3 - hop, w: s[2], h: s[3] };
      };
      guest = q;
    }
    function lose(q, from) {
      const d = q.drop, t0 = clock;
      let x, ground, tries = 0; // it comes down where nothing is in the way
      do {
        x = clamp(from.x + (q.v < 0 ? 14 : 6) + (rnd() - 0.5) * tries * 4, left + 14, left + vw / cam.z - 14);
        ground = from.y + 40 + rnd() * 26;
      } while (++tries < 24 && markers.some((m) => m.up && Math.abs(x - m.x) < m.w / 2 + 9 && ground > m.y - m.h - 8 && ground < m.y + 12));
      q.empty = true;
      parcel = { burst: d.burst, say: d.say, t: 0 };
      parcel.now = () => {
        const fall = Math.min(1, (clock - t0) / 2600), s = S[d.f];
        return { n: d.f, x: x + (fall < 1 ? Math.sin(clock * 0.003) * 3 * (1 - fall) : 0), y: mix(from.y, ground, fall), w: s[2], h: s[3], falling: fall < 1 };
      };
    }
    function runGuests(dt) {
      if (parcel && (parcel.t += dt) > 22000) parcel = null;
      if (guest) {
        guest.x += dt * 0.001 * guest.v;
        const w = S[guest.now().n][2] / 2 + 8, gone = guest.v > 0 ? guest.x - w > left + vw / cam.z : guest.x + w < left;
        const lost = seasonAt(guest.x, guest.y) !== guest.s; // the season he belongs to is over
        if (lost) puffs.push({ x: guest.x, y: guest.y - 6, t: 0, big: 1 });
        if (gone || lost) {
          nextGuest = lost ? 3200 : guest.often && T.days[guest.often] ? 5000 + rnd() * 7000 : 15000 + rnd() * 15000;
          guest = null;
        }
      } else if (!turn && lit >= STEPS && (nextGuest -= dt) < 0) {
        nextGuest = 9000;
        invite();
      }
    }
    function drawGuests(ix, iy, t) {
      if (parcel) {
        const p = parcel.now();
        if (parcel.t < 19000 || Math.floor(t / 180) % 2) {
          if (p.falling) spr("chute", p.x - ix - 5.5, p.y - iy - p.h - 8);
          else dots(p.x - ix - p.w / 2 + 1, p.y - iy, p.w - 2, 1, "rgba(18,28,62,.3)");
          spr(p.n, p.x - ix - p.w / 2, p.y - iy - p.h + 1);
        }
      }
      if (!guest) return;
      const p = guest.now(), x = p.x - ix, y = p.y - iy;
      ctx.fillStyle = "rgba(18,28,62,.2)"; // his shadow on the ground
      ctx.fillRect(Math.round(x - p.w * 0.34), Math.round(y + 34), Math.round(p.w * 0.68), 3);
      ctx.fillRect(Math.round(x - p.w * 0.25), Math.round(y + 33), Math.round(p.w * 0.5), 5);
      if (guest.beam)
        for (let i = 0; i < 30; i++) dots(x - 3 - i * 0.28, y + i, 7 + Math.round(i * 0.56), 1, `rgba(214,255,190,${(0.34 * (1 - i / 34)).toFixed(3)})`);
      spr(p.n, x - p.w / 2, y - p.h + 1);
    }

    const lens = makeCanvas(1, 1);
    function coarse(w, h) {
      const n = squares, a = (lens.width = Math.ceil(w / n)), b = (lens.height = Math.ceil(h / n));
      lens.getContext("2d").drawImage(view, 0, 0, a * n, b * n, 0, 0, a, b);
      ctx.drawImage(lens, 0, 0, a, b, 0, 0, a * n, b * n);
    }

    let frameMs = 33;
    function draw(t) {
      const z = cam.z;
      left = cam.x - vw / 2 / z;
      top = cam.y - vh / 2 / z;
      const ix = Math.floor(left), iy = Math.floor(top);
      const w = Math.min(view.width, Math.ceil(vw / z) + 2), h = Math.min(view.height, Math.ceil(vh / z) + 2);
      const seen = (x, y, m) => x > ix - m && x < ix + w + m && y > iy - m && y < iy + h + m;

      [ox, oy] = [ix, iy];
      gloom = lamp = 0;
      dressed = flipped = false;
      ctx.fillStyle = T.sea[season];
      ctx.fillRect(0, 0, w, h);
      if (show && show.land) show.land(ctx, base, w, h);
      else ctx.drawImage(base, ix, iy, w, h, 0, 0, w, h);
      const skin = show && show.skin;
      if (skin && skin.ground && skin.r > 0) {
        ctx.save();
        if (skin.r < 1200) (ctx.beginPath(), ctx.arc(skin.x - ix, skin.y - iy, skin.r, 0, 6.284), ctx.clip());
        ctx.drawImage(skin.ground, ix, iy, w, h, 0, 0, w, h);
        ctx.restore();
        dressed = skin.r > 260;
      }

      // glints on the water
      for (let i = 0; i < (M.ice && season === "winter" ? 0 : W.glints.length); i += 2) {
        const x = W.glints[i] - ix, y = W.glints[i + 1] - iy;
        if (x < -4 || y < -2 || x > w || y > h) continue;
        const phase = (i * 397 + (reduced ? 0 : Math.floor(t / 480))) % 9;
        if (phase > 3) continue;
        dots(x, y + 1, 1, 1, "#5fb4c6");
        dots(x + 1, y, 2, 1, "#5fb4c6");
        dots(x + 3, y + 1, 1, 1, "#5fb4c6");
      }
      for (let i = rings.length - 1; i >= 0; i--) {
        const r = rings[i];
        r.t += frameMs;
        const q = r.t / 700;
        if (q >= 1) {
          rings.splice(i, 1);
          continue;
        }
        const s = 1 + q * 9, n = Math.floor(s * 5);
        ctx.fillStyle = q < 0.6 ? "#e6fbf6" : "#8adccb";
        for (let k = 0; k < n; k++) ctx.fillRect(Math.round(r.x - ix + Math.cos((k / n) * 6.283) * s), Math.round(r.y - iy + Math.sin((k / n) * 6.283) * s * 0.6), 1, 1);
      }
      if (opening && opening.t >= opening.hold) drawFront(ix, iy, w, h);
      if (turn) drawTurn(ix, iy, w, h);
      if (!alone()) drawRoute(ix, iy, t);

      // cloud shadows, then clouds, below everything you can tap
      const solid = deep ? clamp(2.4 - z / (homeZoom * 1.5), 0, 1) : 1; // everything on the ground steps aside on the way down
      const soft = opening || alone() ? 0 : cloudFade * solid;
      if (soft > 0) {
        for (const pass of [0, 1])
          for (const c of clouds) {
            const s = S[c.n], x = Math.round(c.x) - ix, y = Math.round(c.y) - iy;
            if (x > w || y > h + 20 || x + s[2] < 0 || y + s[3] + 16 < 0) continue;
            if (!pass) {
              ctx.globalAlpha = 0.2 * soft;
              ctx.drawImage(cloudShade[c.n], x + 7, y + 13);
            } else {
              ctx.globalAlpha = (dark > 0.5 ? 0.62 : 0.95) * soft;
              spr(c.n, x, y);
              if (c.wet > t) {
                const cold = seasonAt(c.x + s[2] / 2, c.y + 20) === "winter";
                for (let i = 0; i < s[2] / 3; i++) dots(x + 4 + ((i * 11) % (s[2] - 8)), y + s[3] - 1 + ((t * (cold ? 0.014 : 0.04) + i * 7) % 24), cold && i % 3 ? 2 : 1, 2, cold ? "#ffffff" : i % 3 ? "#8fcbea" : "#e6f6ff");
              }
            }
          }
        ctx.globalAlpha = 1;
      }

      // the night falls on the ground, before anything stands on it
      if (dark > 0) {
        const own = skin && skin.own; // it knows by itself how it looks at night
        ctx.save();
        if (own) (ctx.beginPath(), ctx.rect(0, 0, w, h), ctx.arc(skin.x - ix, skin.y - iy, Math.max(0.1, skin.r), 0, 6.284, true), ctx.clip());
        if (!own || skin.r < 1200) drawNight(ix, iy, w, h, t, solid);
        ctx.restore();
      }
      if (show && show.ground) show.ground();
      gloom = dark;

      // everything that stands on the ground, from back to front
      const list = [], stand = (x, y, draw, who) => list.push([y, x, draw, who]);
      for (const m of markers) if (m.up && seen(m.x, m.y, 60) && !away(m)) stand(m.x, m.y + (m === ship ? -2 : 0), () => ((flipped = !!(show && show.upside && show.upside(m))), drawMarker(m, ix, iy, t), (flipped = false)), m);
      for (const q of scenery) {
        const s = seen(q.x, q.y, 60) && here(q), p = s && pose(q, s, t);
        if (p) stand(p.x, q.y + (q.front || 0), () => drawScenery(q, p, ix, iy, t), q);
      }
      if (lit >= STEPS && !alone()) {
        for (const s of sails)
          if (seen(s.x, s.y, 20) && !(M.ice && season === "winter")) {
            const time = reduced ? 0 : t, x = s.x + Math.sin(time * 0.00012 + s.p) * 9, q = S[s.n];
            stand(x, s.y, () => (dots(x - ix - 5, s.y - iy, 10, 1, "#bff0e4"), spr(s.n, x - ix - q[2] / 2, s.y - iy - q[3] + 1 + (Math.sin(time * 0.002 + s.p) > 0.4 ? 1 : 0))), s);
          }
        for (const c of cars) {
          const p = c.now();
          if (seen(p.x, p.y, 20)) stand(p.x, p.y - 1, () => (c.line.wake && dots(p.x - ix - p.w / 2 + 2, p.y - iy, p.w - 4, 1, "#bff0e4"), spr(p.n, p.x - ix - p.w / 2, p.y - iy - p.h + 1)), c);
        }
      }
      if (onFoot() && !away("me")) stand(me.x, me.y + 0.5, () => drawMe(ix, iy, t), "me");
      if (show && show.things) for (const q of show.things()) stand(q.x, q.y + (q.front || 0), () => part(q), "cast");
      list.sort((a, b) => a[0] - b[0]);
      ctx.globalAlpha = solid;
      const plain = dressed;
      if (solid)
        for (const [y, x, draw, who] of list) {
          lamp = lampAt(x, y);
          if (!show || who === "cast") {
            draw();
            continue;
          }
          const [dx, dy, a] = bent(x, y, who);
          dressed = within(x, y);
          gloom = nightAt(x, y);
          if (dx || dy || a) {
            ctx.save();
            ctx.translate(Math.round(x - ix + dx), Math.round(y - iy + dy));
            if (a) (ctx.translate(0, -9), ctx.rotate(a), ctx.translate(0, 9));
            ctx.translate(ix - x, iy - y);
            draw();
            ctx.restore();
          } else draw();
        }
      dressed = plain;
      gloom = nightAt(ix + w / 2, iy + h / 2);
      ctx.globalAlpha = 1;
      lamp = 0;

      // smoke, whale, monster, balloons, rain, birds
      if (lit >= STEPS && !reduced && solid === 1 && !alone()) {
        for (const q of wild) {
          const p = q.now();
          if (p && seen(p.x, p.y, 40)) spr(p.n, p.x - ix - p.w / 2, p.y - iy - p.h + 1);
        }
        if (rain && awake.has("United Kingdom") && seen(...rain, 60)) {
          const x = Math.round(rain[0] - ix), y = Math.round(rain[1] - iy), s = seasonAt(...rain), wet = s === "spring" ? (t % 26000) / 26000 : 0;
          if (wet > 0.42) {
            // in spring the sun comes out in between
            const k = Math.min(1, (wet - 0.42) * 9, (1 - wet) * 9);
            ctx.globalAlpha = 0.62 * k;
            ["#ff6b5e", "#ffb04d", "#ffe45e", "#7fdc7a", "#6fb8ff", "#b48cf0"].forEach((c, i) => {
              const r = 27 - i * 1.5;
              for (let a = 0; a <= 62; a++) dots(x + 30 - Math.cos((a / 62) * Math.PI) * r, y + 32 - Math.sin((a / 62) * Math.PI) * r, 2, 2, c);
            });
            ctx.globalAlpha = 1;
          }
          if (wet < 0.6) drawShower(x, y, s, t);
          else spr("raincloud", x - 3, y - 2);
        }
        for (const q of scenery) if (q.go === "tuck" && q.hit != null && clock - q.hit < RAIN - 700) for (const d of [-14, 12]) drawShower(Math.round(q.x - ix + d + (clock - q.hit) * 0.002), Math.round(q.y - iy - 52 + d / 4), seasonAt(q.x, q.y), t);
        if (birds.v) for (let i = 0; i < 5; i++) {
          const x = birds.x - Math.sign(birds.v) * Math.abs(i - 2) * 7 - ix, y = birds.y + (i - 2) * 5 - iy, f = Math.floor(t / 170 + i) % 2 ? [-2, -1] : [1, 0];
          for (const [q, e] of [[0, 0], [1, f[1]], [2, f[0]]]) for (const d of [-1, 1]) dots(x + d * q, y + e, 1, 1, q ? "#f4f7fb" : "#c9d8e8");
        }
      }
      if (lit >= STEPS && !reduced && !alone()) {
        for (const b of butterflies) {
          const s = seasonAt(...b.at);
          if ((s !== "spring" && s !== "summer") || dark > 0.5 || !seen(...b.at, 30)) continue;
          const x = Math.round(b.at[0] + Math.sin(t * 0.0006 + b.p) * 13 + Math.sin(t * 0.0021 + b.p) * 3) - ix, y = Math.round(b.at[1] + Math.cos(t * 0.0009 + b.p) * 7 + Math.sin(t * 0.004 + b.p) * 2) - iy;
          const open = Math.floor(t / 150 + b.p) % 2;
          for (const d of open ? [-1, 1] : [0]) (dots(x + d - (d < 0 ? 1 : 0), y - 1, d ? 2 : 1, 2, b.c), d && dots(x + d, y + 1, 1, 1, b.c));
          dots(x, y - 1, 1, 3, INK);
        }
        if (dark <= 0.5) drawBats(ix, iy, t);
        drawSky(season, ix, iy, w, h, t);
        if (turn) drawSky(turn.to, ix, iy, w, h, t);
      }
      for (let i = puffs.length - 1; i >= 0; i--) {
        const p = puffs[i];
        p.t += frameMs;
        const q = p.t / (p.big ? 420 : 900);
        if (q >= 1) {
          puffs.splice(i, 1);
          continue;
        }
        ctx.globalAlpha = p.big ? 1 : 0.8 * (1 - q);
        const n = "puff" + (p.big ? Math.min(2, Math.floor(q * 3)) : q < 0.3 ? 0 : 1);
        spr(n, p.x - ix - 4, p.y - iy - 4 - (p.big ? 0 : q * 8));
      }
      ctx.globalAlpha = 1;

      // from here on nothing gets dark any more: sparks and fireworks, the shooting star, signs and pointers
      gloom = 0;
      drawBits(false, ix, iy);
      if (dark > 0.5) drawBats(ix, iy, t);
      drawBits(true, ix, iy);
      drawStar(ix, iy, t);
      if (show && show.above) for (const q of show.above()) part(q);
      if (solid === 1)
        for (const m of markers)
          if (m.up && seen(m.x, m.y, 50) && !away(m)) {
            const [dx, dy] = bent(m.x, m.y, m);
            drawBadge(m, ix - Math.round(dx), iy - Math.round(dy), t);
          }

      if (me.trip && me.trip.fly) {
        const q = me.trip, p = tripPoint(q, q.t), n = tripPoint(q, Math.min(1, q.t + 0.02));
        for (const d of me.trail) dots(d.x - ix, d.y - iy, 1, 1, "#fff6df");
        ctx.globalAlpha = 0.28;
        dots(p.x - ix - 4, p.y - iy, 9, 2, "#121c3e");
        ctx.globalAlpha = 1;
        const a = Math.atan2(n.y - n.up - (p.y - p.up), n.x - p.x), dir = ((Math.round((a / Math.PI) * 4) + 2) % 8 + 8) % 8;
        const s = S["plane" + dir];
        spr("plane" + dir, p.x - ix - s[2] / 2, p.y - p.up - iy - s[3] / 2 - 4);
      }
      if (!alone()) drawGuests(ix, iy, t);
      if (selected && selected.up && !opening && !deep && !away(selected)) {
        const [dx, dy] = bent(selected.x, selected.y, selected);
        drawCursor(selected, ix - Math.round(dx), iy - Math.round(dy), t);
      } else if (hovered && hovered !== selected && hovered.up && !away(hovered)) {
        const m = hovered;
        spr("pin", m.x - ix - 5 + (m.kind === "flag" ? 5 : 0), m.y - iy - m.h - 11 - (m.cards ? 9 : 0));
      }

      dressed = false;
      if (show && show.over) (ctx.save(), show.over(ctx, w, h), ctx.restore());
      if (squares > 1) coarse(w, h);
      const jolt = quake > 0 ? Math.round(Math.sin(t * 0.09) * Math.min(2, quake / 160) * z) : 0;
      const fx = Math.round(-(left - ix) * z * dpr) / dpr, fy = Math.round(-(top - iy) * z * dpr) / dpr + jolt;
      view.style.width = view.width * z + "px";
      view.style.height = view.height * z + "px";
      view.style.transform = `translate3d(${fx}px,${fy}px,0)`;
      if (onMove) onMove();
    }

    /* ---------------------------------------------------------------- the loop */
    let last = 0, paused = false, cloudFade = 0, cloudShade = {}, running = false;
    function step(dt) {
      if (opening) runOpening(dt);
      if (turn) runTurn(dt);
      moveShip(dt);
      moveCamera(dt);
      quake = Math.max(0, quake - dt);
      if (show && show.step && show.step(dt) === false) drop();
      if (mode !== darkGoal) mode = reduced ? darkGoal : darkGoal > mode ? Math.min(darkGoal, mode + dt / 1100) : Math.max(darkGoal, mode - dt / 1100);
      dark = Math.max(mode, (show && show.shade) || 0);
      if (opening) reach = 40 + (lit / (STEPS - 20)) * far_; // the first time they follow the light that wakes the countries
      else if (show && show.blackout) reach = 0;
      else if ((darkGoal || (show && show.shade > 0.4)) && dark > 0.4) reach = reduced || reach > 2000 ? EVERYWHERE : reach + dt * 0.2;
      else if (!dark) reach = 0;
      if (!opening && cloudFade < 1) cloudFade = Math.min(1, cloudFade + dt / 1400);
      if (!reduced) {
        for (const c of clouds) {
          c.x += (c.v * dt) / 1000;
          if (c.x > W.w + 10) c.x = -60;
        }
        for (const q of lines) runLine(q, dt);
        const aw = vw / cam.z, ah = vh / cam.z;
        if (birds.v) {
          birds.x += dt * birds.v;
          birds.y += dt * birds.up;
          if (birds.v > 0 ? birds.x > left + aw + 40 : birds.x < left - 40) Object.assign(birds, { v: 0, t: 9000 + rnd() * 9000 });
        } else if ((birds.t -= dt) < 0) {
          // in autumn they leave for the south, in spring they come back
          const south = season === "autumn";
          Object.assign(birds, { v: south ? -0.019 : 0.022, up: south ? 0.011 : season === "spring" ? -0.011 : 0, x: south ? left + aw + 20 : left - 20, y: top + (south ? 0.1 + rnd() * 0.3 : season === "spring" ? 0.5 + rnd() * 0.4 : 0.25 + rnd() * 0.4) * ah });
        }
        if (lit >= STEPS && !turn) {
          if (T.days.fireworks && (season === "winter" || season === "summer") && (rockets -= dt) < 0) {
            rockets = (dark > 0.5 ? 160 : 420) + rnd() * 520;
            const m = season === "summer" ? byId.get(M.feast) : pickOne(markers.filter((q) => q !== ship && q.x > left - 10 && q.x < left + aw + 10 && q.y > top && q.y < top + ah + 30));
            if (m && bits.length < 620) rocket(m.x + (rnd() - 0.5) * (season === "summer" ? 60 : 24), m.y - m.h * 0.7);
          }
          if (T.days.hearts && season === "winter" && rnd() < dt / 330 && byId.has("paris")) burst("hearts", byId.get("paris").x, byId.get("paris").y - 24, 1);
          if (star.on) {
            star.x += dt * star.v;
            star.y += dt * Math.abs(star.v) * 0.5;
            if ((star.life -= dt) < 0) Object.assign(star, { on: false, t: (T.days.stars ? 500 : 3500) + rnd() * 5500 });
          } else if (darkGoal && dark > 0.7 && (star.t -= dt) < 0) {
            const way = rnd() < 0.5 ? -1 : 1;
            Object.assign(star, { on: true, life: STAR, v: way * clamp(aw / 1500, 0.1, 0.22), x: left + (0.5 - way * (0.2 + rnd() * 0.2)) * aw, y: top + (0.16 + rnd() * 0.34) * ah });
          }
        }
        runGuests(dt);
        const gust = 1 + (season === "autumn" ? 3.2 : 1.2) * Math.pow(Math.max(0, Math.sin(clock * 0.00042)), 10) + (flurry > 0 ? 2.4 : 0);
        air.x += dt * 0.001 * gust;
        air.y += dt * 0.001 * (flurry > 0 ? 1.7 : 1);
        flurry = Math.max(0, flurry - dt);
      }
      const q = me.trip;
      if (q) {
        const was = q.t;
        q.t = Math.min(1, q.t + dt / q.ms);
        const p = tripPoint(q, q.t);
        me.x = p.x;
        me.y = p.y;
        if (q.fly && Math.floor(was * q.ms * 0.02) !== Math.floor(q.t * q.ms * 0.02)) me.trail.push({ x: p.x, y: p.y - p.up - 4 });
        if (q.t === 1) {
          Object.assign(me, q.to, { at: q.id, trip: null, trail: [], look: q.look });
          if (q.fly) puffs.push({ x: me.x, y: me.y - 4, t: 0, big: 1 });
        }
      } else if (ship && me.at === ship.id) Object.assign(me, { x: ship.x, y: ship.y });
    }
    function loop(now) {
      if (!running) return;
      requestAnimationFrame(loop);
      const busy = gesture || fly || glide || opening || turn || me.trip || dirty;
      if (paused || document.hidden) {
        last = now;
        return;
      }
      if (!busy && now - last < (reduced ? 240 : 30)) return;
      const dt = Math.min(60, now - last || 16);
      last = now;
      frameMs = dt;
      clock += dt;
      dirty = false;
      try {
        step(dt);
        draw(clock);
      } catch (e) {
        if (!show) throw e;
        drop(); // the show may break off, the map goes on
        console.error(e);
      }
    }

    /* ---------------------------------------------------------------- touching the map */
    let gesture = null, glide = null;
    const held = () => deep || (fly && fly.held); // on the way from one map to the other nobody else steers
    const fingers = new Map();
    const toArt = (px, py) => ({ x: left + px / cam.z, y: top + py / cam.z });
    function markerAt(px, py) {
      const p = toArt(px, py);
      let best = null, score = 1e9;
      for (const m of markers) {
        if (!m.up || away(m)) continue;
        const [bx, by] = bent(m.x, m.y, m), cx = m.x + bx + (m.kind === "flag" ? 5 : 0), cy = m.y + by - m.h / 2 - (m.cards ? 3 : 0);
        const hw = Math.max(23 / cam.z, (m.kind === "flag" ? 9 : m.w / 2) + 2), hh = Math.max(23 / cam.z, m.h / 2 + (m.cards ? 6 : 2));
        const dx = Math.abs(p.x - cx) / hw, dy = Math.abs(p.y - cy) / hh;
        if (dx > 1 || dy > 1) continue;
        const s = Math.hypot(dx, dy);
        if (s < score) [best, score] = [m, s];
      }
      return best;
    }
    /* small surprises: they only react, there is nothing to open */
    function surpriseAt(px, py, reach, list) {
      const p = toArt(px, py);
      let best = null, score = 1e9;
      for (const q of list) {
        const a = q && q.burst && place(q);
        if (!a) continue;
        const dx = Math.abs(p.x - a.x) / Math.max(reach / cam.z, a.w / 2 + 1), dy = Math.abs(p.y - a.y + a.h / 2) / Math.max(reach / cam.z, a.h / 2 + 1), d = Math.max(dx, dy);
        if (d <= 1 && d < score) [best, score] = [q, d];
      }
      return best;
    }
    const inside = (m, p) => m && Math.abs(p.x - m.x - (m.kind === "flag" ? 5 : 0)) <= m.w / 2 && p.y <= m.y && p.y >= m.y - m.h;
    const hit = (q) => q.go === "tuck" && q.hit != null && clock - q.hit < RAIN || (q.hit = clock); // one shower at a time
    function react(q) {
      const p = place(q);
      if (!p) return;
      hit(q);
      dirty = true;
      burst(q.burst, p.x, p.y - p.h / 2);
      if (q.with) hit(scenery.find((o) => o.id === q.with));
      if (q.line) {
        const l = q.line;
        l.boost = 1;
        l.spoke = q.k;
        if (l.smoke) for (let i = 0; i < 4; i++) puffs.push({ x: p.x + i * 3 - 4, y: p.y - 9 - i * 2, t: -i * 90 });
        if (l.say && onFind) onFind(l);
        return;
      }
      if (q.drop && !q.empty) lose(q, p);
      if (q === parcel) parcel = null;
      if (q === star) Object.assign(star, { v: 0, life: 2600, wishes: star.wishes + 1 });
      if (onFind) onFind(q);
    }
    function tap(px, py) {
      if (opening) {
        finishOpening();
        return;
      }
      const who = castAt(px, py);
      if (who || (show && show.tap && show.tap(toArt(px, py), px, py))) return void (who && who.tap(), (dirty = true));
      if (alone()) return void (puffs.push({ ...toArt(px, py), t: 0, big: 1 }), (dirty = true)); // nobody at home
      // guests fly above everything; the others wait until no landmark is meant
      const p = toArt(px, py), x = Math.floor(p.x), y = Math.floor(p.y), all = [...cars, ...wild, ...scenery];
      const m = markerAt(px, py), q = surpriseAt(px, py, 34, [star.v && star]) || surpriseAt(px, py, 14, [parcel, guest]) || (!inside(m, p) && surpriseAt(px, py, 0, all)) || (!m && surpriseAt(px, py, 20, all));
      if (q) react(q);
      if (q && !q.pass) return;
      for (const c of clouds)
        if (x > c.x + 3 && x < c.x + S[c.n][2] - 3 && y > c.y && y < c.y + S[c.n][3]) {
          c.wet = clock + 3600; // a cloud with a tickle; whoever doesn't like rain hides
          for (const q of scenery) if (q.go === "tuck" && q.x > c.x - 20 && q.x < c.x + S[c.n][2] + 20 && q.y > c.y && q.y < c.y + 90) react(q);
        }
      if (m) return onPick({ id: m.id, kind: m.kind, door: m.door });
      const n = W.names[ids.data[clamp(y, 0, W.h - 1) * W.w + clamp(x, 0, W.w - 1)]];
      if (n) {
        const c = visited.get(n);
        if (inland) return onPick({ id: null, kind: "ground" });
        if (n === D.home.country) return onPick({ id: "home", kind: "home", door: DOORS.home && DOORS.home.to });
        if (!c) return onPick({ id: null, kind: "unvisited", name: n, code: W.codes[W.names.indexOf(n)] });
        const own = markers.filter((q) => q.country === n).sort((a, b) => Math.hypot(a.x - p.x, a.y - p.y) - Math.hypot(b.x - p.x, b.y - p.y));
        if (own[0]) return onPick({ id: own[0].id, kind: own[0].kind });
        return;
      }
      rings.push({ x: p.x, y: p.y, t: 0 }, { x: p.x, y: p.y, t: -220 });
      dirty = true;
      onPick({ id: null, kind: "sea" });
    }
    function zoomAround(px, py, z) {
      const a = toArt(px, py);
      cam.z = clamp(z, minZoom, maxZoom);
      cam.x = a.x - (px - vw / 2) / cam.z;
      cam.y = a.y - (py - vh / 2) / cam.z;
      keepInside();
      left = cam.x - vw / 2 / cam.z;
      top = cam.y - vh / 2 / cam.z;
      dirty = true;
    }
    let settle = 0;
    function settleZoom(px, py) {
      const z = snap(cam.z);
      if (Math.abs(z - cam.z) < 0.001) return;
      const a = toArt(px, py), from = cam.z, t0 = performance.now();
      const run = (now) => {
        if (gesture || fly) return;
        const f = clamp((now - t0) / 140, 0, 1);
        cam.z = f === 1 ? z : mix(from, z, easeOut(f));
        cam.x = a.x - (px - vw / 2) / cam.z;
        cam.y = a.y - (py - vh / 2) / cam.z;
        keepInside();
        dirty = true;
        if (f < 1) requestAnimationFrame(run);
      };
      requestAnimationFrame(run);
    }
    const local = (e) => {
      const r = host.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    };
    view.addEventListener("pointerdown", (e) => {
      if (e.button) return;
      const p = local(e);
      fingers.set(e.pointerId, p);
      try {
        view.setPointerCapture(e.pointerId);
      } catch (_) {}
      if (held()) return;
      glide = null;
      if (opening) return;
      if (fingers.size === 1) gesture = { kind: "press", x: p.x, y: p.y, last: p, t: performance.now(), vx: 0, vy: 0, moved: 0 };
      else if (fingers.size === 2) {
        const [a, b] = [...fingers.values()];
        gesture = { kind: "pinch", d: Math.hypot(a.x - b.x, a.y - b.y), z: cam.z, mid: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }, moved: 99 };
        fly = follow = null;
      }
    });
    view.addEventListener("pointermove", (e) => {
      const p = local(e);
      if (!fingers.has(e.pointerId)) {
        if (e.pointerType === "mouse" && !opening) {
          const over = alone() ? null : surpriseAt(p.x, p.y, 0, [star.v && star, parcel, guest]) || (!inside(markerAt(p.x, p.y), toArt(p.x, p.y)) && surpriseAt(p.x, p.y, 0, [...cars, ...wild, ...scenery])), m = over ? null : markerAt(p.x, p.y);
          if (m !== hovered) {
            hovered = m;
            dirty = true;
          }
          view.style.cursor = m || over || castAt(p.x, p.y) ? "pointer" : "";
        }
        return;
      }
      fingers.set(e.pointerId, p);
      if (!gesture) return;
      if (gesture.kind === "pinch" && fingers.size >= 2) {
        const [a, b] = [...fingers.values()], d = Math.hypot(a.x - b.x, a.y - b.y), mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
        cam.x -= (mid.x - gesture.mid.x) / cam.z;
        cam.y -= (mid.y - gesture.mid.y) / cam.z;
        gesture.mid = mid;
        keepInside();
        left = cam.x - vw / 2 / cam.z;
        top = cam.y - vh / 2 / cam.z;
        zoomAround(mid.x, mid.y, (gesture.z * d) / gesture.d);
        return;
      }
      const g = gesture, dx = p.x - g.last.x, dy = p.y - g.last.y, now = performance.now(), dt = Math.max(1, now - g.t);
      g.moved = Math.max(g.moved, Math.hypot(p.x - g.x, p.y - g.y));
      if (g.moved > 5 && g.kind === "press" && show && show.wipe && show.wipe(g.last, p)) {
        Object.assign(g, { last: p, t: now, wiped: true });
        dirty = true;
        return;
      }
      if (g.wiped) return void (g.last = p);
      if (g.kind === "press" && g.moved > (e.pointerType === "mouse" ? 4 : 9)) {
        g.kind = "drag";
        fly = follow = null;
        view.style.cursor = "grabbing";
      }
      if (g.kind === "drag") {
        const way = Math.abs(dx) > 2 ? Math.sign(dx) : 0;
        if (way && way !== g.way) {
          // to and fro and to and fro: like a snow globe
          g.way = way;
          g.shakes = [...(g.shakes || []).filter((s) => now - s < 1500), now];
          if (g.shakes.length > 5) (flurry = 7000), (g.shakes = []);
        }
        cam.x -= dx / cam.z;
        cam.y -= dy / cam.z;
        g.vx = mix(g.vx, dx / cam.z / dt, 0.4);
        g.vy = mix(g.vy, dy / cam.z / dt, 0.4);
        keepInside();
        dirty = true;
      }
      g.last = p;
      g.t = now;
    });
    const release = (e) => {
      if (!fingers.has(e.pointerId)) return;
      const p = fingers.get(e.pointerId), g = gesture;
      fingers.delete(e.pointerId);
      if (opening) {
        if (e.type === "pointerup") finishOpening();
        return;
      }
      if (!g) return;
      if (g.kind === "pinch") {
        if (fingers.size === 1) {
          const q = [...fingers.values()][0];
          gesture = { kind: "drag", x: q.x, y: q.y, last: q, t: performance.now(), vx: 0, vy: 0, moved: 99 };
        } else gesture = null;
        if (!gesture || gesture.kind === "drag") {
          const keep = gesture;
          gesture = null;
          settleZoom(g.mid.x, g.mid.y);
          gesture = keep && fingers.size ? keep : null;
        }
        return;
      }
      gesture = null;
      view.style.cursor = "";
      if (g.kind === "drag" && e.type === "pointerup") {
        if (performance.now() - g.t < 70 && Math.hypot(g.vx, g.vy) * cam.z > 0.12 && !reduced) glide = { x: g.vx, y: g.vy };
      } else if (g.kind === "press" && !g.wiped && e.type === "pointerup") tap(p.x, p.y);
    };
    view.addEventListener("pointerup", release);
    view.addEventListener("pointercancel", release);
    view.addEventListener("pointerleave", () => {
      if (hovered) {
        hovered = null;
        dirty = true;
      }
    });
    view.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        if (opening || held()) return;
        fly = follow = glide = null;
        const p = local(e), k = e.deltaMode === 1 ? 18 : 1, by = clamp(e.deltaY * k, -90, 90) * (e.ctrlKey ? 0.011 : 0.0024);
        zoomAround(p.x, p.y, cam.z * Math.exp(-by));
        clearTimeout(settle);
        settle = setTimeout(() => settleZoom(p.x, p.y), 150);
      },
      { passive: false }
    );

    /* ---------------------------------------------------------------- what the page can ask for */
    const api = {
      canvas: view,
      markers: () => markers.map((m) => ({ id: m.id, kind: m.kind, door: m.door })),
      ready: Promise.all([loadImage("img/sprites.png"), ground(season), M.shade && loadImage(M.shade), loadImage(W.ids), M.sheet && loadImage(M.sheet)]).then(([a, d, s, i, more]) => {
        sheets = [a, more];
        day = d;
        shade = s;
        ids = { image: i };
        scenery.forEach((q) => ([q.x, q.y] = project(q.at).map(Math.round)));
        prepareLight();
        prepareNight();
        for (const n of ["cloud0", "cloud1", "cloud2"]) {
          const q = S[n], c = makeCanvas(q[2], q[3]), x = c.getContext("2d");
          x.drawImage(a, q[0], q[1], q[2], q[3], 0, 0, q[2], q[3]);
          x.globalCompositeOperation = "source-in";
          x.fillStyle = "#121c3e";
          x.fillRect(0, 0, q[2], q[3]);
          cloudShade[n] = c;
        }
        {
          const q = S.cloud1, c = (sheets[2] = makeCanvas(q[2], q[3])), x = c.getContext("2d");
          S.raincloud = [0, 0, q[2], q[3], 2];
          x.drawImage(a, q[0], q[1], q[2], q[3], 0, 0, q[2], q[3]);
          x.globalCompositeOperation = "source-atop";
          x.fillStyle = "rgba(72,86,118,.62)";
          x.fillRect(0, 0, q[2], q[3]);
        }
        paint(bctx, day, shade);
        window.addEventListener("resize", resize);
        if (window.ResizeObserver) new ResizeObserver(resize).observe(host);
      }),
      /* intro: light spreads from home over the visited countries. then() runs when the world is awake */
      start({ intro, then }) {
        running = true;
        if (intro && !reduced) {
          Object.assign(cam, aim(homeX, homeY - 8, clamp(snap(homeZoom * 1.7), minZoom, maxZoom)));
          const h = byId.get("home");
          h.up = true;
          h.pop = 1;
          opening = { t: 0, hold: 850, ms: 3300, then };
          setTimeout(() => {
            if (opening) flyTo(homeX, homeY, Math.max(minZoom, Math.min(minZoom * 1.02, homeZoom)), 3400);
          }, 700);
        } else {
          Object.assign(cam, aim(homeX, homeY, homeZoom));
          light(STEPS);
          wakeMarkers(1, true);
          keepVeil();
          cloudFade = 1;
          if (then) then();
        }
        requestAnimationFrame((n) => ((last = n), loop(n)));
      },
      skip: finishOpening,
      opening: () => !!opening,
      insets(p) {
        Object.assign(pad, p);
      },
      /* one map leads into the other: down to a place, back up from there, and into focus. height: how close the view usually is */
      middle: M.middle,
      height: () => homeZoom,
      home(ms, then) {
        deep = false;
        if (ms) {
          flyTo(homeX, homeY, homeZoom, ms, then);
          if (fly) fly.held = true;
          return;
        }
        fly = follow = glide = null;
        Object.assign(cam, aim(homeX, homeY, homeZoom));
        dirty = true;
      },
      dive(at, z, ms, then) {
        const [x, y] = project(at);
        deep = true;
        glide = null;
        selected = hovered = null;
        flyTo(x, y, z, ms, then);
      },
      rise(at, z, ms, then) {
        const [x, y] = project(at);
        deep = true;
        Object.assign(cam, aim(x, y, z));
        flyTo(x, y, homeZoom, ms, () => {
          deep = false;
          keepInside();
          if (then) then();
        });
      },
      squares(n) {
        squares = n;
        dirty = true;
      },
      select(id, o = {}) {
        const m = byId.get(id);
        if (ship && (!m || m !== ship)) ship.goal = null;
        selected = m || null;
        dirty = true;
        if (!m) {
          follow = null;
          return;
        }
        if (o.travel !== false) travelTo(id, o.look);
        if (o.fly !== false) {
          const z = Math.max(o.zoom || 0, cam.z < homeZoom || cam.z > homeZoom * 1.8 ? homeZoom : snap(cam.z));
          flyTo(m.x + (m.kind === "flag" ? 5 : 0), m.y - m.h / 2, z, o.ms, () => {
            if (m === ship && selected === ship) follow = ship;
          });
        }
      },
      port(i, jump) {
        if (!ship) return;
        ship.goal = ship.stops[i];
        if (jump) ship.d = ship.goal;
        if (selected === ship) follow = ship;
        dirty = true;
      },
      zoom(f) {
        if (held()) return;
        const z = snap(f > 1 ? Math.max(cam.z * f, cam.z + 1 / dpr) : Math.min(cam.z * f, cam.z - 1 / dpr)), c = { x: (pad.left + vw - pad.right) / 2, y: (pad.top + vh - pad.bottom) / 2 };
        const a = toArt(c.x, c.y);
        flyTo(a.x, a.y, z, 260);
      },
      pan(dx, dy) {
        if (held()) return;
        fly = follow = null;
        glide = { x: -dx * 0.16, y: -dy * 0.16 };
        dirty = true;
      },
      night(on) {
        darkGoal = on ? 1 : 0;
        if (show && show.turn) show.turn(!!on);
        dirty = true;
      },
      /* the season on the map; with a name, turn to that one, starting where somebody turns the year, or all at once */
      season(to, now) {
        return to ? change(to, ...(now ? [] : turnAt)) : turn ? turn.to : season;
      },
      /* something the reader has found: an egg is gone then */
      found(q) {
        if (q) q.found = true;
        else scenery.forEach((o) => (o.found = false)); // hide them all again
        dirty = true;
      },
      /* play: what happens (js/happenings.js); sheet, sprites: how it looks; page: what the page adds, to speak for example; done: runs when it is over */
      happen(play, sheet, sprites, page, done) {
        drop();
        sheets[3] = sheet;
        for (const n of Object.keys(sprites)) S["lit:" + n] = S[n] = [...sprites[n], 3];
        show = play({ ...kit, ...page, screen: () => [vw, vh], toArt }) || null;
        if (show) show.done = done;
        dirty = true;
      },
      happening: () => show,
      drop,
      surprises: () => [star, guest, parcel, ...wild, ...scenery].filter((q) => q && q.burst && place(q)),
      poke: react,
      cars: () => cars,
      celebrate(kind) {
        markers.forEach((m) => m.up && burst(kind, m.x, m.y - m.h / 2, 12));
      },
      pause(on) {
        paused = on;
        dirty = true;
        fingers.clear();
        gesture = null;
      },
      unread(set) {
        unread = set;
      },
      label() {
        const m = selected && !opening ? selected : null, h = hovered && hovered !== selected ? hovered : null;
        const at = (q) => {
          if (!q || away(q)) return null;
          const [dx, dy] = bent(q.x, q.y, q);
          return { id: q.id, x: (q.x + dx + (q.kind === "flag" ? 5 : 0) - left) * cam.z, y: (q.y + dy - top) * cam.z, h: q.h * cam.z };
        };
        return { selected: at(m), hovered: at(h) };
      },
      /* the marker's place on the screen, for the postcard that flies out of it */
      screen(id) {
        const m = byId.get(id);
        return m && { x: (m.x - left) * cam.z, y: (m.y - m.h / 2 - top) * cam.z };
      },
      /* the middle of the upper edge of a surprise or a marker, and its height, for the bubble when it speaks */
      spot(q) {
        const p = q === "me" ? { x: me.x, y: me.y, h: 20 } : typeof q === "string" ? byId.get(q) : q.now ? q.now() : pose(q.go === "tuck" ? { ...q, go: "" } : q, seasonAt(q.x, q.y), clock);
        return p && { x: (p.x - left) * cam.z, y: (p.y - p.h + 1 - top) * cam.z, h: p.h * cam.z };
      },
      calm(on) {
        reduced = on;
      },
      sprite(name, scale) {
        const s = S[look(name, turn ? turn.to : season)];
        if (!s || !sheets.length) return null;
        const c = makeCanvas(s[2], s[3]);
        c.getContext("2d").drawImage(sheets[s[4] || 0], s[0], s[1], s[2], s[3], 0, 0, s[2], s[3]);
        c.style.width = s[2] * scale + "px";
        c.style.height = s[3] * scale + "px";
        c.className = "px";
        c.setAttribute("aria-hidden", "true");
        return c;
      },
    };
    resize();
    return api;
  };
})();
