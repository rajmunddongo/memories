/* Hands and eyes for the tests.
 *
 * The page's clock stands still. run(1000) plays one second of the site's life in a few milliseconds, so nothing ever
 * has to be waited for. Flights and curtains drawn by the browser itself are over in an instant.
 *
 *   const site = await visit({ size: PHONE, lang: "hu-HU", day: "2026-12-24", at: "#london" });
 *   await site.show([2.35, 48.7]); // pull the map until this place is in view
 *   await site.tap([2.35, 48.7]);
 */
const { test: base, expect } = require("@playwright/test");

const PHONE = [390, 844], SMALL = [320, 568], SIDEWAYS = [844, 390], TABLET = [820, 1180], DESK = [1280, 800];

/* runs in the page before anything else */
function before(kept) {
  localStorage.removeItem("memories.been"); // always a first visit: no dice, unless a test asks for an event
  for (const [k, v] of Object.entries(kept)) if (localStorage.getItem("memories." + k) == null) localStorage.setItem("memories." + k, v);

  let make, started;
  const maps = []; // the big one, then Hungary and Budapest as soon as somebody has been there
  Object.defineProperty(window, "theMap", { get: () => maps.find((m) => !m.canvas.hidden) }); // the one on show
  window.started = new Promise((ok) => (started = ok));
  Object.defineProperty(window, "createMap", {
    get: () => make && ((...a) => {
      const map = make(...a), start = map.start;
      map.land = a[1].land || "";
      map.start = (o) => (start(o), started());
      maps.push(map);
      return map;
    }),
    set: (f) => (make = f),
  });

  // what the site really has to wait for: pictures, and the way back in the browser's history
  const waiting = new Set(), wait = (p) => (waiting.add(p), p.then(() => waiting.delete(p), () => waiting.delete(p)), p);
  const tick = () => new Promise((ok) => {
    const c = new MessageChannel(); // so that the site hears of it, too
    c.port1.onmessage = () => (c.port1.close(), ok());
    c.port2.postMessage(0);
  });
  const Picture = window.Image, decode = HTMLImageElement.prototype.decode, back = History.prototype.back;
  window.Image = function (...a) {
    const i = new Picture(...a);
    wait(new Promise((ok) => ["load", "error"].forEach((e) => i.addEventListener(e, ok))));
    return i;
  };
  HTMLImageElement.prototype.decode = function () {
    return wait(decode.call(this));
  };
  History.prototype.back = function () {
    wait(new Promise((ok) => addEventListener("popstate", ok, { once: true })));
    back.call(this);
  };

  // what the browser moves by itself is over at once
  const animate = Element.prototype.animate, scroll = Element.prototype.scrollTo;
  Element.prototype.animate = function (frames, how) {
    return animate.call(this, frames, { ...(typeof how === "number" ? {} : how), duration: 1, delay: 0 });
  };
  Element.prototype.scrollTo = function (...a) {
    return scroll.apply(this, a.length === 1 ? [{ ...a[0], behavior: "auto" }] : a);
  };
  document.addEventListener("DOMContentLoaded", () => {
    const s = document.createElement("style");
    s.textContent = "*, *::before, *::after { transition: none !important; animation-duration: 1ms !important; animation-delay: 0s !important; animation-iteration-count: 1 !important; }";
    document.head.append(s);
  });

  const RAD = Math.PI / 180, merc = (l) => Math.log(Math.tan(Math.PI / 4 + (l * RAD) / 2)) / RAD;
  const land = () => ({ hungary: window.HUNGARY, budapest: window.BUDAPEST })[theMap.land] || WORLD;
  const art = ([lon, lat]) => land().flat ? [lon, lat] : [(lon - land().west) * land().scale, (merc(land().north) - merc(lat)) * land().scale];
  const shown = (e) => !!e && !e.hidden && e.getBoundingClientRect().height > 0 && getComputedStyle(e).visibility !== "hidden";
  const call = (e) => (e.id ? "#" + e.id : e.getAttribute("class") ? "." + e.getAttribute("class").split(" ")[0] : `${e.tagName.toLowerCase()} "${(e.textContent || (e.src || "").split("/").pop()).slice(0, 24)}"`);
  /* the room something takes: of a line of text only its letters count */
  const room = (e) => {
    const b = e.getBoundingClientRect(), r = document.createRange();
    if (!/^(H1|H2|P|SPAN|DT|DD)$/.test(e.tagName)) return b;
    r.selectNodeContents(e);
    const { left, right, width } = r.getBoundingClientRect();
    return width ? { left, right, top: b.top, bottom: b.bottom } : { left: b.left, right: b.left, top: b.top, bottom: b.top };
  };
  const leaving = (f, all, within = document) => all.flatMap((q) => [...within.querySelectorAll(q)]).filter(shown).flatMap((e) => {
    const r = room(e);
    return r.left < f.left - 1 || r.top < f.top - 1 || r.right > f.right + 1 || r.bottom > f.bottom + 1 ? [`${call(e)} leaves ${within === document ? "the screen" : call(within)}: ${[r.left, r.top, r.right, r.bottom].map(Math.round)}`] : [];
  });
  const touch = (type, x, y) => theMap.canvas.dispatchEvent(new PointerEvent(type, { bubbles: true, isPrimary: true, pointerId: 77, pointerType: "touch", clientX: x, clientY: y }));
  window.eyes = {
    async rest() {
      do await Promise.all(waiting).then(tick);
      while (waiting.size);
      const moving = document.getAnimations().filter((a) => a.playState !== "finished");
      for (const a of moving) a.finish();
      if (moving.length) await this.frame();
    },
    frame: () => animate.call(document.documentElement, [], { duration: 1 }).finished.then(() => {}),
    camera() {
      const t = theMap.land ? MEMORIES[theMap.land][0] : { id: "home", at: MEMORIES.home.at }, tall = (t.sprite ? land().sprites[t.sprite] : SPRITES.home0)[3];
      const [x, y] = art(t.at).map(Math.round), at = theMap.screen(t.id), c = theMap.canvas, z = parseFloat(c.style.width) / c.width;
      return { z, left: x - at.x / z, top: y - tall / 2 - at.y / z };
    },
    at(place) {
      const [x, y] = art(place), c = this.camera();
      return [(x - c.left) * c.z, (y - c.top) * c.z];
    },
    /* one drag that brings a place to a point of the screen; false if it is there already */
    pull(place, x, y) {
      const [a, b] = this.at(place), dx = x * innerWidth - a, dy = y * innerHeight - b, [u, v] = [innerWidth / 2, innerHeight / 2];
      if (Math.hypot(dx, dy) < 5) return false;
      touch("pointerdown", u, v);
      for (const f of [0.1, 1]) touch("pointermove", u + dx * f, v + dy * f);
      touch("pointercancel", u + dx, v + dy); // so that it does not glide on
      return true;
    },
    said: () => (shown(document.getElementById("bubble")) ? document.getElementById("bubble").textContent : ""),
    shown: (q) => shown(document.querySelector(q)),
    /* those that leave the screen */
    outside: (...all) => leaving({ left: 0, top: 0, right: innerWidth, bottom: innerHeight }, all),
    /* those that leave their frame */
    within: (frame, ...all) => [...document.querySelectorAll(frame)].filter(shown).flatMap((f) => leaving(f.getBoundingClientRect(), all, f)),
    /* those that lie on top of each other */
    crowd(...all) {
      const list = all.flatMap((q) => [...document.querySelectorAll(q)]).filter(shown).map((e) => [e, room(e)]);
      return list.flatMap(([a, p], i) => list.slice(i + 1).filter(([b, q]) => !a.contains(b) && !b.contains(a) && p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1).map(([b]) => `${call(a)} on ${call(b)}`));
    },
  };
}

