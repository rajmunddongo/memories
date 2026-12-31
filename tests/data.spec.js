/* What is written in js/ and what lies in img/ has to fit together. No browser needed. */
const { test, expect } = require("@playwright/test");
const fs = require("fs"), path = require("path");
const { ROOT, read, content } = require("./content");

const there = (f) => fs.existsSync(path.join(ROOT, f)), list = (d) => fs.readdirSync(path.join(ROOT, d));
const { D, S, Y, W, H, M, C, P, B, STAMPS } = content();

const twice = (o, where) => {
  for (const l of ["en", "hu"]) expect(typeof o === "string" ? o : o && o[l], `${where} (${l})`).toMatch(/\S/);
};
const once = (names) => expect(names.filter((n, i) => names.indexOf(n) !== i), "used twice").toEqual([]);
const png = (f) => {
  const b = fs.readFileSync(path.join(ROOT, f));
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
};

test("every postcard has its picture, its landmark and its words", () => {
  once(D.postcards.map((c) => c.id));
  for (const c of D.postcards) {
    expect(png(`img/postcards/${c.id}.png`), c.id).toEqual(c.upright ? [96, 128] : [128, 96]);
    expect([...[...D.landmarks, ...D.hungary, ...D.budapest].map((l) => l.id), D.cruise.id], c.id).toContain(c.landmark);
    twice(c.place, c.id + " place");
    twice(c.alt, c.id + " alt");
    if (c.text && (c.text.en || c.text.hu)) twice(c.text, c.id + " text");
    if (c.photo) expect(there(c.photo), c.photo).toBe(true);
  }
});

test("every country is on the map, with a flag and a stamp", () => {
  once(D.countries.map((c) => c.id));
  for (const c of D.countries) {
    expect(W.names, c.id).toContain(c.map);
    expect(Object.keys(S), c.id).toContain(`flag:${c.map}:0`);
    expect(png(`img/stamps/${c.id}.png`), c.id).toEqual(STAMPS[c.id]);
    twice(c.name, c.id);
  }
  for (const l of D.landmarks) {
    expect(D.countries.map((c) => c.id), l.id).toContain(l.country);
    expect(Object.keys(S), l.id).toContain(l.sprite);
    expect(there(`img/stamps/post-${l.sprite}.png`), l.sprite).toBe(true);
    twice(l.name, l.id);
  }
});

test("the handwriting has a letter for everything written by hand", () => {
  const known = /^[\x20-\x7eáéíóöőúüűÁÉÍÓÖŐÚÜŰ–—‘’“”„•…€\n]*$/;
  for (const t of [...D.postcards, ...D.backpack]) for (const l of ["en", "hu"]) expect((t.text || {})[l] || "", `${t.id} (${l})`).toMatch(known);
});

test("photos tell nobody where and when they were taken", () => {
  for (const f of list("photos")) {
    const b = fs.readFileSync(path.join(ROOT, "photos", f)), parts = [];
    for (let i = 2; b[i] === 0xff && b[i + 1] !== 0xda; i += 2 + b.readUInt16BE(i + 2)) parts.push(b[i + 1]);
    expect(parts.filter((p) => p === 0xe1 || p === 0xed || p === 0xfe), `${f}: Exif, XMP, IPTC or a comment`).toEqual([]);
  }
});

test("the date picks the season", () => {
  for (const [day, season] of [["2026-12-01", "winter"], ["2027-02-28", "winter"], ["2027-03-01", "spring"], ["2027-05-31", "spring"], ["2027-06-01", "summer"], ["2027-08-31", "summer"], ["2027-09-01", "autumn"], ["2027-11-30", "autumn"]]) {
    expect(content({ on: day }).Y.now, day).toBe(season);
    expect(content({ search: "?day=" + day.slice(5) }).Y.now, "asked for " + day).toBe(season);
  }
  expect(content({ on: "2027-07-15", search: "?season=autumn" }).Y.now, "in the address").toBe("autumn");
  expect(content({ on: "2027-07-15", change: (text) => text.replace('season: ""', 'season: "winter"') }).Y.now, "in js/places.js").toBe("winter");
});

