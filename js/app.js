/* The page around the map: panel, postcards, path, passport, languages. */
(function () {
  "use strict";

  const D = window.MEMORIES;
  const YEAR = window.SEASONS;
  const cards = D.postcards.slice().sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0)); // the same day: as listed
  const country = (id) => D.countries.find((c) => c.id === id);
  const landmark = (id) => D.landmarks.find((l) => l.id === id);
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
      noPhoto: "No postcard from here yet", notYet: "I haven't been here yet", home: "Home", homeText: "Every trip starts here and ends with laundry.",
      day: (i) => "Day " + i, atSea: "At sea", prevDay: "Previous day", nextDay: "Next day",
      turn: "Turn it over", turnBack: "Turn it back", photo: "See the photo", drawing: "See the pixels",
      older: "Older", map: "Map", newer: "Newer", next: "Where next?", path: "Postcards in order",
      passport: "Passport", name: "Name", close: "Close", countries: "Countries", cards: "Postcards", first: "First stamp", last: "Latest stamp", page: (i, n) => "Page " + i + " of " + n, prevPage: "Previous page", nextPage: "Next page",
      toNight: "Switch to night", toDay: "Switch to day", zoomIn: "Zoom in", zoomOut: "Zoom out", places: "Places on the map", mapLabel: "Map of the places I've been",
      bag: "My backpack", toBag: "Open the backpack next to the house", lid: "Open the backpack", closeBag: "Close the bag",
      seasons: "Seasons", toSeason: { winter: "Make it winter", spring: "Make it spring", summer: "Make it summer", autumn: "Make it autumn" }, eggs: (n) => n + " of 6", allEggs: "All six! The bunny is proud of you.",
    },
    hu: {
      title: "Emlékek", count: (n) => "Eddig " + n + " ország",
      latest: "Legújabb képeslap", open: "Képeslap megnyitása", postcards: (n) => n + " képeslap",
      noPhoto: "Innen még nincs képeslap", notYet: "Itt még nem jártam", home: "Itthon", homeText: "Minden út itt kezdődik, és mosással ér véget.",
      day: (i) => i + ". nap", atSea: "Tengeren", prevDay: "Előző nap", nextDay: "Következő nap",
      turn: "Megfordítom", turnBack: "Megfordítom", photo: "Eredeti fotó", drawing: "Pixelkép",
      older: "Régebbi", map: "Térkép", newer: "Újabb", next: "Merre tovább?", path: "Képeslapok sorrendben",
      passport: "Útlevél", name: "Név", close: "Bezárás", countries: "Országok", cards: "Képeslapok", first: "Első pecsét", last: "Legutóbbi pecsét", page: (i, n) => i + ". oldal, összesen " + n, prevPage: "Előző oldal", nextPage: "Következő oldal",
      toNight: "Legyen éjszaka", toDay: "Legyen nappal", zoomIn: "Közelítés", zoomOut: "Távolítás", places: "Helyek a térképen", mapLabel: "Térkép a helyekről, ahol jártam",
      bag: "A hátizsákom", toBag: "A ház melletti hátizsák kinyitása", lid: "A hátizsák kinyitása", closeBag: "Becsukom",
      seasons: "Évszakok", toSeason: { winter: "Legyen tél", spring: "Legyen tavasz", summer: "Legyen nyár", autumn: "Legyen ősz" }, eggs: (n) => n + " a 6-ból", allEggs: "Mind a hat! A nyuszi büszke rád.",
    },
  };
  let lang = notes.get("lang") || ((navigator.language || "en").toLowerCase().startsWith("hu") ? "hu" : "en");
  if (!WORDS[lang]) lang = "en";
  const say = (k, ...a) => (typeof WORDS[lang][k] === "function" ? WORDS[lang][k](...a) : WORDS[lang][k]);
  const tr = (o) => (o ? o[lang] || o.en : "");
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

  /* ------------------------------------------------------------------ the map */
  let choice = { kind: "latest" }; // what the panel is about
  let shown = 0;
  const map = window.createMap($("map"), {
    reduced: calm.matches,
    night: YEAR.days.fireworks, // they look best in the dark
    onPick: pick,
    onFind: find,
    onCount(n) {
      shown = n;
      count();
    },
    onMove: tags,
  });
  const opened = new Set((notes.get("opened") || "").split(",").filter(Boolean));
  const unread = () => map.unread(new Set(cards.filter((c) => !opened.has(c.id)).map((c) => c.landmark)));
  const latest = cards[cards.length - 1];

  function count() {
    $("count").textContent = shown ? say("count", shown) : "\u00a0";
  }
  function nameOf(id) {
    if (id === "home") return say("home");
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
      // clear of the title and of the buttons on the right
      const w = b.offsetWidth, h = b.offsetHeight, head = $("count").getBoundingClientRect(), tools = document.querySelector(".tools").getBoundingClientRect();
      const below = at.y - h - 9 < head.bottom + 6 && at.x - w / 2 < Math.max(head.right, 330), y = below ? at.y + at.h + 9 : at.y - h - 9;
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
  function find(q) {
    if (q.turns) return turnTo(following());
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
    if (to === "spring") (map.found(), (talk.eggs = 0));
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
    if (choice.kind === "home" && !$("panel").hidden) panel(false);
  }

  function pick(hit) {
    if (hit.kind === "sea") {
      if (choice.kind !== "latest") choose({ kind: "latest" }, true);
      return;
    }
    if (hit.kind === "unvisited") {
      choose({ kind: "unvisited", name: hit.name, code: hit.code });
      return;
    }
    const same = choice.id === hit.id;
    if (same && hit.kind === "landmark") return openCard(cards.indexOf(cards.filter((c) => c.landmark === hit.id)[0]));
    if (same && hit.kind === "home") return openBag();
    choose({ kind: hit.kind, id: hit.id });
  }
  /* postcards from a day of the cruise, wherever they are on the map */
  const cruiseDay = (c) => (D.cruise && c.date ? Math.round((day(c.date) - day(D.cruise.from)) / 864e5) : -1);
  const ofDay = (i) => cards.filter((c) => cruiseDay(c) === i);
  function choose(next, stay) {
    choice = next;
    if (next.kind === "cruise") next.day = next.day || 0;
    panel(true); // first, so the map knows how much room is left
    if (next.kind === "latest" && !stay) map.select(latest.landmark, { look: latest.id });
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
    if (q.kind === "latest" && away()) return slideOut();
    p.dataset.kind = q.kind;
    p.hidden = false; // first, so that its width is known
    const TW = p.clientWidth < 320 ? 96 : 108, TH = TW * 0.75;
    if (q.kind === "latest") {
      row.append(thumb(latest, TW, TH), words(say("latest"), placeOf(latest).name, placeOf(latest).rest));
      parts.push(button(say("open"), "gold", () => openCard(cards.length - 1)));
    } else if (q.kind === "landmark") {
      const l = landmark(q.id), c = country(l.country), here = cards.filter((k) => k.landmark === q.id);
      const kind = tr(c.name) === tr(l.name) ? "" : tr(c.name);
      if (here.length > 1) {
        row.append(words(kind, tr(l.name), say("postcards", here.length), c.map));
        parts.push(thumbs(here));
      } else if (here.length) {
        row.append(thumb(here[0], TW, TH), words(kind, tr(l.name), "", c.map));
        parts.push(button(say("open"), "gold", () => openCard(cards.indexOf(here[0]))));
      } else row.append(words(kind, tr(l.name), say("noPhoto"), c.map));
    } else if (q.kind === "flag") {
      const c = country(q.id), s = make("span", "art"), k = crisp(small() ? 1.5 : 2);
      s.append(stampImage(c, k));
      s.style.maxWidth = "160px";
      const more = cards.filter((x) => (landmark(x.landmark) || {}).country === c.id);
      row.append(s, words(c.place ? tr(c.name) : "", tr(c.place || c.name), more.length ? say("postcards", more.length) : say("noPhoto"), c.map));
      if (more.length > 1) parts.push(thumbs(more));
      else if (more.length) parts.push(button(placeOf(more[0]).name, "gold", () => openCard(cards.indexOf(more[0]))));
    } else if (q.kind === "home") {
      row.append(D.backpack ? doorway() : make("span", "art"), words(tr(D.home.name), say("home"), say("homeText"), D.home.country));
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
    choose({ kind: "latest" }, true);
  }
  function slideOut() {
    const p = $("panel"), end = () => ((sliding = null), (p.hidden = true), insets());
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
    map.insets({ top: Math.min(150, h * 0.2), bottom: p.hidden || wide ? 24 : h - p.offsetTop, left: beside ? right : 0, right: 0 });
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
    const gift = map.sprite(sprite, crisp(s * (c.upright ? 0.9 : 1)));
    if (gift) gift.classList.add("souvenir");
    back.append(split, msg, stamp, mark);
    if (gift) back.append(gift);
    back.setAttribute("aria-hidden", "true");
    k.msg = msg;
    k.gift = gift;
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
    map.pause(false);
    const here = landmark(c.landmark) ? "landmark" : "cruise";
    if (choice.kind !== "latest" || c !== latest) {
      choice = { kind: here, id: c.landmark, day: here === "cruise" ? Math.max(0, cruiseDay(c)) : 0 };
      panel(false);
    }
    map.select(c.landmark, { look: c.id, travel: true });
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
  const both = (x) => (typeof x === "string" ? x : tr(x)), OUTSIDE = ["shoes", "laptop", "boots", "buds", "ferrata", "skis", "cody"]; // these are there before the bag opens
  const packing = () => Promise.all(["things", "doorstep-" + map.season(), "street-" + map.season()].map((n) => picture("img/home/" + n + ".png")));
  /* the house in its panel: small, but somebody left a backpack there */
  function doorway() {
    const b = button("", "", () => openBag()), k = crisp(small() ? 2.5 : 3);
    b.className = "art door";
    b.setAttribute("aria-label", say("toBag"));
    b.style.width = 31 * k + "px";
    b.style.height = 27 * k + "px";
    for (const [n, x, y] of [["homestead", 5, 0], ["satchel", 23, 16], ["cody0", 0, 18]]) {
      const c = map.sprite(n, k);
      if (!c) continue;
      c.style.left = x * k + "px";
      c.style.top = y * k + "px";
      if (n === "satchel") c.classList.add("leaning");
      b.append(c);
    }
    packing().catch(() => {});
    return b;
  }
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
      b.setAttribute("aria-label", both(t.name));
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
    kind.textContent = both(t.name);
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
  /* the picture opens from the house on the map, and closes on it again */
  function iris(opens) {
    const p = map.screen("home") || { x: window.innerWidth / 2, y: window.innerHeight / 2 }, x = Math.round(p.x), y = Math.round(p.y);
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
    const back = viewer.back && viewer.back.isConnected ? viewer.back : $("panel").querySelector(".door"), s = $("bag");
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

  /* ------------------------------------------------------------------ the address bar: every postcard has its own link */
  let steady = false;
  function address(id, push) {
    try {
      const url = id ? "#" + id : location.pathname + location.search, there = location.hash === url; // somebody pasted the link, or came back to it
      if (push && !there) history.pushState({ card: id }, "", url);
      else if (!id && history.state && history.state.card && steady) {
        steady = false;
        history.back();
      } else history.replaceState(id ? { card: id } : null, "", url);
      if (push) steady = !there;
    } catch (_) {}
  }
  function follow() {
    if (viewer.busy || bag.busy) return void setTimeout(follow, 120); // let the running animation finish first
    const i = cards.findIndex((c) => "#" + c.id === location.hash), home = D.backpack && location.hash === "#backpack";
    if (home && viewer.on) return closeCard(true), void setTimeout(follow, 120);
    if (home) return bag.on ? undefined : openBag(true);
    if (bag.on) return closeBag(true), i < 0 ? undefined : void setTimeout(follow, 120);
    if (i >= 0 && !viewer.on) openCard(i, true);
    else if (i >= 0) go(i);
    else if (viewer.on) closeCard(true);
  }
  window.addEventListener("popstate", follow);

  /* ------------------------------------------------------------------ language, day and night, buttons */
  let night = !!YEAR.days.fireworks;
  function language() {
    document.documentElement.lang = lang;
    document.title = say("title");
    const t = $("title"), was = t.textContent;
    if (was !== say("title") || !t.children.length) t.replaceChildren(...[...say("title")].map((ch) => make("span", "", ch)));
    t.setAttribute("aria-label", say("title"));
    count();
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
    night = !night;
    map.night(night);
    dayAndNight();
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
  $("passport-open").onclick = openPassport;
  $("p-close").onclick = () => closePassport();
  $("p-prev").onclick = () => leaf(-1);
  $("p-next").onclick = () => leaf(1);
  $("passport").addEventListener("click", (e) => e.target === $("passport") && closePassport());
  $("zoom-in").append(icon("plus", 2));
  $("zoom-out").append(icon("minus", 2));
  $("zoom-in").onclick = () => map.zoom(1.35);
  $("zoom-out").onclick = () => map.zoom(1 / 1.35);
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
    const pan = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (pan) (e.preventDefault(), map.pan(...pan));
    else if (e.key === "+" || e.key === "=") map.zoom(1.35);
    else if (e.key === "-") map.zoom(1 / 1.35);
    else if (e.key === "Escape" && !$("panel").hidden) putAway();
  });
  let sizing = 0, across = window.innerWidth;
  window.addEventListener("resize", () => {
    clearTimeout(sizing);
    sizing = setTimeout(() => {
      fit($("title"), window.innerWidth - 36);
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
  if (calm.addEventListener) calm.addEventListener("change", () => map.calm(calm.matches));

  /* ------------------------------------------------------------------ begin */
  language();
  season(map.season());
  fit($("title"), window.innerWidth - 36);
  if (!calm.matches)
    [...$("title").children].forEach((s, i) => s.animate([{ transform: "translateY(-180px)" }, { transform: "translateY(9px)", offset: 0.6 }, { transform: "translateY(-6px)", offset: 0.8 }, { transform: "none" }], { duration: 640, delay: 60 + i * 55, easing: "ease-out", fill: "backwards" }));
  map.ready
    .then(() => (document.fonts && document.fonts.ready ? Promise.race([document.fonts.ready, new Promise((ok) => setTimeout(ok, 1500))]) : null))
    .then(() => {
      fit($("title"), window.innerWidth - 36);
      const p = map.sprite("passport", crisp(2));
      if (p) $("passport-open").replaceChildren(p);
      dayAndNight();
      unread();
      const direct = cards.findIndex((c) => "#" + c.id === location.hash), toBag = D.backpack && location.hash === "#backpack";
      map.start({
        intro: direct < 0 && !toBag,
        then() {
          shown = D.countries.length;
          count();
          if (direct >= 0) {
            address("", false); // so that "back" leads to the map
            choice = { kind: "latest" };
            panel(false);
            map.select(cards[direct].landmark, { fly: false, look: cards[direct].id });
            openCard(direct, true);
          } else if (toBag) {
            address("", false);
            choice = { kind: "home", id: "home" };
            panel(false);
            map.select("home", { fly: false });
            openBag(true);
          } else {
            panel(true);
            choose({ kind: "latest" });
            if (YEAR.hello) setTimeout(() => !busy() && speak("me", tr(YEAR.hello), 7000), calm.matches ? 0 : 2200);
          }
        },
      });
    })
    .catch((e) => {
      console.error(e);
      panel(false);
    });
})();
