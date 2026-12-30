/* The map behind the house. */
const { test, expect, everybodySpeaks, PHONE, SMALL, DESK } = require("./site");
const { D, H, M, S } = require("./content").content();

const IN = 2600, turn = 3300; // how long the zoom takes, and a new season
const state = async (site) => [await site.text("#title"), await site.hash(), (await site.page.locator("#back:not([hidden]) + #pack:not([hidden])").count()) === 1];
const HERE = ["Hungary", "#hungary", true], AWAY = ["Memories", "", false];
const counted = async (site) => +(await site.text("#count")).match(/\d+/)[0];

test("tap Hungary and the map zooms in; a button leads back", async ({ visit }) => {
  const site = await visit();
  await site.show(D.home.at);
  await site.tap(D.home.at, 8);
  await site.run(IN);
  expect(await state(site)).toEqual(HERE);
  expect(await site.eyes("shown", "#panel"), "nothing is in the way").toBe(false);
  await site.click("#back", IN);
  expect(await state(site)).toEqual(AWAY);
  expect(await site.text(".panel .kind")).toBe("Latest postcard");
  await site.pick("Hungary", IN);
  await site.page.goBack();
  await site.run(IN);
  expect(await state(site), "the browser's own button works, too").toEqual(AWAY);
  await site.page.goForward();
  await site.run(IN);
  expect(await state(site)).toEqual(HERE);
});

test("Hungary has its own link, and the keyboard gets out again", async ({ visit }) => {
  const site = await visit({ size: DESK, lang: "hu-HU", at: "#hungary" });
  await site.run(IN);
  expect(await state(site)).toEqual(["Magyarország", "#hungary", true]);
  await site.pick("Eger");
  expect(await site.text(".panel h2")).toBe("Eger");
  await site.key("Escape");
  expect(await site.eyes("shown", "#panel")).toBe(false);
  await site.key("Escape", IN);
  expect(await state(site)).toEqual(["Emlékek", "", false]);
});

test("nobody can stop the zoom halfway, neither with a finger nor with the wheel", async ({ visit }) => {
  const site = await visit(), wave = [[200, 500], [170, 480], [120, 440], [90, 420]];
  for (const [way, there] of [["Hungary", HERE], ["#back", AWAY]]) {
    if (way === "#back") await site.click(way, 200);
    else await site.pick(way, 200);
    for (let i = 0; i < 4; i++) await (await site.fingers(wave)).lift(150);
    await (await site.fingers(wave, [[100, 300], [140, 320], [180, 330], [220, 340]])).lift(IN);
    expect(await state(site), way).toEqual(there);
  }
  const desk = await visit({ size: DESK });
  await desk.pick("Hungary", 200);
  for (let i = 0; i < 8; i++) {
    await desk.page.mouse.move(600, 400);
    await desk.page.mouse.wheel(0, i % 2 ? 120 : -120);
    await desk.key("-", 60);
    await desk.key("ArrowLeft", 60);
  }
  await desk.run(IN);
  expect(await state(desk)).toEqual(HERE);
});

test("only a tap opens Hungary and only the button leads out of it; fingers and the wheel just make the map larger or smaller", async ({ visit }) => {
  const site = await visit(), pinch = async (from, to) => { for (let i = 0; i < 3; i++) await (await site.fingers(...[-1, 1].map((s) => Array.from({ length: 9 }, (_, i) => [195 + s * (from + ((to - from) * i) / 8), 337])))).lift(IN); };
  const size = (on) => on.eyes("camera").then((c) => c.z);
  await site.show(D.home.at);
  let was = await size(site);
  await pinch(15, 180);
  expect(await size(site)).toBeGreaterThan(was);
  expect(await state(site), "as close as it gets, and still the big map").toEqual(AWAY);
  await site.show(D.home.at);
  await site.tap(D.home.at, 8);
  await site.run(IN);
  expect(await state(site)).toEqual(HERE);
  was = await size(site);
  await pinch(180, 15);
  expect(await size(site)).toBeLessThan(was);
  expect(await state(site), "as far away as it gets, and still Hungary").toEqual(HERE);
  await site.click("#back", IN);
  expect(await state(site)).toEqual(AWAY);

  const desk = await visit({ size: DESK });
  const all = async (way) => {
    await desk.page.mouse.move(640, 320);
    for (let i = 0; i < 16; i++) (await desk.page.mouse.wheel(0, 120 * way), await desk.run(60));
    for (let i = 0; i < 8; i++) await desk.click(way < 0 ? "#zoom-in" : "#zoom-out", 300);
    await desk.run(IN);
  };
  await desk.show(D.home.at, 0.5, 0.4);
  await all(-1);
  expect(await state(desk), "wheel and plus button").toEqual(AWAY);
  await desk.pick("Hungary", IN);
  await all(1);
  expect(await state(desk), "wheel and minus button").toEqual(HERE);
});

