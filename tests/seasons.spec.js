const { test, expect, SMALL, DESK } = require("./site");
const { scenery: S } = require("./content").content().Y;

const YEAR = ["winter", "spring", "summer", "autumn"], turn = 3300; // how long the new season needs to spread
const next = async (site, ms = turn) => (await site.page.evaluate(() => document.querySelector("#places .turner").click()), await site.run(ms));
const now = (site) => site.page.evaluate(() => [document.documentElement.dataset.season, theMap.season()].filter((s, i, a) => a.indexOf(s) === i).join(" but "));
const middle = async (site, what) => {
  const b = await site.page.locator(what).boundingBox();
  return [b.x + b.width / 2, b.y + b.height / 2];
};
const choose = async (site, season) => {
  await site.page.evaluate((s) => {
    document.getElementById("night").dispatchEvent(new MouseEvent("contextmenu", { bubbles: true, cancelable: true, clientX: 5 }));
    document.querySelector(`#seasons [data-to=${s}]`).click();
  }, season);
};

test("the page wears the season of the day, and fetches no other", async ({ visit }) => {
  for (const [day, season] of [["2027-02-28", "winter"], ["2027-10-12", "autumn"]]) {
    const site = await visit({ day });
    expect(await now(site)).toBe(season);
    expect(site.fetched.filter((f) => /world-\w+\.png/.test(f)).sort()).toEqual(["/img/world-shade.png", `/img/world-${season}.png`].sort());
  }
});

test("whoever stands in front of the house turns the year", async ({ visit }) => {
  const site = await visit();
  await site.show([17.9, 45.7]);
  for (const [season, word] of [["spring", "Spring!"], ["summer", "Summer!"], ["autumn", "Autumn!"], ["winter", "Winter!"]]) {
    await site.tap([17.9, 45.7], 8);
    for (let i = 0; i < 12 && !(await site.eyes("said")); i++) await site.run(300);
    expect([await now(site), await site.eyes("said")]).toEqual([season, word]);
    await site.run(turn);
  }
});

test("people ski at Murau in winter, and the rest of the year nobody takes up any room there", async ({ visit }) => {
  const site = await visit({ at: "?season=winter" }), austria = () => site.page.evaluate(() => theMap.surprises().filter((q) => q.c === "Austria").map((q) => q.f[0]));
  const landmarks = await site.page.evaluate(() => theMap.markers().length);
  const seen = new Set();
  for (let i = 0; i < 30; i++) ((await austria()).forEach((f) => seen.add(f)), await site.run(200)); // they come and go
  expect([...seen].sort()).toEqual(["piste", "ski-green0", "ski-me0"]);
  expect(await site.page.evaluate(() => theMap.markers().length), "it is no landmark").toBe(landmarks);
  const at = S.winter.find((q) => q.f[0] === "piste").at;
  await site.show(at);
  await site.tap(at, 3);
  expect(await site.eyes("said")).toMatch(/Murau/);
  for (const season of ["spring", "summer", "autumn"]) {
    await next(site);
    expect([await now(site), await austria()]).toEqual([season, []]);
  }
});

test("hold the sun or the moon, and choose a season", async ({ visit }) => {
  const site = await visit(), sun = await middle(site, "#night"), menu = () => site.eyes("shown", "#seasons"), night = () => site.page.getAttribute("#night", "aria-pressed");
  const hold = await site.fingers([sun]);
  await site.run(250);
  expect(await menu(), "not yet").toBe(false);
  await site.run(400);
  expect(await menu()).toBe(true);
  await hold.lift();
  expect([await menu(), await night()], "it stays, and it is still day").toEqual([true, "false"]);
  await site.hit(...(await middle(site, "#seasons [data-to=summer]")));
  await site.run(turn);
  expect([await now(site), await menu()]).toEqual(["summer", false]);

  const slide = await site.fingers([sun]);
  await site.run(600);
  await slide.to(await middle(site, "#seasons [data-to=autumn]"));
  await slide.lift(turn);
  expect([await now(site), await menu()], "sliding over to it counts, too").toEqual(["autumn", false]);

  await (await site.fingers([sun])).lift(400);
  expect([await night(), await menu()], "a short tap is for the night").toEqual(["true", false]);
  const again = await site.fingers([sun]);
  await site.run(600);
  await again.lift(400);
  await site.hit(60, 560);
  await site.run(200);
  expect([await menu(), await now(site)], "a tap elsewhere closes it").toEqual([false, "autumn"]);
});

test("the seasons with a mouse and with the keyboard", async ({ visit }) => {
  const site = await visit({ size: DESK }), menu = () => site.eyes("shown", "#seasons");
  await site.page.click("#night", { button: "right" });
  expect(await menu()).toBe(true);
  await site.key("Escape", 50);
  expect(await menu()).toBe(false);
  await site.page.focus("#night");
  for (const k of ["ArrowLeft", "ArrowRight", "Enter"]) await site.page.keyboard.press(k);
  await site.run(turn);
  expect(await now(site)).toBe("spring");
  for (const s of ["winter", "summer", "autumn"]) (await choose(site, s), await site.run(250));
  await site.run(turn);
  expect(await now(site), "in a hurry the last one wins").toBe("autumn");
});

