const { test, expect, DESK } = require("./site");
const { latest, newer, older } = require("./content").content();

const turned = (site) => site.page.evaluate(() => !!document.querySelector(".inner.turned"));
const real = (site) => site.page.evaluate(() => !!document.querySelector("img.real"));
const middle = async (site) => {
  const b = await site.page.locator("#deck .card").first().boundingBox();
  return [b.x + b.width / 2, b.y + b.height / 2];
};

test("a link opens its postcard and leads back to the map", async ({ visit }) => {
  const site = await visit({ at: "#prague" });
  expect(await site.text("#v-title")).toBe("Prague");
  await site.click("#to-map", 900);
  expect([await site.eyes("shown", "#viewer"), await site.hash()]).toEqual([false, ""]);
  await site.click(".panel .btn, .panel .thumb");
  expect(await site.eyes("shown", "#viewer")).toBe(true);
  await site.page.goBack();
  await site.run(900);
  expect(await site.eyes("shown", "#viewer"), "the back button closes it").toBe(false);
});

test("a link pasted while the map is open works like any other", async ({ visit }) => {
  const site = await visit(), seen = () => site.eyes("shown", "#viewer"), paste = async (id) => (await site.page.evaluate((i) => (location.hash = i), id), await site.run(900));
  await paste("prague");
  expect([await seen(), await site.text("#v-title")]).toEqual([true, "Prague"]);
  await site.click("#to-map", 900);
  expect([await seen(), await site.hash()]).toEqual([false, ""]);
  await paste("backpack");
  await site.click("#b-close", 900);
  expect([await site.eyes("shown", "#bag"), await site.hash()], "the front door as well").toEqual([false, ""]);
  await site.click(".panel .btn, .panel .thumb");
  await site.page.goBack();
  await site.run(900);
  await site.page.goForward();
  await site.run(900);
  expect(await seen(), "back, and forward again").toBe(true);
  await site.click("#to-map", 900);
  expect([await seen(), await site.hash()]).toEqual([false, ""]);
});

test("swipe, turn over, see the photo", async ({ visit }) => {
  const site = await visit({ at: "#london" });
  await (await site.fingers(site.line([300, 300], [90, 310]))).lift(900);
  expect(await site.hash()).toBe("#" + newer("london"));
  await (await site.fingers(site.line([90, 300], [300, 310]))).lift(900);
  expect(await site.hash()).toBe("#london");
  await site.hit(...(await middle(site)));
  await site.run(700);
  expect(await turned(site)).toBe(true);
  await site.click('#viewer [data-lang="hu"]');
  expect(await turned(site), "still turned in the other language").toBe(true);
  expect(await site.page.locator(".message").textContent()).toMatch(/^Belelógott/);
  await site.click("#photo", 1800);
  expect([await turned(site), await real(site)], "it turns to show the photo").toEqual([false, true]);
  await site.click("#photo", 1200);
  expect(await real(site)).toBe(false);
});

test("no tap is lost while the photo appears", async ({ visit }) => {
  const site = await visit({ at: "#london" });
  await site.click("#photo", 150);
  await site.click("#photo", 300);
  expect(await real(site), "a second tap finishes at once").toBe(true);
  await site.click("#photo", 150);
  await site.click("#newer", 900);
  expect([await site.hash(), await site.page.locator(".card").count()]).toEqual(["#" + newer("london"), 1]);
  await site.click("#older", 900);
  await site.click("#photo", 150);
  await site.click("#to-map", 700);
  expect(await site.eyes("shown", "#viewer")).toBe(false);
});

test("the keyboard works, too", async ({ visit }) => {
  const last = "#" + latest, one = "#" + older(latest), site = await visit({ size: DESK, at: one });
  await site.key("ArrowRight", 900);
  expect(await site.hash()).toBe(last);
  await site.key("ArrowLeft", 900);
  await site.key("ArrowUp", 700);
  expect([await site.hash(), await turned(site)]).toEqual([one, true]);
  await site.key("Escape", 900);
  expect(await site.eyes("shown", "#viewer")).toBe(false);
});

test("a postcard without a text is just its picture", async ({ visit }) => {
  const site = await visit({ at: "#stockholm", places: `(() => { const P = Object.fromEntries(MEMORIES.postcards.map((c) => [c.id, c])); P.stockholm.text = { en: "", hu: " " }; delete P.cruise.text; P.bari.text = { en: "", hu: "Csak magyarul." }; })();` });
  const buttons = async () => [await site.eyes("shown", "#turn"), await site.eyes("shown", "#photo")], go = async (id) => (await site.page.evaluate((i) => (location.hash = i), id), site.run(1200));
  expect(await buttons()).toEqual([false, true]);
  await site.hit(...(await middle(site)));
  await site.run(600);
  expect(await turned(site)).toBe(false);
  await go("cruise");
  expect(await buttons(), "no text and no photo").toEqual([false, false]);
  const nav = async () => Math.round((await site.page.locator("#v-nav").boundingBox()).y), a = await nav();
  await site.click("#older", 900);
  expect(await nav(), "nothing jumps").toBe(a);
  await go("bari");
  expect(await buttons()).toEqual([false, true]);
  await site.click('#viewer [data-lang="hu"]');
  expect(await buttons(), "written in one language only").toEqual([true, true]);
});