test("some days are special", () => {
  for (const [day, what, hello] of [["2026-12-05", "presents", "Boots on the window sill!"], ["2026-12-24", "presents", "Merry Christmas!"], ["2026-12-31", "fireworks", "Happy New Year!"], ["2027-01-01", "fireworks", "Happy New Year!"], ["2027-02-14", "hearts"], ["2027-08-12", "stars"], ["2027-08-20", "fireworks", "Fireworks tonight!"], ["2027-10-31", "halloween", "Trick or treat!"]]) {
    const { days, hello: word } = content({ on: day }).Y;
    expect([days[what], word && word.en], day).toEqual([true, hello]);
  }
  for (const day of ["2026-04-05", "2027-03-28", "2028-04-16", "2029-04-01", "2030-04-21"]) expect(content({ on: day }).Y.hello, day).toEqual({ en: "Happy Easter!", hu: "Kellemes húsvétot!" });
  expect(content({ on: "2027-03-27" }).Y.hello).toBeUndefined();
});

test("everything a season brings has been drawn", () => {
  const code = read("js/map.js"), some = (k) => new RegExp(`\\b${k}\\b`);
  const say = (q, where) => q.say && twice(q.say, where);
  expect(Y.all).toEqual(["winter", "spring", "summer", "autumn"]);
  for (const s of Y.all) {
    for (const f of [`img/world-${s}.png`, `img/lane-${s}.png`, `img/home/street-${s}.png`, `img/home/doorstep-${s}.png`]) expect(there(f), f).toBe(true);
    expect(png(`img/world-${s}.png`)).toEqual([W.w, W.h]);
    expect(Y.scenery[s].filter((q) => q.turns), `somebody turns ${s} into the next season`).toHaveLength(1);
    for (const q of Y.scenery[s]) {
      const where = `${s}: ${q.f[0]}`;
      for (const f of [...q.f, q.up, q.night].filter(Boolean)) expect(Object.keys(S), where).toContain(f);
      if (q.c) expect(W.names, where).toContain(q.c);
      if (q.go) expect(code.slice(code.indexOf("const MOVES"), code.indexOf("const BURSTS")), where).toMatch(some(q.go));
      if (q.burst) expect(code.slice(code.indexOf("const BURSTS"), code.indexOf("const SKY")), where).toMatch(some(q.burst));
      say(q, where);
    }
    expect(Y.guests[s].length, `somebody flies over in ${s}`).toBeGreaterThan(0);
    for (const g of Y.guests[s]) {
      for (const f of g.f) for (const n of g.lang ? [f + ":en", f + ":hu"] : [f]) expect(Object.keys(S), s).toContain(n);
      say(g, g.f[0]);
      if (g.drop) (expect(Object.keys(S)).toContain(g.drop.f), say(g.drop, g.drop.f));
    }
  }
  expect(Y.scenery.spring.filter((q) => q.egg != null).map((q) => q.egg)).toEqual([0, 1, 2, 3, 4, 5]);
});

test("every place has its lamps, whatever the season", () => {
  for (const [places, drawn] of [[D.landmarks, S], [D.hungary, H.sprites], [D.budapest, C.sprites]])
    for (const { sprite } of places)
      for (const n of [sprite, ...Y.all.map((s) => s + ":" + sprite)].filter((n) => drawn[n]))
        expect([drawn["lit:" + n], drawn["lit:" + sprite]].some((q) => q && q[2] === drawn[n][2] && q[3] === drawn[n][3]), n).toBe(true);
});

/* the maps behind the house: which places and jokes are on them, and where their land is */
const INNER = [
  ["Hungary", "img/hungary", D.hungary, H, M, ([x, y]) => x > 16.1 && x < 22.9 && y > 45.7 && y < 48.6, [M.train]],
  ["Budapest", "img/budapest", D.budapest, C, P, ([x, y]) => x > 205 && x < 660 && y > 180 && y < 520, P.lines],
];
test("no place is named twice", () => once([...D.landmarks, ...D.countries, ...D.hungary, ...D.budapest].map((q) => q.id)));

