/* Everything has to fit, on every screen: nothing cut off, nothing on top of something else. In Hungarian, because its words are longer. */
const { test, expect, PHONE, SMALL, SIDEWAYS, TABLET, DESK } = require("./site");

const ALL = [["the smallest phone", SMALL], ["a phone", PHONE], ["a small phone held sideways", [568, 320]], ["an older phone held sideways, under the browser's bar", [667, 331]], ["an Android phone held sideways, under the browser's bar", [800, 280]], ["a tablet", TABLET], ["a computer", DESK], ["a very wide screen", [3440, 1440]]];
const SCREENS = process.env.QUICK ? [ALL[0], ALL[3], ALL[6]] : ALL; // the three where something goes wrong first

/* every place on the map, and every day of the cruise */
const onMap = async (site) => {
  const wrong = await site.page.evaluate(() => {
    const wrong = [], look = (where) => {
      for (const a of document.getAnimations()) a.finish();
      const frame = ["#title", "#count", "#ui .lang", "#passport-open", "#night", ".zoom", "#panel", "#back", "#pack"], inside = [".kind", "h2", ".date", ".thumb", ".btn", ".stop", ".art", ".x svg"];
      const bad = [...eyes.outside(...frame), ...eyes.within("#panel", ...inside), ...eyes.crowd(...frame), ...eyes.crowd(...inside.map((q) => "#panel " + q))];
      if (bad.length) wrong.push([where, ...bad]);
    };
    look("before anything is picked");
    for (const b of document.querySelectorAll("#places button:not(.turner)")) {
      if (b.textContent === MEMORIES.home.name[document.documentElement.lang] || b.textContent === "Budapest") continue; // that is the next map
      b.click();
      if (document.querySelector("#panel h2, #panel .stop").textContent.trim() === "") wrong.push([b.textContent, "has no name"]);
      look(b.textContent);
      for (let next; (next = document.querySelector("#panel .days .btn:last-child")) && !next.disabled; ) (next.click(), look(b.textContent + ", " + document.querySelector("#panel .stop").innerText.replace(/\s+/g, " ")));
    }
    return wrong;
  });
  await site.page.evaluate(() => document.getElementById("night").dispatchEvent(new MouseEvent("contextmenu", { bubbles: true, cancelable: true, clientX: 5 })));
  await site.run(50);
  const menu = [...(await site.eyes("outside", "#seasons", "#seasons button")), ...(await site.eyes("crowd", "#seasons", "#night", "#passport-open", "#ui .lang", ".zoom"))];
  if (menu.length) wrong.push(["the seasons", ...menu]);
  await site.page.keyboard.press("Escape");
  return wrong;
};

/* the maps behind the house, with the name of everything there is to find */
const onInner = async (site, id) => {
  await site.page.evaluate((id) => (location.hash = id), id);
  await site.run(700);
  const wrong = await site.page.evaluate(() => (eyes.shown("#back") && eyes.shown("#pack") ? [] : ["the corners are empty"]));
  wrong.push(...(await onMap(site)));
  await site.page.evaluate(() => document.querySelector("#panel .x").click());
  wrong.push(...(await site.page.evaluate(() => {
    const frame = ["#title", "#count", "#what", "#ui .lang", "#passport-open", "#night", ".zoom", "#back", "#pack"];
    return { hungary: MAGYAR, budapest: PESTI }[theMap.land].scenery.filter((q) => !q.turns).flatMap((q) => {
      theMap.poke({ ...theMap.surprises()[0], ...q, x: 0, y: 0, woke: true, s: null, away: [], dark: null, go: "", with: "" });
      const bad = eyes.shown("#what") ? [...eyes.outside("#what"), ...eyes.crowd(...frame)] : ["its name does not show"];
      return bad.length ? [[document.querySelector("#what").textContent, ...bad]] : [];
    });
  })));
  await site.page.evaluate(() => (location.hash = ""));
  await site.run(700);
  return wrong;
};

const inPassport = async (site) => {
  await site.click("#passport-open", 400);
  const wrong = await site.page.evaluate(() => {
    const id = document.querySelector(".page .id"), full = id.scrollHeight > id.clientHeight + 1 || id.scrollWidth > id.clientWidth + 1;
    const words = [".id h2", ".id dt", ".id dd", ".photo", ".flags canvas", ".stamp img", ".stamp span", ".no"];
    return [...eyes.outside("#book", "#p-prev", "#p-next", "#p-close"), ...eyes.crowd("#book", "#p-prev", "#p-next", "#p-close"), ...eyes.within(".page", ...words), ...eyes.crowd(...words), ...(full ? ["the first page is too full"] : [])];
  });
  await site.click("#p-close", 100);
  return wrong;
};