test("our own house is not on it", async ({ visit }) => {
  // the one on the big map stands in the middle of the country, for all of Hungary
  expect(Math.hypot(D.home.at[0] - 19.5, D.home.at[1] - 47.16)).toBeLessThan(0.05);
  const site = await visit({ calm: true, at: "#hungary" });
  await site.run(400);
  const markers = await site.page.evaluate(() => theMap.markers());
  expect(markers.map((m) => [m.id, m.kind])).toEqual(D.hungary.map((l) => [l.id, "landmark"]));
  for (const q of [...D.hungary, ...M.scenery]) expect(`${q.id} ${q.sprite || q.f} ${q.name ? JSON.stringify(q.name) : ""}`).not.toMatch(/home|house|itthon|otthon/i);
});

test("every town can be visited, with a postcard or without", async ({ visit }) => {
  const site = await visit({ calm: true, at: "#hungary" });
  await site.run(400);
  for (const l of D.hungary.filter((l) => l.id !== "budapest")) { // that one has a map of its own
    await site.pick(l.name.en || l.name, 100);
    expect([await site.text(".panel h2"), await site.text(".panel .kind")]).toEqual([l.name.en || l.name, l.what.en]);
    if (!D.postcards.some((c) => c.landmark === l.id)) expect(await site.text(".panel .date")).toBe("No postcard from here yet");
  }
});

test("postcards from Hungary live on this map", async ({ visit }) => {
  const site = await visit({ places: 'MEMORIES.postcards.find((c) => c.id === "prague").landmark = "eger";', at: "#hungary" });
  await site.run(IN);
  await site.pick("Eger");
  await site.click(".panel .btn.gold", 900);
  expect(await site.hash()).toBe("#prague");
  await site.click("#to-map", 900);
  expect(await state(site), "and lead back to it").toEqual(HERE);
  await site.click(".panel .btn.gold", 900);
  await site.click("#newer", 900);
  await site.click("#to-map", 900);
  expect(await state(site), "one from abroad leads to the big map").toEqual(AWAY);
  expect(await site.text(".panel h2")).toBe("Prague");

  const direct = await visit({ places: 'MEMORIES.postcards.find((c) => c.id === "prague").landmark = "eger";', at: "#prague" });
  await direct.run(600);
  await direct.click("#to-map", 900);
  expect(await state(direct), "from a link as well").toEqual(HERE);
});

test("a new town needs no drawing of its own", async ({ visit }) => {
  const places = 'MEMORIES.hungary.push({ id: "somewhere", name: "Somewhere", at: [20.6, 46.7] }); MEMORIES.postcards.find((c) => c.id === "prague").landmark = "somewhere";';
  const site = await visit({ places, at: "#hungary" });
  await site.run(IN);
  await site.show([20.6, 46.7]);
  await site.tap([20.6, 46.7], 10);
  await site.run(400);
  expect([await site.text(".panel h2"), await site.text(".panel .kind")]).toEqual(["Somewhere", ""]);
  await site.click(".panel .btn.gold", 900);
  expect(await site.eyes("shown", ".card .postage"), "a stamp all the same").toBe(true);
  expect(await site.page.locator(".card .souvenir").count()).toBe(1);
  const bare = await visit({ places: 'MEMORIES.hungary.push({ id: "somewhere", name: "Somewhere", at: [20.6, 46.7] });', at: "#hungary" });
  await bare.run(IN);
  await bare.pick("Somewhere");
  expect(await bare.page.locator(".panel .art canvas").count(), "its picture in the panel").toBe(1);
});

test("a tap on a neighbour leads nowhere, it only closes the panel", async ({ visit }) => {
  const site = await visit({ calm: true, at: "#hungary" });
  await site.run(400);
  await site.pick("Eger", 100);
  await site.show([19.4, 48.7]);
  await site.tap([19.4, 48.7], 0);
  await site.run(400);
  expect(await state(site)).toEqual(HERE);
  expect(await site.eyes("shown", "#panel")).toBe(false);
});

