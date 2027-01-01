/* What only happens now and then: the dice, the dates, and every single event. */
const { test, expect, PHONE, SMALL, DESK } = require("./site");
const vm = require("vm"), { read } = require("./content");

const box = { window: {} };
vm.runInNewContext(read("js/events.js"), box);
const E = box.window.EVENTS;
const roll = (day, seen, n = 20000) => {
  let k = 1;
  const dice = () => (k = (k * 16807) % 2147483647) / 2147483647, all = {};
  for (let i = 0; i < n; i++) ((e) => (all[e ? e.id : "-"] = (all[e ? e.id : "-"] || 0) + 1 / n))(E.roll(day, dice, seen));
  return all;
};

test("the dice: at most one thing, as often as promised, and never on the first visit", () => {
  const usual = roll("2027-10-10");
  expect(usual["-"]).toBeGreaterThan(0.71);
  expect(usual["-"]).toBeLessThan(0.76);
  expect(usual.fog + usual.sheep + usual.sausage).toBeCloseTo(0.2, 1);
  expect(roll("2027-10-10", { first: true })).toEqual({ "-": expect.closeTo(1, 5) });
  expect(roll("2027-10-10", { last: "fog" }).fog).toBeUndefined();
  for (const id of Object.keys(roll("2027-10-10", { calm: true }))) if (id !== "-") expect(E.find(id).still, id).toBe(true);
});

test("the real days", () => {
  for (const [day, id] of [["2027-01-15", "unix"], ["2027-04-01", "puskas"], ["2027-08-02", "eclipse"], ["2027-08-07", "asteroid"], ["2027-08-13", "friday13"]]) expect([roll(day)[id], roll(day, { first: true })[id]], day).toEqual([expect.closeTo(1, 5), undefined]);
  for (const [day, id] of [["2027-02-24", "falun"], ["2027-05-15", "burgas"], ["2027-07-18", "cyclists"], ["2027-08-01", "race"], ["2027-12-19", "handball"]]) expect(roll(day)[id], day).toBeGreaterThan(0.2);
  expect(roll("2028-08-02").eclipse).toBeUndefined();
});

test("every event has its words", () => {
  for (const e of E.list) for (const o of [e.name, ...(e.land ? [e.hint] : [])]) for (const l of ["en", "hu"]) expect(o[l], e.id).toMatch(/\S/);
});

for (const [i, e] of E.list.entries())
  test(`it happens: ${e.id}`, async ({ visit }) => {
    test.setTimeout(60000);
    const site = await visit({ size: i % 3 ? PHONE : DESK, lang: i % 2 ? "hu-HU" : "en-GB", at: "?event=" + e.id, day: i % 2 ? "2026-12-31" : "2026-12-30" }), on = () => site.page.evaluate(() => !!theMap.happening());
    for (let k = 0; k < 14 && !(await on()); k++) await site.run(500);
    expect(await on()).toBe(true);
    expect(await site.page.evaluate(() => theMap.land)).toBe(e.land || "");
    // everybody who can be tapped is tapped, again and again
    for (let k = 0; k < 7; k++) {
      await site.run(3000);
      await site.page.evaluate(() => {
        const h = theMap.happening();
        if (h) for (const q of [...(h.above ? h.above() : []), ...(h.things ? h.things() : [])]) if (q.tap) q.tap();
      });
    }
    await site.page.evaluate(() => theMap.drop());
    await site.run(200);
    expect([await on(), await site.page.locator(".board").count()]).toEqual([false, 0]);
  });

test("seven taps on the title bring one of the big ones", async ({ visit }) => {
  const site = await visit();
  for (let k = 0; k < 7; k++) await site.page.locator("#title").click();
  await site.run(1500);
  const id = await site.page.evaluate(() => document.documentElement.dataset.event);
  expect(E.find(id).chance).toBe("mythic");
});