const atHome = async (site) => {
  await site.page.evaluate(() => (location.hash = "backpack"));
  await site.run(400);
  const wrong = await site.page.evaluate(() => {
    const out = new Set(), $ = (q) => document.querySelector(q), box = (e) => e.getBoundingClientRect();
    const cross = (a, b, s = 1) => a.left < b.right - s && b.left < a.right - s && a.top < b.bottom - s && b.top < a.bottom - s;
    for (const lang of ["en", "hu"]) {
      $(`#bag [data-lang=${lang}]`).click();
      for (const id of [...document.querySelectorAll("#yard .thing")].map((b) => b.dataset.id)) {
        $(`#yard .thing[data-id=${id}]`).click();
        const note = box($("#b-note")), hand = $("#b-note .hand"), say = (s) => out.add(`${id} (${lang}): ${s}`);
        for (const o of eyes.outside("#b-note", "#b-close", "#b-link", "#bag .lang")) say(o);
        if (cross(note, box($("#b-close")), 0)) say("the note is on the button");
        if (box(hand).bottom > note.bottom - 8 || box($("#b-note .kind")).top < note.top + 5 || hand.scrollWidth > hand.clientWidth + 1) say("the text leaves the note");
        for (const b of document.querySelectorAll("#yard .thing")) {
          const c = b.querySelector("canvas"), r = box(c && c.offsetWidth ? c : b), reach = getComputedStyle(b, "::before");
          if (r.left < -2 || r.top < -2 || r.right > innerWidth + 2 || r.bottom > innerHeight + 2) say(b.dataset.id + " leaves the screen");
          if (cross(r, note, 6)) say(b.dataset.id + " is under the note");
          if (parseFloat(reach.width) < 43.5 || parseFloat(reach.height) < 43.5) say(b.dataset.id + " is too small for a finger");
        }
      }
    }
    return [...out];
  });
  await site.click("#b-close", 300);
  return wrong;
};

const onPostcards = async (site) => {
  await site.page.evaluate(() => (location.hash = [...MEMORIES.postcards].sort((a, b) => (a.date < b.date ? -1 : 1))[0].id));
  await site.run(400);
  return site.page.evaluate(async () => {
    const $ = (q) => document.querySelector(q), box = (q) => $(q).getBoundingClientRect(), wrong = [], seen = new Set();
    for (;;) {
      await eyes.rest();
      const id = location.hash.slice(1), c = MEMORIES.postcards.find((q) => q.id === id), text = ((c.text || {})[document.documentElement.lang] || "").trim();
      const all = ["#deck .card", "#v-title", "#v-sub", "#viewer .lang", "#turn", "#photo", "#older", "#newer", "#to-map"], bad = [...eyes.outside(...all), ...eyes.crowd(...all)];
      if ($("#turn").hidden === !!text) bad.push("the turn button does not match the text");
      if ($("#photo").hidden === !!c.photo) bad.push("the photo button does not match the photo");
      if (/\b(19|20)\d\d\b/.test($("#viewer").innerText.replace(text, ""))) bad.push("shows a year");
      if (text) {
        $("#turn").click();
        const m = document.createRange(), back = box(".back"), lines = (m.selectNodeContents($(".message")), [...m.getClientRects()]);
        const stamps = [...document.querySelectorAll(".back img, .back canvas")].map((e) => e.getBoundingClientRect()).filter((q) => q.width);
        if (lines.some((l) => l.bottom > back.bottom - 3 || l.right > back.right - 3 || l.left < back.left + 3)) bad.push("the text leaves the card");
        if (lines.some((l) => stamps.some((q) => l.left < q.right - 1 && q.left < l.right - 1 && l.top + 4 < q.bottom - 1 && q.top < l.bottom - 5))) bad.push("the text meets the stamp");
        $("#turn").click();
      }
      seen.add(id);
      if (bad.length) wrong.push([id, ...bad]);
      if ($("#newer").disabled) break;
      $("#newer").click();
    }
    return seen.size === MEMORIES.postcards.length ? wrong : [...wrong, `only ${seen.size} postcards`];
  });
};

for (const [name, size] of SCREENS)
  test(`everything fits on ${name}`, async ({ visit }) => {
    const site = await visit({ size, lang: "hu-HU", calm: true });
    expect.soft(await onMap(site), "the map").toEqual([]);
    expect.soft(await onInner(site, "hungary"), "Hungary").toEqual([]);
    expect.soft(await onInner(site, "budapest"), "Budapest").toEqual([]);
    expect.soft(await inPassport(site), "the passport").toEqual([]);
    expect.soft(await atHome(site), "the backpack").toEqual([]);
    expect.soft(await onPostcards(site), "the postcards").toEqual([]);
  });

test("the English postcards fit, too", async ({ visit }) => {
  expect(await onPostcards(await visit({ size: SMALL, calm: true }))).toEqual([]);
});

test("the phone may be turned at any time", async ({ visit }) => {
  const site = await visit({ size: PHONE, lang: "hu-HU" }), turned = async (size) => (await site.page.setViewportSize({ width: size[0], height: size[1] }), await site.eyes("frame"), await site.run(700));
  await site.pick("MSC Musica");
  for (let i = 0; i < 4; i++) await site.click("#panel .days .btn >> nth=1", 100);
  await turned([844, 342]);
  expect(await site.eyes("outside", "#panel", "#panel button")).toEqual([]);
  expect(await site.page.evaluate(() => [...document.querySelectorAll("#panel .thumb")].filter((t) => { const a = t.getBoundingClientRect(), b = t.querySelector("img").getBoundingClientRect(); return b.width < a.width - 7 || b.height < a.height - 7; }).length), "every picture fills its frame").toBe(0);
  await site.page.evaluate(() => (location.hash = "krakow"));
  await site.run(900);
  await turned(PHONE);
  expect(await site.eyes("outside", "#deck .card", "#v-title", "#turn", "#photo", "#older", "#newer", "#to-map")).toEqual([]);
});