for (const [name, folder, places, land, jokes, inside, lines] of INNER) {
  test(`every place in ${name} has its drawing and its stamp`, () => {
    for (const l of places) {
      expect(Object.keys(land.sprites), l.id).toContain(l.sprite);
      expect(png(`img/stamps/post-${l.sprite}.png`), l.id).toEqual(STAMPS["post-" + l.sprite]);
      expect(inside(l.at), `${l.id} at ${l.at}`).toBe(true);
      twice(l.name, l.id);
      if (l.what) twice(l.what, l.id);
      if (l.say) twice(l.say, l.id);
    }
    for (const s of Y.all) expect(png(`${folder}/land-${s}.png`)).toEqual([land.w, land.h]);
  });

  test(`everything to find in ${name} has been drawn, stands there and has something to say`, () => {
    const code = read("js/map.js"), moves = code.slice(code.indexOf("const MOVES"), code.indexOf("const BURSTS")), bursts = code.slice(code.indexOf("const BURSTS"), code.indexOf("const SKY"));
    const all = Object.keys({ ...S, ...land.sprites }), some = (k) => new RegExp(`\\b${k}\\b`), seasons = (id) => jokes.scenery.filter((q) => q.id === id).flatMap((q) => q.s || Y.all);
    for (const id of new Set(jokes.scenery.map((q) => q.id).filter(Boolean))) once(seasons(id)); // the same thing may look different in another season
    for (const q of jokes.scenery) {
      const where = q.id || q.f[0];
      for (const f of [...q.f, q.up].filter(Boolean)) expect(all, where).toContain(f);
      if (q.go === "stroll" && !q.same) for (const f of q.f) expect(all, where).toContain(f + "-left");
      if (q.go) expect(moves, where).toMatch(some(q.go));
      if (q.burst) expect(bursts, where).toMatch(some(q.burst));
      if (q.when) expect(read("js/seasons.js"), where).toMatch(some(q.when));
      if (q.with) expect(jokes.all, where).toContain(q.with);
      expect(inside(q.at), `${where} at ${q.at}`).toBe(true);
      twice(q.say, where);
      twice(q.name, where + " name");
      if (q.turns) twice(q.bye, where);
    }
    for (const s of Y.all) {
      expect(jokes.scenery.filter((q) => q.turns && q.s.includes(s)), `somebody turns ${s} into the next season`).toHaveLength(1);
      expect(jokes.guests[s].length, `somebody flies over in ${s}`).toBeGreaterThan(0);
      for (const g of jokes.guests[s]) {
        for (const f of g.f) expect(all, s).toContain(g.lang ? f + ":hu" : f);
        for (const q of [g, g.drop].filter(Boolean)) (twice(q.say, q.f), twice(q.name, q.f + " name"));
        if (g.drop) expect(all, s).toContain(g.drop.f);
      }
    }
    for (const q of lines) {
      twice(q.say, q.id);
      twice(q.name, q.id + " name");
      for (const f of q.cars || []) expect(all, q.id).toContain(f);
      if (q.way && q.way !== "rail") expect(land.lines[q.way].length, q.id).toBeGreaterThan(20);
    }
  });
}

test("everything in the backpack has been drawn", () => {
  once(D.backpack.map((t) => t.id));
  for (const t of D.backpack) {
    if (t.id !== "me") expect(Object.keys(B.pieces)).toContain(t.id);
    for (const s of t.season || []) expect(Y.all).toContain(s);
    twice(t.name, t.id);
    twice(t.text, t.id);
  }
});

test("nothing points to a file that is not there", () => {
  const html = read("index.html"), css = read("css/site.css");
  const files = [...[...html.matchAll(/(?:src|href)="([^"#:]+)"/g)].map((m) => m[1]), ...[...css.matchAll(/url\("\.\.\/([^"]+)"\)/g)].map((m) => m[1])];
  expect(files.length).toBeGreaterThan(20);
  expect(files.filter((f) => !there(f))).toEqual([]);
});

test("the site stays light", () => {
  const size = (f) => fs.statSync(path.join(ROOT, f)).size / 1024;
  const late = /^(props|happenings|wonders)\.js$/; // only fetched when something happens, see js/events.js
  const first = [...list("js").filter((f) => !late.test(f)).map((f) => "js/" + f), ...list("css").map((f) => "css/" + f), "img/sprites.png", "img/world-shade.png", "img/world-winter.png", "img/trim.png"];
  expect(first.reduce((n, f) => n + size(f), 0), "kB before the map shows").toBeLessThan(640);
  for (const f of [...list("img").map((f) => "img/" + f), ...INNER.flatMap(([, d]) => list(d).map((f) => d + "/" + f))].filter((f) => f.endsWith(".png"))) expect(size(f), f).toBeLessThan(120);
});