test("the secret page opens after five seconds on the passport, and starts whatever is tapped", async ({ visit }) => {
  const site = await visit(), hold = () => site.page.locator("#passport-open").dispatchEvent("pointerdown", { button: 0 }), secret = site.page.locator(".secret");
  await hold();
  await site.run(4000);
  await site.page.locator("#passport-open").dispatchEvent("pointerup");
  await site.run(2000);
  await expect(secret).toHaveCount(0);
  await hold();
  await site.run(5100);
  await expect(secret.locator(".list button")).toHaveCount(E.list.length);
  expect(await site.eyes("outside", ".secret .sheet", ".secret .x", ".secret .tabs .btn")).toEqual([]);
  await site.click(".secret .tabs .btn:nth-child(2)");
  expect(await secret.locator(".list p").count()).toBeGreaterThan(125);
  await site.click(".secret .tabs .btn:nth-child(1)");
  for (const id of ["neon", "giant"]) {
    if (!(await secret.count())) (await hold(), await site.run(5100));
    await secret.locator(".list button", { hasText: E.find(id).name.en }).click();
    await site.run(1500);
    expect(await site.page.evaluate(() => document.documentElement.dataset.event)).toBe(id);
  }
  await expect(secret).toHaveCount(0);
});

test("day and night, while something happens", async ({ visit }) => {
  const night = (site) => site.page.evaluate(() => document.getElementById("night").getAttribute("aria-pressed") === "true"), going = (site) => site.page.evaluate(() => !!theMap.happening());
  const wait = async (site) => { for (let k = 0; k < 20 && !(await going(site)); k++) await site.run(500); await site.run(2500); };
  const press = (site) => site.click("#night", 1500);
  let site = await visit({ at: "?event=starstorm" }); // it brings the night along, and takes it away again
  await wait(site);
  expect(await night(site)).toBe(true);
  await press(site);
  expect([await going(site), await night(site)]).toEqual([false, false]);
  site = await visit({ at: "?event=eclipse", day: "2026-12-31" }); // no eclipse at night
  await wait(site);
  expect(await night(site)).toBe(false);
  await site.page.evaluate(() => theMap.drop());
  expect(await night(site)).toBe(true);
  site = await visit({ at: "?event=neon", day: "2026-12-31" }); // two looks
  await wait(site);
  const colour = () => site.page.evaluate(() => [...theMap.happening().skin.ground.getContext("2d").getImageData(5, 300, 1, 1).data].slice(0, 3).reduce((a, b) => a + b));
  expect([await night(site), (await colour()) < 200]).toEqual([true, true]);
  await press(site);
  expect([await going(site), await night(site), (await colour()) > 500]).toEqual([true, false, true]);
});

test("low batteries: he fetches the one that is tapped, without any buttons", async ({ visit }) => {
  const site = await visit({ at: "?event=handheld" }), left = () => site.page.evaluate(() => (theMap.happening() ? theMap.happening().things().length : -1));
  for (let k = 0; k < 20 && (await left()) < 0; k++) await site.run(500);
  expect([await left(), await site.page.locator(".pad").count()]).toEqual([4, 0]);
  await site.page.evaluate(() => ((q) => theMap.happening().tap({ x: q.x, y: q.y - 5 }))(theMap.happening().things()[0]));
  await site.run(9000);
  expect(await left()).toBeLessThan(4);
});

test("it is announced in the middle, and then stands under the counter", async ({ visit }) => {
  const site = await visit({ size: SMALL, lang: "hu-HU", at: "?event=pieces" }), box = site.page.locator(".announce");
  for (let k = 0; k < 20 && !(await box.count()); k++) await site.run(300);
  await expect(box.locator("h2")).toHaveText(E.find("pieces").name.hu);
  expect(await site.eyes("outside", ".announce")).toEqual([]);
  await site.run(4000);
  await expect(box).toHaveCount(0);
  await expect(site.page.locator("#what")).toHaveText(E.find("pieces").name.hu);
});
