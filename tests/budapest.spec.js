/* The map behind the Parliament. What both inner maps have in common is tested in hungary.spec.js. */
const { test, expect, everybodySpeaks, SMALL, DESK } = require("./site");
const { D, C, P } = require("./content").content();

const IN = 2600, turn = 3300; // how long the zoom takes, and a new season
const state = async (site) => [await site.text("#title"), await site.hash(), await site.page.evaluate(() => !document.querySelector("#back").hidden && document.querySelector("#back").textContent)];
const CITY = ["Budapest", "#budapest", "Hungary"], LAND = ["Hungary", "#hungary", "The big map"], WORLD = ["Memories", "", false];
const of = (id) => P.scenery.find((q) => q.id === id), capital = D.hungary.find((l) => l.id === "budapest").at;
const found = async (site) => +(await site.text("#count")).match(/\d+/)[0];

test("tap Budapest on the map of Hungary and the city opens; the way back leads through Hungary", async ({ visit }) => {
  const site = await visit({ at: "#hungary" });
  await site.run(IN);
  await site.show(capital);
  await site.tap(capital, 12);
  await site.run(IN);
  expect(await state(site)).toEqual(CITY);
  expect(await site.eyes("shown", "#panel"), "nothing is in the way").toBe(false);
  await site.click("#back", IN);
  expect(await state(site)).toEqual(LAND);
  await site.pick("Budapest", IN);
  for (const there of [LAND, WORLD]) {
    await site.page.goBack();
    await site.run(IN);
    expect(await state(site), "the browser's own button").toEqual(there);
  }
  await site.page.goForward();
  await site.run(IN);
  await site.page.goForward();
  await site.run(IN);
  expect(await state(site)).toEqual(CITY);
});

test("the city has its own link, and Escape leads out of it step by step", async ({ visit }) => {
  const site = await visit({ size: DESK, lang: "hu-HU", at: "#budapest" });
  await site.run(IN * 2);
  expect(await state(site)).toEqual(["Budapest", "#budapest", "Magyarország"]);
  await site.pick("Halászbástya");
  expect(await site.text(".panel h2")).toBe("Halászbástya");
  await site.key("Escape");
  await site.key("Escape", IN);
  expect(await state(site)).toEqual(["Magyarország", "#hungary", "A nagy térkép"]);
  await site.key("Escape", IN);
  expect(await state(site)).toEqual(["Emlékek", "", false]);
});

test("two fingers neither open the city nor close it: a tap and the button do", async ({ visit }) => {
  const site = await visit({ at: "#hungary" });
  await site.run(IN);
  const pinch = async (from, to) => { for (let i = 0; i < 3; i++) await (await site.fingers(...[-1, 1].map((s) => Array.from({ length: 9 }, (_, i) => [195 + s * (from + ((to - from) * i) / 8), 337])))).lift(IN); };
  await site.show(capital);
  await pinch(15, 180);
  expect(await state(site)).toEqual(LAND);
  await site.show(capital);
  await site.tap(capital, 12);
  await site.run(IN);
  expect(await state(site)).toEqual(CITY);
  await pinch(180, 15);
  expect(await state(site)).toEqual(CITY);
  await site.click("#back", IN);
  expect(await state(site)).toEqual(LAND);
});

test("a tap next to the city leads nowhere", async ({ visit }) => {
  const site = await visit({ calm: true, at: "#budapest" });
  await site.run(800);
  await site.show([300, 160]);
  await site.tap([300, 160], 0);
  await site.run(400);
  expect(await state(site)).toEqual(CITY);
});

test("every sight can be visited and has something to say; our own house is not among them", async ({ visit }) => {
  const site = await visit({ calm: true, at: "#budapest" });
  await site.run(800);
  expect((await site.page.evaluate(() => theMap.markers())).map((m) => [m.id, m.kind])).toEqual(D.budapest.map((l) => [l.id, "landmark"]));
  for (const l of D.budapest) {
    await site.pick(l.name.en, 100);
    expect([await site.text(".panel h2"), await site.eyes("said")]).toEqual([l.name.en, l.say.en]);
    expect(await site.eyes("outside", "#bubble", "#panel"), l.id).toEqual([]);
  }
  for (const q of [...D.budapest, ...P.scenery]) expect(`${q.id} ${q.sprite || q.f} ${JSON.stringify(q.name)}`).not.toMatch(/\bhome|itthon|otthon/i);
});

test("postcards from Budapest live on this map, and count on the maps around it", async ({ visit }) => {
  const places = 'MEMORIES.postcards.find((c) => c.id === "prague").landmark = "bazilika";', site = await visit({ places, at: "#budapest" });
  await site.run(IN * 2);
  await site.pick("St Stephen's Basilica");
  await site.click(".panel .btn.gold", 900);
  expect(await site.hash()).toBe("#prague");
  await site.click("#to-map", 900);
  expect(await state(site)).toEqual(CITY);
  await site.click(".panel .btn.gold", 900);
  await site.click("#newer", 900);
  await site.click("#to-map", 900);
  expect(await state(site), "one from abroad leads to the big map").toEqual(WORLD);

  const direct = await visit({ places, at: "#prague" });
  await direct.run(900);
  await direct.click("#to-map", 900);
  expect(await state(direct), "from a link as well").toEqual(CITY);
  await direct.click("#panel .x");
  await direct.click("#back", IN);
  expect(await state(direct), "even where Hungary has not been open yet").toEqual(LAND);
});

