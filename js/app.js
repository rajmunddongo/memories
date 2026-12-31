/* The page around the maps: panel, postcards, path, passport, languages, the way to Hungary and Budapest and back. */
(function () {
  "use strict";

  const D = window.MEMORIES;
  const YEAR = window.SEASONS;
  const cards = D.postcards.slice().sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0)); // the same day: as listed
  const country = (id) => D.countries.find((c) => c.id === id);
  /* The maps lie inside each other: Hungary behind the house, Budapest behind its Parliament.
   * door: the marker on the map around it that opens it; at: where that map comes down; close: how much closer it is; notes: where the browser keeps what was found */
  const LEVELS = [
    { id: "", places: D.landmarks },
    { id: "hungary", name: D.home.name, places: D.hungary, land: window.HUNGARY, jokes: window.MAGYAR, door: "home", at: [19.25, 47.12], close: 8, notes: "found" },
    { id: "budapest", name: "Budapest", places: D.budapest, land: window.BUDAPEST, jokes: window.PESTI, door: "budapest", at: ((D.hungary || []).find((l) => l.id === "budapest") || {}).at, close: 9, notes: "found.budapest" },
  ];
  for (let k = 1; k < LEVELS.length; k++) if (!LEVELS[k].land || !(LEVELS[k].places || []).length || !LEVELS[k].at) LEVELS.length = k; // a map without places stays closed, and all behind it
  const levelOf = (id) => Math.max(0, LEVELS.findIndex((q, k) => k && q.places.some((l) => l.id === id))); // on which map a place is
  const town = (id) => levelOf(id) > 0;
  const landmark = (id) => LEVELS.reduce((l, q) => l || q.places.find((o) => o.id === id), null);
  for (const q of LEVELS.slice(1)) for (const l of q.places) if (!q.land.sprites[l.sprite]) l.sprite = "church"; // until somebody draws it something of its own
  const $ = (id) => document.getElementById(id);
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  const wait = (ms) => new Promise((ok) => setTimeout(ok, calm.matches ? 0 : ms));

  /* small notes the browser may or may not keep for us */
  const notes = {
    get(k) {
      try {
        return localStorage.getItem("memories." + k);
      } catch (_) {
        return null;
      }
    },
    set(k, v) {
      try {
        localStorage.setItem("memories." + k, v);
      } catch (_) {}
    },
  };

  /* ------------------------------------------------------------------ words */
  const WORDS = {
    en: {
      title: "Memories", count: (n) => (n === 1 ? "1 country so far" : n + " countries so far"),
      latest: "Latest postcard", open: "Open the postcard", postcards: (n) => (n === 1 ? "1 postcard" : n + " postcards"),
      noPhoto: "No postcard from here yet", notYet: "I haven't been here yet", home: "Home", back: "The big map",
      found: (n, all) => "Found: " + n + " of " + all, allFound: { hungary: "That's all of them! You're an honorary Hungarian now.", budapest: "That's all of them! Here are the keys to the city." },
      day: (i) => "Day " + i, atSea: "At sea", prevDay: "Previous day", nextDay: "Next day",
      turn: "Turn it over", turnBack: "Turn it back", photo: "See the photo", drawing: "See the pixels",
      older: "Older", map: "Map", newer: "Newer", next: "Where next?", path: "Postcards in order",
      passport: "Passport", name: "Name", close: "Close", countries: "Countries", cards: "Postcards", first: "First stamp", last: "Latest stamp", page: (i, n) => "Page " + i + " of " + n, prevPage: "Previous page", nextPage: "Next page",
      toNight: "Switch to night", toDay: "Switch to day", zoomIn: "Zoom in", zoomOut: "Zoom out", places: "Places on the map", mapLabel: "Map of the places I've been",
      bag: "My backpack", toBag: "Open my backpack", lid: "Open the backpack", closeBag: "Close the bag",
      seasons: "Seasons", toSeason: { winter: "Make it winter", spring: "Make it spring", summer: "Make it summer", autumn: "Make it autumn" }, eggs: (n) => n + " of 6", allEggs: "All six! The bunny is proud of you.",
      secret: "The secret page", tabs: ["Events", "Easter eggs"], kinds: { real: "Real days of 2027", common: "Common: 1 visit in 5", rare: "Rare: 1 in 20", legendary: "Legendary: 1 in 100", mythic: "Mythic: 1 in 250" }, year: { winter: "Winter", spring: "Spring", summer: "Summer", autumn: "Autumn" },
    },
    hu: {
      title: "Emlékek", count: (n) => "Eddig " + n + " ország",
      latest: "Legújabb képeslap", open: "Képeslap megnyitása", postcards: (n) => n + " képeslap",
      noPhoto: "Innen még nincs képeslap", notYet: "Itt még nem jártam", home: "Itthon", back: "A nagy térkép",
      found: (n, all) => "Megtalálva: " + n + " / " + all, allFound: { hungary: "Mind megvan! Mostantól tiszteletbeli magyar vagy.", budapest: "Mind megvan! Tessék, a város kulcsa." },
      day: (i) => i + ". nap", atSea: "Tengeren", prevDay: "Előző nap", nextDay: "Következő nap",
      turn: "Megfordítom", turnBack: "Megfordítom", photo: "Eredeti fotó", drawing: "Pixelkép",
      older: "Régebbi", map: "Térkép", newer: "Újabb", next: "Merre tovább?", path: "Képeslapok sorrendben",
      passport: "Útlevél", name: "Név", close: "Bezárás", countries: "Országok", cards: "Képeslapok", first: "Első pecsét", last: "Legutóbbi pecsét", page: (i, n) => i + ". oldal, összesen " + n, prevPage: "Előző oldal", nextPage: "Következő oldal",
      toNight: "Legyen éjszaka", toDay: "Legyen nappal", zoomIn: "Közelítés", zoomOut: "Távolítás", places: "Helyek a térképen", mapLabel: "Térkép a helyekről, ahol jártam",
      bag: "A hátizsákom", toBag: "A hátizsákom kinyitása", lid: "A hátizsák kinyitása", closeBag: "Becsukom",
      seasons: "Évszakok", toSeason: { winter: "Legyen tél", spring: "Legyen tavasz", summer: "Legyen nyár", autumn: "Legyen ősz" }, eggs: (n) => n + " a 6-ból", allEggs: "Mind a hat! A nyuszi büszke rád.",
      secret: "A titkos oldal", tabs: ["Események", "Rejtett poénok"], kinds: { real: "2027 igazi napjai", common: "Gyakori: minden 5. látogatás", rare: "Ritka: minden 20.", legendary: "Legendás: minden 100.", mythic: "Mitikus: minden 250." }, year: { winter: "Tél", spring: "Tavasz", summer: "Nyár", autumn: "Ősz" },
    },
  };
  let lang = notes.get("lang") || ((navigator.language || "en").toLowerCase().startsWith("hu") ? "hu" : "en");
  if (!WORDS[lang]) lang = "en";
  const say = (k, ...a) => (typeof WORDS[lang][k] === "function" ? WORDS[lang][k](...a) : WORDS[lang][k]);
  const tr = (o) => (typeof o === "string" ? o : o ? o[lang] || o.en : ""); // the same word in both languages needs no list
  const LOCALE = { en: "en-GB", hu: "hu-HU" };
  const day = (s) => new Date(s + "T12:00:00Z");
  /* only the passport shows dates; postcards use theirs for the order alone */
  const date = (s) => new Intl.DateTimeFormat(LOCALE[lang], { timeZone: "UTC", day: "numeric", month: "long", year: "numeric" }).format(day(s));
  function placeOf(c) {
    const [name, ...rest] = tr(c.place).split(",");
    return { name: name.trim(), rest: rest.join(",").trim() };
  }

  /* ------------------------------------------------------------------ small tools */
  function make(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  const ICONS = {
    left: ["...#...", "..##...", ".######", "#######", ".######", "..##...", "...#..."],
    right: ["...#...", "...##..", "######.", "#######", "######.", "...##..", "...#..."],
    pin: [".#####.", "#######", "##...##", "##...##", "#######", ".#####.", "..###..", "...#..."],
    flip: ["..####.#", ".#....##", "#....###", "#.......", ".......#", "###....#", "##....#.", "#.####.."],
    cross: ["##...##", "###.###", ".#####.", "..###..", ".#####.", "###.###", "##...##"],
    plus: ["...##...", "...##...", "...##...", "########", "########", "...##...", "...##...", "...##..."],
    minus: ["........", "........", "........", "########", "########", "........", "........", "........"],
    photo: ["..###....", "#########", "#..###..#", "#.#...#.#", "#.#...#.#", "#..###..#", "#########"],
    pixels: ["###..###", "###..###", "...##...", "...##...", "###..###", "###..###"],
  };
  function icon(name, k = 3) {
    const rows = ICONS[name], w = rows[0].length, h = rows.length, ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg"), path = document.createElementNS(ns, "path");
    let d = "";
    rows.forEach((r, y) => r.replace(/#+/g, (m, x) => ((d += `M${x} ${y}h${m.length}v1h-${m.length}z`), m)));
    svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    svg.setAttribute("width", w * k);
    svg.setAttribute("height", h * k);
    svg.setAttribute("shape-rendering", "crispEdges");
    svg.setAttribute("aria-hidden", "true");
    path.setAttribute("d", d);
    path.setAttribute("fill", "currentColor");
    svg.append(path);
    return svg;
  }
  function fill(btn, label, before, after) {
    btn.replaceChildren(...(before ? [icon(before)] : []), document.createTextNode(label), ...(after ? [icon(after)] : []));
  }
  const dpr = () => window.devicePixelRatio || 1;
  const crisp = (v) => Math.max(1, Math.floor(v * dpr() + 0.01)) / dpr(); // whole screen pixels only
  const pictures = new Map();
  function picture(src) {
    if (!pictures.has(src))
      pictures.set(
        src,
        new Promise((ok, no) => {
          const i = new Image();
          i.onload = () => ok(i);
          i.onerror = () => no(new Error(src));
          i.src = src;
        })
      );
    return pictures.get(src);
  }
  const artOf = (c) => "img/postcards/" + c.id + ".png";
  const photoOf = (c) => (c.photo ? picture(c.photo).catch(() => null) : Promise.resolve(null));

  /* ------------------------------------------------------------------ the maps */
  let choice = { kind: "latest" }; // what the panel is about
  let shown = 0;
  const world = window.createMap($("map"), {
    reduced: calm.matches,
    night: YEAR.days.fireworks, // they look best in the dark
    onPick: pick,
    onFind: find,
    onCount(n) {
      shown = n;
      count();
    },
    onMove: () => map === world && tags(),
  });
  const maps = [world]; // the others are made as soon as somebody wants to see them
  let map = world, level = 0; // the one on show
  const inland = () => level > 0;
  const every = () => maps.filter(Boolean);
  const nothing = () => ({ kind: inland() ? "none" : "latest" }); // what there is to see while nothing is picked
  const spotOf = (c) => (levelOf(c.landmark) > level ? LEVELS[level + 1].door : c.landmark); // on the big map all of Hungary is one house
  const drawing = (n, k) => every().reduce((d, m) => d || m.sprite(n, k), null);

  const opened = new Set((notes.get("opened") || "").split(",").filter(Boolean));
  function unread() {
    const fresh = new Set(cards.filter((c) => !opened.has(c.id)).map((c) => c.landmark));
    for (let k = LEVELS.length - 1; k; k--) if (!notes.get(LEVELS[k].id) || LEVELS[k].places.some((l) => fresh.has(l.id))) fresh.add(LEVELS[k].door); // also until somebody has been there
    every().forEach((m) => m.unread(fresh));
  }
  const latest = cards[cards.length - 1];

  function count() {
    $("count").textContent = fate.count && map === fate.on ? tr(fate.count) : inland() ? say("found", eggs().found.size, eggs().all.length) : shown ? say("count", shown) : "\u00a0";
  }
  function nameOf(id) {
    if (id === "home") return tr(D.home.name);
    if (D.cruise && id === D.cruise.id) return D.cruise.name;
    const l = landmark(id), c = country(id);
    return l ? tr(l.name) : c ? tr(c.place || c.name) : "";
  }
  function tags() {
    const l = map.label();
    for (const [el, q, soft] of [[$("tag"), l.selected], [$("tag-hover"), l.hovered, true]]) {
      if (!q || busy()) {
        el.hidden = true;
        continue;
      }
      const name = nameOf(q.id);
      el.hidden = false;
      if (el.textContent !== name) {
        el.textContent = name;
        el.dataset.w = el.offsetWidth;
      }
      const w = +el.dataset.w, x = Math.max(9, Math.min(window.innerWidth - w - 9, q.x - w / 2));
      el.style.transform = `translate3d(${Math.round(x)}px,${Math.round(q.y + (soft ? 9 : 12))}px,0)`;
    }
    const b = $("bubble"), at = talk.who && !busy() && map.spot(talk.who), seen = at && at.x > -30 && at.x < window.innerWidth + 30 && at.y + at.h > 0 && at.y < window.innerHeight;
    b.hidden = !seen;
    if (seen) {
      // clear of the title, of the buttons on the right and of the panel; and not over what is just happening
      const w = b.offsetWidth, h = b.offsetHeight, head = $("count").getBoundingClientRect(), top = ($("what").hidden ? head : $("what").getBoundingClientRect()).bottom + 6, tools = document.querySelector(".tools").getBoundingClientRect();
      const below = talk.who.below || (at.y - h - 9 < top && at.x - w / 2 < Math.max(head.right, 330)), floor = $("panel").hidden || $("panel").offsetLeft + $("panel").offsetWidth < at.x ? 1e4 : $("panel").offsetTop + 3 - h;
      const y = below ? Math.min(floor, Math.max(top, at.y + at.h + 9)) : at.y - h - 9;
      const room = (y < tools.bottom + 6 && y + h > tools.top - 6 ? tools.left - 6 : window.innerWidth) - 9, x = Math.round(Math.max(9, Math.min(room - w, at.x - w / 2)));
      b.classList.toggle("below", below);
      b.style.transform = `translate3d(${x}px,${Math.round(y)}px,0)`;
      b.style.setProperty("--tip", Math.max(9, Math.min(w - 9, at.x - x)) + "px");
    }
  }

  /* ------------------------------------------------------------------ small surprises on the map */
  const talk = { who: null, timer: 0, eggs: 0 };
  function speak(who, text, ms) {
    const b = $("bubble");
    clearTimeout(talk.timer);
    talk.who = who;
    talk.timer = setTimeout(() => ((talk.who = null), tags()), ms || 1700 + text.length * 45);
    b.textContent = text;
    b.classList.remove("in");
    tags();
    void b.offsetWidth;
    b.classList.add("in");
  }
  /* on the map of Hungary their names stand under the counter for a moment */
  const label = { who: null, timer: 0 };
  function tell(q, ms = 4000) {
    const w = $("what"), name = q ? tr(q.name) : "";
    clearTimeout(label.timer);
    label.who = name ? q : null;
    w.hidden = !name;
    if (!name) return;
    w.textContent = name;
    w.classList.remove("in", "out");
    void w.offsetWidth;
    w.classList.add("in");
    label.timer = setTimeout(() => {
      w.classList.replace("in", "out");
      label.timer = setTimeout(() => tell(null), 260);
    }, ms);
  }
  /* and they are counted, on each map for itself */
  const eggs = (k = level) => {
    const q = LEVELS[k];
    if (!q.found) {
      q.all = q.jokes ? q.jokes.all : [];
      q.found = new Set((notes.get(q.notes) || "").split(",").filter((id) => q.all.includes(id)));
    }
    return q;
  };
  function discover(q) {
    const e = eggs();
    if (!inland() || e.found.has(q.id) || !e.all.includes(q.id)) return;
    e.found.add(q.id);
    notes.set(e.notes, [...e.found].join(","));
    count();
    $("count").classList.remove("one-more");
    void $("count").offsetWidth;
    $("count").classList.add("one-more");
    if (e.found.size === e.all.length) setTimeout(() => (map.celebrate("sparks"), speak(q, say("allFound")[e.id], 7000)), 2800);
  }
  function find(q) {
    if (inland()) tell(q);
    discover(q);
    if (q.turns) {
      if (q.bye) speak(q, tr(q.bye));
      return turnTo(following());
    }
    if (q.egg != null) {
      map.found(q);
      const all = ++talk.eggs === 6;
      speak(q, say(all ? "allEggs" : "eggs", talk.eggs), all ? 5200 : 0);
      if (all) map.celebrate("petals");
    } else if (q.say) speak(q, tr(q.say));
  }
  const following = () => YEAR.all[(YEAR.all.indexOf(map.season()) + 1) % 4];
  /* the season spreads from the house; the page around the map changes a moment later */
  function turnTo(to) {
    if (to === "spring") (world.found(), (talk.eggs = 0));
    map.season(to).then(
      (ok) =>
        ok &&
        setTimeout(() => {
          season(to);
          const k = map.surprises().find((q) => q.turns);
          if (k) speak(k, tr(k.say));
        }, calm.matches ? 0 : 460),
      () => {}
    );
  }
  const sea = () => YEAR.sea[map.season()];
  function season(now) {
    document.documentElement.dataset.season = now;
    const c = document.querySelector('meta[name="theme-color"]'), b = $("places").querySelector(".turner");
    if (c) c.content = YEAR.sea[now];
    if (b) b.textContent = say("toSeason")[following()];
  }

  function pick(hit) {
    if (moving) return;
    if (hit.kind === "sea" || hit.kind === "ground") {
      if (choice.kind !== nothing().kind) choose(nothing(), true);
      return;
    }
    if (hit.door) return enter();
    if (hit.kind === "home") return;
    if (hit.kind === "unvisited") return choose({ kind: "unvisited", name: hit.name, code: hit.code });
    const l = landmark(hit.id);
    if (l && l.say) speak(hit.id, tr(l.say)); // the sights of Budapest have something to say
    if (choice.id === hit.id && hit.kind === "landmark") return openCard(cards.findIndex((c) => c.landmark === hit.id));
    choose({ kind: hit.kind, id: hit.id });
  }
  /* postcards from a day of the cruise, wherever they are on the map */
  const cruiseDay = (c) => (D.cruise && c.date ? Math.round((day(c.date) - day(D.cruise.from)) / 864e5) : -1);
  const ofDay = (i) => cards.filter((c) => cruiseDay(c) === i);
  function choose(next, stay) {
    choice = next;
    if (next.kind === "cruise") next.day = next.day || 0;
    panel(true); // first, so the map knows how much room is left
    if (next.kind === "latest" && !stay) map.select(spotOf(latest), { look: latest.id });
    else if (next.id) {
      const here = cards.filter((c) => c.landmark === next.id);
      map.select(next.id, { look: here.length ? here[here.length - 1].id : "" });
      here.forEach((c) => (picture(artOf(c)).catch(() => {}), photoOf(c)));
      if (next.kind === "cruise") map.port(next.day);
    } else map.select(null);
  }

  /* ------------------------------------------------------------------ the panel */
  /* a small window onto the picture, at a size where every art pixel stays a sharp square */
  function thumb(c, w, h) {
    const b = make("button", "thumb"), i = make("img"), q = dpr();
    b.type = "button";
    b.setAttribute("aria-label", tr(c.place));
    b.style.width = w + 6 + "px";
    b.style.height = h + 6 + "px";
    const aw = c.upright ? 96 : 128, ah = c.upright ? 128 : 96, k = Math.ceil(Math.max(w / aw, h / ah) * q - 0.01) / q;
    const [fx, fy] = c.focus || [0.5, c.upright ? 0.42 : 0.5], usual = Math.max(h, w * 0.75); // a flatter window shows the upper part of the usual one, where the faces are
    i.alt = "";
    i.src = artOf(c);
    i.style.cssText = `width:${aw * k}px;height:${ah * k}px;left:${Math.round((w - aw * k) * fx * q) / q}px;top:${Math.round(((usual - ah * k) * fy - (usual - h) * 0.35) * q) / q}px`;
    b.append(i);
    b.onclick = () => openCard(cards.indexOf(c));
    return b;
  }
  function words(kind, name, extra, flag) {
    const w = make("div", "words"), k = make("p", "kind");
    if (flag) {
      const f = map.sprite("cloth:" + flag, 2) || map.sprite("cloth:any", 2);
      if (f) k.append(f);
    }
    k.append(kind);
    w.append(k, make("h2", "", name));
    if (extra) w.append(make("p", "date", extra));
    return w;
  }
  function thumbs(list) {
    const t = make("div", "thumbs"), n = Math.min(list.length, 3), air = parseFloat(getComputedStyle($("panel")).paddingLeft) * 2;
    const w = Math.floor(($("panel").clientWidth - air - 12 * (n - 1)) / n) - 6, h = Math.round(w * 0.75);
    list.slice(0, 3).forEach((k) => t.append(thumb(k, w, window.innerHeight < 340 ? Math.min(h, 60) : h)));
    return t;
  }
  function button(label, cls, onclick) {
    const b = make("button", "btn " + (cls || ""), label);
    b.type = "button";
    b.onclick = onclick;
    return b;
  }
  function stampImage(c, scale) {
    const size = (window.STAMPS || {})[c.id];
    if (!size) return make("span", "plain", tr(c.name).toUpperCase()); // no drawing for this country yet
    const i = make("img");
    i.alt = "";
    i.style.width = size[0] * scale + "px";
    i.style.height = size[1] * scale + "px";
    i.src = "img/stamps/" + c.id + ".png";
    return i;
  }
  function regionName(name, code) {
    try {
      if (code) return new Intl.DisplayNames([LOCALE[lang]], { type: "region" }).of(code) || name;
    } catch (_) {}
    return name;
  }

  const small = () => window.innerWidth < 360;
  function panel(moved) {
    const p = $("panel"), row = make("div", "row"), parts = [row], q = choice;
    if (sliding) sliding.cancel();
    sliding = null;
    if (q.kind === "none" || (q.kind === "latest" && away())) return slideOut();
    p.dataset.kind = q.kind;
    p.hidden = false; // first, so that its width is known
    $("ui").classList.add("reading");
    const TW = p.clientWidth < 320 ? 96 : 108, TH = TW * 0.75;
    if (q.kind === "latest") {
      row.append(thumb(latest, TW, TH), words(say("latest"), placeOf(latest).name, placeOf(latest).rest));
      parts.push(button(say("open"), "gold", () => openCard(cards.length - 1)));
    } else if (q.kind === "landmark") {
      const l = landmark(q.id), c = country(l.country) || { name: l.what, map: D.home.country }, here = cards.filter((k) => k.landmark === q.id);
      const kind = tr(c.name) === tr(l.name) ? "" : tr(c.name);
      if (here.length > 1) {
        row.append(words(kind, tr(l.name), say("postcards", here.length), c.map));
        parts.push(thumbs(here));
      } else if (here.length) {
        row.append(thumb(here[0], TW, TH), words(kind, tr(l.name), "", c.map));
        parts.push(button(say("open"), "gold", () => openCard(cards.indexOf(here[0]))));
      } else {
        const s = make("span", "art"), d = town(q.id) && (LEVELS[level].land.sprites[l.sprite] || window.SPRITES[l.sprite]), k = d && map.sprite(l.sprite, crisp(Math.min(small() ? 1.5 : 2, TW / d[2])));
        if (k) (s.append(k), row.append(s));
        row.append(words(kind, tr(l.name), say("noPhoto"), c.map));
      }
    } else if (q.kind === "flag") {
      const c = country(q.id), s = make("span", "art"), k = crisp(small() ? 1.5 : 2);
      s.append(stampImage(c, k));
      s.style.maxWidth = "160px";
      const more = cards.filter((x) => (landmark(x.landmark) || {}).country === c.id);
      row.append(s, words(c.place ? tr(c.name) : "", tr(c.place || c.name), more.length ? say("postcards", more.length) : say("noPhoto"), c.map));
      if (more.length > 1) parts.push(thumbs(more));
      else if (more.length) parts.push(button(placeOf(more[0]).name, "gold", () => openCard(cards.indexOf(more[0]))));
    } else if (q.kind === "unvisited") {
      const s = make("span", "art"), k = map.sprite("sign", crisp(5));
      if (k) s.append(k);
      row.append(s, words(say("next"), regionName(q.name, q.code), say("notYet")));
    } else if (q.kind === "cruise") {
      const stops = D.cruise.stops, s = stops[q.day], today = ofDay(q.day), c = today[0] || cards.find((x) => x.landmark === q.id);
      if (today.length > 1) row.append(words(D.cruise.name, tr(s.name), say("postcards", today.length)));
      else row.append(thumb(c, TW, TH), words(placeOf(c).rest, placeOf(c).name, ""));
      const steps = make("div", "days"), prev = button("", "", () => goDay(q.day - 1)), next = button("", "", () => goDay(q.day + 1)), mid = make("p", "stop");
      prev.append(icon("left"));
      next.append(icon("right"));
      prev.setAttribute("aria-label", say("prevDay"));
      next.setAttribute("aria-label", say("nextDay"));
      prev.disabled = q.day === 0;
      next.disabled = q.day === stops.length - 1;
      const pips = make("i", "pips"); // one for each day, gold where a postcard waits
      stops.forEach((_, i) => pips.append(make("b", (ofDay(i).length ? "has" : "") + (i === q.day ? " now" : ""))));
      mid.append(make("small", "", say("day", q.day + 1)), make("span", "", tr(s.name)), pips);
      steps.append(prev, mid, next);
      parts.push(steps, today.length > 1 ? thumbs(today) : button(say("open"), "gold", () => openCard(cards.indexOf(c))));
    }
    const x = make("button", "x");
    x.type = "button";
    x.setAttribute("aria-label", say("close"));
    x.append(icon("cross"));
    x.onclick = putAway;
    parts.push(x);
    p.replaceChildren(...parts);
    const h = row.querySelector("h2"); // names stay on one line, a little smaller if they have to
    for (let f = 40; h && h.scrollWidth > h.clientWidth && f > 24; ) h.style.fontSize = (f -= 2) + "px";
    if (h && h.scrollWidth > h.clientWidth) h.style.whiteSpace = "normal";
    if (moved) {
      p.classList.remove("in");
      void p.offsetWidth;
      p.classList.add("in");
    }
    insets();
  }
  /* The latest postcard can be put away, for more map. It stays away until there is a newer one. */
  let closed = notes.get("closed"), sliding = null;
  const away = () => closed === latest.id;
  function putAway() {
    if (choice.kind === "latest") notes.set("closed", (closed = latest.id));
    choose(nothing(), true);
  }
  function slideOut() {
    const p = $("panel"), end = () => ((sliding = null), (p.hidden = true), insets());
    $("ui").classList.remove("reading");
    if (p.hidden || calm.matches) return end();
    sliding = p.animate([{ transform: `translateY(${pull.at}px)` }, { transform: `translateY(${p.offsetHeight + 60}px)` }], { duration: 200, easing: "ease-in", fill: "forwards" });
    sliding.onfinish = () => (sliding.cancel(), end());
    pull.at = 0;
  }
  /* or pull it down */
  const pull = { y: null, by: 0, at: 0 };
  {
    const p = $("panel");
    p.addEventListener("pointerdown", (e) => !e.button && Object.assign(pull, { y: e.clientY, by: 0, id: e.pointerId }));
    p.addEventListener("pointermove", (e) => {
      if (pull.y == null || e.pointerId !== pull.id) return;
      const by = Math.max(0, e.clientY - pull.y);
      if (!pull.by && by < 9) return;
      if (!pull.by) {
        p.classList.remove("in");
        try {
          p.setPointerCapture(e.pointerId);
        } catch (_) {}
      }
      pull.by = Math.max(1, by);
      p.style.transform = `translateY(${Math.round(by)}px)`;
    });
    const end = (e) => {
      if (pull.y == null || e.pointerId !== pull.id) return;
      const far = pull.by > Math.min(70, p.offsetHeight * 0.4) && e.type === "pointerup";
      if (pull.by) pull.stop = performance.now(); // the click that follows does not count
      pull.at = far ? pull.by : 0; // where the way out begins
      pull.y = null;
      pull.by = 0;
      p.style.transform = "";
      if (far) putAway();
    };
    p.addEventListener("pointerup", end);
    p.addEventListener("pointercancel", end);
    p.addEventListener("click", (e) => performance.now() - (pull.stop || -1e4) < 350 && (e.preventDefault(), e.stopPropagation()), true);
  }
  function goDay(i) {
    choice.day = Math.max(0, Math.min(D.cruise.stops.length - 1, i));
    map.port(choice.day);
    panel(false);
  }
  function insets() {
    const p = $("panel"), w = window.innerWidth, h = window.innerHeight, wide = p.offsetWidth < w * 0.6, right = p.offsetLeft + p.offsetWidth;
    const beside = wide && p.offsetHeight > h * 0.33 && right > w * 0.33; // the panel takes a real bite out of the left side
    every().forEach((m) => m.insets({ top: Math.min(150, h * 0.2), bottom: p.hidden || wide ? 24 : h - p.offsetTop, left: beside ? right : 0, right: 0 }));
    const top = p.hidden ? h : p.offsetTop; // on a short screen the title makes way for the panel
    for (const e of [$("title"), $("count")]) e.style.visibility = e.getBoundingClientRect().bottom + 6 > top ? "hidden" : "";
  }

  /* ------------------------------------------------------------------ titles always fit on one line; on the smallest phones two small ones */
  function fit(el, room) {
    el.style.fontSize = el.style.lineHeight = el.style.whiteSpace = el.style.maxWidth = "";
    el.classList.remove("small");
    let size = parseFloat(getComputedStyle(el).fontSize);
    const range = document.createRange();
    range.selectNodeContents(el);
    const width = () => range.getBoundingClientRect().width;
    while (width() > room && size > 27) {
      size -= 27 / Math.max(1, Math.round(dpr()));
      el.style.fontSize = size + "px";
      el.style.lineHeight = Math.round(size * 0.78) + "px";
    }
    if (width() > room) Object.assign(el.style, { whiteSpace: "normal", maxWidth: room + "px" });
    el.classList.toggle("small", size < 60);
  }
  /* the name of the map; where there is hardly any height, the count stands next to it */
  function headline() {
    const top = document.querySelector(".top"), beside = getComputedStyle(top).display === "flex";
    fit($("title"), beside ? document.querySelector("#ui > .tools").getBoundingClientRect().left - top.getBoundingClientRect().left - $("count").offsetWidth - 33 : window.innerWidth - 36);
  }

  /* ------------------------------------------------------------------ a postcard */
  const viewer = { on: false, i: 0, card: null, turned: false, real: false, busy: false };
  const bag = { on: false, open: false, busy: false, id: "closed", unit: 3, small: false, timer: 0 }; // the backpack at home
  const busy = () => viewer.on || !$("passport").hidden || bag.on;

  function room() {
    const s = $("stage").getBoundingClientRect();
    return { w: window.innerWidth >= 760 || window.innerHeight < 520 ? s.width : window.innerWidth - 26, h: s.height - (viewer.beside ? 24 : 14) };
  }
  function scale(c) {
    const r = room();
    return Math.min(crisp(Math.min(r.w / ((c.upright ? 96 : 128) + 8), r.h / ((c.upright ? 128 : 96) + 8))), 6);
  }
  function build(c) {
    const el = make("div", "card " + (c.upright ? "tall" : "wide")), inner = make("div", "inner"), front = make("figure", "face front"), back = make("article", "face back");
    const aw = c.upright ? 96 : 128, ah = c.upright ? 128 : 96, s = scale(c);
    const w = (aw + 8) * s, h = (ah + 8) * s;
    el.style.setProperty("--s", s + "px");
    el.style.setProperty("--w", w + "px");
    el.style.setProperty("--h", h + "px");
    inner.append(front, back);
    el.append(inner);
    const k = { c, el, inner, front, back, s, w, h, aw, ah, text: tr(c.text).trim() };

    // the front: the drawing appears from coarse to fine
    const art = make("canvas");
    art.width = aw;
    art.height = ah;
    art.setAttribute("role", "img");
    art.setAttribute("aria-label", tr(c.alt));
    front.append(art);
    k.art = art;
    picture(artOf(c))
      .then((img) => {
        const x = art.getContext("2d"), t = make("canvas"), y = t.getContext("2d");
        const sizes = calm.matches ? [1] : [16, 8, 4, 2, 1];
        const sharpen = () => {
          const b = sizes.shift();
          x.imageSmoothingEnabled = false;
          if (b === 1) return x.drawImage(img, 0, 0, aw, ah);
          t.width = Math.ceil(aw / b);
          t.height = Math.ceil(ah / b);
          y.imageSmoothingEnabled = true;
          y.drawImage(img, 0, 0, t.width, t.height);
          x.drawImage(t, 0, 0, t.width * b, t.height * b);
          setTimeout(sharpen, 75);
        };
        sharpen();
      })
      .catch(() => {});
    if (c.photo)
      photoOf(c).then((img) => {
        k.photo = img;
        if (viewer.card === k) buttons();
      });

    // the back: message, stamp, postmark, a small souvenir
    const p = Math.max(1, crisp(s * 0.76)), sprite = (landmark(c.landmark) || { sprite: "cruise" }).sprite;
    const msg = make("p", "message", k.text), split = make("i", "split"), stamp = make("img", "postage"), mark = make("div", "mark"), wave = make("img");
    stamp.alt = wave.alt = "";
    const ps = (window.STAMPS || {})["post-" + sprite];
    wave.src = "img/stamps/postmark.png";
    if (ps) {
      const sw = ps[0] * p, sh = ps[1] * p;
      stamp.src = "img/stamps/post-" + sprite + ".png";
      stamp.style.width = sw + "px";
      stamp.style.height = sh + "px";
      mark.style.left = Math.max(c.upright ? 15 : w * 0.54 + 9, w - 15 - sw - 34 * p) + "px";
      mark.style.top = 15 + 5 * p + "px";
      if (c.upright) {
        split.style.top = 15 + sh + 12 + "px";
        msg.style.top = 15 + sh + 21 + "px";
      }
    } else stamp.hidden = mark.hidden = true;
    wave.style.width = 65 * p + "px";
    wave.style.height = 35 * p + "px";
    mark.append(wave);
    back.append(split, msg, stamp, mark);
    back.setAttribute("aria-hidden", "true");
    k.msg = msg;
    const give = () => {
      const tall = (window.SPRITES[sprite] || (LEVELS[levelOf(c.landmark)].land || { sprites: {} }).sprites[sprite] || [])[3] || 1; // the sights of Budapest are larger than the others
      k.gift = drawing(sprite, crisp(s * Math.min(c.upright ? 0.9 : 1, 40 / tall)));
      if (k.gift) (k.gift.classList.add("souvenir"), back.append(k.gift));
    };
    if (town(c.landmark)) prepare(levelOf(c.landmark)).then(() => (give(), write(k)), () => {}); // the drawings of the towns come with their map
    else give();
    return k;
  }
  /* the handwriting gets smaller until the message fits */
  function write(k) {
    if (!k.el.isConnected) return;
    const reserve = k.c.upright && k.gift ? parseFloat(k.gift.style.height) + 6 : 0;
    const roomH = k.h - k.msg.offsetTop - 12 - reserve;
    k.msg.style.bottom = "auto";
    for (const f of [84, 78, 72, 66, 60, 54, 48, 45, 42, 39, 36, 33, 30, 27, 24, 21, 18]) {
      if (f > k.s * 14) continue;
      k.msg.style.fontSize = f + "px";
      k.msg.style.lineHeight = Math.round(f * 0.92) + "px";
      if (k.msg.scrollHeight <= roomH && k.msg.scrollWidth <= k.msg.clientWidth + 1) break;
    }
  }

  function heading() {
    const c = cards[viewer.i], p = placeOf(c);
    $("v-title").textContent = p.name;
    $("v-sub").textContent = p.rest;
    const sub = $("v-sub"), beside = viewer.beside; // on a wide screen the title stands next to the card
    const line = $("v-title").parentElement.getBoundingClientRect().width, tight = $("viewer").classList.contains("compact") && window.innerHeight > window.innerWidth;
    const box = beside ? (window.innerWidth - (c.upright ? 104 : 136) * scale(c)) / 2 - 75 : tight ? line - 93 : line;
    fit($("v-title"), box - 6);
    sub.style.fontSize = "";
    sub.style.whiteSpace = "nowrap";
    for (let f = parseFloat(getComputedStyle(sub).fontSize); sub.scrollWidth > sub.clientWidth && f > 22; ) sub.style.fontSize = --f + "px";
    sub.style.whiteSpace = "";
  }
  function buttons() {
    const k = viewer.card, turn = $("turn"), photo = $("photo");
    turn.hidden = !(k && k.text); // nothing written, nothing to turn over
    fill(turn, say(viewer.turned ? "turnBack" : "turn"), "flip");
    photo.hidden = !(k && k.photo);
    fill(photo, say(viewer.real ? "drawing" : "photo"), viewer.real ? "pixels" : "photo");
    photo.setAttribute("aria-pressed", String(viewer.real));
    const o = $("older"), n = $("newer"), m = $("to-map");
    fill(o, say("older"), "left");
    fill(m, say("map"), "pin");
    fill(n, say("newer"), null, "right");
    o.disabled = viewer.i === 0;
    n.disabled = viewer.i === cards.length - 1;
  }
  function sizes() {
    const h = window.innerHeight, w = window.innerWidth, v = $("viewer").style;
    const big = w >= 760 && h >= 560, beside = big && w > h * 1.1, k = h > (beside ? 820 : 740) ? 3 : 2;
    viewer.beside = beside;
    $("viewer").classList.toggle("beside", beside);
    $("viewer").classList.toggle("compact", k === 2 && !big);
    $("viewer").classList.toggle("near", k === 2);
    const pad = parseFloat(getComputedStyle($("viewer")).paddingBottom);
    const under = k === 3 ? (big ? 96 : 87) : 60; // stops and dates
    const lane = 40 * k + under + 51 + pad;
    v.setProperty("--k", k + "px");
    v.setProperty("--lane-h", lane + "px");
    v.setProperty("--gap", lane - 51 - pad - 5 * k + "px");
    viewer.k = k;
  }
  function deck(k) {
    $("deck").style.setProperty("--cw", k.w + "px");
    $("deck").style.setProperty("--ch", k.h + "px");
  }

  function openCard(i, instant) {
    if (i < 0 || viewer.busy) return;
    if (viewer.on) return go(i);
    const c = cards[i], from = map.screen(c.landmark);
    Object.assign(viewer, { on: true, i, turned: false, real: false });
    viewer.back = document.activeElement;
    $("viewer").hidden = false;
    $("ui").inert = $("map").inert = true;
    sizes();
    heading();
    path();
    walkTo(i, true);
    const k = (viewer.card = build(c));
    deck(k);
    $("deck").append(k.el);
    write(k);
    seen(c);
    buttons();
    tags();
    address(c.id, true);
    if (!instant && !calm.matches) {
      const b = $("deck").getBoundingClientRect(), dx = (from ? from.x : b.x + b.width / 2) - (b.x + b.width / 2), dy = (from ? from.y : b.y) - (b.y + b.height / 2);
      $("deck").animate([{ transform: `translate(${dx}px,${dy}px) scale(.07) rotate(-24deg)` }, { transform: "none" }], { duration: 560, easing: "cubic-bezier(.2,.85,.25,1.08)" });
      $("viewer").querySelector(".sea").animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, easing: "steps(5)" });
      $("viewer").animate([{ backgroundColor: sea() + "00" }, { backgroundColor: sea() }], { duration: 260, easing: "steps(5)" });
      for (const e of [$("lane"), $("v-nav"), $("viewer").querySelector(".acts")]) e.animate([{ transform: "translateY(110%)" }, { transform: "none" }], { duration: 460, easing: "cubic-bezier(.2,.85,.3,1)" });
      $("viewer").querySelector(".v-top").animate([{ transform: "translateY(-160px)" }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.2,.85,.3,1.05)" });
    }
    setTimeout(() => viewer.on && map.pause(true), 300);
    $("viewer").focus({ preventScroll: true });
    near(i);
  }
  function near(i) {
    [i - 1, i + 1].forEach((j) => cards[j] && (picture(artOf(cards[j])).catch(() => {}), photoOf(cards[j])));
  }
  function seen(c) {
    if (opened.has(c.id)) return;
    opened.add(c.id);
    notes.set("opened", [...opened].join(","));
    unread();
  }
  function closeCard(quiet) {
    if (!viewer.on || viewer.busy) return;
    if (hurry) hurry();
    const c = cards[viewer.i], k = viewer.card;
    viewer.on = false;
    const own = levelOf(c.landmark);
    if (!quiet && own !== level && maps[own] && maps[own].awake) swap(own); // underneath lies the map this postcard belongs to
    map.pause(false);
    const here = spotOf(c) === "home" ? "latest" : landmark(c.landmark) ? "landmark" : "cruise";
    if (choice.kind !== "latest" || c !== latest) {
      choice = here === "latest" ? { kind: here } : { kind: here, id: c.landmark, day: here === "cruise" ? Math.max(0, cruiseDay(c)) : 0 };
      panel(false);
    }
    map.select(spotOf(c), { look: c.id, travel: true });
    if (here === "cruise") map.port(choice.day || 0);
    if (!quiet) address("", false);
    const end = () => {
      $("viewer").hidden = true;
      k.el.remove();
      viewer.busy = false;
      tags();
    };
    $("ui").inert = $("map").inert = false;
    if (viewer.back && viewer.back.isConnected) viewer.back.focus({ preventScroll: true });
    if (calm.matches) return end();
    viewer.busy = true;
    const b = $("deck").getBoundingClientRect(), dx = window.innerWidth / 2 - (b.x + b.width / 2);
    $("deck").animate([{ transform: "none" }, { transform: `translate(${dx}px,-30px) scale(.06) rotate(20deg)`, opacity: 1 }], { duration: 300, easing: "cubic-bezier(.5,0,.8,.4)", fill: "forwards" }).onfinish = (e) => (e.target.cancel(), end());
    const fade = { duration: 280, easing: "steps(5)", fill: "forwards" };
    const others = [$("lane"), $("v-nav"), $("viewer").querySelector(".acts"), $("viewer").querySelector(".v-top"), $("viewer").querySelector(".sea")].map((e) => e.animate([{ opacity: 1 }, { opacity: 0 }], fade));
    others.push($("viewer").animate([{ backgroundColor: sea() }, { backgroundColor: sea() + "00" }], fade));
    setTimeout(() => others.forEach((a) => a.cancel()), 310);
  }
  function go(i, dx) {
    if (i < 0 || i >= cards.length || i === viewer.i || viewer.busy) return;
    if (hurry) hurry();
    const old = viewer.card, dir = i > viewer.i ? 1 : -1;
    Object.assign(viewer, { i, turned: false, real: false });
    const k = (viewer.card = build(cards[i]));
    deck(k);
    $("deck").append(k.el);
    write(k);
    if (calm.matches) old.el.remove();
    else {
      old.el.style.zIndex = 2;
      const far = window.innerWidth * 0.62 + old.w / 2;
      old.el.animate([{ transform: `translateX(${dx || 0}px) rotate(${(dx || 0) * 0.03}deg)` }, { transform: `translateX(${-dir * far}px) rotate(${-dir * 14}deg)` }], { duration: 330, easing: "cubic-bezier(.45,.05,.75,.6)", fill: "forwards" }).onfinish = () => old.el.remove();
      k.el.animate([{ transform: "translate(5px,9px) scale(.97)" }, { transform: "none" }], { duration: 340, easing: "cubic-bezier(.2,.9,.3,1.2)" });
    }
    heading();
    buttons();
    walkTo(i);
    seen(cards[i]);
    address(cards[i].id, false);
    near(i);
  }
  let hurry = null; // makes a running photo effect finish at once, so that no tap is lost
  function turn() {
    const k = viewer.card;
    if (!k || !k.text || viewer.busy) return;
    if (hurry) hurry();
    viewer.turned = !viewer.turned;
    k.inner.classList.toggle("turned", viewer.turned);
    k.front.setAttribute("aria-hidden", String(viewer.turned));
    k.back.setAttribute("aria-hidden", String(!viewer.turned));
    buttons();
  }

  /* the drawing falls apart into squares and comes back as the photo */
  async function reveal() {
    const k = viewer.card, turned = viewer.turned;
    if (!k || !k.photo || viewer.busy) return;
    if (hurry) return hurry();
    if (turned) turn();
    let skip = false, done = () => {};
    const mine = (hurry = () => {
      skip = true;
      hurry = null;
      done();
    });
    if (turned) await Promise.race([wait(520), new Promise((ok) => (done = ok))]);
    if (viewer.card !== k || !viewer.on) return;
    const to = !viewer.real, pw = k.aw * k.s, ph = k.ah * k.s, q = dpr();
    viewer.real = to;
    buttons();
    let img = k.front.querySelector("img.real");
    const photo = () => {
      const i = make("img", "real");
      i.src = k.photo.src;
      i.alt = tr(k.c.alt);
      k.front.append(i);
      return i;
    };
    if (calm.matches) {
      if (to) photo();
      else if (img) img.remove();
      hurry = null;
      return;
    }
    const fx = make("canvas");
    fx.width = Math.round(pw * q);
    fx.height = Math.round(ph * q);
    const x = fx.getContext("2d");
    x.imageSmoothingEnabled = false;
    const levels = [k.aw / 4, k.aw / 2, k.aw, k.aw * 2, k.aw * 4].map((n) => {
      const c = make("canvas");
      c.width = Math.round(n);
      c.height = Math.round((n * k.ah) / k.aw);
      const y = c.getContext("2d");
      y.imageSmoothingEnabled = true;
      y.imageSmoothingQuality = "high";
      y.drawImage(k.photo, 0, 0, c.width, c.height);
      return c;
    });
    const cols = k.aw / 8, rows = k.ah / 8, order = [];
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) order.push([i, j, 0.62 * (Math.hypot(i - cols / 2 + 0.5, j - rows / 2 + 0.5) / Math.hypot(cols / 2, rows / 2)) + 0.38 * Math.random()]);
    const paint = (p) => {
      if (p < 0.52) {
        const f = p / 0.5, cw = fx.width / cols, ch = fx.height / rows, m = levels[0], a = k.art;
        x.drawImage(a, 0, 0, fx.width, fx.height);
        for (const [i, j, t] of order)
          if (t < f) x.drawImage(m, (i * m.width) / cols, (j * m.height) / rows, m.width / cols, m.height / rows, Math.round(i * cw), Math.round(j * ch), Math.ceil(cw), Math.ceil(ch));
      } else {
        const m = levels[Math.min(levels.length - 1, Math.floor(((p - 0.52) / 0.48) * levels.length))];
        x.drawImage(m, 0, 0, fx.width, fx.height);
      }
    };
    paint(to ? 0 : 1);
    k.front.append(fx);
    if (img) img.remove();
    if (!skip) await new Promise((ok) => {
      done = ok;
      const t0 = performance.now(), ms = to ? 1050 : 760;
      const run = (now) => {
        if (skip) return;
        const p = Math.min(1, (now - t0) / ms);
        paint(to ? p : 1 - p);
        if (p < 1) requestAnimationFrame(run);
        else ok();
      };
      requestAnimationFrame(run);
    });
    if (to) {
      img = photo();
      try {
        await img.decode();
      } catch (_) {}
    }
    fx.remove();
    if (hurry === mine) hurry = null;
  }

  /* pull the card aside with a finger */
  {
    const stage = $("stage");
    let g = null;
    stage.addEventListener("pointerdown", (e) => {
      if (e.button || viewer.busy || !viewer.card) return;
      g = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, t: performance.now(), on: viewer.card.el.contains(e.target) };
    });
    window.addEventListener("pointermove", (e) => {
      if (!g || e.pointerId !== g.id) return;
      const dx = e.clientX - g.x, dy = e.clientY - g.y;
      if (!g.pull && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) {
        g.pull = true;
        try {
          stage.setPointerCapture(e.pointerId);
        } catch (_) {}
      }
      if (!g.pull) return;
      const stuck = (dx > 0 && viewer.i === 0) || (dx < 0 && viewer.i === cards.length - 1);
      g.dx = stuck ? dx * 0.25 : dx;
      viewer.card.el.style.transform = `translateX(${g.dx}px) rotate(${g.dx * 0.03}deg)`;
    });
    const drop = (e) => {
      if (!g || e.pointerId !== g.id) return;
      const q = g, el = viewer.card && viewer.card.el;
      g = null;
      if (!el) return;
      el.style.transform = "";
      if (q.pull) {
        const fast = Math.abs(q.dx) / Math.max(1, performance.now() - q.t) > 0.45, to = viewer.i + (q.dx < 0 ? 1 : -1);
        if (e.type === "pointerup" && (Math.abs(q.dx) > 72 || (fast && Math.abs(q.dx) > 24)) && cards[to]) go(to, q.dx);
        else if (!calm.matches) el.animate([{ transform: `translateX(${q.dx}px) rotate(${q.dx * 0.03}deg)` }, { transform: "none" }], { duration: 260, easing: "cubic-bezier(.2,.9,.3,1.3)" });
      } else if (e.type === "pointerup" && q.on && Math.hypot(e.clientX - q.x, e.clientY - q.y) < 9) turn();
    };
    window.addEventListener("pointerup", drop);
    window.addEventListener("pointercancel", drop);
  }

  /* ------------------------------------------------------------------ the path: one stop for each postcard */
  const BEFORE = 12, laneY = (i) => 40 + 3 * Math.sin((2 * Math.PI * (26 * i + 13)) / 104);
  let steps = null, walkAt = 0;
  function path() {
    const s = $("strip"), k = viewer.k, sw = 26 * k, bits = [];
    s.style.width = (cards.length + BEFORE * 2 + 8) * sw + "px";
    $("lane").setAttribute("role", "group");
    $("lane").setAttribute("aria-label", say("path"));
    cards.forEach((c, i) => {
      const b = make("button", "stop-btn");
      b.type = "button";
      b.style.left = (i + BEFORE) * sw + "px";
      b.style.top = laneY(i) * k - 36 + "px";
      const off = map.sprite("stop", k), on = map.sprite("stop-on", k);
      if (off) (off.classList.add("off"), (off.style.marginTop = -0.5 * k + "px"));
      if (on) (on.classList.add("on"), (on.style.marginTop = -1.5 * k + "px"));
      b.append(...[off, on].filter(Boolean), make("b", "", placeOf(c).name));
      b.setAttribute("aria-label", tr(c.place));
      b.onclick = () => go(i);
      bits.push(b);
    });
    const n = make("span", "stop-btn"), sign = map.sprite("sign", k);
    n.style.left = (cards.length + BEFORE) * sw + "px";
    n.style.top = laneY(cards.length) * k - 36 + "px";
    if (sign) {
      sign.style.top = 36 - 9 * k + "px";
      n.append(sign);
    }
    n.append(make("b", "", say("next")));
    bits.push(n);
    s.replaceChildren(...bits);
    here();
  }
  /* marks the current stop. Its name always shows, the others wherever they fit next to it */
  function here() {
    const stops = [...$("strip").querySelectorAll(".stop-btn")], names = stops.map((b) => b.querySelector("b"));
    stops.forEach((b, i) => (i === viewer.i ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current")));
    const half = names.map((n) => n.offsetWidth / 2), x = (i) => i * 26 * viewer.k;
    names[viewer.i].style.visibility = "";
    for (const way of [-1, 1])
      for (let i = viewer.i + way, last = viewer.i; names[i]; i += way) {
        const fits = Math.abs(x(i) - x(last)) > half[i] + half[last] + 6;
        names[i].style.visibility = fits ? "" : "hidden";
        if (fits) last = i;
      }
  }
  function walker(look, f) {
    const w = $("walker"), key = look + viewer.k;
    if (w.dataset.key !== key) {
      const names = [0, 1, 2].map((n) => map.sprite("me:" + look + ":" + n, viewer.k) || map.sprite("traveller" + n, viewer.k)).filter(Boolean);
      w.replaceChildren(...names);
      w.dataset.key = key;
    }
    [...w.children].forEach((c, n) => c.classList.toggle("now", n === f));
  }
  function placeWalker(pos) {
    const k = viewer.k, sw = 26 * k;
    walkAt = pos;
    $("strip").style.transform = `translate3d(${-Math.round((pos + BEFORE + 0.5) * sw)}px,0,0)`;
    $("walker").style.transform = `translate3d(0,${Math.round(laneY(pos) * k + 1.4 * k)}px,0)`;
  }
  function walkTo(i, now) {
    here();
    cancelAnimationFrame(steps);
    const from = walkAt, far = Math.abs(i - from), look = cards[i].id;
    if (now || calm.matches || far < 0.01) {
      placeWalker(i);
      return walker(look, 0);
    }
    const ms = Math.min(1500, 420 + far * 190), t0 = performance.now(), was = $("walker").dataset.key || "";
    const old = was.slice(0, -1) || look;
    const run = (t) => {
      const p = Math.min(1, Math.max(0, (t - t0) / ms)), e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      placeWalker(from + (i - from) * e);
      walker(p < 0.6 ? old : look, p === 1 ? 0 : 1 + (Math.floor((t - t0) / 110) % 2));
      if (p < 1) steps = requestAnimationFrame(run);
    };
    steps = requestAnimationFrame(run);
  }

  /* ------------------------------------------------------------------ the passport */
  const dated = (c) => {
    const own = cards.filter((k) => k.date && (landmark(k.landmark) || {}).country === c.id).map((k) => k.date);
    if (D.cruise && D.cruise.stamps && D.cruise.stamps.includes(c.id)) own.push(D.cruise.from);
    return own.sort()[0] || "";
  };
  const spread = () => window.matchMedia("(min-width: 760px) and (min-height: 560px), (min-width: 760px) and (max-height: 520px) and (orientation: landscape)").matches; // two pages next to each other, as in site.css
  function passport() {
    const list = D.countries.map((c) => ({ c, d: dated(c) })).sort((a, b) => (!a.d - !b.d) || (a.d < b.d ? -1 : a.d > b.d ? 1 : 0) || tr(a.c.name).localeCompare(tr(b.c.name), lang));
    const bits = [], id = make("section", "page"), me = make("div", "id"), who = make("div", "who"), photo = make("div", "photo"), img = make("img"), k = crisp(small() || window.innerHeight < 380 ? 3 : 4), pageWidth = $("pages").clientWidth / (spread() ? 2 : 1);
    img.src = "img/me.png";
    img.alt = "";
    img.style.width = 22 * k + "px";
    photo.style.height = 33 * k + "px";
    photo.append(img);
    const facts = make("dl");
    const fact = (a, b) => {
      const w = make("div");
      w.append(make("dt", "", a), make("dd", "", b));
      facts.append(w);
    };
    if (D.name) {
      const room = pageWidth - 60 - 22 * k; // beside the photo
      fact(say("name"), D.name);
      facts.lastChild.className = "name";
      facts.lastChild.style.setProperty("--u", crisp(Math.max(1, Math.min(4, Math.floor(room / [...D.name].length / 8)))) + "px"); // one pixel of its letters
    }
    fact(say("countries"), D.countries.length);
    fact(say("cards"), cards.length);
    who.append(photo, facts);
    const h = make("h2", "", say("passport"));
    h.id = "p-title";
    me.append(h, who);
    const more = make("dl", "more"), stamps = list.filter((x) => x.d);
    [[say("home"), tr(D.home.name)], [say("first"), stamps.length ? date(stamps[0].d) : ""], [say("last"), stamps.length ? date(stamps[stamps.length - 1].d) : ""]].forEach(([a, b]) => {
      if (!b) return;
      const w = make("div");
      w.append(make("dt", "", a), make("dd", "", b));
      more.append(w);
    });
    me.append(more);
    const flags = make("div", "flags"), fly = (k2) => flags.replaceChildren(...list.map((x) => map.sprite("cloth:" + x.c.map, crisp(k2)) || map.sprite("cloth:any", crisp(k2))).filter(Boolean));
    fly(small() || window.innerHeight < 520 ? 2 : 3);
    me.append(flags);
    id.append(me);
    bits.push(id);
    const per = 6, pages = Math.ceil((list.length + 1) / per);
    const flat = window.innerHeight < 520 && window.innerWidth > window.innerHeight, room = [(pageWidth - 24) / (flat ? 3 : 2) - 4, ($("pages").clientHeight - 45) / (flat ? 2 : 3) - 30]; // for one stamp
    const scale = Math.min(2, crisp(Math.max(1, Math.min(room[0] / 80, room[1] / 62))));
    for (let p = 0; p < pages; p++) {
      const page = make("section", "page"), grid = make("div", "stamps");
      for (let j = 0; j < per; j++) {
        const x = list[p * per + j];
        if (!x) {
          const e = make("div", "stamp empty");
          if (p * per + j === list.length) {
            const s = map.sprite("sign", crisp(3));
            if (s) e.append(s);
            e.append(make("span", "", say("next")));
          }
          grid.append(e);
          continue;
        }
        const b = make("button", "stamp");
        b.type = "button";
        b.append(stampImage(x.c, scale), make("span", "", tr(x.c.name)));
        b.onclick = () => closePassport(x.c);
        grid.append(b);
      }
      page.append(grid);
      bits.push(page);
    }
    if (spread() && bits.length % 2) bits.push(make("section", "page"));
    bits.forEach((p, i) => p.append(make("p", "no", i + 1)));
    $("pages").replaceChildren(...bits);
    $("pages").querySelectorAll("button.stamp").forEach((b, j) => {
      const c = list[j].c, tall = () => parseFloat(b.firstChild.style.height) + b.lastChild.offsetHeight + 3 > b.clientHeight;
      for (let k = scale - 1 / dpr(); k >= 1 && tall(); k -= 1 / dpr()) b.firstChild.replaceWith(stampImage(c, k)); // a long name takes two lines
    });
    const over = () => me.scrollHeight > me.clientHeight; // a short screen: smaller flags, then less air, then one line fewer
    if (over()) fly(2);
    for (const c of ["tight", "tighter"]) if (over()) me.classList.add(c);
    $("cover").replaceChildren();
    const emblem = map.sprite("passport", crisp(6));
    if (emblem) $("cover").append(emblem);
    $("cover").append(make("span", "", say("passport")));
    fill($("p-close"), say("close"), "cross");
    for (const [b, n, l] of [[$("p-prev"), "left", "prevPage"], [$("p-next"), "right", "nextPage"]]) {
      b.replaceChildren(icon(n));
      b.setAttribute("aria-label", say(l));
    }
  }
  const stamped = new WeakSet();
  function turnPages() {
    const p = $("pages"), all = [...p.children], w = all[0].offsetWidth, i = Math.round(p.scrollLeft / w), n = Math.round(p.clientWidth / w);
    $("p-prev").disabled = i <= 0;
    $("p-next").disabled = i + n >= all.length;
    all.slice(i, i + n).forEach((q) => {
      if (stamped.has(q)) return;
      stamped.add(q);
      [...q.querySelectorAll("button.stamp")].forEach((b, j) => {
        for (const e of b.querySelectorAll("img, .plain")) e.style.animationDelay = (viewer.fresh ? 900 : 120) + j * 110 + "ms";
        b.classList.add("thump");
      });
    });
  }
  function leaf(by) {
    const p = $("pages"), w = p.children[0].offsetWidth, n = Math.round(p.clientWidth / w);
    p.scrollTo({ left: Math.round(p.scrollLeft / w + by * n) * w, behavior: calm.matches ? "auto" : "smooth" });
  }
  function openPassport() {
    if (viewer.on || bag.on) return;
    const s = $("passport");
    viewer.back = document.activeElement;
    s.hidden = false;
    $("ui").inert = $("map").inert = true;
    passport();
    $("pages").scrollLeft = 0;
    viewer.fresh = true;
    s.classList.add("in");
    $("cover").classList.remove("open");
    void $("cover").offsetWidth;
    $("cover").classList.add("open");
    turnPages();
    clearTimeout(viewer.leaf);
    if (!spread() && !calm.matches) viewer.leaf = setTimeout(() => !s.hidden && $("pages").scrollLeft === 0 && leaf(1), 1900); // on to the first stamps
    setTimeout(() => (viewer.fresh = false), 700);
    map.pause(true);
    tags();
    $("passport").focus({ preventScroll: true });
  }
  function closePassport(c) {
    $("passport").hidden = true;
    $("ui").inert = $("map").inert = false;
    map.pause(false);
    if (viewer.back && viewer.back.isConnected) viewer.back.focus({ preventScroll: true });
    if (c && c.id) {
      if (inland()) (swap(0), address(false));
      const spot = map.markers().find((m) => m.id === c.id) || map.markers().find((m) => (landmark(m.id) || {}).country === c.id);
      if (spot) choose({ kind: spot.kind, id: spot.id });
    }
    tags();
  }
  for (const e of ["pointerdown", "keydown"]) $("passport").addEventListener(e, () => clearTimeout(viewer.leaf));
  $("pages").addEventListener("scroll", () => {
    clearTimeout(viewer.scroll);
    viewer.scroll = setTimeout(turnPages, 60);
  });

  /* ------------------------------------------------------------------ at home: the backpack next to the front door */
  const B = window.BACKPACK, all = (D.backpack || []).filter((t) => t.id === "me" || (t.id !== "closed" && B.pieces[t.id]));
  const packed = () => all.filter((t) => !t.season || t.season.includes(map.season())); // skis in winter, the via ferrata set from spring to autumn
  const either = (x) => (typeof x === "string" ? x : tr(x)), OUTSIDE = ["shoes", "laptop", "boots", "buds", "ferrata", "skis", "cody"]; // these are there before the bag opens
  const packing = () => Promise.all(["things", "doorstep-" + map.season(), "street-" + map.season()].map((n) => picture("img/home/" + n + ".png")));
  function sketch(w, h, draw) {
    const c = make("canvas"), g = c.getContext("2d");
    c.width = w;
    c.height = h;
    c.setAttribute("aria-hidden", "true");
    draw((x, y, a, b, colour) => ((g.fillStyle = colour), g.fillRect(x, y, a, b)), g);
    return c;
  }
  const INK = "#23204a", art = (v) => `calc(var(--k) * ${v}px)`; // measured in pixels of the drawing
  function put(el, x, y, w, h, z) {
    el.style.cssText = `left:${art(x)};top:${art(y)};width:${art(w)};height:${art(h)};z-index:${z}`;
    return el;
  }
  const LAYERS = Object.keys((B || { pieces: {} }).pieces);
  /* one drawing from img/home/things.png, at its place in the yard or inside a button that is already there */
  function piece(n, cls, from) {
    const [sx, sy, w, h, x, y] = B.pieces[n], c = sketch(w, h, (_, g) => g.drawImage(bag.sheet, sx, sy, w, h, 0, 0, w, h));
    if (cls) c.className = cls;
    return put(c, from ? x - from[0] : x, from ? y - from[1] : y, w, h, LAYERS.indexOf(n) + 1);
  }
  function spot(id) {
    if (id === "me") return B.label;
    const [, , w, h, x, y] = B.pieces[id];
    return [x, y, w, Math.min(h, B.seen[id] || h)];
  }
  function unpack() {
    const step = make("img"), parts = [put(step, -B.step.door, -B.step.floor, B.step.w, B.step.h, 0)], here = (id) => packed().some((t) => t.id === id);
    step.src = "img/home/doorstep-" + map.season() + ".png";
    step.alt = "";
    if (bag.open) parts.push(...["shade", "back", "front", "pocket"].map((n) => piece(n)));
    else {
      const [, , w, h, x, y] = B.pieces.closed, lid = put(button("", "", liftLid), x, y, w, h, LAYERS.indexOf("closed") + 1);
      lid.className = "lid";
      lid.setAttribute("aria-label", say("lid"));
      lid.append(piece("closed", "", [x, y]));
      parts.push(piece("shade-closed"), lid);
    }
    for (const t of packed()) {
      if (!bag.open && !OUTSIDE.includes(t.id)) continue;
      const at = spot(t.id), b = put(button("", "", () => look(t.id)), ...at, LAYERS.indexOf(t.id === "me" ? "pocket" : t.id) + 1);
      b.className = "thing" + (["tablet", "reader", "pad"].includes(t.id) ? " pops" : "");
      b.dataset.id = t.id;
      b.setAttribute("aria-label", either(t.name));
      if (t.id === "cody") b.append(piece("cody", "asleep", at), piece("cody-awake", "awake", at));
      else if (t.id !== "me") b.append(piece(t.id, "", at));
      parts.push(b);
    }
    if (here("cody")) parts.push(piece("dogshade"), piece("tufts"), piece("zzz", "zzz"));
    $("yard").replaceChildren(...parts);
  }
  /* the same white corners and red arrow the map uses */
  function corners(id) {
    let [x, y, w, h] = spot(id);
    if (id === "cody") [, , w, h, x, y] = B.pieces["cody-awake"];
    else y -= 4;
    const W = w + 8, H = h + 20, mid = W >> 1, bars = [];
    for (const [a, s] of [[1, 1], [W - 1, -1]]) for (const [b, t] of [[13, 1], [H - 1, -1]]) bars.push([s > 0 ? a : a - 6, t > 0 ? b : b - 2, 6, 2], [s > 0 ? a : a - 2, t > 0 ? b : b - 6, 2, 6]);
    for (let i = 0; i < 5; i++) bars.push([mid - 5 + i, 1 + i, 11 - 2 * i, 1, i ? "#e2483d" : "#ff8a7a"]);
    const c = sketch(W, H, (rect) => {
      for (const [a, b, m, n] of bars) (rect(a - 1, b, m + 2, n, INK), rect(a, b - 1, m, n + 2, INK));
      for (const [a, b, m, n, colour] of bars) rect(a, b, m, n, colour || "#ffffff");
    });
    c.className = "mark";
    return put(c, x - 4, y - 16, W, H, LAYERS.length + 2);
  }
  function look(id) {
    bag.id = id;
    const y = $("yard"), old = y.querySelector(".mark");
    y.querySelectorAll(".thing").forEach((b) => {
      b.classList.toggle("up", b.dataset.id === id);
      b.setAttribute("aria-pressed", String(b.dataset.id === id));
    });
    y.classList.toggle("awake", id === "cody");
    if (old) old.remove();
    if (id !== "me" && id !== "closed") y.append(corners(id));
    read();
  }
  function nextThing(by) {
    if (!bag.open) return liftLid();
    const list = packed();
    look(list[(list.findIndex((t) => t.id === bag.id) + by + list.length) % list.length].id);
  }
  /* the note is a luggage tag */
  function luggageTag(cols, rows, hole) {
    return sketch(cols + 2, rows + 2, (rect) => {
      const row = (r) => [Math.max(0, 9 - r, 9 - (rows - 1 - r)), cols - (r === 0 || r === rows - 1 ? 1 : 0)];
      for (let r = 0; r < rows; r++) {
        const [a, b] = row(r);
        (rect(a, r + 1, b - a + 2, 1, INK), rect(a + 1, r, b - a, 3, INK));
      }
      for (let r = 0; r < rows; r++) {
        const [a, b] = row(r);
        rect(a + 1, r + 1, b - a, 1, r < rows - 3 ? "#fff3d6" : "#ead8ae");
      }
      const cy = Math.round(rows / 2) - 1;
      for (let y = -5; hole && y <= 5; y++)
        for (let x = -5; x <= 5; x++) {
          const d = Math.hypot(x, y);
          if (d <= 4.6) rect(12 + x, cy + 1 + y, 1, 1, d <= 2.4 ? INK : Math.hypot(x + 0.5, y + 0.5) <= 3.4 ? "#ff7a68" : "#e2483d");
        }
    });
  }
  function read() {
    const t = (D.backpack || []).find((x) => x.id === bag.id) || all[0], n = $("b-note"), kind = n.querySelector(".kind"), hand = n.querySelector(".hand"), link = $("b-link"), u = bag.unit;
    kind.textContent = either(t.name);
    hand.textContent = tr(t.text);
    link.hidden = !t.link;
    if (t.link) {
      link.textContent = t.link.text;
      link.href = t.link.url;
    }
    $("b-close").classList.toggle("gold", !t.link);
    kind.style.fontSize = (bag.small ? 21 : u * 7 + 4) + "px";
    kind.style.lineHeight = kind.style.fontSize;
    const space = n.clientHeight - parseFloat(n.style.paddingTop) - parseFloat(n.style.paddingBottom) - kind.offsetHeight - 2;
    for (const f of [10, 9, 8, 7, 6, 5.5, 5]) { // the handwriting gets smaller until it fits
      hand.style.fontSize = f * u + "px";
      hand.style.lineHeight = Math.round(f * u * 0.92) + "px";
      if (hand.scrollHeight <= space && hand.scrollWidth <= hand.clientWidth + 1) break;
    }
  }
  /* tall screens: note and button under the lawn. Wide ones: next to the door */
  function arrange() {
    const s = $("bag"), css = getComputedStyle(s), [pt, pr, pb, pl] = ["Top", "Right", "Bottom", "Left"].map((e) => parseFloat(css["padding" + e]));
    const w = window.innerWidth - pl - pr, h = window.innerHeight - pt - pb, wide = w > h * 1.15, low = wide && h < 560, tight = !wide && h < 790, tiny = !wide && h < 540;
    const UP = 126, TALL = 174, ACROSS = 130, whole = (v) => Math.round(v * dpr()) / dpr();
    let k, x, y, u, nx, ny, nw, nh, by, act = tiny ? 44 : tight || low ? 48 : 51;
    if (wide) {
      const head = low ? 4 : 100, foot = 4, edge = low ? 18 : 34, free = h - head - foot;
      k = Math.min(crisp(free / TALL), crisp((w - 270 - 2 * edge) / ACROSS));
      u = low ? 3 : Math.max(3, Math.min(6, Math.floor(k + 0.01)));
      nw = Math.min(low ? 330 : 106 * u, w - ACROSS * k - 2 * edge);
      nh = low ? 117 : 42 * u;
      x = Math.max((ACROSS * k) / 2 + 6, (w - nw - edge) / 2);
      y = head + UP * k + (free - TALL * k) * 0.55;
      nx = w - edge - nw;
      by = h - foot - act - (low ? 14 : 24);
      ny = low ? by - 15 - nh : Math.min(y - 40 * k, by - 28 - nh);
      if (!low) by = ny + nh + 28;
    } else {
      const head = tiny ? 58 : tight ? 78 : 108, foot = tiny ? 8 : tight ? 11 : 16, gap = tiny ? 9 : tight ? 12 : 18;
      u = w >= 700 ? 4 : 3;
      nh = tiny ? 96 : tight ? 102 : 42 * u;
      const free = h - head - foot - act - gap - nh - 3;
      k = Math.max(1, Math.min(crisp(free / TALL), crisp(w / ACROSS)));
      nw = Math.min(w - 24, 122 * u);
      x = w / 2;
      y = head + UP * k + Math.max(0, free - TALL * k) / 2;
      nx = (w - nw) / 2;
      by = h - foot - act;
      ny = by - gap - nh;
    }
    s.classList.toggle("wide", wide);
    s.classList.toggle("low", low);
    s.classList.toggle("tight", tight);
    s.classList.toggle("tiny", tiny);
    s.style.setProperty("--k", k);
    s.style.setProperty("--x", whole(pl + x) + "px");
    s.style.setProperty("--y", whole(pt + y) + "px");
    const cols = Math.round(nw / u) - 2, rows = Math.round(nh / u) - 2, hole = !tiny && nw >= 290, n = $("b-note"), old = n.querySelector("canvas");
    Object.assign(n.style, { left: whole(pl + nx) + "px", top: whole(pt + ny) + "px", width: (cols + 2) * u + "px", height: (rows + 2) * u + "px", padding: `${2 * u}px ${4 * u}px ${4 * u}px ${(hole ? 21 : 9) * u}px` });
    if (old) old.remove();
    n.prepend(luggageTag(cols, rows, hole));
    Object.assign($("b-acts").style, { left: pl + (wide ? nx : 18) + "px", top: whole(pt + by) + "px", width: (wide ? nw : w - 36) + "px" });
    $("b-acts").querySelectorAll(".btn").forEach((b) => (b.style.height = act + "px"));
    Object.assign(bag, { unit: u, small: tight || low });
    if (!low) {
      $("b-title").style.setProperty("font-size", "");
      fit($("b-title"), Math.min(w - 21 - 18 - 90 - 15, wide || w >= 700 ? 1e4 : 246));
    }
  }
  function dress() {
    if ($("bag").hidden) return;
    $("b-title").textContent = say("bag");
    $("b-close").textContent = say("closeBag");
    $("yard").classList.remove("fresh");
    arrange();
    unpack();
    look(bag.id);
  }
  function liftLid() {
    if (!bag.on || bag.open) return;
    clearTimeout(bag.timer);
    bag.open = true;
    if (bag.id === "closed") bag.id = "me";
    const held = $("yard").contains(document.activeElement);
    dress();
    $("yard").classList.add("fresh");
    if (held) $("yard").querySelector('[data-id="me"]').focus({ preventScroll: true });
  }
  /* the picture opens from the backpack in the corner, and closes on it again */
  function iris(opens) {
    const b = $("pack").getBoundingClientRect(), x = Math.round(b.width ? b.left + b.width / 2 : window.innerWidth / 2), y = Math.round(b.width ? b.top + b.height / 2 : window.innerHeight / 2);
    const r = Math.ceil(Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y))), f = [0, r].map((v) => ({ clipPath: `circle(${v}px at ${x}px ${y}px)` }));
    return $("bag").animate(opens ? f : f.reverse(), { duration: opens ? 520 : 360, easing: "steps(13)" });
  }
  function openBag(instant) {
    if (bag.on || bag.busy || busy() || viewer.busy || !all.length) return;
    bag.on = true;
    viewer.back = document.activeElement;
    address("backpack", true);
    packing().then(
      ([sheet]) => {
        if (!bag.on) return; // closed again before the pictures were there
        Object.assign(bag, { sheet, open: calm.matches, id: calm.matches ? "me" : "closed" });
        $("bag").hidden = false;
        $("ui").inert = $("map").inert = true;
        dress();
        tags();
        if (!instant && !calm.matches) iris(true);
        if (!bag.open) bag.timer = setTimeout(liftLid, 1900);
        setTimeout(() => bag.on && map.pause(true), 520);
        $("bag").focus({ preventScroll: true });
      },
      () => bag.on && closeBag()
    );
  }
  function closeBag(quiet) {
    if (!bag.on) return;
    clearTimeout(bag.timer);
    bag.on = false;
    map.pause(false);
    if (!quiet) address("", false);
    $("ui").inert = $("map").inert = false;
    const back = viewer.back && viewer.back.isConnected ? viewer.back : $("pack"), s = $("bag");
    if (back) back.focus({ preventScroll: true });
    const end = () => {
      s.hidden = true;
      bag.busy = false;
      $("yard").replaceChildren();
      tags();
    };
    if (calm.matches || s.hidden) return end();
    bag.busy = true;
    iris(false).onfinish = end;
  }

  /* ------------------------------------------------------------------ from one map into the next */
  let moving = false;
  const beat = (ms) => new Promise((ok) => setTimeout(ok, ms));
  /* a map is made as soon as somebody wants to see it */
  function prepare(k) {
    if (!LEVELS[k]) return Promise.reject(new Error("There is no such map"));
    if (!k) return Promise.resolve();
    if (!maps[k]) {
      const m = (maps[k] = window.createMap($("map"), { land: LEVELS[k].id, reduced: calm.matches, night, season: map.season(), onPick: pick, onFind: find, onMove: () => map === m && tags() }));
      m.canvas.hidden = true;
      m.there = m.ready.then(
        () => (m.start({}), m.pause(true), (m.awake = true), unread(), insets()),
        (e) => (m.canvas.remove(), delete maps[k], Promise.reject(e))
      );
    }
    return maps[k].there;
  }
  /* another map, all at once */
  function swap(k, flying) {
    const from = map, to = maps[k];
    map = to;
    level = k;
    if (!flying) (to.season(from.season(), true), to.home());
    from.select(null);
    from.canvas.hidden = true;
    to.canvas.hidden = false;
    from.pause(true);
    to.pause(false);
    talk.who = null;
    tell(null);
    choice = nothing();
    $("back").hidden = $("pack").hidden = !inland();
    if (inland()) notes.set(LEVELS[k].id, "1");
    unread();
    language(); // another title, other places
    panel(true);
  }
  /* One map further in: the camera falls on the house (or on the Parliament) until every pixel is a large square, and out of the squares comes Hungary (or Budapest). */
  function enter(quiet, then) {
    const k = level + 1, L = LEVELS[k];
    if (!L || moving) return false;
    moving = true;
    choose({ kind: "none" }, true); // the panel makes room
    const up = map, here = prepare(k), m = maps[k], p = $("pack"), at = up.screen(L.door), first = p.hidden;
    p.hidden = false;
    if (first && !calm.matches && at) {
      // the backpack leaves the house: where that is, stays between us
      const b = p.getBoundingClientRect(), dx = at.x - b.left - b.width / 2, dy = at.y - b.top - b.height / 2;
      p.animate([{ transform: `translate(${dx}px,${dy}px) scale(.3)` }, { transform: `translate(${dx * 0.55}px,${dy * 0.55 - 110}px) scale(.8) rotate(-12deg)`, offset: 0.45 }, { transform: "none" }], { duration: 900, easing: "cubic-bezier(.4,.1,.5,1)" });
    }
    Promise.all([here, calm.matches ? null : new Promise((ok) => up.dive(L.at, m.height() * L.close, 1150, ok))])
      .then(() => m.season(up.season(), true))
      .then(async () => {
        m.home();
        if (!calm.matches) {
          m.squares(8);
          m.canvas.hidden = false;
          m.pause(false);
          await m.canvas.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 280, easing: "steps(4)" }).finished;
        }
        if (!quiet) address(L.id, true);
        swap(k, true);
        if (!calm.matches) for (const n of [4, 2, 1]) (await beat(90), m.squares(n));
        moving = false;
        if (then) then();
      })
      .catch(() => {
        moving = false;
        p.hidden = first;
        up.home();
        choose(nothing(), true);
      });
    return true;
  }
  function leave(quiet, then) {
    const k = level - 1, L = LEVELS[level];
    if (!inland() || moving) return false;
    moving = true;
    const m = map, near = m.height() * L.close;
    choose({ kind: "none" }, true);
    Promise.all([prepare(k).then(() => maps[k].season(m.season(), true)), calm.matches ? null : new Promise((ok) => m.home(420, ok))]).then(async () => {
      const up = maps[k];
      if (calm.matches) up.home();
      else {
        for (const n of [2, 4, 8]) (m.squares(n), await beat(80));
        up.canvas.hidden = false;
        up.pause(false);
        up.rise(L.at, near, 1100);
        await m.canvas.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 280, easing: "steps(4)" }).finished;
        m.squares(1);
      }
      swap(k, true);
      if (!quiet) address("", false);
      moving = false;
      if (then) then();
    }, () => (moving = false));
    return true;
  }
  /* through all the maps in between */
  function goTo(k, quiet) {
    if (k > level) enter(quiet, () => goTo(k, quiet));
    else if (k < level) leave(quiet, () => goTo(k, quiet));
  }

  /* ------------------------------------------------------------------ what only happens now and then: js/events.js has the list and the dice */
  const E = window.EVENTS;
  const fate = { next: null, on: null, timer: 0, hinted: -1, title: null, count: null, words: null, keys: null, taps: [] }; // next: what is about to happen; on: the map on which something is happening
  const seenBefore = () => (notes.get("events") || "").split(",").filter(Boolean);
  function quiet() {
    // the page looks as usual again
    Object.assign(fate, { on: null, title: null, count: null, words: null, keys: null });
    delete document.documentElement.dataset.event;
    document.querySelectorAll(".board, .announce").forEach((b) => b.remove());
    const back = fate.mode;
    fate.mode = null;
    if (back != null && back !== night) turnNight(back);
    language();
  }
  /* what an event may do to the page around the map */
  const stage = {
    lang: () => lang,
    tr,
    say: (who, words, ms) => !busy() && speak(who, tr(words), ms),
    name: (words, ms) => tell(words && { name: words }, ms),
    title: (words) => ((fate.title = words), language(), headline()),
    count: (words) => ((fate.count = words), count()),
    /* the event would like it to be night, or day; afterwards everything is as it was, unless somebody has pressed the button */
    night(on) {
      if (night === on) return;
      if (fate.mode == null) fate.mode = night;
      turnNight(on);
    },
    nameOf,
    panel: (on) => on || choose({ kind: "none" }, true),
    keys: (f) => (fate.keys = f),
    /* a box of its own over the map, until the event is over; write() fills it, and again in the other language.
     * With close() it is a page that lies over everything else, and Escape closes it */
    board(kind, write, close) {
      const b = make("div", "board " + kind);
      if (close) {
        b.tabIndex = -1;
        b.setAttribute("role", "alertdialog");
        b.setAttribute("aria-modal", "true");
        b.addEventListener("keydown", (e) => (e.stopPropagation(), e.key === "Escape" && close()));
        document.body.append(b);
      } else $("ui").append(b);
      fate.words = () => b.isConnected && write(b);
      fate.words();
      if (close) b.focus();
      return Object.assign(b, { words: fate.words });
    },
  };
  /* in the middle of the screen for a moment, then small under the counter */
  function announce(e) {
    const b = make("div", "announce box"), m = map;
    b.setAttribute("role", "status");
    b.append(make("p", "", say("kinds")[e.chance || "real"].split(":")[0]), make("h2", "", tr(e.name)));
    $("ui").append(b);
    setTimeout(() => {
      b.remove();
      if (fate.on === m && document.documentElement.dataset.event === e.id) tell(e, 5000);
    }, 3400);
  }
  function happen(e) {
    fate.next = null;
    const m = map;
    return E.load().then(({ sheet, sprites, plays }) => {
      if (m !== map || busy() || moving) return void ((fate.next = e), wonderAbout()); // too late, or too early
      every().forEach((q) => q.drop());
      fate.on = m;
      document.documentElement.dataset.event = e.id;
      notes.set("events", [e.id, ...seenBefore().filter((id) => id !== e.id)].join(","));
      if (choice.kind === "latest") map.select(null); // the name tag would only be in the way
      m.happen(plays[e.id], sheet, sprites, stage, quiet);
      if (e.id !== "oops") announce(e); // that one is a surprise
    });
  }
  /* waits until somebody looks at the right map; the house on the map before it knows that something is going on inside */
  function wonderAbout(ms = 1500) {
    clearTimeout(fate.timer);
    fate.timer = setTimeout(() => {
      const e = fate.next, k = e ? Math.max(0, LEVELS.findIndex((q) => q.id === (e.land || ""))) : 0;
      if (!e) return;
      if (busy() || moving || map.opening() || document.hidden) return wonderAbout();
      if (k === level) return void happen(e).catch(() => {}); // without the drawings nothing happens, and nobody misses it
      if (k > level && fate.hinted !== level && !talk.who) {
        fate.hinted = level;
        speak(LEVELS[level + 1].door, tr(e.hint), 8000);
      }
      wonderAbout();
    }, ms);
  }
  /* seven taps on the title, and one of the big ones comes at once */
  $("title").addEventListener("click", () => {
    const now = Date.now(), seen = seenBefore();
    fate.taps = [...fate.taps.filter((t) => now - t < 4000), now];
    if (fate.taps.length < 7 || map.opening() || moving) return;
    fate.taps = [];
    fate.next = E.wonder(Math.random, { last: seen[0], all: seen, calm: calm.matches });
    if (level) goTo(0);
    wonderAbout(300);
  });
  /* the secret page: hold the passport for five seconds. Everything that can happen, one tap away, and everything there is to find */
  function secrets(page) {
    const old = document.querySelector(".secret");
    if (old) old.remove();
    if (page == null) return $("passport-open").focus();
    const b = make("div", "secret"), sheet = make("div", "sheet box"), tabs = make("div", "tabs"), list = make("div", "list"), x = make("button", "x"), shut = () => secrets(null);
    const line = (text, small, go) => {
      const q = make(go ? "button" : "p", "", text);
      if (small) q.append(make("small", "", small));
      if (go) (q.type = "button"), (q.onclick = go);
      list.append(q);
    };
    b.setAttribute("role", "dialog");
    b.setAttribute("aria-modal", "true");
    b.setAttribute("aria-label", say("secret"));
    say("tabs").forEach((t, i) => {
      const q = make("button", "btn" + (i === page ? " gold" : ""), t);
      q.type = "button";
      q.setAttribute("aria-pressed", String(i === page));
      q.onclick = () => secrets(i);
      tabs.append(q);
    });
    if (!page)
      for (const [k, name] of Object.entries(say("kinds"))) {
        list.append(make("h3", "", name));
        for (const e of E.list.filter((q) => (q.chance || "real") === k)) {
          const land = LEVELS.findIndex((q) => q.id === (e.land || "")), when = e.days ? e.days.map(date).join(" – ") : "";
          line(tr(e.name), [when, e.land && tr(LEVELS[land].name)].filter(Boolean).join(", "), () => {
            shut();
            fate.next = e;
            if (land !== level) goTo(land);
            wonderAbout(300);
          });
        }
      }
    else {
      LEVELS.forEach((L, k) => {
        if (!k) return;
        const J = L.jokes, e = eggs(k), all = [...J.scenery, ...(J.lines || [J.train]), ...YEAR.all.flatMap((s) => J.guests[s].flatMap((g) => [g, g.drop]))].filter((q) => q && q.id);
        list.append(make("h3", "", `${tr(L.name)} (${e.found.size}/${e.all.length})`));
        for (const id of e.all) ((q) => q && line((e.found.has(id) ? "✓ " : "") + tr(q.name), tr(q.say)))(all.find((q) => q.id === id));
      });
      for (const s of YEAR.all) {
        list.append(make("h3", "", say("title") + ": " + say("year")[s]));
        for (const t of new Set([...YEAR.scenery[s], ...YEAR.guests[s]].filter((q) => q.say).map((q) => tr(q.say)))) line(t);
      }
    }
    x.type = "button";
    x.setAttribute("aria-label", say("close"));
    x.append(icon("cross"));
    x.onclick = shut;
    b.onclick = (e) => e.target === b && shut();
    b.addEventListener("keydown", (e) => (e.stopPropagation(), e.key === "Escape" && shut()));
    sheet.append(tabs, list, x);
    b.append(sheet);
    document.body.append(b);
    tabs.children[page].focus();
  }
  const press = { timer: 0, done: false };
  $("passport-open").addEventListener("pointerdown", (e) => {
    if (e.button || map.opening()) return;
    press.done = false;
    clearTimeout(press.timer);
    press.timer = setTimeout(() => {
      press.done = true;
      if (navigator.vibrate) navigator.vibrate(12);
      secrets(0);
    }, 5000);
  });
  for (const e of ["pointerup", "pointercancel", "pointerleave"]) $("passport-open").addEventListener(e, () => clearTimeout(press.timer));
  document.addEventListener("pointerup", () => setTimeout(() => (press.done = false), 350)); // letting go is no tap
  $("passport-open").addEventListener("contextmenu", (e) => e.preventDefault());

  /* one visit, one roll of the dice */
  function rollTheDice() {
    const asked = new URLSearchParams(location.search).get("event"), seen = seenBefore();
    fate.next = asked ? E.find(asked) : E.roll(YEAR.date, Math.random, { first: !notes.get("been"), last: seen[0], calm: calm.matches });
    notes.set("been", "1");
    if (!fate.next) return;
    const k = LEVELS.findIndex((q) => q.id === fate.next.land);
    if (asked && k > level) goTo(k); // somebody wants to see it now
    wonderAbout(asked ? 1200 : YEAR.hello ? 10500 : 4500);
  }

  /* ------------------------------------------------------------------ the address bar: every postcard, the backpack, Hungary and Budapest have their own link */
  const LIFE = Date.now(), step = () => (history.state && history.state.life === LIFE ? history.state : { deep: 0 }); // only the steps we took ourselves
  const base = () => LEVELS[level].id;
  /* with push: something opens over the map on show; without: another postcard takes its place; without an id: it closes */
  function address(id, push) {
    try {
      const q = step(), url = (n) => (n ? "#" + n : location.pathname + location.search), there = location.hash === "#" + id; // somebody pasted the link, or came back to it
      if (push && !there) history.pushState({ life: LIFE, deep: q.deep + 1, under: base() }, "", url(id));
      else if (id) history.replaceState({ ...q, life: LIFE }, "", url(id));
      else if (q.deep && q.under === base()) history.back();
      else history.replaceState({ ...q, life: LIFE }, "", url(base()));
    } catch (_) {}
  }
  function follow() {
    if (viewer.busy || bag.busy || moving) return void setTimeout(follow, 120); // let the running animation finish first
    const id = location.hash.slice(1), i = cards.findIndex((c) => c.id === id), home = D.backpack && id === "backpack";
    if (viewer.on && i < 0) return closeCard(true), void setTimeout(follow, 120);
    if (bag.on && !home) return closeBag(true), void setTimeout(follow, 120);
    if (i >= 0) return viewer.on ? go(i) : openCard(i, true);
    if (home) return bag.on ? undefined : openBag(true);
    goTo(Math.max(0, LEVELS.findIndex((q) => q.id === id)), true);
  }
  window.addEventListener("popstate", follow);

  /* ------------------------------------------------------------------ language, day and night, buttons */
  let night = !!YEAR.days.fireworks;
  function language() {
    document.documentElement.lang = lang;
    document.title = say("title");
    const t = $("title"), was = t.textContent, usual = inland() ? tr(LEVELS[level].name) : say("title"), other = map === fate.on && fate.title, name = other ? tr(other) : usual;
    if (other && other.picture) t.replaceChildren(map.sprite(other.picture, crisp(3.5)));
    else if (was !== name || !t.children.length || t.querySelector("canvas")) t.replaceChildren(...[...name].map((ch) => make("span", "", ch)));
    t.setAttribute("aria-label", usual);
    fill($("back"), level > 1 ? tr(LEVELS[level - 1].name) : say("back"), "left");
    $("pack").setAttribute("aria-label", say("toBag"));
    $("pack").title = say("toBag");
    count();
    headline();
    if (label.who) $("what").textContent = tr(label.who.name);
    if (fate.words) fate.words();
    document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === lang)));
    $("map").setAttribute("aria-label", say("mapLabel"));
    $("passport-open").setAttribute("aria-label", say("passport"));
    $("passport-open").title = say("passport");
    $("night").setAttribute("aria-label", say(night ? "toDay" : "toNight"));
    $("night").title = say(night ? "toDay" : "toNight");
    $("zoom-in").setAttribute("aria-label", say("zoomIn"));
    $("zoom-out").setAttribute("aria-label", say("zoomOut"));
    const n = $("places");
    n.setAttribute("aria-label", say("places"));
    n.replaceChildren(
      ...map.markers().map((m) => {
        const b = make("button", "", nameOf(m.id));
        b.type = "button";
        b.onclick = () => (map.skip(), pick(m));
        return b;
      })
    );
    const next = make("button", "turner", say("toSeason")[following()]);
    next.type = "button";
    next.onclick = () => (map.skip(), turnTo(following()));
    n.append(next);
    if (!$("panel").hidden) panel(false);
    if (viewer.on) {
      heading();
      path();
      const old = viewer.card;
      viewer.card = build(cards[viewer.i]);
      viewer.card.photo = old.photo;
      old.el.replaceWith(viewer.card.el);
      viewer.turned = viewer.turned && !!viewer.card.text;
      if (viewer.turned) {
        viewer.card.inner.style.transition = "none";
        viewer.card.inner.classList.add("turned");
        requestAnimationFrame(() => (viewer.card.inner.style.transition = ""));
      }
      viewer.real = false;
      write(viewer.card);
      buttons();
    }
    if (bag.on) dress();
  }
  document.querySelectorAll("[data-lang]").forEach((b) =>
    b.addEventListener("click", () => {
      lang = b.dataset.lang;
      notes.set("lang", lang);
      language();
    })
  );
  function turnNight(on) {
    night = on;
    every().forEach((m) => m.night(on));
    dayAndNight();
  }
  function dayAndNight() {
    const b = $("night"), s = map.sprite(night ? "sun" : "moon", crisp(2));
    b.replaceChildren(...(s ? [s] : []));
    b.setAttribute("aria-label", say(night ? "toDay" : "toNight"));
    b.title = say(night ? "toDay" : "toNight");
    b.setAttribute("aria-pressed", String(night));
  }
  $("night").onclick = () => {
    if (hold.done) return void (hold.done = false); // the end of a long press
    if (seasonMenu(false)) return;
    const h = map === fate.on && map.happening();
    fate.mode = null; // from now on it is his choice
    if (h && h.needs === night) map.drop(); // no star storm by day, no eclipse at night
    turnNight(!night);
  };
  /* hold the sun or the moon: the four seasons */
  const hold = { timer: 0, done: false };
  function seasonMenu(open) {
    const m = $("seasons"), b = $("night"), was = !m.hidden;
    clearTimeout(hold.timer);
    b.classList.remove("held");
    b.setAttribute("aria-expanded", String(!!open));
    if (!open) {
      m.hidden = true;
      return was;
    }
    m.setAttribute("aria-label", say("seasons"));
    // next to the button; under it where the buttons stand in a row
    const column = getComputedStyle(b.parentElement).flexDirection.startsWith("column"), right = b.parentElement.offsetWidth - b.offsetLeft - b.offsetWidth;
    m.style.top = b.offsetTop + (column ? 0 : b.offsetHeight + 18) + "px";
    m.style.right = right + (column ? 63 : 0) + "px";
    m.replaceChildren(
      ...YEAR.all.map((s) => {
        const o = make("button"), k = map.sprite("season:" + s, crisp(3));
        o.type = "button";
        o.dataset.to = s;
        o.setAttribute("role", "menuitemradio");
        o.setAttribute("aria-checked", String(s === map.season()));
        o.setAttribute("aria-label", say("toSeason")[s]);
        o.title = say("toSeason")[s];
        if (k) o.append(k);
        o.onclick = () => (seasonMenu(false), turnTo(s));
        return o;
      })
    );
    m.hidden = false;
    m.classList.remove("in");
    void m.offsetWidth;
    m.classList.add("in");
    return true;
  }
  $("night").setAttribute("aria-haspopup", "menu");
  $("night").addEventListener("pointerdown", (e) => {
    if (e.button || map.opening()) return;
    hold.done = false;
    clearTimeout(hold.timer);
    try {
      $("night").setPointerCapture(e.pointerId); // so that sliding over to a season counts
    } catch (_) {}
    $("night").classList.add("held");
    hold.timer = setTimeout(() => {
      hold.done = seasonMenu(true);
      if (navigator.vibrate) navigator.vibrate(12);
    }, 420);
  });
  for (const e of ["pointerup", "pointercancel", "pointerleave"])
    $("night").addEventListener(e, (o) => {
      clearTimeout(hold.timer);
      $("night").classList.remove("held");
      if (e !== "pointerup" || !hold.done) return;
      const at = document.elementFromPoint(o.clientX, o.clientY), to = at && at.closest("#seasons button"); // slid over to one without letting go
      if (to) to.click();
      setTimeout(() => (hold.done = false), 350);
    });
  $("night").addEventListener("contextmenu", (e) => {
    e.preventDefault(); // long press on Android, right click, or the menu key
    if ($("night").classList.contains("held")) hold.done = true; // the phone was quicker than our own clock
    if ($("seasons").hidden && !map.opening()) seasonMenu(true);
    if (!e.clientX || e.pointerType === "") $("seasons").querySelector('[aria-checked="true"]').focus();
  });
  document.addEventListener("pointerdown", (e) => !e.target.closest("#seasons, #night") && seasonMenu(false), true);
  $("seasons").addEventListener("keydown", (e) => {
    const all = [...$("seasons").children], i = all.indexOf(document.activeElement), by = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
    if (by) all[(i + by + all.length) % all.length].focus();
    else if (e.key === "Escape") (seasonMenu(false), $("night").focus());
    else return;
    e.preventDefault();
    e.stopPropagation();
  });
  $("night").addEventListener("keydown", (e) => {
    if ((e.key !== "ArrowLeft" && e.key !== "ArrowDown") || map.opening()) return;
    e.preventDefault();
    e.stopPropagation();
    seasonMenu(true);
    $("seasons").querySelector('[aria-checked="true"]').focus();
  });
  if (D.name && document.fonts) setTimeout(() => document.fonts.load('32px "Press Start 2P"', D.name), 2500); // so the name is there when the passport opens
  $("passport-open").onclick = () => press.done || openPassport();
  $("p-close").onclick = () => closePassport();
  $("p-prev").onclick = () => leaf(-1);
  $("p-next").onclick = () => leaf(1);
  $("passport").addEventListener("click", (e) => e.target === $("passport") && closePassport());
  $("zoom-in").append(icon("plus", 2));
  $("zoom-out").append(icon("minus", 2));
  $("zoom-in").onclick = () => map.zoom(1.35);
  $("zoom-out").onclick = () => map.zoom(1 / 1.35);
  $("back").onclick = () => leave();
  $("pack").onclick = () => openBag();
  $("turn").onclick = turn;
  $("photo").onclick = reveal;
  $("older").onclick = () => go(viewer.i - 1);
  $("newer").onclick = () => go(viewer.i + 1);
  $("to-map").onclick = () => closeCard();
  $("b-close").onclick = () => closeBag();

  document.addEventListener("keydown", (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "Escape" && seasonMenu(false)) return;
    if (!$("passport").hidden) {
      if (e.key === "Escape") closePassport();
      else if (e.key === "ArrowRight") (e.preventDefault(), leaf(1));
      else if (e.key === "ArrowLeft") (e.preventDefault(), leaf(-1));
      return;
    }
    if (bag.on) {
      if (e.key === "Escape") closeBag();
      else if (e.key === "ArrowRight" || e.key === "ArrowDown") (e.preventDefault(), nextThing(1));
      else if (e.key === "ArrowLeft" || e.key === "ArrowUp") (e.preventDefault(), nextThing(-1));
      return;
    }
    if (viewer.on) {
      if (e.key === "Escape") closeCard();
      else if (e.key === "ArrowRight") go(viewer.i + 1);
      else if (e.key === "ArrowLeft") go(viewer.i - 1);
      else if (e.key === "ArrowUp" || e.key === "ArrowDown") turn();
      return;
    }
    if (map.opening()) return void map.skip();
    if (fate.keys && map === fate.on && fate.keys(e, true)) return e.preventDefault();
    const pan = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (pan) (e.preventDefault(), map.pan(...pan));
    else if (e.key === "+" || e.key === "=") map.zoom(1.35);
    else if (e.key === "-") map.zoom(1 / 1.35);
    else if (e.key === "Escape") $("panel").hidden ? leave() : putAway();
  });
  document.addEventListener("keyup", (e) => fate.keys && fate.keys(e, false));
  let sizing = 0, across = window.innerWidth;
  window.addEventListener("resize", () => {
    clearTimeout(sizing);
    sizing = setTimeout(() => {
      headline();
      if (across !== window.innerWidth && !$("panel").hidden) panel(false); // a phone turned to its side
      else insets();
      across = window.innerWidth;
      if (viewer.on) {
        sizes();
        language();
        placeWalker(viewer.i);
        $("walker").dataset.key = "";
        walker(cards[viewer.i].id, 0);
        deck(viewer.card);
      }
      if (bag.on) dress();
    }, 120);
  });
  if (calm.addEventListener) calm.addEventListener("change", () => every().forEach((m) => m.calm(calm.matches)));

  /* ------------------------------------------------------------------ begin */
  language();
  season(map.season());
  headline();
  if (!calm.matches)
    [...$("title").children].forEach((s, i) => s.animate([{ transform: "translateY(-180px)" }, { transform: "translateY(9px)", offset: 0.6 }, { transform: "translateY(-6px)", offset: 0.8 }, { transform: "none" }], { duration: 640, delay: 60 + i * 55, easing: "ease-out", fill: "backwards" }));
  map.ready
    .then(() => (document.fonts && document.fonts.ready ? Promise.race([document.fonts.ready, new Promise((ok) => setTimeout(ok, 1500))]) : null))
    .then(() => {
      headline();
      const p = map.sprite("passport", crisp(2));
      if (p) $("passport-open").replaceChildren(p);
      const b = map.sprite("pack", crisp(3));
      if (b) $("pack").replaceChildren(b);
      dayAndNight();
      unread();
      const direct = cards.findIndex((c) => "#" + c.id === location.hash), toBag = D.backpack && location.hash === "#backpack", further = LEVELS.findIndex((q) => q.id && "#" + q.id === location.hash);
      map.start({
        intro: direct < 0 && !toBag && further < 0,
        then() {
          world.awake = true;
          shown = D.countries.length;
          count();
          /* the map underneath, when the link leads to something that belongs to Hungary or Budapest */
          const under = (k, still) => prepare(k).then(() => still() && !inland() && swap(k), () => {});
          if (direct >= 0) {
            address("", false); // so that "back" leads to the map
            choice = { kind: "latest" };
            panel(false);
            map.select(spotOf(cards[direct]), { fly: false, look: cards[direct].id });
            openCard(direct, true);
            if (town(cards[direct].landmark)) under(levelOf(cards[direct].landmark), () => viewer.on);
          } else if (toBag) {
            address("", false);
            choice = { kind: "none" };
            openBag(true);
            under(1, () => bag.on);
          } else if (further > 0) {
            address("", false);
            goTo(further);
          } else {
            panel(true);
            choose({ kind: "latest" });
            if (YEAR.hello) setTimeout(() => !busy() && speak("me", tr(YEAR.hello), 7000), calm.matches ? 0 : 2200);
          }
          rollTheDice();
        },
      });
    })
    .catch((e) => {
      console.error(e);
      panel(false);
    });
})();