test("a stamp in the passport leads back to the big map, too", async ({ visit }) => {
  const site = await visit({ size: DESK, at: "#hungary" });
  await site.run(IN);
  await site.click("#passport-open", 900);
  await site.page.locator(".stamp:not(.empty)").first().click();
  await site.run(1800);
  expect(await state(site)).toEqual(AWAY);
  expect(await site.eyes("shown", "#passport")).toBe(false);
  expect(await site.eyes("shown", "#panel")).toBe(true);
});

test("the busó chases winter away, everywhere", async ({ visit }) => {
  const site = await visit({ at: "?season=winter#hungary" }), at = M.scenery.find((q) => q.id === "buso").at;
  await site.run(IN);
  await site.show(at);
  await site.tap(at, 8);
  expect(await site.eyes("said")).toBe("Winter, get lost!");
  await site.run(turn);
  expect(await site.page.evaluate(() => [theMap.season(), document.documentElement.dataset.season])).toEqual(["spring", "spring"]);
  await site.click("#back", IN);
  expect(await site.page.evaluate(() => theMap.season()), "on the big map as well").toBe("spring");
});

test("whatever was found stays found", async ({ visit }) => {
  const site = await visit({ at: "?season=summer#hungary" }), at = M.scenery.find((q) => q.id === "palace").at;
  await site.run(IN);
  expect(await site.text("#count")).toBe(`Found: 0 of ${M.all.length}`);
  await site.show(at);
  for (const time of ["once", "twice"]) {
    await site.tap(at, 12);
    expect([await site.eyes("said"), await counted(site)], time).toEqual(["Yes, I spin on a duck's leg. No, I'm not dizzy.", 1]);
  }
  await site.reload();
  await site.run(IN);
  expect(await counted(site), "next time").toBe(1);
  const last = await visit({ at: "?season=summer#hungary", kept: { found: M.all.filter((id) => id !== "palace").join() } });
  await last.run(IN);
  await last.show(at);
  await last.tap(at, 12);
  await last.run(3000);
  expect(await last.eyes("said"), "the last one").toMatch(/honorary Hungarian/);
});

test("a tap tells what it is, and a moment later the name is gone", async ({ visit }) => {
  const site = await visit({ at: "?season=summer#hungary" }), of = (id) => M.scenery.find((q) => q.id === id);
  const tap = async (id) => (await site.show(of(id).at), await site.tap(of(id).at, 10), await site.run(300));
  const name = async () => ((await site.eyes("shown", "#what")) ? site.text("#what") : "");
  await site.run(IN);
  expect(await name()).toBe("");
  await tap("palace");
  expect(await name()).toBe("Palace on a duck's leg");
  const [count, what] = [await site.page.locator("#count").boundingBox(), await site.page.locator("#what").boundingBox()];
  expect(what.y, "it stands below the counter").toBeGreaterThanOrEqual(count.y + count.height);
  await tap("goulash");
  expect(await name(), "the next one takes its place").toBe("Goulash in a cauldron");
  await site.run(2500);
  expect(await name(), "there is time to read it").toBe("Goulash in a cauldron");
  await site.run(2500);
  expect(await name(), "then it leaves").toBe("");
  await tap("palace");
  expect(await name(), "found already, but named all the same").toBe("Palace on a duck's leg");
  await site.click('[data-lang="hu"]', 200);
  expect(await name(), "in the other language").toBe("Kacsalábon forgó palota");
  await site.click("#back", IN);
  expect(await name(), "it stays in Hungary").toBe("");
});

for (const lang of process.env.QUICK ? ["hu-HU"] : ["en-GB", "hu-HU"])
  test(`everybody in Hungary can be read on the smallest phone (${lang})`, async ({ visit }) => {
    test.setTimeout(40000);
    const site = await visit({ size: SMALL, lang, calm: true, at: "?season=winter#hungary" });
    await site.run(400);
    const { wrong, met } = await everybodySpeaks(site);
    expect(wrong).toEqual([]);
    expect(M.scenery.filter((q) => q.id && !q.dark && !met.has(q.id)).map((q) => q.id), "never met").toEqual([]);
  });

test("the train is late, and at night the stag comes out", async ({ visit }) => {
  const site = await visit({ at: "?season=summer#hungary", size: DESK });
  await site.run(IN);
  expect(await site.page.evaluate(() => HUNGARY.rail.length)).toBeGreaterThan(200);
  expect(await site.page.evaluate(() => theMap.surprises().some((q) => q.id === "stag"))).toBe(false);
  await site.click("#night", 1500);
  expect(await site.page.evaluate(() => theMap.surprises().some((q) => q.id === "stag"))).toBe(true);
});