test("when it rains the Chain Bridge hides in the tunnel", async ({ visit }) => {
  const site = await visit({ at: "?season=summer#budapest", forgive: /readback/ }), hit = () => site.page.evaluate(() => ["tunnel", "bridge"].map((id) => theMap.surprises().find((q) => q.id === id).hit != null));
  await site.run(IN * 2);
  await site.show(of("tunnel").at);
  /* is there a bridge? the middle of it is grey or water */
  const seen = () => site.page.evaluate(([x, y]) => { const c = theMap.canvas, k = eyes.camera(), d = c.getContext("2d").getImageData(Math.round(x - k.left), Math.round(y - 3 - k.top), 1, 1).data; return [...d].slice(0, 3).join(); }, of("bridge").at);
  const before = await seen();
  expect(await hit()).toEqual([false, false]);
  await site.tap(of("tunnel").at, 8);
  expect([await site.eyes("said"), ...(await hit())]).toEqual([of("tunnel").say.en, true, true]);
  await site.run(2500);
  expect(await seen(), "only the Danube is left").not.toBe(before);
  await site.run(6000);
  expect(await seen(), "and there it is again").toBe(before);
});

test("the big hourglass turns the season, everywhere", async ({ visit }) => {
  const site = await visit({ at: "?season=winter#budapest" }), at = of("hourglass").at;
  await site.run(IN * 2);
  await site.show(at);
  await site.tap(at, 10);
  expect(await site.eyes("said")).toBe("Flip! Here comes spring.");
  await site.run(turn);
  expect(await site.page.evaluate(() => [theMap.season(), document.documentElement.dataset.season])).toEqual(["spring", "spring"]);
  await site.click("#back", IN);
  expect(await site.page.evaluate(() => theMap.season())).toBe("spring");
});

test("the tram is long, and everybody found here is counted here", async ({ visit }) => {
  const site = await visit({ at: "?season=summer#budapest", kept: { found: "palace" } });
  await site.run(IN * 2);
  expect(await site.text("#count")).toBe(`Found: 0 of ${P.all.length}`);
  const cars = () => site.page.evaluate(() => theMap.cars().filter((c) => c.line.id === "tram").map((c) => c.now()).map((p) => [p.x, p.y]));
  expect((await cars()).length).toBeGreaterThan(6);
  await site.show((await cars())[2]);
  await site.tap((await cars())[2], 4);
  expect([await site.eyes("said"), await found(site)]).toEqual(["Still passing. Please be patient.", 1]);
  await site.run(40000);
  expect((await cars()).every(([x, y]) => x > 400 && x < 560 && y > 290 && y < 490), "it stays on its way, there and back").toBe(true);
  await site.click("#back", IN);
  expect(await found(site), "Hungary has its own count").toBe(1);
  await site.pick("Budapest", IN);
  await site.show(of("crown").at);
  await site.tap(of("crown").at);
  expect(await found(site)).toBe(2);
  await site.reload();
  await site.run(IN * 2);
  expect(await found(site), "next time").toBe(2);
});

test("the last one brings the keys to the city", async ({ visit }) => {
  const site = await visit({ at: "?season=summer#budapest", kept: { "found.budapest": P.all.filter((id) => id !== "crown").join() } });
  await site.run(IN * 2);
  await site.show(of("crown").at);
  await site.tap(of("crown").at);
  await site.run(3000);
  expect(await site.eyes("said")).toMatch(/keys to the city/);
});

test("at night the count gets up, and the sights are lit", async ({ visit }) => {
  const site = await visit({ at: "?season=autumn#budapest", size: DESK }), up = () => site.page.evaluate(() => theMap.surprises().filter((q) => q.dark != null).map((q) => q.id || q.f[0]));
  await site.run(IN * 2);
  expect(await up()).toEqual(["labyrinth"]);
  await site.click("#night", 1500);
  expect(await up()).toEqual(["count", "witches", "gyros", "stag"]);
  for (const l of D.budapest) expect(Object.keys(C.sprites)).toContain("lit:" + l.sprite);
});

for (const lang of process.env.QUICK ? ["hu-HU"] : ["en-GB", "hu-HU"])
  test(`everybody in Budapest can be read on the smallest phone (${lang})`, async ({ visit }) => {
    test.setTimeout(60000);
    const site = await visit({ size: SMALL, lang, calm: true, at: "?season=winter#budapest" });
    await site.run(800);
    const { wrong, met } = await everybodySpeaks(site);
    expect(wrong).toEqual([]);
    expect(P.scenery.filter((q) => q.id && !q.dark && !met.has(q.id)).map((q) => q.id), "never met").toEqual([]);
  });
