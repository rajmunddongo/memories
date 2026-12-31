/* The mythic events: the whole map changes. They work like the ones in js/happenings.js, which also explains w.
 *
 * Many of them give the map other clothes. survey() knows for every pixel whether it is sea, a country I have been to or another one,
 * and how far away the coast is; painted() makes a new ground out of that, repaint() dyes the drawings that stand on it.
 */
(function () {
  "use strict";

  const { clamp, mix, ease, easeOut, part, wrap, turn, words, canvas, dither, mouth, somewhere, beside } = window.CRAFT, H = window.HAPPENINGS;
  const rgb = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)), hex = (o) => "#" + o.map((v) => clamp(Math.round(v), 0, 255).toString(16).padStart(2, "0")).join("");
  const light = (r, g, b) => (r * 3 + g * 6 + b) / 2550; // from 0 to 1
  const dark = (r, g, b) => r < 62 && g < 58 && b < 104; // the outline of our drawings
  const put = (o, c, k = 1) => ((o[0] = c[0] * k), (o[1] = c[1] * k), (o[2] = c[2] * k));

  /* ------------------------------------------------------------------ tailoring */
  const surveys = new WeakMap();
  /* own: 0 sea, 1 a country I haven't been to, 2 one I have; toSea, toLand: how far, in thirds of a pixel; edge: 1 a border, 2 the coast */
  function survey(w) {
    const { W } = w, ids = w.ids();
    if (surveys.has(ids)) return surveys.get(ids);
    const n = W.w * W.h, on = W.names.map((q) => (q ? (w.awake.has(q) ? 2 : 1) : 0)), own = new Uint8Array(n), edge = new Uint8Array(n);
    for (let i = 0; i < n; i++) own[i] = on[ids[i]];
    function away(from) {
      const d = new Uint16Array(n), get = (x, y) => (x < 0 || y < 0 || x >= W.w || y >= W.h ? 9999 : d[y * W.w + x]);
      for (let i = 0; i < n; i++) d[i] = from(own[i]) ? 0 : 9999;
      for (let i = 0, y = 0; y < W.h; y++) for (let x = 0; x < W.w; x++, i++) if (d[i]) d[i] = Math.min(d[i], get(x - 1, y) + 3, get(x, y - 1) + 3, get(x - 1, y - 1) + 4, get(x + 1, y - 1) + 4);
      for (let i = n - 1, y = W.h - 1; y >= 0; y--) for (let x = W.w - 1; x >= 0; x--, i--) if (d[i]) d[i] = Math.min(d[i], get(x + 1, y) + 3, get(x, y + 1) + 3, get(x + 1, y + 1) + 4, get(x - 1, y + 1) + 4);
      return d;
    }
    const toSea = away((k) => !k), toLand = away((k) => k);
    for (let i = 0, y = 0; y < W.h; y++)
      for (let x = 0; x < W.w; x++, i++)
        if (own[i]) edge[i] = toSea[i] === 3 ? 2 : (x + 1 < W.w && own[i + 1] && ids[i + 1] !== ids[i]) || (y + 1 < W.h && own[i + W.w] && ids[i + W.w] !== ids[i]) ? 1 : 0;
    const s = { own, edge, toSea, toLand, ids };
    surveys.set(ids, s);
    return s;
  }
  /* soft hills and valleys between 0 and 1, so many pixels wide */
  function noise(rnd, size) {
    const N = 64, g = Float32Array.from({ length: N * N }, rnd), at = (x, y) => g[(y & 63) * N + (x & 63)];
    return (x, y) => {
      const a = x / size, b = y / size, i = Math.floor(a), k = Math.floor(b), u = a - i, v = b - k, s = u * u * (3 - 2 * u), r = v * v * (3 - 2 * v);
      return mix(mix(at(i, k), at(i + 1, k), s), mix(at(i, k + 1), at(i + 1, k + 1), s), r);
    };
  }
  /* a new ground, pixel by pixel: f writes the colour of pixel i into o */
  function painted({ W }, f) {
    const [c, x] = canvas(W.w, W.h), p = x.createImageData(W.w, W.h), d = p.data, o = [0, 0, 0];
    for (let i = 0, y = 0; y < W.h; y++)
      for (let q = 0; q < W.w; q++, i++) {
        f(i, q, y, o);
        d[i * 4] = o[0];
        d[i * 4 + 1] = o[1];
        d[i * 4 + 2] = o[2];
        d[i * 4 + 3] = 255;
      }
    x.putImageData(p, 0, 0);
    return c;
  }
  /* the same drawings in other colours: f writes the new one into o */
  function repaint(img, f) {
    const [c, x] = canvas(img.width, img.height), o = [0, 0, 0];
    x.drawImage(img, 0, 0);
    const p = x.getImageData(0, 0, c.width, c.height), d = p.data;
    for (let i = 0, y = 0; y < c.height; y++)
      for (let q = 0; q < c.width; q++, i += 4) {
        if (!d[i + 3]) continue;
        f(d[i], d[i + 1], d[i + 2], q, y, o);
        d[i] = o[0];
        d[i + 1] = o[1];
        d[i + 2] = o[2];
      }
    x.putImageData(p, 0, 0);
    return c;
  }
  /* other clothes, beginning at one place. dye: a function like the one for repaint(), for the drawings and for single colours */
  function dress(w, from, ground, dye) {
    const sheets = new Map(), colours = new Map(), o = [0, 0, 0];
    const skin = {
      ground, x: from.x, y: from.y, r: w.reduced() ? 1e5 : 0.01,
      sheet: dye && ((k) => {
        if (k === 1 || k > 2) return null; // the guests of an event keep their own
        if (!sheets.has(k)) sheets.set(k, repaint(w.sheet(k), dye));
        return sheets.get(k);
      }),
      dot: dye && ((c) => {
        if (c[0] !== "#") return c;
        if (!colours.has(c)) dye(...rgb(c), 1, 1, o), colours.set(c, hex(o));
        return colours.get(c);
      }),
      /* true as long as it is still spreading, or shrinking */
      grow: (dt) => skin.r < 5000 && ((skin.r += dt * (0.05 + skin.r * 0.0011)), skin.r > 1100 && (skin.r = 1e5), true),
      shrink: (dt) => (skin.r > 1100 && (skin.r = 620), (skin.r -= dt * (0.06 + skin.r * 0.0016)) > 1),
    };
    if (dye) skin.sheet(0), skin.sheet(2);
    return skin;
  }
  /* sparks along its hem */
  function hem(w, skin, colours) {
    if (skin.r > 1100) return;
    const n = Math.min(420, Math.floor(skin.r * 2));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * 6.283 + w.rnd() * 0.04, r = skin.r + w.rnd() * 6 - 4, big = i % 3 ? 1 : 2;
      w.dots(skin.x + Math.cos(a) * r, skin.y + Math.sin(a) * r, big, big, colours[i % colours.length]);
    }
  }
  /* places on land for so many things of one size, apart from each other and from whatever stands there already */
  function spread(w, many, wide, tall, apart, ok = (k) => k > 0, taken = []) {
    const { own } = survey(w), { W } = w, v = w.view(), list = [];
    for (let i = 0; i < 6000 && list.length < many; i++) {
      // first where somebody is looking, then everywhere
      const near = i < 2500 && list.length < many * 0.6, x = Math.round(near ? mix(v.x + 12, v.x + v.w - 12, w.rnd()) : mix(24, W.w - 24, w.rnd())), y = Math.round(near ? mix(v.y0 + tall, v.y1, w.rnd()) : mix(60, W.h - 20, w.rnd()));
      if (x < wide / 2 || x > W.w - wide / 2 || y < tall || y > W.h - 4) continue;
      const all = [[0, 0], [-wide / 2 + 2, -1], [wide / 2 - 2, -1], [0, -Math.min(10, tall)]].every(([a, b]) => ok(own[Math.round(y + b) * W.w + Math.round(x + a)]));
      if (!all || !w.free(x, y, wide, tall) || [...list, ...taken].some((q) => Math.hypot(q.x - x, (q.y - y) * 1.4) < apart)) continue;
      list.push({ x, y });
    }
    return list;
  }
  const at = (last, t, ms) => last < ms && t >= ms;

  /* ================================================================== the clothes */

  /* Anno 1527: ink on parchment, and monsters in the sea. */
  H.oldmap = (w) => {
    const s = survey(w), { W, rnd } = w, stain = noise(rnd, 46), grain = noise(rnd, 7), wild = noise(rnd, 5), [cx, cy] = w.project([18.7, 36.4]).map(Math.round);
    const PAPER = ["#f0dfb4", "#e6cf9a", "#d9bb80", "#c49f62"].map(rgb), WATER = ["#ddd2a4", "#d0c290", "#bfae7a", "#a8935f"].map(rgb), WASH = ["#dfab8c", "#e8c376", "#bcc38b", "#ecd3a0", "#dba870"].map(rgb), INK = rgb("#4a2f1b"), PALE = rgb("#8d7044");
    const ground = painted(w, (i, x, y, o) => {
      const n = stain(x, y) * 0.75 + grain(x, y) * 0.25, tone = clamp(Math.floor((1 - n) * 3.1 + dither(x, y) * 1.3 - 0.6), 0, 3), rim = Math.min(x, y, W.w - 1 - x, W.h - 1 - y);
      if (rim < 7) return void put(o, rim === 0 || rim === 6 || (rim > 1 && rim < 5 && ((x + y) >> 4) % 2) ? INK : PAPER[0]);
      if (!s.own[i]) {
        const d = s.toLand[i] / 3;
        put(o, WATER[tone]);
        if (d <= 1.1) put(o, INK);
        else if (!(y & 1) && d < 3 + wild(x, y) * 7) put(o, PALE);
        else {
          // the winds: thin lines out of the compass
          const a = (Math.atan2(y - cy, x - cx) / Math.PI) * 8, off = Math.abs(a - Math.round(a)) * Math.hypot(x - cx, y - cy) * 0.39;
          if (off < 0.5 && (x + y) % 3) put(o, Math.round(a) & 1 ? rgb("#a5694a") : PALE);
        }
        return;
      }
      if (s.edge[i] === 2) return void put(o, INK, s.own[i] === 2 ? 1 : 1.5);
      if (s.edge[i] === 1) return void put(o, (x + y) % 4 < 2 ? rgb("#7a5230") : PAPER[1]);
      if (s.own[i] === 1) return void put(o, PAPER[Math.min(3, tone + 1)]);
      const c = WASH[s.ids[i] % 5], k = 1.06 - tone * 0.07;
      put(o, c, s.toSea[i] < 10 ? k * 0.93 : k);
    });
    // little hills and woods, the way they drew them
    const x = ground.getContext("2d");
    spread(w, 130, 12, 8, 17).forEach((p, i) => {
      x.fillStyle = "#6b4527";
      if (i % 3) for (let k = 0; k < 4; k++) x.fillRect(p.x - k, p.y - 4 + k, 1, 1), x.fillRect(p.x + k, p.y - 4 + k, 1, 1), k > 1 && x.fillRect(p.x + 1, p.y - 4 + k, 1, 1);
      else for (const d of [-3, 2]) x.fillRect(p.x + d - 1, p.y - 4, 3, 3), x.fillRect(p.x + d, p.y - 1, 1, 2);
    });
    const RAMP = ["#3b2412", "#7d5128", "#d9b272", "#f8eac4"].map(rgb);
    const skin = dress(w, w.byId.get("home"), ground, (r, g, b, q, y, o) => {
      const l = light(r, g, b) * 2.999, i = Math.floor(l), k = l - i, a = RAMP[i], c = RAMP[i + 1];
      for (let j = 0; j < 3; j++) o[j] = mix(mix(a[j], c[j], k), [r, g, b][j], 0.2);
    });
    const spot = (n, lon, lat, dy = 0) => ((p) => ({ n, x: Math.round(p[0]), y: Math.round(p[1]) + dy }))(w.project([lon, lat]));
    const serpent = spot("serpent0", 19.4, 56.9), kraken = spot("kraken0", 33.6, 42.9), fish = spot("seabeast0", 11.9, 39.2), rose = { n: "compass", x: cx, y: cy + 20 }, second = spot("serpent0", -12, 46);
    let t = 0, turns = 0, leaving = false;
    w.look(cx - 6, cy - 78, 1800, w.wide());
    const tell = (q, a, h = 18) => (q.tap = () => (w.ring(q.x, q.y), w.say(mouth(q, h), a, 3600)));
    tell(serpent, words("Here be me.", "Itt lakom én."));
    tell(second, words("You'll fall off the edge that way!", "Arra leesel a világ széléről!"));
    tell(kraken, words("Free hugs!", "Ingyen ölelés!"), 28);
    tell(fish, words("Blub. Which century is it?", "Blub. Hányadik század van?"), 22);
    rose.tap = () => {
      w.say(mouth(rose, 40), [words("North is up there. Probably.", "Észak arra van. Talán."), words("Once more and it's today again.", "Még egyszer, és újra ma van.")][turns++] || words("See you in 500 years!", "Viszlát 500 év múlva!"), 3200);
      if (turns > 2) leaving = true;
    };
    w.title(words("Memoriae", "Memoriae"));
    w.count(words("Anno 1527", "Anno 1527"));
    const things = [serpent, second, kraken, fish, rose];
    return {
      skin,
      things: () => things.filter((q) => Math.hypot(q.x - skin.x, q.y - skin.y) < skin.r),
      ground: () => hem(w, skin, ["#8a5a2c", "#d9b272", "#4a2f1b"]),
      step(dt) {
        t += dt;
        const f = w.reduced() ? 0 : t;
        serpent.n = turn("serpent", 420, 3, f);
        second.n = turn("serpent", 480, 3, f + 700);
        kraken.n = turn("kraken", 620, 2, f);
        fish.n = turn("seabeast", 540, 2, f);
        if (leaving) return (rose.turn = (rose.turn || 0) + dt * 0.012), skin.shrink(dt);
        skin.grow(dt);
        return true;
      },
    };
  };

  /* Grandma has embroidered the map: blue-dyed cloth for the sea, linen and flowers for the countries I've been to. */
  H.embroidery = (w) => {
    const s = survey(w), { S, rnd } = w, home = w.byId.get("home"), granny = { n: "granny0", ...beside(w, home.x, home.y + 4, 20, 22, 24) };
    const LINEN = rgb("#f8f0de"), WEAVE = rgb("#ece1c8"), RED = rgb("#c4152f"), GREEN = rgb("#2f7d4a"), BLUE = rgb("#25357a"), DEEP = rgb("#1f2d69"), WHITE = rgb("#d5e0f6"), SKY = rgb("#7f95d2"), RAW = rgb("#d6c9ac"), RAWER = rgb("#c9bb9b"), PENCIL = rgb("#93a6d8");
    const ground = painted(w, (i, x, y, o) => {
      const odd = (x + y) & 1;
      if (!s.own[i]) {
        // a small flower, a dot, a small flower
        const row = Math.floor(y / 11), a = wrap(x + (row & 1) * 9, 18) - 9, b = (y % 11) - 5, d = Math.abs(a) + Math.abs(b);
        if (s.toLand[i] < 9) return void put(o, s.toLand[i] < 6 && (x + y) % 3 ? WHITE : DEEP);
        return void put(o, d === 1 ? WHITE : d === 0 || (d === 2 && a && b) ? SKY : Math.abs(a) === 9 && !b ? SKY : odd ? BLUE : DEEP);
      }
      if (s.own[i] === 1) return void put(o, s.edge[i] ? ((x + y) % 3 ? PENCIL : RAW) : x % 9 === 4 && y % 9 === 4 ? PENCIL : odd ? RAW : RAWER); // not finished yet: only the pencil marks
      if (s.edge[i]) return void put(o, (x + y) % 5 < 4 ? RED : LINEN);
      put(o, s.toSea[i] > 8 && s.toSea[i] < 12 && (x + 2 * y) % 4 < 2 ? GREEN : odd ? LINEN : WEAVE);
    });
    const x = ground.getContext("2d"), all = ["flowerA", "tulip", "flowerB", "folkbird", "flowerC", "folkheart"];
    spread(w, 190, 12, 11, 20, (k) => k === 2).forEach((p, i) => {
      const n = all[(i * 5 + (i >> 2)) % all.length], q = S[n];
      x.drawImage(w.sheet(3), q[0], q[1], q[2], q[3], Math.round(p.x - q[2] / 2), Math.round(p.y - q[3] + 1), q[2], q[3]);
    });
    // everything that stands there is needlework, too: red thread for the lines, and the cloth shows through
    const skin = dress(w, granny, ground, (r, g, b, q, y, o) => {
      if (dark(r, g, b)) return void put(o, [142, 22, 46]);
      const k = (q + y) & 1 ? 1.05 : 0.9;
      put(o, [Math.min(255, r * k), Math.min(255, g * k), Math.min(255, b * k)]);
    });
    const SAY = [words("Have you eaten, dear?", "Ettél már, kisfiam?"), words("Sit down, there's soup.", "Ülj le, van húsleves."), words("Did you wear a hat on that ship?", "Volt rajtad sapka azon a hajón?"), words("The grey ones? When you've been there.", "A szürkék? Majd ha ott is jártál."), words("Shall I unpick it? Pity.", "Fejtsem vissza? Kár érte.")];
    let t = 0, k = 0, leaving = false;
    w.look(home.x - 14, home.y - 10, 1600, w.wide());
    granny.tap = () => {
      w.say(mouth(granny, 21), SAY[k++], 3800);
      if (k === SAY.length) leaving = true;
    };
    return {
      skin,
      things: () => [granny],
      ground: () => hem(w, skin, ["#c4152f", "#f8f0de", "#2f7d4a", "#25357a"]),
      over() {
        // her needle, and the thread
        if (skin.r > 1100 || leaving) return;
        const a = t * 0.0042, nx = granny.x + Math.cos(a) * skin.r, ny = granny.y - 9 + Math.sin(a) * skin.r, n = Math.min(300, Math.ceil(skin.r));
        for (let i = 0; i < n; i++) w.dots(mix(granny.x + 5, nx, i / n), mix(granny.y - 9, ny, i / n) + Math.sin((i / n) * Math.PI) * 9, 1, 1, "#e8203f");
        for (let i = 0; i < 9; i++) w.dots(nx + i * 0.9, ny - i * 0.9, 1, 2, i > 6 ? "#ffffff" : "#c9d2e4");
      },
      step(dt) {
        t += dt;
        if (!w.reduced()) granny.n = turn("granny", 520, 2, t);
        if (at(t - dt, t, 2600)) w.say(mouth(granny, 21), words("Nearly done. Lift your feet!", "Mindjárt kész. Emeld a lábad!"), 3600);
        if (leaving) return skin.shrink(dt);
        skin.grow(dt);
        return true;
      },
    };
  };

  /* A woodblock print: waves, cherry blossom, a red sun. */
  H.japan = (w) => {
    const s = survey(w), { rnd } = w, home = w.byId.get("home"), grain = noise(rnd, 9), sun = w.project([19.6, 57.4]);
    const SEA = ["#254a80", "#2f5c97", "#3a6ca8"].map(rgb), LINE = rgb("#6f9ccb"), FOAM = rgb("#f4ead6"), RED = rgb("#ea4a3c"), LAND = ["#f7dcd8", "#f5e6c6", "#e3e7c4", "#eed5e6", "#fbeadb"].map(rgb), GREY = ["#c5b9c6", "#b9acbc"].map(rgb), EDGE = rgb("#8a3447"), R = 9;
    const ground = painted(w, (i, x, y, o) => {
      if (!s.own[i]) {
        const d = s.toLand[i] / 3;
        if (d < 2.2) return void put(o, FOAM);
        if (Math.hypot(x - sun[0], y - sun[1]) < 27) return void put(o, RED);
        // scales of water: the lower row lies in front of the upper one
        for (let k = Math.floor(y / 5) + 2; ; k--) {
          const cy = k * 5, cx = Math.round((x - (k & 1) * R) / (2 * R)) * 2 * R + (k & 1) * R, r = Math.hypot(x - cx, y - cy);
          if (r > R + 0.3 || cy < y) {
            if (k < y / 5 - 3) return void put(o, SEA[0]);
            continue;
          }
          return void put(o, r > R - 0.9 ? LINE : SEA[Math.floor((R - r) / 2.1) & 1 ? 0 : 1]);
        }
      }
      if (s.edge[i]) return void put(o, EDGE, s.own[i] === 2 ? 1 : 1.35);
      if (s.own[i] === 1) return void put(o, GREY[grain(x, y) * 1.4 - 0.2 > dither(x, y) ? 1 : 0]);
      put(o, LAND[s.ids[i] % 5], grain(x, y) * 1.3 - 0.15 > dither(x, y) ? 0.965 : 1);
    });
    const skin = dress(w, { x: sun[0], y: sun[1] }, ground), spot = (n, lon, lat) => ((p) => ({ n, x: Math.round(p[0]), y: Math.round(p[1]) }))(w.project([lon, lat]));
    const gate = spot("torii", 19.6, 55.5), hill = spot("fuji", 27.3, 48.6), tower = spot("pagoda", 29.2, 52.4), fixed = [gate, hill, tower], cranes = [];
    const trees = spread(w, 13, 32, 26, 40, (k) => k > 0, fixed).map((p) => ({ ...p, n: "sakura" })), poles = spread(w, 5, 40, 40, 70, (k) => k > 0, [...fixed, ...trees]).map((p, i) => ({ ...p, i }));
    const lamps = [-1, 1].map((d) => ({ n: "paperlamp", glow: 1, x: home.x + d * (home.w / 2 + 5), y: home.y - 9 })), petals = Array.from({ length: 60 }, () => ({ x: rnd(), y: rnd(), v: 0.6 + rnd() * 0.8, p: rnd() * 6.283 }));
    let t = 0, haiku = 0, next = 2500, leaving = false;
    w.look(gate.x, gate.y + 62, 1600, w.wide());
    const tell = (q, a, h, more) => (q.tap = () => (w.burst("petals", q.x, q.y - h * 0.6, 18), w.say(mouth(q, h), a, 3600), more && more()));
    tell(hill, words("I'm not shy today. No clouds!", "Ma nem bujkálok. Sehol egy felhő!"), 32);
    tell(tower, words("Five floors, no lift.", "Öt emelet, lift nincs."), 40);
    trees.forEach((q) => tell(q, words("Ah. Ah. Ahtchoo!", "Ha… ha… hapci!"), 28));
    gate.tap = () => {
      w.burst("petals", gate.x, gate.y - 16, 30);
      if (haiku++ < 2) w.say(mouth(gate, 30), haiku === 1 ? words("Old train, running late. The sea waits without a clock. Cody's fast asleep.", "Késik a vonat. A tenger nem néz órát. Cody már alszik.") : words("Once more, and you're back in Europe.", "Még egyszer, és újra Európában vagy."), 7000);
      else leaving = true;
    };
    w.title({ picture: "omoide" });
    const flutter = (q) => ({
      x: q.x, y: q.y,
      draw() {
        w.dots(q.x, q.y - 44, 1, 45, "#8a5a3c");
        w.dots(q.x + 1, q.y - 44, 1, 45, "#5b3a2e");
        w.dots(q.x - 1, q.y - 46, 4, 2, "#ffd25a");
        for (const [k, n] of [[0, q.i % 2 ? "koi" : "koiR"], [1, q.i % 2 ? "koiR" : "koi"]]) w.put({ n: turn(n, 260, 2, (w.reduced() ? 0 : t) + k * 140 + q.i * 90), x: q.x + 19, y: q.y - 29 + k * 15, flip: true });
      },
    });
    const flags = poles.map(flutter);
    return {
      skin,
      ground: () => hem(w, skin, ["#ffc2d6", "#ffffff", "#ea4a3c"]),
      things: () => [...fixed, ...trees, ...flags, ...(w.isNight() ? lamps : [])].filter((q) => Math.hypot(q.x - skin.x, q.y - skin.y) < skin.r),
      above: () => cranes,
      over(ctx, vw, vh) {
        if (w.reduced()) return;
        const [ox, oy] = w.corner();
        for (const p of petals) {
          const x = wrap(p.x * vw + t * 0.012 * p.v + Math.sin(t * 0.001 + p.p) * 8 - ox, vw), y = wrap(p.y * vh + t * 0.009 * p.v - oy, vh), flat = Math.sin(t * 0.004 * p.v + p.p) > 0;
          if (Math.hypot(x + ox - skin.x, y + oy - skin.y) > skin.r) continue;
          ctx.fillStyle = p.p > 3 ? "#ff9dbf" : "#ffd9e6";
          ctx.fillRect(Math.round(x), Math.round(y), flat ? 2 : 1, flat ? 1 : 2);
        }
      },
      step(dt) {
        t += dt;
        if (leaving) return skin.shrink(dt);
        skin.grow(dt);
        if (!w.reduced() && (next -= dt) < 0) {
          const v = w.view(), y = mix(v.y0 + 20, v.y1 - 40, rnd());
          next = 11000;
          for (let i = 0; i < 3; i++) {
            const q = { n: "crane0", x: v.x - 20 - i * 26, y: y + (i % 2 ? 16 : 0), up: 24, p: i * 0.8 };
            q.tap = () => (w.burst("petals", q.x, q.y - 30, 14), w.say(mouth(q, 18), words("Fold me a thousand times!", "Hajtogass meg ezerszer!"), 2800));
            cranes.push(q);
          }
        }
        for (let i = cranes.length - 1; i >= 0; i--) {
          const q = cranes[i];
          q.x += dt * 0.026;
          q.n = Math.sin(t * 0.007 + q.p) > 0 ? "crane0" : "crane1";
          q.up = 24 + Math.sin(t * 0.0016 + q.p) * 3;
          if (q.x > w.view().x + w.view().w + 30) cranes.splice(i, 1);
        }
        return true;
      },
    };
  };

  /* Neon night: everything glows, and the light has a beat. */
  H.neon = (w) => {
    const s = survey(w), home = w.byId.get("home"), GLOW = ["#ff2fd0", "#b45cff", "#4f7bff", "#19e8ff", "#5cffb1"].map(rgb), DAY = ["#e4009d", "#8226e0", "#2c56f0", "#009fc0", "#00a56b"].map(rgb);
    const NIGHT = ["#0a0620", "#1c1150", "#170d38", "#0f0928"].map(rgb), PALE = ["#eee8ff", "#ddd2fb", "#fff7fd", "#d6cdea"].map(rgb), made = {};
    /* at night the lines shine, by day they are drawn on bright paper */
    function look(night) {
      if (made[night]) return made[night];
      const [sea, grid, land, dim] = night ? NIGHT : PALE, all = night ? GLOW : DAY, hue = (x, y, o, k, on) => {
        const v = wrap((x + y * 1.4) / 210, 1) * all.length, i = Math.floor(v), a = all[i], b = all[(i + 1) % all.length];
        for (let j = 0; j < 3; j++) o[j] = night ? Math.min(255, mix(a[j], b[j], v - i) * k + on[j]) : mix(on[j], mix(a[j], b[j], v - i), k);
      };
      const ground = painted(w, (i, x, y, o) => {
        const own = s.own[i], been = own === 2, d = Math.round((own ? s.toSea[i] : s.toLand[i]) / 3);
        if (!own) return hue(x, y, o, d < 2 ? 0.42 : d < 3 ? 0.24 : d < 5 ? 0.12 : d < 7 ? 0.05 : 0, !(x % 20) || !(y % 20) ? grid : sea);
        hue(x, y, o, s.edge[i] === 2 ? (been ? 1 : 0.32) : s.edge[i] === 1 ? (been ? 0.55 : 0.16) : !been ? 0 : d < 3 ? 0.34 : d < 5 ? 0.16 : (x + y) % 6 === 0 ? 0.1 : 0, been ? land : dim);
      });
      made[night] = dress(w, home, ground, (r, g, b, q, y, o) => {
        if (dark(r, g, b)) return hue(q * 3, y * 5, o, 1, [0, 0, 0]);
        if (!night) return void put(o, [mix(r, 255, 0.4), mix(g, 250, 0.4), mix(b, 255, 0.4)]);
        if (light(r, g, b) > 0.82) return void put(o, [r, g, b], 0.92);
        put(o, [20 + r * 0.3, 8 + g * 0.24, 48 + b * 0.38]);
      });
      made[night].own = true;
      return made[night];
    }
    let t = 0, skin = look(w.isNight());
    w.look(home.x, home.y - 10, 1600, w.wide());
    return {
      get skin() {
        return skin;
      },
      turn: (night) => ((r) => ((skin = look(night)), (skin.r = r)))(skin.r),
      ground: () => hem(w, skin, ["#ff2fd0", "#19e8ff", "#ffffff"]),
      over(ctx, vw, vh) {
        // a wave of light runs over the lines, twice in three seconds
        if (w.reduced() || skin.r < 1000 || !w.isNight()) return;
        const [ox, oy] = w.corner(), x = home.x - ox, y = home.y - 10 - oy, r = (t % 1500) * 0.3;
        ctx.beginPath();
        ctx.arc(x, y, r + 26, 0, 6.284);
        ctx.arc(x, y, r, 0, 6.284, true);
        ctx.clip();
        ctx.globalCompositeOperation = "lighter";
        ctx.globalAlpha = 0.75 * (1 - r / 460);
        ctx.drawImage(skin.ground, ox, oy, vw, vh, 0, 0, vw, vh);
      },
      step(dt) {
        t += dt;
        if (at(t - dt, t, 3200)) w.say("home", words("Open all night!", "Egész éjjel nyitva!"), 3600);
        skin.grow(dt);
        return true;
      },
    };
  };

  /* Four shades of green, and Rajmi walks to wherever somebody taps. There are four batteries to fetch. */
  H.handheld = (w) => {
    const s = survey(w), me = w.me, home = w.byId.get("home"), G = ["#1b2c18", "#3f6233", "#87a648", "#cddb89"].map(rgb), before = w.pixels(), made = {};
    const paint = (P) => painted(w, (i, x, y, o) => {
      if (!s.own[i]) return void put(o, P[s.toLand[i] < 5 ? 2 : x % 8 === (y >> 2) % 2 * 4 && y % 8 === 3 ? 2 : 3]);
      if (s.edge[i]) return void put(o, P[s.own[i] === 2 ? 0 : 1]);
      const l = light(before[i * 4], before[i * 4 + 1], before[i * 4 + 2]);
      put(o, s.own[i] === 1 ? P[(x + y) & 1 ? 1 : 2] : P[l * 1.25 > 0.42 + dither(x, y) * 0.5 ? 3 : 2]);
    });
    function look(night) {
      const P = night ? [...G].reverse() : G; // like a negative
      return (made[night] = made[night] || Object.assign(dress(w, home, paint(P), (r, g, b, q, y, o) => put(o, P[dark(r, g, b) ? 0 : ((l) => (l < 0.36 ? 1 : l < 0.7 ? 2 : 3))(light(r, g, b))])), { own: true }));
    }
    let skin = look(w.isNight());
    const v = w.view(), far = (p) => Math.hypot(p.x - v.x - v.w / 2, p.y - (v.y0 + v.y1) / 2);
    const cells = spread(w, 8, 16, 14, 40, (k) => k === 2).sort((a, b) => far(a) - far(b)).slice(0, 4), keep = { x: me.x, y: me.y }; // all of them in view
    let t = 0, got = 0, go = [0, 0], to = null, leaving = 0, idle = 0;
    const press = (x, y) => ((go = [x, y]), (to = null));
    w.count(words("Batteries: 0 of 4", "Elem: 0 / 4"));
    w.keys((e, down) => {
      const k = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
      if (!k) return false;
      if (down) press(...k);
      else if (k[0] === go[0] && k[1] === go[1]) press(0, 0);
      return true;
    });
    const battery = (q) => ({
      x: q.x, y: q.y,
      draw() {
        const y = q.y - (w.reduced() ? 0 : Math.round(Math.abs(Math.sin(t * 0.004 + q.x)) * 3));
        w.dots(q.x - 1, y - 11, 3, 2, "#1b2c18");
        w.dots(q.x - 3, y - 9, 7, 10, "#1b2c18");
        w.dots(q.x - 2, y - 8, 5, 8, "#cddb89");
        w.dots(q.x - 2, y - 4, 5, 4, "#3f6233");
      },
    });
    const cast = cells.map(battery);
    return {
      get skin() {
        return skin;
      },
      turn: (night) => ((r) => ((skin = look(night)), (skin.r = r)))(skin.r),
      ground: () => hem(w, skin, ["#1b2c18", "#87a648", "#cddb89"]),
      things: () => cast.filter((q, i) => !cells[i].got),
      tap(p) {
        if (leaving) return false;
        const cell = cells.find((q) => !q.got && Math.hypot(q.x - p.x, q.y - 5 - p.y) < Math.max(10, 24 / w.view().z));
        if (!cell && w.markers.some((m) => m.up && Math.abs(p.x - m.x) < m.w / 2 + 3 && p.y < m.y + 3 && p.y > m.y - m.h - 8)) return false; // the landmarks work as always
        to = cell || { x: p.x, y: p.y };
        return true;
      },
      end() {
        me.walk = false;
        if (!me.trip) Object.assign(me, keep);
      },
      step(dt) {
        t += dt;
        skin.r = leaving ? skin.r : (skin.grow(dt), skin.r);
        me.walk = false;
        let [gx, gy] = go;
        if (to && !me.trip) {
          const far = Math.hypot(to.x - me.x, to.y - me.y);
          if (far < 2) to = null;
          else [gx, gy] = [(to.x - me.x) / far, (to.y - me.y) / far];
        }
        idle += dt;
        if (!me.trip && (gx || gy)) {
          idle = 0;
          const x = clamp(me.x + gx * dt * 0.052, 10, w.W.w - 10), y = clamp(me.y + gy * dt * 0.052, 30, w.W.h - 6);
          Object.assign(me, { x, y, walk: true });
          w.follow(me.x, me.y - 8, dt);
          if (!s.own[Math.round(y) * w.W.w + Math.round(x)] && Math.floor(t / 420) !== Math.floor((t - dt) / 420)) w.ring(x, y); // he can walk on water here
        }
        for (const q of cells)
          if (!q.got && Math.hypot(q.x - me.x, q.y - me.y) < 12) {
            q.got = true;
            got++;
            w.burst("sparks", q.x, q.y - 6, 22);
            w.count(words("Batteries: " + got + " of 4", "Elem: " + got + " / 4"));
            w.say("me", [words("Beep!", "Pí!"), words("Beep beep!", "Pí-pí!"), words("One more!", "Már csak egy!"), words("Full! Thank you for playing.", "Tele van! Köszi a játékot.")][got - 1], got === 4 ? 5000 : 1800);
            if (got === cells.length) leaving = 1;
          }
        if (at(t - dt, t, 3000)) w.say("me", words("My batteries are low! Tap one, and I'll get it.", "Merül az elemem! Koppints egyre, és érte megyek."), 5600);
        if (idle > 60000 && !leaving) leaving = 1;
        if (leaving) return (leaving += dt) < 2600 || skin.shrink(dt);
        return true;
      },
    };
  };

  /* The map as a mosaic, and every road leads to the same place. */
  H.rome = (w) => {
    const s = survey(w), { W, rnd } = w, [rx, ry] = w.project([12.5, 41.9]).map(Math.round), T = 4;
    const SEA = ["#2b587e", "#34688f", "#24496b", "#4581a6"].map(rgb), LAND = [["#c9673f", "#d57a4f", "#b95732"], ["#dba948", "#e6bb62", "#c89435"], ["#ecdcb5", "#f5e9cb", "#dccb9d"], ["#8f9c52", "#a2af63", "#7c8944"], ["#d39180", "#dfa595", "#c17c6b"]].map((q) => q.map(rgb)), GREY = ["#968c84", "#a39a92", "#877d76"].map(rgb), GOLD = rgb("#f0c04f"), GROUT = 0.8;
    const cols = Math.ceil(W.w / T), pick = Array.from({ length: cols * Math.ceil(W.h / T) }, () => rnd());
    const ground = painted(w, (i, x, y, o) => {
      const a = Math.floor(x / T), b = Math.floor(y / T), m = Math.min(W.h - 1, b * T + 2) * W.w + Math.min(W.w - 1, a * T + 1), k = pick[b * cols + a], own = s.own[m], coast = own && s.toSea[m] < 10;
      const c = !own ? (s.toLand[m] < 15 ? SEA[3] : SEA[Math.floor(k * 3)]) : own === 1 ? GREY[Math.floor(k * 3)] : coast ? GOLD : LAND[s.ids[m] % 5][Math.floor(k * 3)];
      put(o, c, x % T === T - 1 || y % T === T - 1 ? GROUT : x % T === 0 && y % T === 0 ? 1.08 : 1);
    });
    const skin = dress(w, { x: rx, y: ry }, ground, (r, g, b, q, y, o) => put(o, dark(r, g, b) ? [74, 38, 30] : [Math.min(255, r * 1.02 + 6), g * 0.94, b * 0.8])), x = ground.getContext("2d");
    const roads = w.markers.filter((m) => m.kind !== "cruise" && Math.hypot(m.x - rx, m.y - ry) > 34).map((m) => {
      const far = Math.hypot(m.x - rx, m.y - ry), bow = (rnd() - 0.5) * far * 0.35, mx = (m.x + rx) / 2 + ((m.y - ry) / far) * bow, my = (m.y + ry) / 2 - ((m.x - rx) / far) * bow;
      return { m, far, k: 0, c: 0, at: (k) => ({ x: (1 - k) * (1 - k) * rx + 2 * k * (1 - k) * mx + k * k * m.x, y: (1 - k) * (1 - k) * (ry + 3) + 2 * k * (1 - k) * my + k * k * (m.y + 4) }) };
    });
    const boss = { n: "consul", x: rx - 2, y: ry + 9 }, busy = roads.filter((r) => r.far > 60 && r.far < 230).sort(() => rnd() - 0.5).slice(0, 6);
    const march = busy.map((r, i) => ({ r, k: 1 + i * 0.12, n: i % 3 === 2 ? "chariot0" : "legion0", x: 0, y: 0, v: i % 3 === 2 ? 0.03 : 0.0125 }));
    march.forEach((q) => (q.tap = () => w.say(mouth(q, 19), q.n.startsWith("c") ? words("Mind your toes!", "Vigyázz a lábadra!") : words("Sin, dex, sin, dex… are we there yet?", "Bal, jobb, bal, jobb… messze van még?"), 2800)));
    const roman = (n) => [[10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"]].reduce(([left, text], [v, c]) => [left % v, text + c.repeat(Math.floor(left / v))], [n, ""])[1];
    let t = 0, k = 0, leaving = false;
    w.look(rx + 10, ry - 36, 1800, w.wide());
    const SAY = [words("Veni, vidi, pixi.", "Veni, vidi, pixi."), words("All these stones, by hand!", "Ennyi követ, kézzel!"), words("Sic transit gloria mundi.", "Sic transit gloria mundi.")];
    boss.tap = () => (w.say(mouth(boss, 19), SAY[k++], 3800), k === SAY.length && (leaving = true));
    w.title(words("Memoriae", "Memoriae"));
    w.count(words(roman(w.awake.size) + " terrae", roman(w.awake.size) + " terrae"));
    return {
      skin,
      ground: () => hem(w, skin, ["#f0c04f", "#c9673f", "#ecdcb5"]),
      things: () => [boss, ...march.filter((q) => q.k <= 1 && q.k > 0)],
      step(dt) {
        t += dt;
        if (leaving) return skin.shrink(dt);
        skin.grow(dt);
        // the roads grow out of Rome
        if (t > 1200)
          for (const r of roads) {
            // first its edge, a little later the paving, so that one stone never covers the last
            const to = r.k + (dt * 0.11) / r.far, lay = (k, d, size, c) => {
              const p = r.at(k);
              x.fillStyle = c;
              x.fillRect(Math.round(p.x) + d, Math.round(p.y) + d, size, size);
            };
            for (; r.k < Math.min(1, to); r.k += 1 / r.far) lay(r.k, -1, 4, "#7d6350");
            for (const end = r.k >= 1 ? 1 : r.k - 5 / r.far; r.c < end; r.c += 1 / r.far) lay(r.c, 0, 2, Math.floor(r.c * r.far) % 4 < 2 ? "#fff6df" : "#e8d6ad");
          }
        if (at(t - dt, t, 4200)) w.say(mouth(boss, 19), words("Friends, pixels, countrymen!", "Barátaim, pixelek, honfitársak!"), 3800);
        for (const q of march) {
          if (t < 5200) continue;
          q.k -= (dt * q.v) / q.r.far;
          if (q.k <= 0.08) q.k = 1.02 + rnd() * 0.3;
          const p = q.r.at(clamp(q.k, 0, 1));
          Object.assign(q, { x: p.x, y: p.y + 5, flip: q.r.m.x > rx, n: turn(q.n.slice(0, -1), q.n.startsWith("c") ? 130 : 260, 2, t) });
        }
        return true;
      },
    };
  };

  /* ================================================================== at the pictures */

  H.film = (w) => {
    const v0 = w.view(), rnd = w.rnd, home = w.byId.get("home"), hat = { n: "hat", x: v0.x1 - 30, y: mix(v0.y0, v0.y1, 0.45), up: 10, reach: 32 }, lady = { n: "hatlady0", x: v0.x0 - 14, y: mix(v0.y0, v0.y1, 0.62) }, CARDS = {
      title: words("The Hat|A drama in one gust of wind", "A kalap|Dráma egy széllökésben"), help: words("“My hat! Somebody catch my hat!”", "„A kalapom! Kapja el valaki!”"), caught: words("“My hero!”", "„Hősöm!”"), sea: words("The hat went to sea and lived happily ever after.", "A kalap tengerre szállt, és boldogan élt, míg meg nem ázott."), end: words("The End", "Vége"),
    };
    let t = 0, card = null, till = 0, caught = 0, over = 0, to = { x: hat.x, y: hat.y }, wind = 0, vignette = null;
    const board = w.board("intertitle", (b) => {
      b.hidden = !card;
      if (card) b.replaceChildren(...w.tr(CARDS[card]).split("|").map((q, i) => Object.assign(document.createElement("p"), { className: i ? "small" : "", textContent: q })));
    });
    const show = (k, ms) => ((card = k), (till = t + ms), board.words());
    hat.tap = () => {
      if (caught || card) return;
      caught = 1;
      w.burst("sparks", hat.x, hat.y - hat.up, 16);
    };
    w.panel(false);
    w.night(false); // the light is off in the cinema, not on the screen
    show("title", 3000);
    const reel = { n: "projector", ...beside(w, w.me.x, w.me.y, 26, 26, 18) };
    return {
      things: () => [lady, reel],
      above: () => (caught > 1 ? [] : [hat]),
      step(dt) {
        const last = t;
        t += dt;
        if (card && t > till && !over) (card = null), board.words();
        if (Math.floor(t / 2700) !== Math.floor(last / 2700) && rnd() < 0.6) w.shake(110); // the reel jumps
        if (at(last, t, 6200) && !caught) show("help", 2600);
        if (!caught) {
          if (Math.hypot(to.x - hat.x, to.y - hat.y) < 6 || wind > 2600) (to = somewhere(w, 20)), (wind = 0);
          wind += dt;
          hat.x = mix(hat.x, to.x, dt * 0.0011);
          hat.y = mix(hat.y, to.y, dt * 0.0011);
          hat.up = 12 + Math.sin(t * 0.006) * 5;
          hat.turn = Math.sin(t * 0.005) * 0.6;
          if (t > 42000) (caught = 1), (hat.sea = true);
        } else if (caught === 1) {
          hat.up = Math.max(0, hat.up - dt * 0.02);
          hat.turn = 0;
          if (hat.sea) (caught = 2), show("sea", 4200), (over = 1);
        }
        const far = Math.hypot(hat.x - lady.x, hat.y + 4 - lady.y);
        if (far > 7 || caught > 1) {
          if (caught < 2) {
            const p = dt * (caught ? 0.085 : 0.046);
            lady.x += ((hat.x - lady.x) / far) * p;
            lady.y += ((hat.y + 4 - lady.y) / far) * p;
            lady.flip = hat.x < lady.x;
          }
          lady.n = turn("hatlady", caught ? 90 : 130, 2, t);
          lady.up = Math.abs(Math.sin(t * 0.012)) * 3;
        } else if (caught === 1) {
          caught = 2;
          over = 1;
          lady.up = 0;
          w.burst("hearts", lady.x, lady.y - 14, 24);
          show("caught", 2600);
        }
        if (over) {
          over += dt;
          if (over > 3400 && card !== "end" && !hat.sea) show("end", 9000);
          if (over > 4600 && card !== "end") show("end", 9000);
          if (over > 7600) return false;
        }
        return true;
      },
      over(ctx, vw, vh) {
        ctx.globalCompositeOperation = "saturation";
        ctx.fillStyle = "#777777";
        ctx.fillRect(0, 0, vw, vh);
        ctx.globalCompositeOperation = "multiply";
        ctx.fillStyle = Math.floor(t / 90) % 7 === 0 ? "#d9cba9" : "#f3e7c9";
        ctx.fillRect(0, 0, vw, vh);
        ctx.globalCompositeOperation = "source-over";
        // scratches, dust, a hair
        const f = Math.floor(t / 110), r = (n) => wrap(Math.sin((f + n) * 91.7) * 4371.3, 1);
        ctx.fillStyle = "rgba(255,250,230,.5)";
        if (r(1) > 0.45) ctx.fillRect(Math.floor(r(2) * vw), 0, 1, vh);
        if (r(3) > 0.7) ctx.fillRect(Math.floor(r(4) * vw), 0, 1, vh);
        ctx.fillStyle = "rgba(20,14,10,.75)";
        for (let i = 0; i < 7; i++) ctx.fillRect(Math.floor(r(10 + i) * vw), Math.floor(r(20 + i) * vh), r(30 + i) > 0.7 ? 2 : 1, 1);
        if (!vignette || vignette.width !== vw || vignette.height !== vh) {
          const [c, x] = canvas(vw, vh);
          x.fillStyle = "#120d0a";
          for (let y = 0; y < vh; y++) for (let q = 0; q < vw; q++) if (Math.pow(Math.abs(q / vw - 0.5) * 2, 3) + Math.pow(Math.abs(y / vh - 0.5) * 2, 3) > 0.86 + dither(q, y) * 0.55) x.fillRect(q, y, 1, 1);
          vignette = c;
        }
        ctx.drawImage(vignette, 0, 0);
        if (caught < 2 && t > 4400) w.put({ ...hat, glow: 1 }); // the only thing in colour
        // the picture opens like an eye, and closes like one
        const [ox, oy] = w.corner(), open = t < 5200 ? ease(part(t, 2900, 4700)) : over ? 1 - ease(part(over, 4300, 5600)) : 1;
        if (open < 1) {
          const e = over ? lady : home;
          ctx.fillStyle = "#120d0a";
          ctx.beginPath();
          ctx.rect(0, 0, vw, vh);
          ctx.arc(e.x - ox, e.y - 8 - oy, Math.max(0.01, open * Math.hypot(vw, vh)), 0, 6.284, true);
          ctx.fill();
        }
      },
    };
  };

  /* ================================================================== the forces of nature */

  /* The sky throws everything it has. Catch it with taps, or with one long wipe. */
  H.starstorm = (w) => {
    const rnd = w.rnd, stars = [], END = 36000;
    let t = 0, n = 0, comet = null, over = 0, spoke = false;
    const count = () => w.count(words(n + (n === 1 ? " star" : " stars"), n + " csillag"));
    count();
    w.night(true);
    function born(far) {
      const v = w.view(), way = rnd() < 0.72 ? 1 : -1, pace = 0.06 + rnd() * 0.1;
      stars.push({ x: v.x + rnd() * v.w * 1.2 - v.w * 0.1 - way * v.w * 0.3, y: far ? v.y - 6 : v.y + rnd() * v.h * 0.55, vx: way * pace, vy: pace * (0.45 + rnd() * 0.4), life: 1500 + rnd() * 1500, t: 0, gold: rnd() < 0.12 });
    }
    function grab(x, y, r) {
      let hit = false;
      for (let i = stars.length - 1; i >= 0; i--) {
        const q = stars[i];
        if (Math.hypot(q.x - x, q.y - y) > r) continue;
        stars.splice(i, 1);
        n += q.gold ? 5 : 1;
        hit = true;
        w.burst("sparks", q.x, q.y, q.gold ? 26 : 9);
      }
      if (comet && Math.hypot(comet.x - x, comet.y - y) < r + 8 && !comet.got) (comet.got = true), (n += 20), (hit = true), w.burst("sparks", comet.x, comet.y, 70), w.shake(400), w.say(mouth(comet, 10), words("The comet! 20 at once!", "Az üstökös! 20 egyszerre!"), 2600);
      if (hit) count();
      return hit;
    }
    return {
      needs: true,
      tap: (p) => !over && (grab(p.x, p.y, 30 / w.view().z) || true),
      wipe(a, b) {
        if (over) return false;
        const p = w.toArt(a.x, a.y), q = w.toArt(b.x, b.y), k = Math.max(1, Math.ceil(Math.hypot(p.x - q.x, p.y - q.y) / 6));
        for (let i = 1; i <= k; i++) grab(mix(p.x, q.x, i / k), mix(p.y, q.y, i / k), 24 / w.view().z);
        w.spark(q.x, q.y, 0, 6, "#a9bdf5", 260);
        return true;
      },
      step(dt) {
        const last = t;
        t += dt;
        const rate = t < 1400 ? 0 : t < END ? 5 + 34 * Math.pow(Math.sin(Math.PI * part(t, 1400, END)), 1.6) : 0; // stars in a second
        for (let k = (rate * dt) / 1000; k > 0; k--) if (rnd() < k && stars.length < 90) born(rnd() < 0.5);
        for (let i = stars.length - 1; i >= 0; i--) {
          const q = stars[i];
          q.t += dt;
          q.x += q.vx * dt;
          q.y += q.vy * dt;
          if (q.t > q.life) stars.splice(i, 1);
        }
        if (at(last, t, 20000)) {
          const v = w.view();
          comet = { x: v.x - 30, y: v.y0 + 10, vx: (v.w + 60) / 7000, vy: (v.h * 0.4) / 7000, t: 0 };
        }
        if (comet) (comet.x += comet.vx * dt), (comet.y += comet.vy * dt), (comet.t += dt), comet.t > 7600 && (comet = null);
        if (t > END && !over) over = 1;
        if (over) {
          over += dt;
          if (!spoke) (spoke = true), w.say("me", n ? words(n + " stars! One wish each. Don't tell anybody.", n + " csillag! Mindegyik egy kívánság. El ne áruld!") : words("You just watched? Good choice.", "Csak nézted? Jól tetted."), 6500);
          if (n > 9 && over < 4500 && Math.floor(over / 260) !== Math.floor((over - dt) / 260)) w.rocket(w.view().x + rnd() * w.view().w, w.view().y1 - 20);
          return over < 7600;
        }
        return true;
      },
      over() {
        const line = (q, long, wide, tones) => {
          const v = Math.hypot(q.vx, q.vy), dx = q.vx / v, dy = q.vy / v;
          for (let i = long; i >= 0; i--) {
            const k = i / long, b = k < 0.16 ? wide : k < 0.45 ? Math.max(1, wide - 1) : 1;
            w.dots(q.x - dx * i, q.y - dy * i, b, b, tones[Math.min(tones.length - 1, Math.floor(k * tones.length))]);
          }
        };
        for (const q of stars) {
          const long = Math.round(Math.min(q.gold ? 34 : 22, q.t * 0.06, (q.life - q.t) * 0.05));
          if (long > 1) line(q, long, q.gold ? 3 : 2, q.gold ? ["#ffffff", "#fff0b3", "#ffd25a", "#ff9a4a", "#a8552f"] : ["#ffffff", "#fff6d8", "#cfe0ff", "#8fa6ea", "#5f78c8"]);
        }
        if (comet) {
          for (const d of [3, -3, 0]) line({ ...comet, y: comet.y + d }, 70 - Math.abs(d) * 9, d ? 2 : 4, comet.got ? ["#ffffff", "#ffd25a", "#ff8a3c", "#a8552f"] : ["#ffffff", "#c8f2fb", "#8fdcf0", "#5a8fe0", "#3b4fa8"]);
          w.dots(comet.x - 2, comet.y - 3, 7, 7, "#ffffff");
          w.dots(comet.x - 3, comet.y - 1, 9, 3, "#ffffff");
        }
      },
    };
  };

  /* Ice comes down from the north. Somebody should light a fire. */
  H.iceage = (w) => {
    const s = survey(w), { W, rnd } = w, me = w.me, home = w.byId.get("home"), before = w.pixels(), grain = noise(rnd, 13), fine = noise(rnd, 4), crack = noise(rnd, 22);
    const SNOW = ["#ffffff", "#eef6fd", "#dcebf8", "#c4dbf0"].map(rgb), SHEET = ["#d3ebf7", "#bfdff1", "#a7cfe8", "#8fbcdc"].map(rgb), GAP = rgb("#6b9fc8");
    const ice = painted(w, (i, x, y, o) => {
      if (!s.own[i]) return void put(o, Math.abs(crack(x, y) - 0.5) < 0.012 || Math.abs(crack(y + 300, x) - 0.42) < 0.009 ? GAP : SHEET[clamp(Math.floor(grain(x, y) * 3.4 + dither(x, y) - 0.7), 0, 3)]);
      const l = light(before[i * 4], before[i * 4 + 1], before[i * 4 + 2]);
      put(o, s.edge[i] === 2 ? GAP : SNOW[clamp(Math.floor((1 - l) * 3.6 + fine(x, y) * 1.4 + dither(x, y) - 1.3), 0, 3)]);
    });
    const SOUTH = w.project([0, 43.6])[1], man = { n: "caveman0", ...beside(w, home.x - 4, home.y + 3, 30, 20, 20), reach: 26 }, fire = { x: man.x + 13, y: man.y + 1 };
    let t = 0, rubs = 0, lit = 0, melt = 0, edge = -20;
    const front = (x) => edge + Math.sin(x * 0.071) * 7 + Math.sin(x * 0.023 + 2) * 13 + Math.sin(x * 0.19 + 1) * 3;
    const cold = (x, y) => y < front(x) && Math.hypot(x - fire.x, (y - fire.y) * 1.15) > melt;
    const skin = {
      has: cold, r: 0, x: 0, y: 0,
      sheet: ((sheet) => (k) => (k ? null : (sheet = sheet || repaint(w.sheet(0), (r, g, b, q, y, o) => (dark(r, g, b) ? put(o, [52, 74, 128]) : put(o, [mix(r, 226, 0.5), mix(g, 240, 0.5), mix(b, 255, 0.5)]))))))(null),
    };
    w.look(home.x - 10, home.y - 40, 1600, w.wide());
    const v = { ...w.view() }, wide = v.w * (v.z / w.wide());
    Object.assign(v, { x: home.x - 10 - wide / 2, w: wide, y0: home.y - 150, y1: home.y + 60 }); // what will be in view in a moment
    const herd = [["mammoth", 0.3, 0.3, 0.0085], ["mammoth", 0.72, 0.44, -0.0075], ["mammoth", 0.08, 0.98, 0.008], ["sabre", 0.55, 0.16, 0.026], ["mammoth", 1.25, 0.36, -0.008], ["mammoth", -0.3, 0.2, 0.009]].map(([n, a, b, pace], i) => ({ kind: n, n: n + "0", x: mix(v.x, v.x + v.w, a), y: mix(v.y0 + 20, v.y1, b), pace, i }));
    herd.forEach((q) => (q.tap = () => (w.shake(q.kind === "sabre" ? 0 : 320), w.say(mouth(q, q.kind === "sabre" ? 18 : 34), q.kind === "sabre" ? words("Meow. I mean: grrr!", "Miau. Vagyis: grrr!") : [words("Törööö!", "Töröröő!"), words("Is this Berlin? Lovely and cool.", "Ez Berlin? Kellemesen hűvös."), words("Nice coat? Thank you, it's mine.", "Tetszik a bundám? Saját.")][q.i % 3], 3000))));
    man.tap = () => {
      if (lit) return;
      rubs++;
      for (let i = 0; i < 3 + rubs * 3; i++) w.spark(fire.x, fire.y - 3, (rnd() - 0.5) * 34, -14 - rnd() * 26, ["#ffd25a", "#ff8a3c", "#fff0b3"][i % 3], 420, 60);
      if (rubs < 5) return w.say(mouth(man, 19), [words("Rub, rub.", "Dörzs, dörzs."), words("It's getting warm!", "Melegszik!"), words("Smoke! I see smoke!", "Füst! Füstöl!"), words("Once more!", "Még egyszer!")][rubs - 1], 1700);
      lit = 1;
      w.shake(200);
      w.burst("sparks", fire.x, fire.y - 6, 60);
      w.say(mouth(man, 19), words("FIRE! I have invented fire!", "TŰZ! Feltaláltam a tüzet!"), 4600);
    };
    const flame = {
      x: fire.x, y: fire.y, front: 1, glow: 1,
      draw() {
        w.dots(fire.x - 5, fire.y - 1, 11, 2, "#5b3a2e");
        w.dots(fire.x - 3, fire.y - 2, 7, 1, "#8a5a3c");
        if (!lit) return;
        for (let i = -4; i <= 4; i++) {
          const h = Math.round((10 - Math.abs(i) * 1.9) * (0.75 + 0.25 * Math.sin(t * 0.017 + i * 2.1)));
          w.dots(fire.x + i, fire.y - 2 - h, 1, h, "#e2483d");
          w.dots(fire.x + i, fire.y - 2 - Math.round(h * 0.66), 1, Math.round(h * 0.66), "#ff9a3c");
          w.dots(fire.x + i, fire.y - 2 - Math.round(h * 0.33), 1, Math.round(h * 0.33), "#ffe27a");
        }
      },
    };
    return {
      skin,
      hides: (q) => q === "me",
      hush: true,
      things: () => [man, flame, ...herd.filter((q) => cold(q.x, q.y - 4))],
      land(ctx, base, vw, vh) {
        const [ox, oy] = w.corner();
        ctx.drawImage(base, ox, oy, vw, vh, 0, 0, vw, vh);
        if (front(ox) < oy - 30 && edge < oy) return;
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(0, 0);
        for (let x = 0; x <= vw; x++) ctx.lineTo(x, Math.round(front(x + ox) - oy)), ctx.lineTo(x + 1, Math.round(front(x + ox) - oy));
        ctx.lineTo(vw, 0);
        ctx.closePath();
        ctx.clip();
        ctx.drawImage(ice, ox, oy, vw, vh, 0, 0, vw, vh);
        ctx.restore();
        // the edge of the glacier, as high as a house
        for (let x = 0; x < vw; x++) {
          const y = Math.round(front(x + ox) - oy), high = 4 + (((x + ox) * 7) % 5 > 2 ? 1 : 0);
          if (y < -8 || y > vh + 4) continue;
          for (const [d, h, c] of [[0, 1, "#ffffff"], [1, high - 2, "#a9d6f0"], [high - 1, 2, "#6fa9d6"], [high + 1, 1, "rgba(18,40,82,.45)"]]) (ctx.fillStyle = c), ctx.fillRect(x, y + d, 1, h);
        }
        if (!melt) return;
        ctx.save();
        ctx.beginPath();
        ctx.ellipse(fire.x - ox, fire.y - oy, melt, melt / 1.15, 0, 0, 6.284);
        ctx.clip();
        ctx.drawImage(base, ox, oy, vw, vh, 0, 0, vw, vh);
        ctx.restore();
        const n = Math.min(900, Math.floor(melt * 5));
        for (let i = 0; i < n; i++) {
          const a = (i / n) * 6.284, x = fire.x + Math.cos(a) * melt, y = fire.y + (Math.sin(a) * melt) / 1.15;
          if (y < front(x)) (ctx.fillStyle = i % 3 ? "#e6f6ff" : "#8fdcf0"), ctx.fillRect(Math.round(x - ox), Math.round(y - oy), 2, 2);
        }
      },
      over(ctx, vw, vh) {
        // a blizzard
        const [ox, oy] = w.corner(), k = part(t, 600, 5000) * (1 - part(melt, 40, 200));
        for (let i = 0; i < 150 * k; i++) {
          const f = 0.6 + ((i * 37) % 10) / 14, x = wrap(i * 53.7 + t * 0.075 * f - ox, vw), y = wrap(i * 97.3 + t * 0.045 * f - oy, vh);
          ctx.fillStyle = i % 4 ? "#ffffff" : "#9fc4e6";
          ctx.fillRect(Math.round(x), Math.round(y), i % 3 ? 2 : 1, 1);
        }
      },
      step(dt) {
        const last = t;
        t += dt;
        if (!lit) edge = mix(-20, SOUTH, easeOut(part(t, 300, 11000)));
        if (at(last, t, 2600)) w.say(mouth(man, 19), words("Brrr! Is it just me?", "Brrr! Csak én fázom?"), 3400);
        if (at(last, t, 11500)) w.say(mouth(man, 19), words("Help me rub these two sticks!", "Segíts dörzsölni ezt a két botot!"), 5200);
        man.n = turn("caveman", lit ? 320 : 700, 2, t);
        if (lit) man.up = Math.abs(Math.sin(t * 0.009)) * 5;
        for (const q of herd) {
          q.x += q.pace * dt;
          q.flip = q.pace < 0;
          q.n = turn(q.kind, q.kind === "sabre" ? 150 : 420, 2, t + q.i * 130);
          if (q.x < v.x - 90) q.pace = Math.abs(q.pace);
          if (q.x > v.x + v.w + 90) q.pace = -Math.abs(q.pace);
        }
        if (t > 60000 && !lit) (rubs = 4), man.tap();
        if (lit) {
          lit += dt;
          if (lit > 700) melt += dt * (0.045 + melt * 0.0007);
          if (at(lit - dt, lit, 7400)) w.say(mouth(man, 19), words("Oh. Sorry about the glaciers.", "Hoppá. Bocs a gleccserekért."), 4200);
          if (melt > 760) return w.puff(man.x, man.y - 8, 1), w.puff(me.x, me.y - 8, 1), false;
        }
        return true;
      },
    };
  };

  /* Somebody has left the tap running. */
  H.flood = (w) => {
    const s = survey(w), { W, rnd } = w, home = w.byId.get("home"), hill = noise(rnd, 17), n = W.w * W.h, height = new Uint8Array(n), LIMIT = 96, layers = Array.from({ length: LIMIT + 1 }, () => []);
    const PEAKS = [[9.8, 46.6, 34], [13, 47.1, 30], [6.8, 45.6, 30], [0.5, 42.7, 24], [24.4, 45.6, 26], [20, 49.2, 26], [23.5, 48.5, 20], [8, 61.5, 30], [13.5, 65, 26], [13.6, 42.6, 20], [20.6, 42.4, 22], [-4, 57, 18], [35, 38.6, 40], [43, 42.4, 34], [-4, 40.4, 26], [3, 45.2, 20]].map(([a, b, h]) => [...w.project([a, b]), h]);
    for (let i = 0, y = 0; y < W.h; y++)
      for (let x = 0; x < W.w; x++, i++) {
        if (!s.own[i]) continue;
        let h = s.toSea[i] / 3 + hill(x, y) * 13;
        for (const [px, py, top] of PEAKS) h += top * Math.max(0, 1 - Math.hypot(x - px, (y - py) * 1.3) / (top * 1.1));
        height[i] = clamp(Math.round(h * 0.9), 1, LIMIT);
        layers[height[i]].push(i);
      }
    const [water, x] = canvas(W.w, W.h), SEA = window.SEASONS.sea[w.season()], deep = rgb(SEA), pale = hex(deep.map((v) => Math.min(255, v * 1.12 + 16)));
    let t = 0, level = 0, painted = 0, off = 0, squeaks = 0, glad = false, late = 0;
    const wet = (a, b) => height[clamp(Math.round(b), 0, W.h - 1) * W.w + clamp(Math.round(a), 0, W.w - 1)] <= painted, v0 = w.view(), [wide] = w.size("faucet0");
    const tap = { n: "faucet0", x: 0, y: 0, reach: 30 }, duck = { n: "duck0", x: mix(v0.x0, v0.x1, 0.46), y: mix(v0.y0, v0.y1, 0.27), reach: 26 }, SPOUT = [18, 0]; // where the water leaves it
    const close = () => ((off = 1), (tap.n = "faucetoff"), w.shake(200), w.say(mouth(tap, 40), words("There. Was that so hard?", "Na. Olyan nehéz volt?"), 4200));
    tap.tap = () => {
      if (off) return;
      w.burst("rain", tap.x + SPOUT[0], tap.y + SPOUT[1], 14);
      if (++squeaks < 3) w.say(mouth(tap, 40), squeaks === 1 ? words("Squeak.", "Nyik.") : words("Squeeeak!", "Nyiiikk!"), 1500);
      else close();
    };
    duck.tap = () => (w.ring(duck.x, duck.y), w.say(mouth(duck, 24), off ? words("Quack? Where did it go?", "Háp? Hová lett a víz?") : words("Quack! Best day ever.", "Háp! Életem legjobb napja."), 2600));
    const swims = () => !s.own[Math.round(duck.y) * W.w + Math.round(duck.x)] || (painted > 0 && wet(duck.x, duck.y));
    const near = () => Object.assign(tap, { x: Math.round(w.view().x + wide / 2) - 1, y: Math.round(mix(w.view().y0, w.view().y1, 0.4)) });
    near();
    return {
      land(ctx, base, vw, vh) {
        const [ox, oy] = w.corner();
        ctx.drawImage(base, ox, oy, vw, vh, 0, 0, vw, vh);
        if (painted) ctx.drawImage(water, ox, oy, vw, vh, 0, 0, vw, vh);
      },
      ground() {
        for (const m of w.markers) if (m.up && m.kind !== "cruise" && painted && wet(m.x, m.y)) w.dots(m.x - m.w / 2 + 1 + Math.round(Math.sin(t * 0.0009 + m.x) * 2), m.y, m.w - 2, 1, "#e6fbf6");
        if (swims()) w.dots(duck.x - 13, duck.y, 26, 1, "#e6fbf6");
      },
      bend(a, b, who) {
        if (!painted || !who || who.kind === "cruise" || who.line || !wet(a, b)) return [0, 0, 0];
        return [Math.sin(t * 0.0009 + a) * 2, Math.round(Math.sin(t * 0.0019 + a * 0.3)) + 1, Math.sin(t * 0.0013 + a) * 0.08];
      },
      things: () => (swims() || off ? [duck] : []),
      above: () => [tap],
      hush: true,
      over() {
        w.lit(0.45, () => this.stream());
      },
      stream() {
        // the stream, down to where it hits the map
        if (off > 400) return;
        const sx = tap.x + SPOUT[0], sy = tap.y + SPOUT[1], long = 40;
        for (let i = 0; i < long; i++) for (const [d, k, c] of [[-5, 12, "#23204a"], [-4, 10, "#4fb0d8"], [-3, 6, "#8fdcf0"], [-2, 2, "#ffffff"]]) w.dots(sx + d + (d === -2 ? Math.round(Math.sin((i + t * 0.05) * 0.6) * 2) : 0), sy + i, k, 1, c);
        for (let i = 0; i < 12; i++) w.dots(sx - 15 + ((i * 41 + Math.floor(t / 60) * 17) % 30), sy + long - 3 - ((i * 13 + Math.floor(t / 60) * 7) % 7), 2, 2, i % 2 ? "#ffffff" : "#c8f2fb");
      },
      step(dt) {
        const last = t;
        t += dt;
        near();
        if (!off) {
          tap.n = turn("faucet", 170, 2, t);
          level = Math.min(LIMIT - 8, level + dt * 0.0024);
          if (at(last, t, 7000)) w.say("me", words("Turn it off! Turn it off!", "Zárd el! Zárd el!"), 3600);
          if (t > 58000) close();
        } else {
          off += dt;
          if (off > 900) level = Math.max(0, level - dt * 0.026);
        }
        const to = Math.floor(level);
        for (; painted < to; painted++) {
          x.fillStyle = SEA;
          for (const i of layers[painted]) x.fillRect(i % W.w, (i / W.w) | 0, 1, 1);
          x.fillStyle = "#5fb4c6";
          for (const i of layers[painted]) if ((i * 7 + ((i / W.w) | 0) * 13) % 223 === 0) x.fillRect(i % W.w, (i / W.w) | 0, 3, 1);
          x.fillStyle = pale;
          for (const i of layers[painted + 1]) x.fillRect(i % W.w, (i / W.w) | 0, 1, 1);
        }
        for (; painted > to; painted--) for (const i of layers[painted + 1].concat(layers[painted])) x.clearRect(i % W.w, (i / W.w) | 0, 1, 1);
        if (!glad && wet(home.x, home.y)) (glad = true), w.say("home", words("At last! Hungary has a sea!", "Végre! Magyar tenger!"), 5200);
        duck.n = turn("duck", 520, 2, t);
        if (!off) duck.x += Math.sin(t * 0.0004) * dt * 0.004;
        if (off && !painted) {
          late += dt;
          if (at(late - dt, late, 300)) w.say(mouth(duck, 24), words("Quack?", "Háp?"), 2600);
          if (late > 6500) return w.puff(duck.x, duck.y - 10, 1), false;
        }
        return true;
      },
    };
  };

  /* Somebody has switched off gravity. */
  H.weightless = (w) => {
    const me = w.me, rnd = w.rnd, cody = w.scenery.find((q) => q.f[0] === "cody0"), own = new Map(), END = 30000, drops = [];
    const self = { n: "astro0", x: me.x, y: me.y, reach: 26 }, dog = cody && { n: "cosmocody", x: cody.x, y: cody.y, reach: 26 };
    let t = 0;
    const of = (q) => own.get(q) || own.set(q, { p: rnd() * 6.283, v: 0.6 + rnd() * 0.8, high: 14 + rnd() * 24, spin: 0, a: 0 }).get(q);
    /* how far off the ground: up slowly, then down like a stone, and one small hop */
    const lift = () => (t < END ? ease(part(t, 600, 4800)) : ((k) => (k < 1 ? 1 - k * k : k < 1.6 ? Math.sin(((k - 1) / 0.6) * Math.PI) * 0.16 : 0))((t - END) / 520));
    const float = (q) => ((o, k) => [Math.sin(t * 0.0005 * o.v + o.p) * 7 * k, (-o.high + Math.sin(t * 0.0011 * o.v + o.p) * 5) * k, (Math.sin(t * 0.0006 * o.v + o.p) * 0.35 + o.a) * k])(of(q), lift());
    const ride = (q) => ((f) => Object.assign(q, { dx: f[0], up: -f[1], turn: f[2] }))(float(q));
    const SAY = [words("Wheee!", "Hűűű!"), words("I can see my postcard from here!", "Innen látom a képeslapomat!"), words("Is this in the travel insurance?", "Erre vonatkozik az utasbiztosítás?"), words("Who's holding my foundations?", "Kinél van az alapom?")];
    let said = 0;
    w.night(true); // the stars lie deeper then; by day it works, too
    self.tap = () => ((of(self).spin = 0.012), w.say(mouth(self, 20), words("One small step… woah!", "Kis lépés egy… hűha!"), 2800));
    if (dog) dog.tap = () => ((of(dog).spin = -0.014), w.say(mouth(dog, 15), words("Woooof.", "Vaaaú."), 2200));
    return {
      floats: true,
      hides: (q) => q === "me" || q === cody,
      bend: (x, y, q) => (q && q !== "me" && !q.line ? float(q) : [0, 0, 0]),
      things: () => [self, dog].filter(Boolean).map((q) => (ride(q), { ...q, x: q.x + q.dx, tap: q.tap })),
      ground() {
        // their shadows stay behind
        const k = lift();
        if (k > 0.05) for (const m of w.markers) if (m.up && m.kind !== "cruise") w.dots(m.x - m.w * 0.34, m.y - 1, Math.round(m.w * 0.68), 2, "rgba(8,10,40,.45)");
      },
      over() {
        for (const q of drops) {
          const r = q.r + (Math.sin(t * 0.004 + q.p) > 0.4 ? 1 : 0);
          w.dots(q.x - r, q.y - r + 1, r * 2 + 1, r * 2 - 1, "#4fb0d8");
          w.dots(q.x - r + 1, q.y - r, r * 2 - 1, r * 2 + 1, "#4fb0d8");
          w.dots(q.x - r + 1, q.y - r + 1, r, r, "#c8f2fb");
        }
      },
      tap(p) {
        // everything can be pushed
        for (const m of w.markers) {
          if (!m.up) continue;
          const [dx, dy] = float(m), x = m.x + dx, y = m.y + dy - m.h / 2;
          if (Math.abs(p.x - x) > m.w / 2 + 6 || Math.abs(p.y - y) > m.h / 2 + 6) continue;
          of(m).spin = (p.x < x ? 1 : -1) * 0.013;
          of(m).high += 6;
          w.burst("sparks", x, y, 8);
          w.say(m.id, SAY[said++ % SAY.length], 2600);
          return true;
        }
        return true;
      },
      step(dt) {
        const last = t;
        t += dt;
        for (const o of own.values()) (o.a += o.spin * dt), (o.spin *= Math.pow(0.35, dt / 1000));
        Object.assign(self, { n: turn("astro", 700, 2, t) });
        if (t > 2500 && t < END - 4000 && drops.length < 46 && rnd() < dt / 170) {
          const v = w.view(), x = v.x + rnd() * v.w, y = v.y + rnd() * v.h;
          if (!w.ids()[Math.round(clamp(y, 0, w.W.h - 1)) * w.W.w + Math.round(clamp(x, 0, w.W.w - 1))]) drops.push({ x, y, r: rnd() < 0.3 ? 2 : 1, p: rnd() * 6, v: 0.004 + rnd() * 0.008, to: y });
        }
        for (let i = drops.length - 1; i >= 0; i--) {
          const q = drops[i];
          if (t < END) (q.y -= q.v * dt), (q.x += Math.sin(t * 0.001 + q.p) * dt * 0.004);
          else if ((q.y += dt * 0.12) > q.to) w.ring(q.x, q.to), drops.splice(i, 1);
        }
        if (at(last, t, 3400)) w.say(mouth({ get x() { return self.x + (self.dx || 0); }, get y() { return self.y - (self.up || 0); } }, 20), words("Er… where is the floor going?", "Izé… hová megy a padló?"), 3600);
        if (at(last, t, END - 2600)) w.say("home", words("Found the switch! Hold on tight.", "Megvan a kapcsoló! Kapaszkodj!"), 3000);
        if (at(last, t, END + 520)) {
          w.shake(700);
          for (const m of w.markers) if (m.up) for (const d of [-0.4, 0.4]) w.puff(m.x + m.w * d, m.y - 1);
          for (const o of own.values()) o.a = o.spin = 0;
        }
        if (at(last, t, END + 1500)) w.say("home", words("Is everybody still in one piece?", "Mindenki egyben van?"), 3400);
        return t < END + 5000;
      },
    };
  };

  /* ================================================================== long ago */

  /* 66 million years ago. It doesn't end well. */
  H.dinosaurs = (w) => {
    const s = survey(w), { W, rnd } = w, home = w.byId.get("home"), grove = noise(rnd, 11), swamp = noise(rnd, 27), v0 = w.view(), HIT = 27000, BIG = 36500;
    const JUNGLE = ["#7cbf4e", "#5aa845", "#3f9142", "#2c743c", "#215c36"].map(rgb), SAND = rgb("#e8d79a"), WATER = ["#2a9d9b", "#35b0a6", "#59c9b4", "#9be3c9"].map(rgb);
    const ground = painted(w, (i, x, y, o) => {
      const d = s.toSea[i] / 3, island = 2 + swamp(x, y) * 7; // Europe was a bunch of islands then
      if (!s.own[i] || d < island) {
        const k = s.own[i] ? 3 - (d < island - 2 ? 1 : 0) : s.toLand[i] < 12 ? 1 : 0;
        return void put(o, WATER[k], (x + y * 3) % 23 === 0 && !k ? 1.14 : 1);
      }
      if (d < island + 1.6) return void put(o, SAND);
      const n = grove(x, y) + (grove(y * 3, x * 3) - 0.5) * 0.4, q = clamp(Math.floor(n * 5 + dither(x, y) * 0.9 - 0.5), 0, 4);
      put(o, JUNGLE[q], (x * 7 + y * 13) % 11 === 0 ? 0.86 : 1);
    });
    const skin = dress(w, home, ground), wet = (x, y) => ((i) => !s.own[i] || s.toSea[i] / 3 < 6)(clamp(Math.round(y), 0, W.h - 1) * W.w + clamp(Math.round(x), 0, W.w - 1));
    const inView = (a, b) => ({ x: mix(v0.x + 8, v0.x + v0.w - 8, a), y: mix(v0.y0 + 40, v0.y1, b) });
    function ashore(p) {
      for (let r = 0; r < 120; r += 5) for (let i = 0; i < 12; i++) {
        const x = p.x + Math.cos(i * 0.524) * r, y = p.y + Math.sin(i * 0.524) * r;
        if (![-24, 0, 24].some((d) => wet(x + d, y))) return { x, y };
      }
      return p;
    }
    const herd = [["longneck", 0.3, 0.32, 0.0065], ["longneck", 0.72, 0.98, -0.006], ["rex", 0.66, 0.3, -0.017], ["threehorn", 0.24, 0.62, 0.01], ["threehorn", 0.8, 0.62, -0.009], ["rex", 0.1, 0.86, 0.015], ["longneck", 1.5, 0.5, -0.006], ["threehorn", -0.4, 0.4, 0.01]].map(([kind, a, b, pace], i) => ({ kind, n: kind + "0", ...ashore(inView(a, b)), pace, i }));
    const SAY = { longneck: [words("Mmmh. Leaves.", "Mmm. Levél."), words("What's the weather like down there?", "Milyen odalent az idő?")], rex: [words("ROAR! …Sorry. Habit.", "HRRR! …Bocs. Megszokás."), words("High five? Oh. Never mind.", "Pacsi? Ja. Hagyjuk.")], threehorn: [words("Three horns, no brakes.", "Három szarv, semmi fék."), words("Snort.", "Hrmpf.")] };
    herd.forEach((q) => (q.tap = () => (w.shake(q.kind === "threehorn" ? 160 : 380), w.say(mouth(q, w.size(q.n)[1]), SAY[q.kind][(q.k = (q.k || 0) + 1) % 2], 2800))));
    const nests = [0.2, 0.52, 0.86].map((a, i) => ({ n: "hatch0", ...ashore(inView(a, [0.78, 0.5, 0.42][i])), k: 0, reach: 20 }));
    nests.forEach((q) => (q.tap = () => {
      q.k = Math.min(2, q.k + 1);
      q.n = "hatch" + q.k;
      w.burst("sparks", q.x, q.y - 7, 10);
      w.say(mouth(q, 14), q.k === 1 ? words("Knock knock.", "Kopp, kopp.") : words("Mama?", "Mama?"), 2200);
    }));
    const hills = [w.project([-19, 64.6]), w.project([15.2, 37.8]), [home.x + 58, home.y - 48], [home.x - 78, home.y - 52]].map(([x, y]) => ({ n: "volcano0", glow: 0.75, x: Math.round(x), y: Math.round(y) })), ferns = spread(w, 60, 14, 12, 17).map((p) => ({ ...p, n: "fern" })), flyers = [];
    const rain = Array.from({ length: 10 }, (_, i) => ({ ...inView(rnd(), 0.05 + rnd() * 0.95), when: HIT + 700 + i * 780 + rnd() * 300 })), big = { x: home.x - 30, y: home.y + 34, when: BIG, big: true }, craters = [], baby = { n: "hatch2", ...beside(w, home.x, home.y + 5, 16, 16, 20), reach: 24 };
    let t = 0, flash = 0, after = 0, next = 3000;
    baby.tap = () => (w.burst("hearts", baby.x, baby.y - 10, 16), w.say(mouth(baby, 14), [words("Mama?", "Mama?"), words("Mama! Mama! Mama!", "Mama! Mama! Mama!")][Math.floor(rnd() * 2)], 2400));
    const play = {
      skin,
      alone: true,
      hides: () => play.alone,
      ground() {
        hem(w, skin, ["#7cbf4e", "#ffd25a", "#2c743c"]);
        for (const c of craters) w.put({ glow: 0.6, n: "crater", x: c.x, y: c.y + 7 });
      },
      things: () => (after ? [baby] : [...hills, ...ferns, ...nests, ...herd].filter((q) => Math.hypot(q.x - skin.x, q.y - skin.y) < skin.r)),
      above: () => (after ? [] : [...flyers, ...[...rain, big].filter((m) => t > m.when - 1300 && t < m.when).map((m) => {
        const k = (m.when - t) / 1300;
        return { glow: 1, n: turn("meteor", 90, 2, t), x: m.x - k * 150, y: m.y - k * 190 + 10 };
      })]),
      over(ctx, vw, vh) {
        const glow = after ? 0 : part(t, HIT - 3500, HIT + 1500) * 0.36;
        if (glow) (ctx.globalCompositeOperation = "multiply"), (ctx.fillStyle = `rgba(255,120,60,${glow.toFixed(3)})`), ctx.fillRect(0, 0, vw, vh), (ctx.globalCompositeOperation = "source-over");
        if (flash > 0) (ctx.fillStyle = `rgba(255,248,226,${Math.min(1, flash).toFixed(3)})`), ctx.fillRect(0, 0, vw, vh);
      },
      step(dt) {
        const last = t;
        t += dt;
        flash = Math.max(0, flash - dt / (after ? 1100 : 240));
        if (after) {
          after += dt;
          if (at(after - dt, after, 2400)) w.say(mouth(baby, 14), words("Mama?", "Mama?"), 3200);
          if (at(after - dt, after, 6200)) w.say("me", words("Can we keep him? Cody won't mind.", "Megtarthatjuk? Codyt nem zavarja."), 4600);
          baby.up = Math.max(0, Math.sin(after * 0.006)) * 3;
          return true; // the craters stay for this visit, and so does he
        }
        skin.grow(dt);
        const panic = t > HIT ? 3.2 : 1;
        for (const q of herd) {
          const step = q.pace * dt * panic;
          if (wet(q.x + Math.sign(step) * 24, q.y) && panic === 1) q.pace = -q.pace;
          else q.x += step;
          q.flip = q.pace < 0;
          q.n = turn(q.kind, ({ longneck: 460, rex: 210, threehorn: 280 })[q.kind] / panic, 2, t + q.i * 90);
          if (q.x < v0.x - 70) q.pace = Math.abs(q.pace);
          if (q.x > v0.x + v0.w + 70) q.pace = -Math.abs(q.pace);
        }
        for (const q of hills) {
          q.n = turn("volcano", 380, 2, t + q.x);
          if (rnd() < dt / 420) w.puff(q.x + rnd() * 4 - 2, q.y - 33);
          if (rnd() < dt / 260) w.spark(q.x, q.y - 32, (rnd() - 0.5) * 26, -18 - rnd() * 18, rnd() < 0.5 ? "#ff8a3c" : "#ffd25a", 800, 44);
        }
        for (const q of nests) if (!q.k) q.x += Math.sin(t * 0.03 + q.y) * (Math.sin(t * 0.001 + q.x) > 0.7 ? 0.25 : 0);
        if ((next -= dt) < 0) {
          const v = w.view();
          next = 7000;
          flyers.push({ n: "flyer0", x: v.x - 20, y: mix(v.y0 + 10, v.y1, rnd()), up: 26 });
        }
        for (let i = flyers.length - 1; i >= 0; i--) {
          const q = flyers[i];
          q.x += dt * 0.036;
          q.up = 26 + Math.sin(t * 0.002) * 4;
          q.n = Math.sin(t * 0.008) > 0 ? "flyer0" : "flyer1";
          if (q.x > w.view().x + w.view().w + 30) flyers.splice(i, 1);
        }
        if (at(last, t, HIT - 3400)) w.say(mouth(herd[2], 34), words("What's that light in the sky?", "Mi az a fény ott fent?"), 3200);
        for (const m of [...rain, big])
          if (at(last, t, m.when)) {
            craters.push(m);
            w.shake(m.big ? 1600 : 380);
            flash = m.big ? 1.9 : 0.4;
            w.burst("sparks", m.x, m.y, m.big ? 90 : 30);
            w.burst("sand", m.x, m.y, m.big ? 80 : 24);
            for (const d of [-10, 0, 10]) w.puff(m.x + d, m.y - 2, 1);
            if (m.big) (after = 1), (skin.r = 0), (play.alone = false), w.name(words("66 million years later", "66 millió évvel később"), 5000);
          }
        return true;
      },
    };
    return play;
  };

  /* The sky-high tree of the Hungarian tale, and the little swineherd who climbs it. */
  H.skytree = (w) => {
    const home = w.byId.get("home"), rnd = w.rnd, x = home.x + 46, y = home.y + 24, [, piece] = w.size("trunk0"), [, crown] = w.size("treetop"), PIECES = 11, HIGH = PIECES * piece, fell = [];
    const boughs = [[1.7, "L"], [2.9, "R"], [4.3, "L"], [5.6, "R"], [7.1, "L"], [8.4, "R"], [9.6, "L"]].map(([k, side]) => ({ k: k * piece, side })), boy = { n: "climber0", x, y: y - 6, reach: 26 };
    let t = 0, high = 0, climb = 0, top = false, over = 0, apples = 0;
    const SAY = [words("An apple of youth! Don't eat it, you're young enough.", "Fiatalság almája! Te ne edd meg, elég fiatal vagy."), words("Another one! For the king.", "Még egy! Ez a királyé."), words("The third one is for Cody.", "A harmadik Codyé.")];
    const head = { n: "treetop", x, y: 0, reach: 40 };
    w.look(x - 14, y - 74, 1500, w.wide());
    head.tap = () => {
      if (!top || over) return;
      fell.push({ n: "goldapple", x: x + (rnd() - 0.5) * 80, y: 0, from: head.y - 20, t: 0, i: apples++ });
      w.shake(120);
      w.burst("leaves", x, head.y - crown / 2, 26);
    };
    boy.tap = () => w.say(mouth(boy, 18), climb ? words("Don't look down. Don't look down.", "Ne nézz le. Ne nézz le!") : words("How high can it be?", "Milyen magas lehet?"), 2600);
    const [bw] = w.size("branchL");
    return {
      above() {
        const list = [{ n: "roots", x, y: y + 3 }], show = Math.floor(high / piece);
        for (let i = 0; i <= show && i < PIECES; i++) list.push({ n: "trunk" + (i % 2), x, y: y - i * piece, rows: i === show ? high - i * piece : undefined });
        for (const b of boughs) if (high > b.k + 14) {
          const k = Math.min(1, (high - b.k - 14) / 26), dy = Math.round(Math.sin(t * 0.0013 + b.k) * 1);
          list.push({ n: "branch" + b.side, x: x + (b.side === "L" ? -1 : 1) * (bw / 2 + 11 - (1 - k) * 20), y: y - b.k + dy, alpha: k < 0.3 ? 0 : 1 });
        }
        head.y = y - high + 8;
        if (high > 26) list.push(head);
        if (climb && !over) list.push(boy);
        return [...list, ...fell.map((q) => ({ ...q, turn: q.t < 900 ? q.t * 0.01 : 0 }))];
      },
      things: () => (climb ? [] : t > 900 ? [boy] : []),
      step(dt) {
        const last = t;
        t += dt;
        if (over) {
          over += dt;
          high = HIGH * (1 - ease(part(over, 1200, 4600)));
          if (over < 4600) w.rnd() < dt / 120 && w.burst("leaves", x, y - high - 20, 6);
          return over < 5200 || (w.puff(x, y - 6, 1), false);
        }
        if (at(last, t, 1500)) w.say("home", words("Who planted that?", "Ezt meg ki ültette?"), 3000);
        if (t > 1500 && high < HIGH) {
          high = HIGH * easeOut(part(t, 1500, 10500));
          if (Math.floor(t / 160) !== Math.floor(last / 160)) w.shake(120), w.puff(x + (rnd() - 0.5) * 40, y);
        }
        if (at(last, t, 5200)) w.look(x - 10, y - HIGH * 0.52, 5200);
        if (at(last, t, 3000)) climb = 0.001;
        if (climb) {
          climb += dt * 0.027;
          const h = Math.min(climb, high - 6, HIGH - 12);
          Object.assign(boy, { x: x + Math.sin(climb * 0.05) * 5, y: y - h, n: turn("climber", 260, 2, t) });
          if (!top && h >= HIGH - 13) (top = true), w.say({ ...mouth(boy, 18), below: true }, words("There's a castle up here! It turns on a duck's leg!", "Itt egy vár van! Kacsalábon forog!"), 5000);
        }
        if (at(last, t, 12000)) w.look(x - 10, y - HIGH + 20, 2600), w.say({ ...mouth({ x, get y() { return head.y; } }, 14), below: true }, words("Shake me! There are golden apples.", "Rázz meg! Aranyalma terem rajtam."), 5000);
        if (!top && t > 12500) top = true;
        for (const q of fell) {
          q.t += dt;
          const k = part(q.t, 0, 1500);
          q.y = mix(q.from, y + 12 + (q.i % 3) * 5, k * k);
          if (at(q.t - dt, q.t, 1500)) w.burst("sparks", q.x, q.y - 4, 24), w.look(q.x, q.y - 40, 900), w.say(mouth(q, 10), SAY[Math.min(2, q.i)], 4200);
        }
        if ((apples >= 3 && fell[2].t > 5200) || t > 60000) (over = 1), w.look(x - 10, y - 60, 1500), w.say(mouth(boy, 18), words("Going down!", "Megyek lefelé!"), 2600);
        return true;
      },
    };
  };

  /* ================================================================== the end of the world, twice */

  /* Ragnarök. The giant has got the address wrong. */
  H.ragnarok = (w) => {
    const { W, rnd } = w, home = w.byId.get("home"), [wide, tall] = w.size("titan"), gx = home.x - 80, gy = home.y - 78, start = { x: gx + 44, y: gy }; // there his axe comes down
    // the crack: from the top of the map through his axe down to the sea in the south
    const way = new Int16Array(W.h), jag = noise(rnd, 9), bow = noise(rnd, 60);
    for (let y = 0; y < W.h; y++) way[y] = Math.round(start.x + (bow(3, y) - bow(3, start.y)) * 90 + (jag(7, y) - 0.5) * 17 + (y % 7 < 3 ? 1 : 0));
    const halves = [0, 1].map(() => canvas(W.w, W.h));
    function tear() {
      halves.forEach(([, x], side) => {
        x.clearRect(0, 0, W.w, W.h);
        x.drawImage(w.base, 0, 0);
        for (let y = 0; y < W.h; y++) {
          side ? x.clearRect(0, y, way[y], 1) : x.clearRect(way[y], y, W.w, 1);
          // earth and rock along the edge
          for (const [d, c2] of [[0, "#2b1a1f"], [1, "#6b4327"], [2, "#8e5f38"], [3, y % 5 < 2 ? "#a97b4c" : "#8e5f38"]]) (x.fillStyle = c2), x.fillRect(side ? way[y] + d : way[y] - 1 - d, y, 1, 1);
        }
      });
    }
    let t = 0, gap = 0, long = 0, phase = "rise", asked = 0;
    const man = { n: "titan", glow: 0.5, x: gx, y: gy, rows: 0, reach: 30 }, plasters = [];
    const patch = (y) => plasters.push({ n: "plaster", x: way[y], y: y + 6, when: 21500 + plasters.length * 300, turn: (rnd() - 0.5) * 0.5 });
    for (let y = Math.round(start.y) + 18; y < W.h - 60; y += 27) patch(y);
    for (let y = Math.round(start.y) - 12; y > 40; y -= 31) patch(y);
    // lumps of earth where he has come out of the ground
    const rubble = Array.from({ length: 40 }, (_, i) => ({ x: Math.round(gx + (((i * 17) % 40) / 39 - 0.5) * wide * 0.74 + (rnd() - 0.5) * 3), y: gy + 1 + Math.round(rnd() * 4), r: 3 + Math.floor(rnd() * 5), c: [["#6b4327", "#8e5f38"], ["#7a6a5c", "#a39282"], ["#5a3b24", "#7d5733"]][i % 3] })).sort((a, b) => a.y - b.y), earth = {
      x: gx, y: gy, front: 1,
      draw() {
        const k = Math.min(1, man.rows / 30);
        for (const q of rubble) {
          const high = Math.round(q.r * 1.2 * k), half = (j) => Math.round(q.r * Math.sqrt(1 - Math.pow(j / (q.r * 1.2 + 1), 2)));
          for (let j = -1; j <= high; j++) w.dots(q.x - half(Math.max(0, j - 1)) - 1, q.y - j, half(Math.max(0, j - 1)) * 2 + 2, 1, "#23204a");
          for (let j = 0; j < high; j++) w.dots(q.x - half(j), q.y - j, half(j) * 2, 1, q.c[0]), w.dots(q.x - half(j), q.y - j, half(j), 1, j > high * 0.35 ? q.c[1] : q.c[0]);
        }
      },
    };
    const AXE = 9200, OOPS = 13600, FIX = 18200, DOWN = 27500, POKE = [words("Stop that. It tickles.", "Hagyd abba, csikis vagyok!"), words("I am very frightening, you know.", "Pedig nagyon ijesztő vagyok."), words("Is there a bakery here?", "Van itt egy pékség?")];
    man.tap = () => (w.shake(240), w.say(mouth(man, tall - 14), POKE[asked++ % 3], 3000));
    const side = (x, y) => (x < way[clamp(Math.round(y), 0, W.h - 1)] ? -1 : 1), say = (a, ms) => w.say(mouth(man, tall - 16), a, ms);
    w.look(home.x - 46, home.y - 64, 2200, w.wide());
    let rows = 0;
    function lava(ctx, ox, oy) {
      for (let y = 0; y < rows; y++) {
        const m = way[clamp(y + oy, 0, W.h - 1)] - ox, a = Math.sin((y + oy) * 0.13 + t * 0.003) * 2, f = Math.sin((y + oy) * 0.31 - t * 0.006);
        for (const [k, c] of [[0.8, "#4b0f1a"], [0.56, "#a3241c"], [0.36, "#e8542a"], [0.18, f > 0 ? "#ffd25a" : "#ff9a3c"]]) {
          const r = Math.round(gap * k);
          if (r > 0) (ctx.fillStyle = c), ctx.fillRect(Math.round(m + a * (1 - k)) - r, y, r * 2, 1);
        }
      }
    }
    const play = {
      hush: true,
      shade: 0,
      land(ctx, base, vw, vh) {
        const [ox, oy] = w.corner();
        rows = vh;
        if (gap < 0.5) {
          ctx.drawImage(base, ox, oy, vw, vh, 0, 0, vw, vh);
          return;
        }
        // fire down there
        ctx.fillStyle = "#1c0a14";
        ctx.fillRect(0, 0, vw, vh);
        lava(ctx, ox, oy);
        const g = Math.round(gap);
        ctx.drawImage(halves[0][0], ox + g, oy, vw, vh, 0, 0, vw, vh);
        ctx.drawImage(halves[1][0], ox - g, oy, vw, vh, 0, 0, vw, vh);
      },
      ground() {
        if (gap >= 0.5 && w.dark() > 0) (w.ctx.globalAlpha = w.dark()), lava(w.ctx, ...w.corner()), (w.ctx.globalAlpha = 1); // fire needs no lamp
        if (gap < 0.5 && long > 0) {
          // the crack runs south, and north behind his back
          for (let y = Math.max(0, Math.round(start.y - long)); y < Math.min(W.h, start.y + long); y++) w.dots(way[y] - 1, y, 3, 1, "#2b1a1f"), phase === "glued" || w.dots(way[y], y, 1, 1, "#ff8a3c");
        }
        for (const p of plasters) if (t > p.when) w.put(p);
      },
      bend(x, y, who) {
        if (!who || gap < 0.5) return [0, 0, 0];
        const d = side(x, y), near = Math.abs(x - way[clamp(Math.round(y), 0, W.h - 1)]);
        return [d * gap, 0, near < 34 ? d * -0.05 * Math.min(1, gap / 14) + Math.sin(t * 0.004 + x) * 0.03 : 0];
      },
      things: () => (man.rows > 0 ? [man, earth] : []),
      over(ctx, vw, vh) {
        const red = (part(t, 1200, 5200) - part(t, FIX, FIX + 5000)) * 0.4;
        if (red > 0) (ctx.globalCompositeOperation = "multiply"), (ctx.fillStyle = `rgba(255,96,66,${red.toFixed(3)})`), ctx.fillRect(0, 0, vw, vh);
      },
      step(dt) {
        const last = t, is = (ms) => at(last, t, ms);
        t += dt;
        play.shade = 0.55 * (part(t, 1200, 5200) - part(t, FIX, FIX + 4000));
        if (is(400)) w.shake(900), w.say("home", words("Did you hear that?", "Ezt hallottad?"), 2600);
        if (is(2400)) w.shake(1500);
        if (t > 2800 && t < DOWN) man.rows = tall * easeOut(part(t, 2800, 6400));
        if (t > 2800 && t < 6400 && Math.floor(t / 180) !== Math.floor(last / 180)) w.shake(200), w.puff(gx + (rnd() - 0.5) * wide * 0.7, gy - 1, 1);
        if (is(6600)) say(words("RAGNARÖK! THE WORLD ENDS TODAY!", "RAGNARÖK! MA VÉGE A VILÁGNAK!"), 2600);
        if (is(8300)) man.n = "titanup";
        if (is(AXE)) {
          man.n = "titanhit";
          tear();
          w.shake(1700);
          for (let i = 0; i < 60; i++) w.spark(start.x, start.y - 2, (rnd() - 0.5) * 120, -20 - rnd() * 70, ["#ffd25a", "#ff8a3c", "#a97b4c", "#ffffff"][i % 4], 1100, 90);
          for (const d of [-16, 0, 16]) w.puff(start.x + d, start.y, 1);
        }
        if (t > AXE && t < FIX) {
          long = Math.pow(part(t, AXE, AXE + 1300), 1.5) * W.h;
          gap = easeOut(part(t, AXE + 1000, AXE + 3400)) * 21;
          if (gap > 1 && rnd() < dt / 50) {
            const v = w.view(), y = mix(v.y, v.y + v.h, rnd());
            w.spark(way[clamp(Math.round(y), 0, W.h - 1)] + (rnd() - 0.5) * gap, y, (rnd() - 0.5) * 8, -14 - rnd() * 14, rnd() < 0.5 ? "#ffd25a" : "#ff8a3c", 1300);
          }
        }
        if (is(AXE + 2300)) w.say("me", words("Hey! I live there!", "Hé! Én ott lakom!"), 2800);
        if (is(OOPS)) man.n = "titanoops", say(words("Wait. This isn't Asgard?", "Várjunk. Ez nem Asgard?"), 3400);
        if (is(OOPS + 3300)) say(words("Oh dear. Wrong address. So sorry!", "Jaj, rossz cím. Elnézést!"), 3200);
        if (is(FIX)) man.n = "titanfix";
        if (t > FIX && t < FIX + 2600) {
          gap = 21 * (1 - ease(part(t, FIX, FIX + 2400)));
          if (is(FIX + 2300)) (phase = "glued"), (gap = 0), w.shake(500);
        }
        if (t > FIX + 2600) gap = 0;
        for (const p of plasters) if (is(p.when)) w.puff(p.x, p.y - 4);
        if (is(FIX + 3700)) say(words("There. Good as new.", "Tessék. Mintha új volna."), 3600);
        if (is(DOWN - 1200)) say(words("Not a word to my mother.", "Anyukámnak egy szót se!"), 3200);
        if (t > DOWN) {
          man.rows = tall * (1 - ease(part(t, DOWN + 1600, DOWN + 5200)));
          if (t < DOWN + 5200 && t > DOWN + 1600 && Math.floor(t / 260) !== Math.floor(last / 260)) w.puff(gx + (rnd() - 0.5) * wide * 0.6, gy - 1, 1);
        }
        if (is(DOWN + 5400)) plasters.forEach((p) => (p.tap = () => w.say(mouth(p, 10), words("Ouch!", "Au!"), 1400)));
        return true; // the plasters stay for this visit
      },
    };
    play.above = () => (t > DOWN + 5400 ? plasters : []); // now they can be tapped
    return play;
  };

  /* The map has fallen to pieces. Two taps, and two of them change places. */
  H.pieces = (w) => {
    const rnd = w.rnd, v = w.view(), upright = v.y1 - v.y0 > v.x1 - v.x0, cols = upright ? 3 : 4, rows = upright ? 4 : 3, all = cols * rows, [copy, x] = canvas(1, 1);
    const at0 = Array.from({ length: all }, (_, i) => i); // at0[place] = the piece that lies there
    for (let i = 0; i < 6; i++) {
      const a = Math.floor(rnd() * all), b = (a + 1 + Math.floor(rnd() * (all - 1))) % all;
      [at0[a], at0[b]] = [at0[b], at0[a]];
    }
    let t = 0, first = -1, swap = null, done = 0, help = 0;
    const solved = () => at0.every((p, i) => p === i), tilt = Array.from({ length: all }, () => (rnd() - 0.5) * 0.09);
    function change(a, b) {
      swap = { a, b, t: 0 };
      first = -1;
    }
    const box = () => {
      const q = w.view(), x0 = 0, y0 = Math.max(0, Math.round(q.y0 - q.y) - 4), x1 = Math.round(q.w), y1 = Math.round(q.y1 - q.y) + 2;
      return { x: x0, y: y0, w: (x1 - x0) / cols, h: (y1 - y0) / rows };
    };
    return {
      wipe: () => !done,
      tap(p) {
        if (done || t < 2600) return true;
        const b = box(), q = w.view(), a = Math.floor((p.x - q.x - b.x) / b.w), c = Math.floor((p.y - q.y - b.y) / b.h);
        if (a < 0 || c < 0 || a >= cols || c >= rows) return false;
        const i = c * cols + a;
        if (swap) return true;
        if (first < 0) first = i;
        else if (first === i) first = -1;
        else change(first, i);
        return true;
      },
      step(dt) {
        t += dt;
        if (t < 900 && Math.floor(t / 120) !== Math.floor((t - dt) / 120)) w.shake(160);
        if (at(t - dt, t, 1500)) w.shake(500);
        if (at(t - dt, t, 3000)) w.say("me", words("That wasn't me.", "Nem én voltam."), 3000);
        if (swap && (swap.t += dt) > 300) {
          [at0[swap.a], at0[swap.b]] = [at0[swap.b], at0[swap.a]];
          swap = null;
          w.shake(90);
          if (solved()) {
            done = 1;
            w.say("me", words("Good as new. Nobody will notice.", "Mintha új volna. Senki sem veszi észre."), 5200);
            const q = w.view();
            for (let i = 0; i < 9; i++) w.burst("sparks", mix(q.x0, q.x1, rnd()), mix(q.y0, q.y1, rnd()), 14);
          }
        }
        if (!done && !swap && t > 80000 && (help += dt) > 700) {
          // all right, let me
          help = 0;
          const i = at0.findIndex((p, k) => p !== k);
          if (i >= 0) change(i, at0.indexOf(i));
        }
        if (done) return (done += dt) < 900;
        return true;
      },
      over(ctx, vw, vh) {
        const b = box(), [ox, oy] = w.corner(), q = w.view(), sx = q.x - ox, sy = q.y - oy;
        if (copy.width !== vw || copy.height !== vh) (copy.width = vw), (copy.height = vh);
        x.drawImage(ctx.canvas, 0, 0, vw, vh, 0, 0, vw, vh);
        const X = (i) => Math.round(sx + b.x + (i % cols) * b.w), Y = (i) => Math.round(sy + b.y + Math.floor(i / cols) * b.h), fall = part(t, 900, 2300), gone = done ? part(done, 0, 700) : 0;
        // the table underneath
        if (t > 900) {
          ctx.fillStyle = "#5b3a2e";
          ctx.fillRect(0, Y(0), vw, Math.round(b.h * rows));
          ctx.fillStyle = "#6d4a36";
          for (let y = Y(0); y < Y(0) + b.h * rows; y += 9) ctx.fillRect(0, y, vw, 1);
          if (w.dark() > 0) (ctx.fillStyle = `rgba(18,20,62,${(0.6 * w.dark()).toFixed(2)})`), ctx.fillRect(0, Y(0), vw, Math.round(b.h * rows));
        }
        const draw = (piece, px, py, lift, a) => {
          const pw = Math.round(b.w), ph = Math.round(b.h), gap = done ? Math.round(2 * (1 - gone)) : t > 900 ? 2 : 0;
          ctx.save();
          ctx.translate(Math.round(px + pw / 2), Math.round(py + ph / 2 - lift));
          if (a) ctx.rotate(a);
          if (lift) (ctx.fillStyle = "rgba(20,12,10,.45)"), ctx.fillRect(-pw / 2 + 5, -ph / 2 + 5 + lift, pw - 4, ph - 4);
          ctx.fillStyle = w.dark() > 0.5 ? "#8a90c2" : "#fff6df";
          ctx.fillRect(-Math.floor(pw / 2) + gap - 1, -Math.floor(ph / 2) + gap - 1, pw - gap * 2 + 2, ph - gap * 2 + 2);
          ctx.drawImage(copy, X(piece) + gap, Y(piece) + gap, pw - gap * 2, ph - gap * 2, -Math.floor(pw / 2) + gap, -Math.floor(ph / 2) + gap, pw - gap * 2, ph - gap * 2);
          ctx.restore();
        };
        if (t <= 900) {
          // first the cracks
          ctx.fillStyle = "#2b1a1f";
          const k = part(t, 0, 850);
          for (let i = 1; i < cols; i++) ctx.fillRect(X(i), Y(0), 1, Math.round(b.h * rows * k));
          for (let i = 1; i < rows; i++) ctx.fillRect(0, Y(i * cols), Math.round(vw * k), 1);
          return;
        }
        const order = at0.map((piece, i) => ({ piece, i })).sort((a, c) => (a.i === first) - (c.i === first) || (swap ? (a.i === swap.a || a.i === swap.b) - (c.i === swap.a || c.i === swap.b) : 0));
        for (const { piece, i } of order) {
          let px = X(i), py = Y(i), lift = 0, a = done ? tilt[i] * (1 - gone) : tilt[i];
          if (fall < 1) {
            // up into the air, and down somewhere else
            const k = ease(clamp(fall * 1.35 - (i % 5) * 0.08, 0, 1));
            (px = mix(X(piece), X(i), k)), (py = mix(Y(piece), Y(i), k)), (lift = Math.sin(Math.PI * k) * 46), (a = tilt[i] * k + Math.sin(Math.PI * k) * (i % 2 ? 0.7 : -0.7));
          } else if (swap && (i === swap.a || i === swap.b)) {
            const k = ease(swap.t / 300), o = i === swap.a ? swap.b : swap.a;
            (px = mix(X(i), X(o), k)), (py = mix(Y(i), Y(o), k)), (lift = Math.sin(Math.PI * k) * 16);
          } else if (i === first) (lift = 6), (a = Math.sin(t * 0.01) * 0.03);
          draw(piece, px, py, Math.round(lift), Math.abs(a) < 0.004 ? 0 : a);
        }
        if (done) (ctx.fillStyle = `rgba(255,255,255,${(0.7 * (1 - gone)).toFixed(3)})`), ctx.fillRect(0, Y(0), vw, Math.round(b.h * rows));
      },
    };
  };
})();
