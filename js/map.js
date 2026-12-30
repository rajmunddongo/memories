/* The living map. Draws the pixel world on one small canvas, enlarged so that every
 * art pixel stays a sharp square, and moves everything that lives in it.
 *
 *   const map = createMap(element, { reduced, night, onPick, onCount, onMove });
 *   map.ready.then(() => map.start({ intro: true, then }));
 *
 * Distances are in art pixels unless a name says otherwise.
 */
(function () {
  "use strict";

  const W = window.WORLD;
  const S = window.SPRITES;
  const D = window.MEMORIES;
  const INK = "#23204a";
  const CREAM = "#fff6df";

  const RAD = Math.PI / 180;
  const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * RAD) / 2)) / RAD;
  const NORTH = merc(W.north);
  const project = (p) => [(p[0] - W.west) * W.scale, (NORTH - merc(p[1])) * W.scale];

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => a + (b - a) * t;
  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const easeOut = (t) => 1 - Math.pow(1 - t, 3);
  const seeded = (n) => () => (n = (n * 16807) % 2147483647) / 2147483647;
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

  /* Scenery that wakes up with its country: frames, milliseconds per frame, place. It cannot be opened. */
  const SCENERY = [
    { c: "Iceland", at: [-16.3, 65.3], f: ["geyser0", "geyser0", "geyser0", "geyser0", "geyser0", "geyser1", "geyser2", "geyser3", "geyser2", "geyser3", "geyser1"], ms: 170 },
    { c: "Portugal", at: [-8.9, 38.65], f: ["tram"] },
    { c: "Spain", at: [-4.9, 38.4], f: ["mancha0", "mancha1"], ms: 300 },
    { c: "Croatia", at: [17.4, 42.2], f: ["walled"] },
    { c: "Romania", at: [23.2, 45.5], f: ["bran"] },
    { c: "Italy", at: [11.1, 43.0], f: ["pisa"] },
    { c: "Malta", at: [16.6, 35.7], f: ["luzzu"], bob: 1 },
    { c: "Tunisia", at: [9.3, 33], f: ["camel"] },
    { c: "Sweden", at: [15.3, 62.7], f: ["moose"] },
    { c: "Hungary", at: [17.3, 46.9], f: ["cody0", "cody0", "cody0", "cody0", "cody0", "cody0", "cody1", "cody0", "cody1"], ms: 240 },
  ];

  window.createMap = function (host, opts) {
    const { onPick, onCount, onMove } = opts;
    let reduced = !!opts.reduced;

    /* ---------------------------------------------------------------- the canvas */
    const view = makeCanvas(1, 1);
    view.className = "world";
    view.setAttribute("aria-hidden", "true");
    host.prepend(view);
    const ctx = view.getContext("2d", { alpha: false });

    const base = makeCanvas(W.w, W.h); // the ground: shadow, with the visited countries in colour
    const bctx = base.getContext("2d");
    const lights = makeCanvas(W.w, W.h); // towns at night
    let atlas, day, shade, ids, mask, maskData, buckets;

    let dpr = 1, vw = 1, vh = 1, minZoom = 1, maxZoom = 6, homeZoom = 2;
    const cam = { x: 0, y: 0, z: 2 };
    const pad = { top: 0, bottom: 0, left: 0, right: 0 };
    let left = 0, top = 0; // art coordinates of the view's corner

    /* ---------------------------------------------------------------- places */
    const visited = new Map(); // map name -> country
    D.countries.forEach((c) => c.map && visited.set(c.map, c));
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
    D.landmarks.forEach((l) => {
      const c = D.countries.find((q) => q.id === l.country);
      addMarker({ id: l.id, kind: "landmark", at: l.at, sprite: S[l.sprite] ? l.sprite : "church", country: c && c.map, cards: cardsAt(l.id).length });
    });
    D.countries.forEach((c) => {
      if (!c.at || !c.map) return;
      const here = project(c.at);
      const taken = D.landmarks.some((l) => l.country === c.id && Math.hypot(...project(l.at).map((v, i) => v - here[i])) < 20);
      const flag = S["flag:" + c.map + ":0"] ? "flag:" + c.map : "flag:any";
      if (!taken) addMarker({ id: c.id, kind: "flag", at: c.at, sprite: flag + ":0", flag, country: c.map, cards: 0 });
    });
    addMarker({ id: "home", kind: "home", at: D.home.at, sprite: "home0", country: D.home.country, cards: 0 });

    /* ---------------------------------------------------------------- the cruise */
    let ship = null;
    if (D.cruise) {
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
    const clouds = Array.from({ length: 11 }, (_, i) => ({ n: "cloud" + (i % 3), x: rnd() * W.w, y: 20 + rnd() * (W.h - 120), v: 1.1 + rnd() * 1.4 }));
    const sails = [[-14.5, 41.5], [-4.6, 45.8], [25.2, 38.2], [19.6, 56.4], [3.4, 60.5], [34, 43.2], [-20, 57], [18.6, 34.4], [29, 32.9], [-9, 61.3]].map(([a, b], i) => {
      const [x, y] = project([a, b]);
      return { x, y, n: "sail" + (i % 2), p: rnd() * 9 };
    });
    const balloons = [[34.6, 38.5], [36.4, 39.4], [35.4, 37.6]].map((p, i) => ({ at: project(p), n: "balloon" + i, p: i * 2.1 }));
    const whale = project([-14.2, 62.6]), nessie = project([-1.4, 58.6]), rain = project([-4.2, 55.2]);
    const railPts = [];
    let railLen = 0;
    for (let i = 0; i < W.rail.length; i += 2) {
      const x = W.rail[i], y = W.rail[i + 1];
      if (i) railLen += Math.hypot(x - W.rail[i - 2], y - W.rail[i - 1]);
      railPts.push({ x, y, d: railLen });
    }
    if (railPts.length) {
      const a = railPts[0], b = railPts[railPts.length - 1];
      railLen += Math.hypot(a.x - b.x, a.y - b.y);
      railPts.push({ x: a.x, y: a.y, d: railLen });
    }
    const onRail = (d) => {
      d = ((d % railLen) + railLen) % railLen;
      let lo = 1, hi = railPts.length - 1;
      while (lo < hi) {
        const m = (lo + hi) >> 1;
        if (railPts[m].d < d) lo = m + 1;
        else hi = m;
      }
      const a = railPts[lo - 1], b = railPts[lo], f = (d - a.d) / Math.max(0.001, b.d - a.d);
      return { x: mix(a.x, b.x, f), y: mix(a.y, b.y, f), dx: b.x - a.x };
    };
    const train = { d: 40, boost: 0 };
    const puffs = []; // smoke and dust
    const rings = []; // where somebody touched the sea
    const birds = { t: 4000, x: 0, y: 0, v: 0 };

    /* ---------------------------------------------------------------- the traveller */
    const me = { at: "home", x: 0, y: 0, trip: null, trail: [], look: "" };
    const body = (f) => (me.look && S["me:" + me.look + ":" + f] ? "me:" + me.look + ":" + f : "traveller" + f);
    const tall = (n) => (S[n] ? S[n][3] - 1 : 18); // some hats reach higher than others
    const standAt = (m) => (m === ship ? { x: ship.x, y: ship.y } : { x: m.x + Math.round(m.kind === "flag" ? -9 : m.w / 2 + 5), y: m.y + 1 });
    {
      const h = byId.get("home");
      Object.assign(me, standAt(h));
    }
    function travelTo(id, look) {
      const m = byId.get(id);
      if (!m) return;
      if (me.at === id && !me.trip) {
        me.look = look || "";
        return;
      }
      const to = standAt(m), dist = Math.hypot(to.x - me.x, to.y - me.y);
      if (reduced || dist < 3) {
        Object.assign(me, to, { at: id, trip: null, look: look || "" });
        return;
      }
      const fly = dist > 46 || m === ship || me.at === (ship && ship.id);
      me.trip = { x0: me.x, y0: me.y, to, id, look: look || "", t: 0, fly, ms: fly ? clamp(620 + dist * 7, 900, 2700) : dist * 34, lift: fly ? clamp(dist * 0.2, 8, 46) : 0 };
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
      homeZoom = snap(Math.max(2, low, Math.min(vw / 400, vh / 250)));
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
    function keepInside() {
      cam.z = clamp(cam.z, minZoom, maxZoom);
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
      const to = aim(x, y, clamp(z || cam.z, minZoom, maxZoom));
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
        cam.x = mix(fly.from.x, fly.to.x, e);
        cam.y = mix(fly.from.y, fly.to.y, e);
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
    const [homeX, homeY] = project(D.home.at);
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
      buckets = Array.from({ length: STEPS + 1 }, () => []);
      for (let i = 0, y = 0; y < W.h; y++)
        for (let q = 0; q < W.w; q++, i++)
          if (on[ids.data[i]]) buckets[clamp(Math.round((dist[i] / far) * (STEPS - 20) + BAYER[(y & 3) * 4 + (q & 3)] * 1.25), 0, STEPS)].push(i);
      far_ = far;
      SCENERY.forEach((q) => (q.wake = Math.hypot(q.x - homeX, q.y - homeY) / far));
      markers.forEach((m) => (m.wake = m === ship ? 0.62 : clamp(Math.hypot(m.x - homeX, m.y - homeY) / far, 0, 1)));
      mask = makeCanvas(W.w, W.h);
      maskData = mask.getContext("2d").createImageData(W.w, W.h);
    }
    let far_ = 400, lit = 0, opening = null, wave = null;
    const tint = makeCanvas(W.w, W.h);
    function light(to) {
      to = clamp(Math.floor(to), 0, STEPS);
      if (to <= lit && lit) return;
      const d = maskData.data;
      for (let b = lit; b <= to; b++) for (const i of buckets[b]) d[i * 4 + 3] = 255;
      lit = to;
      mask.getContext("2d").putImageData(maskData, 0, 0);
      const t = tint.getContext("2d");
      t.globalCompositeOperation = "copy";
      t.drawImage(mask, 0, 0);
      t.globalCompositeOperation = "source-in";
      t.drawImage(day, 0, 0);
      bctx.drawImage(shade, 0, 0);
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
      SCENERY.forEach((q) => (q.up = q.up || q.wake <= p + 0.001));
      n = seen.size;
      if (onCount) onCount(n);
    }
    function finishOpening() {
      if (!opening) return;
      const then = opening.then;
      opening = null;
      light(STEPS);
      wakeMarkers(1, reduced);
      buckets = maskData = mask = null;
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

    /* ---------------------------------------------------------------- night */
    let dark = opts.night ? 1 : 0, darkGoal = dark;
    let glow, glowSmall;
    function makeGlow(r, stops) {
      const c = makeCanvas(r * 2, r * 2), x = c.getContext("2d");
      for (let y = 0; y < r * 2; y++)
        for (let q = 0; q < r * 2; q++) {
          const f = 1 - Math.hypot(q + 0.5 - r, y + 0.5 - r) / r;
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
    function prepareNight() {
      glow = makeGlow(22, ["rgba(255,170,80,.10)", "rgba(255,180,90,.20)", "rgba(255,196,110,.32)", "rgba(255,220,150,.42)"]);
      glowSmall = makeGlow(5, ["rgba(255,170,80,.16)", "rgba(255,200,110,.34)", "rgba(255,226,150,.7)"]);
      const x = lights.getContext("2d"), r = seeded(77), per = new Map();
      const taken = [];
      for (let i = 0; i < 60000; i++) {
        const q = Math.floor(r() * W.w), y = Math.floor(r() * W.h), n = W.names[ids.data[y * W.w + q]];
        if (!n || !awake.has(n)) continue;
        const c = per.get(n) || 0;
        per.set(n, c + 1);
        if (c % 8 || taken.some((t) => Math.hypot(t[0] - q, t[1] - y) < 5)) continue; // towns keep some distance, big countries get more
        taken.push([q, y]);
        const size = r();
        if (size < 0.34) x.drawImage(glowSmall, q - 5, y - 5);
        x.fillStyle = size < 0.34 ? "#fff2c8" : size < 0.75 ? "#e8b45c" : "#a87a40";
        x.fillRect(q, y, size < 0.14 ? 2 : 1, 1);
      }
      markers.forEach((m) => m !== ship && m.kind !== "flag" && x.drawImage(glow, m.x - 22, m.y - Math.round(m.h / 2) - 22));
    }
    function drawNight(ix, iy, w, h, t) {
      const d = dark;
      const dusk = Math.sin(Math.PI * d);
      ctx.globalCompositeOperation = "multiply";
      ctx.fillStyle = `rgb(${Math.round(mix(255, 84, d) + dusk * 40)},${Math.round(mix(255, 98, d) + dusk * 4)},${Math.round(mix(255, 188, d) - dusk * 24)})`;
      ctx.fillRect(0, 0, w, h);
      ctx.globalCompositeOperation = "lighter";
      ctx.globalAlpha = clamp(d * 1.4 - 0.4, 0, 1);
      ctx.drawImage(lights, ix, iy, w, h, 0, 0, w, h);
      if (iy < 150 && !reduced) {
        // northern lights
        for (let x = -(ix % 3); x < w; x += 3) {
          const q = x + ix, s = Math.sin(q * 0.045 + t * 0.00032) + Math.sin(q * 0.021 - t * 0.0002);
          const y = Math.round(70 + s * 15 - iy), k = 0.55 + 0.45 * Math.sin(q * 0.09 + t * 0.0011), l = Math.round(18 + 14 * k);
          ctx.fillStyle = `rgba(60,220,150,${(0.24 * k).toFixed(3)})`;
          ctx.fillRect(x, y, 3, 5);
          ctx.fillStyle = `rgba(60,200,170,${(0.15 * k).toFixed(3)})`;
          ctx.fillRect(x, y - Math.round(l * 0.5), 3, Math.round(l * 0.5));
          ctx.fillStyle = `rgba(140,90,220,${(0.12 * k).toFixed(3)})`;
          ctx.fillRect(x, y - l, 3, Math.round(l * 0.5));
        }
      }
      if (ship && ship.up) ctx.drawImage(glow, Math.round(ship.x) - ix - 22, Math.round(ship.y) - 7 - iy - 22);
      if (me.trip || me.at) ctx.drawImage(glowSmall, Math.round(me.x) - ix - 5, Math.round(me.y) - iy - 13);
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = "source-over";
    }

    /* ---------------------------------------------------------------- drawing */
    function spr(n, x, y) {
      const s = S[n];
      if (s) ctx.drawImage(atlas, s[0], s[1], s[2], s[3], Math.round(x), Math.round(y), s[2], s[3]);
    }
    function dots(x, y, w, h, c) {
      ctx.fillStyle = c;
      ctx.fillRect(Math.round(x), Math.round(y), w, h);
    }
    let selected = null, hovered = null, unread = null, clock = 0;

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
        const s = S[m.sprite], wave = Math.floor(t / 420 + m.x) % 2 && !reduced ? ":1" : ":0", h = Math.max(2, Math.round(m.h * easeOut(p))), q = S[m.flag + wave];
        ctx.drawImage(atlas, q[0], q[1], q[2], h, x - 3, y - h + 1, s[2], h);
      } else {
        const n = m.kind === "home" ? "home" + (Math.floor(t / 600) % 2) : m.sprite;
        spr(n, x - m.w / 2, y - m.h + 1 + bounce);
      }
      if (m.pop < 1 && m.pop > 0.35 && m.kind !== "flag" && m !== ship) {
        const n = "puff" + Math.min(2, Math.floor((m.pop - 0.35) * 5));
        spr(n, x - m.w / 2 - 6, y - 7);
        spr(n, x + m.w / 2 - 3, y - 7);
      }
    }
    function drawBadge(m, ix, iy, t) {
      if (!m.cards || m.pop < 1 || selected === m) return;
      const fresh = unread && unread.has(m.id), hop = fresh && !reduced ? [0, 1, 2, 1, 0, 0, 0, 0][Math.floor(t / 130 + m.x) % 8] : 0;
      const x = Math.round(m.x - ix - 6), y = Math.round(m.y - iy - m.h - 9 - hop + (m === ship ? 0 : 1));
      for (let i = Math.min(3, m.cards) - 1; i >= 0; i--) spr("badge", x + i * 2, y - i * 2);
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

    let frameMs = 33;
    function draw(t) {
      const z = cam.z;
      left = cam.x - vw / 2 / z;
      top = cam.y - vh / 2 / z;
      const ix = Math.floor(left), iy = Math.floor(top);
      const w = Math.min(view.width, Math.ceil(vw / z) + 2), h = Math.min(view.height, Math.ceil(vh / z) + 2);
      const seen = (x, y, m) => x > ix - m && x < ix + w + m && y > iy - m && y < iy + h + m;

      ctx.fillStyle = "#1c5f86";
      ctx.fillRect(0, 0, w, h);
      ctx.drawImage(base, ix, iy, w, h, 0, 0, w, h);

      // glints on the water
      for (let i = 0; i < W.glints.length; i += 2) {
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
      drawRoute(ix, iy, t);

      // cloud shadows, then clouds, below everything you can tap
      const soft = opening ? 0 : cloudFade;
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
            }
          }
        ctx.globalAlpha = 1;
      }

      // everything that stands on the ground, from back to front
      const list = [];
      for (const m of markers) if (m.up && seen(m.x, m.y, 40)) list.push([m.y + (m === ship ? -2 : 0), () => drawMarker(m, ix, iy, t)]);
      for (const s of SCENERY) {
        if (!awake.has(s.c) || !s.up || !seen(s.x, s.y, 40)) continue;
        const f = s.f[s.f.length > 1 && !reduced ? Math.floor((t + s.x * 31) / s.ms) % s.f.length : Math.min(s.f.length - 1, s.f.length > 4 ? 6 : 0)], q = S[f];
        const bob = s.bob && Math.sin(t * 0.0021) > 0.3 ? 1 : 0;
        list.push([s.y, () => spr(f, s.x - ix - q[2] / 2, s.y - iy - q[3] + 1 + bob)]);
      }
      if (lit >= STEPS) {
        for (const s of sails)
          if (seen(s.x, s.y, 20)) {
            const x = s.x + Math.sin(t * 0.00012 + s.p) * 9, q = S[s.n];
            list.push([s.y, () => (dots(x - ix - 5, s.y - iy, 10, 1, "#bff0e4"), spr(s.n, x - ix - q[2] / 2, s.y - iy - q[3] + 1 + (Math.sin(t * 0.002 + s.p) > 0.4 ? 1 : 0)))]);
          }
        if (railPts.length && !reduced)
          for (let k = 0; k < 4; k++) {
            const p = onRail(train.d - k * 11);
            if (!seen(p.x, p.y, 16)) continue;
            const n = k ? "carriage" : p.dx > 0 ? "engine-right" : "engine", q = S[n];
            list.push([p.y, () => spr(n, p.x - ix - q[2] / 2, p.y - iy - q[3] + 2)]);
          }
      }
      if (!me.trip && !(ship && me.at === ship.id) && !(opening && opening.t < 200)) {
        const idle = reduced ? 0 : Math.floor(t / 520) % 2;
        list.push([me.y + 0.5, () => (dots(me.x - ix - 4, me.y - iy, 8, 1, "rgba(18,28,62,.3)"), spr(body(0), me.x - ix - 6, me.y - iy - tall(body(0)) - idle))]);
      } else if (me.trip && !me.trip.fly) list.push([me.y + 0.5, () => ((f) => spr(f, me.x - ix - 6, me.y - iy - tall(f)))(body(1 + (Math.floor(t / 130) % 2)))]);
      list.sort((a, b) => a[0] - b[0]);
      for (const l of list) l[1]();

      // smoke, whale, monster, balloons, rain, birds
      if (lit >= STEPS && !reduced) {
        const wt = (t % 15000) / 1000;
        if (awake.has("Iceland") && wt < 4 && seen(...whale, 20)) spr("whale" + (wt < 0.5 || wt > 3.5 ? 2 : Math.floor(wt * 2) % 2), whale[0] - ix, whale[1] - iy);
        const nt = ((t + 6000) % 19000) / 1000;
        if (awake.has("United Kingdom") && nt < 6 && seen(...nessie, 20)) spr("nessie" + (Math.floor(nt * 1.6) % 2), nessie[0] - ix + nt * 2, nessie[1] - iy);
        if (awake.has("Turkey"))
          for (const b of balloons) if (seen(...b.at, 30)) spr(b.n, b.at[0] - ix + Math.sin(t * 0.00018 + b.p) * 7, b.at[1] - iy - 14 + Math.sin(t * 0.0007 + b.p) * 4);
        if (awake.has("United Kingdom") && seen(...rain, 30)) {
          const x = Math.round(rain[0] - ix), y = Math.round(rain[1] - iy);
          for (let i = 0; i < 13; i++) dots(x + ((i * 7) % 24), y + 11 + ((t * 0.03 + i * 5) % 15), 1, 2, i % 3 ? "#9fd3ee" : "#e6f6ff");
          ctx.drawImage(rainCloud, x - 3, y - 2);
        }
        if (birds.v) for (let i = 0; i < 5; i++) {
          const x = birds.x - Math.abs(i - 2) * 7 - ix, y = birds.y + (i - 2) * 5 - iy, f = Math.floor(t / 170 + i) % 2 ? [-2, -1] : [1, 0];
          for (const [q, e] of [[0, 0], [1, f[1]], [2, f[0]]]) for (const d of [-1, 1]) dots(x + d * q, y + e, 1, 1, q ? "#f4f7fb" : "#c9d8e8");
        }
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

      if (dark > 0.01) drawNight(ix, iy, w, h, t);
      for (const m of markers) if (m.up && seen(m.x, m.y, 50)) drawBadge(m, ix, iy, t);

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
      if (selected && selected.up && !opening) drawCursor(selected, ix, iy, t);
      else if (hovered && hovered !== selected && hovered.up) {
        const m = hovered;
        spr("pin", m.x - ix - 5 + (m.kind === "flag" ? 5 : 0), m.y - iy - m.h - 11 - (m.cards ? 9 : 0));
      }

      const fx = Math.round(-(left - ix) * z * dpr) / dpr, fy = Math.round(-(top - iy) * z * dpr) / dpr;
      view.style.width = view.width * z + "px";
      view.style.height = view.height * z + "px";
      view.style.transform = `translate3d(${fx}px,${fy}px,0)`;
      if (onMove) onMove();
    }

    /* ---------------------------------------------------------------- the loop */
    let last = 0, paused = false, cloudFade = 0, cloudShade = {}, rainCloud, running = false;
    function step(dt) {
      if (opening) runOpening(dt);
      moveShip(dt);
      moveCamera(dt);
      if (dark !== darkGoal) dark = reduced ? darkGoal : darkGoal > dark ? Math.min(darkGoal, dark + dt / 1100) : Math.max(darkGoal, dark - dt / 1100);
      if (!opening && cloudFade < 1) cloudFade = Math.min(1, cloudFade + dt / 1400);
      if (!reduced) {
        for (const c of clouds) {
          c.x += (c.v * dt) / 1000;
          if (c.x > W.w + 10) c.x = -60;
        }
        train.boost = Math.max(0, train.boost - dt / 1500);
        const before = Math.floor(train.d / 13);
        train.d = (train.d + dt * (0.011 + train.boost * 0.02)) % railLen;
        if (lit >= STEPS && Math.floor(train.d / 13) !== before && railPts.length) {
          const p = onRail(train.d);
          puffs.push({ x: p.x + (p.dx > 0 ? 3 : -3), y: p.y - 9, t: 0 });
        }
        if (birds.v) {
          birds.x += dt * birds.v;
          if (birds.x > left + vw / cam.z + 40) Object.assign(birds, { v: 0, t: 9000 + rnd() * 9000 });
        } else if ((birds.t -= dt) < 0) Object.assign(birds, { v: 0.022, x: left - 20, y: top + (0.25 + rnd() * 0.4) * (vh / cam.z) });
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
      const busy = gesture || fly || glide || opening || me.trip || dirty;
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
      step(dt);
      draw(clock);
    }

    /* ---------------------------------------------------------------- touching the map */
    let gesture = null, glide = null;
    const fingers = new Map();
    const toArt = (px, py) => ({ x: left + px / cam.z, y: top + py / cam.z });
    function markerAt(px, py) {
      const p = toArt(px, py);
      let best = null, score = 1e9;
      for (const m of markers) {
        if (!m.up) continue;
        const cx = m.x + (m.kind === "flag" ? 5 : 0), cy = m.y - m.h / 2 - (m.cards ? 3 : 0);
        const hw = Math.max(23 / cam.z, (m.kind === "flag" ? 9 : m.w / 2) + 2), hh = Math.max(23 / cam.z, m.h / 2 + (m.cards ? 6 : 2));
        const dx = Math.abs(p.x - cx) / hw, dy = Math.abs(p.y - cy) / hh;
        if (dx > 1 || dy > 1) continue;
        const s = Math.hypot(dx, dy);
        if (s < score) [best, score] = [m, s];
      }
      return best;
    }
    function tap(px, py) {
      if (opening) {
        finishOpening();
        return;
      }
      const m = markerAt(px, py);
      if (m) return onPick({ id: m.id, kind: m.kind });
      const p = toArt(px, py), x = Math.floor(p.x), y = Math.floor(p.y);
      for (let k = 0; k < 4; k++) {
        const q = onRail(train.d - k * 11);
        if (Math.hypot(q.x - p.x, q.y - p.y) < 9) {
          train.boost = 1;
          for (let i = 0; i < 4; i++) puffs.push({ x: q.x + i * 3 - 4, y: q.y - 9 - i * 2, t: -i * 90 });
          return;
        }
      }
      const n = W.names[ids.data[clamp(y, 0, W.h - 1) * W.w + clamp(x, 0, W.w - 1)]];
      if (n) {
        const c = visited.get(n);
        if (n === D.home.country) return onPick({ id: "home", kind: "home" });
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
          const m = markerAt(p.x, p.y);
          if (m !== hovered) {
            hovered = m;
            dirty = true;
            view.style.cursor = m ? "pointer" : "";
          }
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
      if (g.kind === "press" && g.moved > (e.pointerType === "mouse" ? 4 : 9)) {
        g.kind = "drag";
        fly = follow = null;
        view.style.cursor = "grabbing";
      }
      if (g.kind === "drag") {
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
      } else if (g.kind === "press" && e.type === "pointerup") tap(p.x, p.y);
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
        if (opening) return;
        fly = follow = glide = null;
        const p = local(e), k = e.deltaMode === 1 ? 18 : 1;
        zoomAround(p.x, p.y, cam.z * Math.exp(-clamp(e.deltaY * k, -90, 90) * (e.ctrlKey ? 0.011 : 0.0024)));
        clearTimeout(settle);
        settle = setTimeout(() => settleZoom(p.x, p.y), 150);
      },
      { passive: false }
    );

    /* ---------------------------------------------------------------- what the page can ask for */
    const api = {
      markers: () => markers.map((m) => ({ id: m.id, kind: m.kind })),
      ready: Promise.all([loadImage("img/sprites.png"), loadImage("img/world-day.png"), loadImage("img/world-shade.png"), loadImage(W.ids)]).then(([a, d, s, i]) => {
        atlas = a;
        day = d;
        shade = s;
        ids = { image: i };
        SCENERY.forEach((q) => ([q.x, q.y] = project(q.at).map(Math.round)));
        prepareLight();
        prepareNight();
        for (const n of ["cloud0", "cloud1", "cloud2"]) {
          const q = S[n], c = makeCanvas(q[2], q[3]), x = c.getContext("2d");
          x.drawImage(atlas, q[0], q[1], q[2], q[3], 0, 0, q[2], q[3]);
          x.globalCompositeOperation = "source-in";
          x.fillStyle = "#121c3e";
          x.fillRect(0, 0, q[2], q[3]);
          cloudShade[n] = c;
        }
        {
          const q = S.cloud1;
          rainCloud = makeCanvas(q[2], q[3]);
          const x = rainCloud.getContext("2d");
          x.drawImage(atlas, q[0], q[1], q[2], q[3], 0, 0, q[2], q[3]);
          x.globalCompositeOperation = "source-atop";
          x.fillStyle = "rgba(72,86,118,.62)";
          x.fillRect(0, 0, q[2], q[3]);
        }
        bctx.drawImage(shade, 0, 0);
        resize();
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
          buckets = maskData = mask = null;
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
        const z = snap(f > 1 ? Math.max(cam.z * f, cam.z + 1 / dpr) : Math.min(cam.z * f, cam.z - 1 / dpr)), c = { x: (pad.left + vw - pad.right) / 2, y: (pad.top + vh - pad.bottom) / 2 };
        const a = toArt(c.x, c.y);
        flyTo(a.x, a.y, z, 260);
      },
      pan(dx, dy) {
        fly = follow = null;
        glide = { x: -dx * 0.16, y: -dy * 0.16 };
        dirty = true;
      },
      night(on) {
        darkGoal = on ? 1 : 0;
        dirty = true;
      },
      pause(on) {
        paused = on;
        dirty = true;
      },
      unread(set) {
        unread = set;
      },
      label() {
        const m = selected && !opening ? selected : null, h = hovered && hovered !== selected ? hovered : null;
        const at = (q) => q && { id: q.id, x: (q.x + (q.kind === "flag" ? 5 : 0) - left) * cam.z, y: (q.y - top) * cam.z, h: q.h * cam.z };
        return { selected: at(m), hovered: at(h) };
      },
      /* the marker's place on the screen, for the postcard that flies out of it */
      screen(id) {
        const m = byId.get(id);
        return m && { x: (m.x - left) * cam.z, y: (m.y - m.h / 2 - top) * cam.z };
      },
      calm(on) {
        reduced = on;
      },
      sprite(name, scale) {
        const s = S[name];
        if (!s || !atlas) return null;
        const c = makeCanvas(s[2], s[3]);
        c.getContext("2d").drawImage(atlas, s[0], s[1], s[2], s[3], 0, 0, s[2], s[3]);
        c.style.width = s[2] * scale + "px";
        c.style.height = s[3] * scale + "px";
        c.className = "px";
        c.setAttribute("aria-hidden", "true");
        return c;
      },
    };
    return api;
  };
})();