test("six eggs in spring", async ({ visit }) => {
  const site = await visit({ size: SMALL, lang: "hu-HU", at: "?season=spring" }), said = [];
  const eggs = await site.page.evaluate(() => SEASONS.scenery.spring.filter((q) => q.egg != null).map((q) => q.at)), left = () => site.page.evaluate(() => theMap.surprises().filter((q) => q.egg != null).length);
  for (const at of eggs) {
    await site.show(at);
    await site.tap(at, 3);
    said.push(await site.eyes("said"));
  }
  expect(said).toEqual(["1 a 6-ból", "2 a 6-ból", "3 a 6-ból", "4 a 6-ból", "5 a 6-ból", "Mind a hat! A nyuszi büszke rád."]);
  expect(await left()).toBe(0);
  for (let i = 0; i < 4; i++) await next(site);
  expect([await now(site), await left()], "a year later they are hidden again").toEqual(["spring", 6]);
});

for (const lang of ["en-GB", "hu-HU"])
  test(`everybody can be read on the smallest phone (${lang})`, async ({ visit }) => {
    const site = await visit({ size: SMALL, lang }), wrong = [];
    for (const season of YEAR) {
      if (season !== "winter") (await choose(site, season), await site.run(turn));
      const who = await site.page.evaluate((s) => theMap.surprises().filter((q) => q.say && !q.turns && q.at).map((q) => q.at), season);
      expect(who.length, season).toBeGreaterThan(3);
      for (const at of who) {
        await site.show(at, 0.8, 0.45);
        const bad = await site.page.evaluate(([x, y]) => (theMap.poke(theMap.surprises().find((q) => q.at && q.at[0] === x && q.at[1] === y)), [...(eyes.said() ? [] : ["says nothing"]), ...eyes.outside("#bubble")]), at);
        if (bad.length) wrong.push([season, at, ...bad]);
      }
    }
    expect(wrong).toEqual([]);
  });

test("Santa loses a present", async ({ visit }) => {
  const site = await visit({ day: "2026-12-24" }), flying = () => site.page.evaluate(() => { const q = theMap.surprises().find((q) => q.v); return q && theMap.spot(q); });
  let at;
  for (let i = 0; i < 40 && !((at = await flying()) && at.x > 90 && at.x < 300); i++) await site.run(500);
  await site.hit(at.x, at.y + at.h / 2);
  await site.run(100);
  expect(await site.eyes("said")).toBe("Ho ho ho!");
  await site.run(2700);
  const gift = await site.page.evaluate(() => theMap.spot(theMap.surprises().find((q) => q.now && !q.v && q.burst === "sparks" && q.say.en === "Socks. Again.")));
  await site.hit(gift.x, gift.y + gift.h / 2);
  await site.run(100);
  expect(await site.eyes("said")).toBe("Socks. Again.");
});

test("some have always lived here", async ({ visit }) => {
  const site = await visit({ at: "?season=summer" }), panel = () => site.text("#panel h2");
  await site.show([-8.9, 38.65]);
  await site.tap([-8.9, 38.65], 3);
  await site.run(200);
  expect([await site.eyes("said"), await panel()], "the tram rings, and Portugal opens").toEqual(["Ding ding!", "Portugal"]);
  await site.show([17.3, 46.9]);
  for (const time of ["once", "twice"]) {
    await site.tap([17.1, 47], 4);
    await site.run(200);
    expect([await site.eyes("said"), await panel(), await site.hash()], `Cody barks ${time}, nothing opens`).toEqual(["Woof!", "Portugal", ""]);
  }
});

test("the path and the front door follow the season", async ({ visit }) => {
  const site = await visit({ at: "?season=autumn" }), style = (q) => site.page.evaluate((q) => getComputedStyle(document.querySelector(q)).backgroundImage, q);
  await site.pick("London");
  await site.click(".panel .btn.gold", 900);
  expect(await style("#strip")).toContain("lane-autumn");
  await site.click("#to-map", 900);
  await site.pick("Hungary", 2600);
  await site.click("#pack", 900);
  expect(await style(".street")).toContain("street-autumn");
  expect(await site.page.locator("#yard img").first().getAttribute("src")).toContain("doorstep-autumn");
});

test("in calm mode the season changes at once, and nobody flies", async ({ visit }) => {
  const site = await visit({ calm: true });
  await site.run(9000);
  expect(await site.page.evaluate(() => theMap.surprises().filter((q) => q.v).length)).toBe(0);
  await next(site, 400);
  expect(await now(site)).toBe("spring");
});

test("a season that does not arrive, and one asked for too early", async ({ visit }) => {
  const site = await visit({ forgive: /world-spring/ });
  await site.page.route("**/world-spring.png", (r) => r.abort());
  await next(site, 900);
  expect(await now(site), "it simply stays winter").toBe("winter");
  await site.page.unroute("**/world-spring.png");
  await next(site);
  expect(await now(site), "and works the next time").toBe("spring");
  const early = await visit({ opening: true });
  await early.run(600);
  await next(early, turn + 600);
  expect(await now(early), "while the light still spreads").toBe("spring");
});
