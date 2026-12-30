const { test, expect, DESK } = require("./site");
const { D, latest, older } = require("./content").content();

test("the light spreads from home, and a tap skips it", async ({ visit }) => {
  const site = await visit({ opening: true });
  await site.run(1500);
  expect(await site.eyes("shown", "#panel")).toBe(false);
  await site.hit(200, 400);
  await site.run(300);
  expect(await site.eyes("shown", "#panel")).toBe(true);
  expect(await site.text("#count")).toBe(`${D.countries.length} countries so far`);
});

test("a landmark, a flag, the sea, a country still in shadow", async ({ visit }) => {
  const site = await visit();
  await site.show([14.42, 50.05]);
  await site.tap([14.42, 50.05], 8);
  expect(await site.text(".panel h2")).toBe("Prague");
  await site.run(1500);
  await site.tap([14.42, 50.05], 8);
  expect(await site.hash(), "the second tap opens it").toBe("#prague");
  await site.key("Escape");

  await site.show([-8.1, 40]);
  await site.tap([-8.1, 40], 12);
  expect(await site.text(".panel h2")).toBe("Portugal");
  await site.run(1500);
  await site.show([9, 61], 0.5, 0.45);
  await site.tap([9, 61], 0);
  expect(await site.text(".panel .kind")).toBe("Where next?");
  expect(await site.text(".panel h2")).toBe("Norway");
  await site.show([-12, 48]);
  await site.tap([-12, 48], 0);
  expect(await site.text(".panel .kind"), "back to the newest postcard").toBe("Latest postcard");
});

test("fingers move the map and make it larger", async ({ visit }) => {
  const site = await visit(), a = await site.eyes("camera");
  await site.run(100);
  await (await site.fingers(site.line([220, 300], [120, 340]))).lift(900);
  const b = await site.eyes("camera");
  expect(b.left - a.left, "pulled to the left").toBeGreaterThan(40);
  await (await site.fingers(site.line([145, 300], [120, 300]), site.line([245, 300], [267, 300]))).lift(600);
  const c = await site.eyes("camera");
  expect(c.z / b.z).toBeGreaterThan(1.2);
  expect(Math.abs(c.z * 2 - Math.round(c.z * 2)), "whole pixels only").toBeLessThan(0.01);
});

test("wheel, arrows and plus on a computer", async ({ visit }) => {
  const site = await visit({ size: DESK }), a = await site.eyes("camera");
  await site.key("ArrowRight", 700);
  const b = await site.eyes("camera");
  expect(b.left).toBeGreaterThan(a.left + 10);
  await site.page.mouse.move(640, 400);
  await site.page.mouse.wheel(0, -300);
  await site.run(600);
  const c = await site.eyes("camera");
  expect(c.z).toBeGreaterThan(b.z);
  await site.key("-", 600);
  expect((await site.eyes("camera")).z).toBeLessThan(c.z);
});

test("the cruise sails day by day", async ({ visit }) => {
  const site = await visit();
  await site.pick("MSC Musica", 2000);
  expect(await site.text(".days .stop small")).toBe("Day 1");
  await site.click(".days .btn >> nth=1");
  expect(await site.text(".days .stop small")).toBe("Day 2");
  await site.click(".days .btn >> nth=0");
  expect(await site.page.locator(".days .btn").first().isDisabled()).toBe(true);
});

test("the newest postcard can be put away, and stays away until there is a newer one", async ({ visit }) => {
  const site = await visit(), open = () => site.eyes("shown", "#panel");
  await site.click(".panel .x");
  expect(await open()).toBe(false);
  await site.pick("London");
  expect(await open(), "a landmark still opens it").toBe(true);
  await site.click(".panel .x");
  expect(await open()).toBe(false);

  await site.reload();
  expect(await open(), "next time").toBe(false);
  const newer = await visit({ kept: { closed: older(latest) } });
  expect(await newer.eyes("shown", "#panel"), "with a new postcard").toBe(true);
});

test("the panel can be pulled down", async ({ visit }) => {
  const site = await visit(), open = () => site.eyes("shown", "#panel"), top = (await site.page.locator("#panel").boundingBox()).y;
  await (await site.fingers(site.line([190, top + 130], [190, top + 165]))).lift();
  expect(await open(), "a short pull springs back").toBe(true);
  expect(await site.hash(), "and does not press the button").toBe("");
  await (await site.fingers(site.line([190, top + 60], [190, top + 190]))).lift();
  expect(await open()).toBe(false);
});

test("night and day, English and Hungarian", async ({ visit }) => {
  const site = await visit();
  await site.click("#night");
  expect(await site.page.getAttribute("#night", "aria-pressed")).toBe("true");
  await site.click('#ui [data-lang="hu"]');
  expect([await site.text("#title"), await site.text("#count"), await site.text(".panel .kind")]).toEqual(["Emlékek", `Eddig ${D.countries.length} ország`, "Legújabb képeslap"]);
  await site.reload();
  expect(await site.text("#title"), "remembered").toBe("Emlékek");
  const other = await visit({ lang: "hu-HU" });
  expect(await other.text("#title"), "the browser's own language").toBe("Emlékek");
});

test("nothing moves for those who asked for calm", async ({ visit }) => {
  const site = await visit({ calm: true }), look = () => site.page.evaluate(() => document.querySelector(".world").toDataURL());
  await site.run(400);
  const a = await look();
  await site.run(9000);
  expect(await look()).toBe(a);
  await site.click(".panel .btn.gold");
  await site.click("#photo");
  expect(await site.page.locator("img.real").count(), "the photo is there at once").toBe(1);
});

test("it opens from its folder, too, without any server", async ({ visit }) => {
  const site = await visit({ at: "file://" + require("path").join(__dirname, "..", "index.html") });
  expect(await site.text("#count")).toBe(`${D.countries.length} countries so far`);
  await site.show([9, 61]);
  await site.tap([9, 61], 0);
  expect(await site.text(".panel h2"), "the map knows its countries").toBe("Norway");
  await site.pick("London");
  await site.click(".panel .btn.gold", 900);
  expect(await site.eyes("shown", "#photo"), "the photo is there").toBe(true);
});
