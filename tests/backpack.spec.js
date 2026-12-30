const { test, expect, DESK } = require("./site");

const open = (site) => site.eyes("shown", "#bag"), hour = 3700;
const things = (site) => site.page.evaluate(() => [...document.querySelectorAll("#yard .thing")].map((b) => b.dataset.id));
const note = (site) => site.page.evaluate(() => [...document.querySelectorAll("#b-note p")].map((p) => p.textContent));
const take = async (site, id) => {
  const b = await site.page.locator(`#yard .thing[data-id="${id}"]`).boundingBox(), at = { tablet: [30, 30], skis: [14, 30] }[id] || [b.width / 2, b.height / 2];
  await site.hit(b.x + at[0], b.y + at[1]);
  await site.run(260);
};

test("the picture of the house opens the front door, and the bag opens by itself", async ({ visit }) => {
  const site = await visit();
  await site.pick("Home");
  const door = await site.page.locator("#panel .door").boundingBox();
  expect(Math.min(door.width, door.height)).toBeGreaterThan(43);
  await site.click("#panel .door", 700);
  expect([await open(site), await site.hash()]).toEqual([true, "#backpack"]);
  const before = (await things(site)).length;
  await site.run(2200);
  expect((await things(site)).length).toBeGreaterThan(before);
  await site.click("#b-close", 900);
  expect([await open(site), await site.hash()]).toEqual([false, ""]);
  await site.click("#panel .door", 700);
  await site.page.goBack();
  await site.run(900);
  expect(await open(site), "the back button closes it, too").toBe(false);
  await site.tap([19.7, 46.95], 8);
  await site.run(700);
  expect(await open(site), "and a second tap on the house opens it").toBe(true);
});

for (const [season, there, away] of [["winter", "skis", "ferrata"], ["summer", "ferrata", "skis"]])
  test(`everything at the door in ${season} says its line in both languages`, async ({ visit }) => {
    const site = await visit({ at: `?season=${season}#backpack` });
    await site.run(hour);
    const ids = await things(site), said = await site.page.evaluate(() => Object.fromEntries(MEMORIES.backpack.map((t) => [t.id, t])));
    expect([...ids].sort()).toEqual(Object.keys(said).filter((id) => id !== "closed" && id !== away).sort());
    expect(ids).toContain(there);
    for (const lang of ["en", "hu"]) {
      await site.click(`#bag [data-lang="${lang}"]`, 200);
      for (const id of ids) {
        await take(site, id);
        expect(await note(site), `${id} (${lang})`).toEqual([said[id].name[lang] || said[id].name, said[id].text[lang]]);
      }
    }
  });

test("spring and autumn bring the via ferrata set as well", async ({ visit }) => {
  for (const season of ["spring", "autumn"]) {
    const site = await visit({ at: `?season=${season}#backpack`, calm: true });
    expect(await things(site)).toContain("ferrata");
    expect(await things(site)).not.toContain("skis");
  }
});

test("the phone leads to Instagram, and Cody wakes up", async ({ visit }) => {
  const site = await visit({ at: "#backpack" });
  await site.run(hour);
  await take(site, "phone");
  const link = site.page.locator("#b-link");
  expect([await link.isVisible(), await link.getAttribute("href"), await link.getAttribute("target"), await link.getAttribute("rel")]).toEqual([true, "https://www.instagram.com/rajmunddongo/", "_blank", "noopener"]);
  await take(site, "boots");
  expect(await link.isVisible()).toBe(false);
  const awake = () => site.page.evaluate(() => document.querySelector('.thing[data-id="cody"]').classList.contains("up"));
  await take(site, "cody");
  expect(await awake()).toBe(true);
  await take(site, "pad");
  expect(await awake(), "and falls asleep again").toBe(false);
});

test("without movement, with the keyboard", async ({ visit }) => {
  const site = await visit({ size: DESK, calm: true, at: "#backpack" });
  expect((await things(site)).length, "open at once").toBe(11);
  await site.key("ArrowRight", 100);
  const a = await note(site);
  await site.key("ArrowRight", 100);
  expect(await note(site)).not.toEqual(a);
  await site.key("Escape", 300);
  expect(await open(site)).toBe(false);
});