class Site {
  constructor(page, touch) {
    Object.assign(this, { page, touch, fetched: [] });
    page.on("request", (r) => this.fetched.push(new URL(r.url()).pathname));
  }
  /* the page is there; the opening is skipped unless a test wants to see it */
  async begin(skip = true) {
    await this.page.evaluate(() => started);
    if (!skip) return;
    await this.page.evaluate(() => theMap.skip());
    await this.run(1800);
  }
  async reload() {
    await this.page.reload();
    await this.begin();
  }
  /* plays so many milliseconds; whatever the browser animates by itself is over then, too */
  async run(ms) {
    for (const part of [0.5, 0.5]) {
      await this.page.clock.runFor(Math.max(1, Math.round(ms * part)));
      await this.eyes("rest");
    }
  }
  eyes(what, ...a) {
    return this.page.evaluate(([w, a]) => eyes[w](...a), [what, a]);
  }
  async hit(x, y) {
    if (this.touch) await this.page.touchscreen.tap(x, y);
    else await this.page.mouse.click(x, y);
  }
  async show(place, x = 0.5, y = 0.4) {
    for (let i = 0; i < 2 && (await this.eyes("pull", place, x, y)); i++) await this.page.clock.runFor(40);
  }
  async tap(place, up = 5) {
    const [x, y] = await this.eyes("at", place), { z } = await this.eyes("camera");
    await this.hit(x, y - up * z);
    await this.run(80);
  }
  /* the list of places for screen readers is the shortest way to any of them */
  async pick(name, ms = 1600) {
    await this.page.evaluate((n) => [...document.querySelectorAll("#places button")].find((b) => b.textContent === n).click(), name);
    await this.run(ms);
  }
  async click(what, ms = 500) {
    await this.page.locator(what).first().click();
    await this.run(ms);
  }
  async key(k, ms = 500) {
    await this.page.keyboard.press(k);
    await this.run(ms);
  }
  text(what) {
    return this.page.locator(what).first().innerText();
  }
  hash() {
    return this.page.evaluate(() => location.hash);
  }
  /* real fingers: a list of points for each one */
  async fingers(...paths) {
    const cdp = (this.cdp = this.cdp || (await this.page.context().newCDPSession(this.page)));
    const send = (type, i) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : paths.map((p, id) => ({ x: p[i][0], y: p[i][1], id })) });
    await send("touchStart", 0);
    for (let i = 1; i < paths[0].length; i++) {
      await send("touchMove", i);
      await this.page.clock.runFor(16);
    }
    return {
      to: async (...at) => cdp.send("Input.dispatchTouchEvent", { type: "touchMove", touchPoints: at.map(([x, y], id) => ({ x, y, id })) }),
      lift: async (ms = 400) => (await send("touchEnd"), this.run(ms)),
    };
  }
  line(from, to, n = 6) {
    return Array.from({ length: n + 1 }, (_, i) => [from[0] + ((to[0] - from[0]) * i) / n, from[1] + ((to[1] - from[1]) * i) / n]);
  }
}

/* pokes everybody on the map on show, through all four seasons: who says nothing, or something that leaves the screen? */
async function everybodySpeaks(site) {
  const wrong = [], met = new Set();
  for (const season of ["winter", "spring", "summer", "autumn"]) {
    if (season !== "winter") (await site.page.evaluate(() => document.querySelector("#places .turner").click()), await site.run(400));
    const who = await site.page.evaluate(() => theMap.surprises().filter((q) => q.say && q.at).map((q) => q.at));
    for (const at of who) {
      await site.show(at, 0.75, 0.45);
      const [id, ...bad] = await site.page.evaluate(([x, y]) => {
        const q = theMap.surprises().find((o) => o.at && o.at[0] === x && o.at[1] === y);
        if (q.turns) return [q.id];
        theMap.poke(q);
        return [q.id, ...(eyes.said() ? [] : ["says nothing"]), ...eyes.outside("#bubble")];
      }, at);
      met.add(id);
      if (bad.length) wrong.push([season, id, ...bad]);
    }
  }
  return { wrong, met };
}

const test = base.extend({
  visit: async ({ browser }, use, info) => {
    const open = [], trouble = [];
    await use(async ({ size = PHONE, dpr = size[0] < 1000 ? 2 : 1, lang = "en-GB", at = "", day = "2026-12-30", calm = false, opening = false, kept = {}, places = "", forgive = /^$/ } = {}) => {
      const touch = size[0] < 1000;
      const context = await browser.newContext({ baseURL: info.project.use.baseURL, viewport: { width: size[0], height: size[1] }, deviceScaleFactor: dpr, locale: lang, hasTouch: touch, reducedMotion: calm ? "reduce" : "no-preference", timezoneId: "Europe/Budapest" });
      const page = await context.newPage(), site = new Site(page, touch), note = (s) => forgive.test(s) || trouble.push(s);
      open.push(context);
      page.on("pageerror", (e) => note(e.stack || String(e)));
      page.on("console", (m) => ["error", "warning"].includes(m.type()) && note(m.text() + " " + m.location().url));
      await page.addInitScript(before, kept);
      if (places) await page.route("**/js/places.js", async (r) => { const q = await r.fetch(); await r.fulfill({ response: q, body: (await q.text()) + "\n" + places }); });
      await page.clock.install({ time: new Date(day + "T12:00:00+01:00") });
      await page.clock.pauseAt(new Date(day + "T12:00:01+01:00"));
      await page.goto(/^file:/.test(at) ? at : "/" + at);
      await site.begin(!opening);
      return site;
    });
    for (const [i, c] of open.entries()) {
      if (info.status !== info.expectedStatus) await c.pages()[0].screenshot({ path: info.outputPath(`page-${i}.png`) }).catch(() => {});
      await c.close();
    }
    expect(trouble, "nothing may be reported in the console").toEqual([]);
  },
});

module.exports = { test, expect, everybodySpeaks, PHONE, SMALL, SIDEWAYS, TABLET, DESK };
