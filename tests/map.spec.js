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

/* the buildings on the screen right now: how much of their outline is dark, and how warm the light on their walls is (more than 1: a lamp, less: only the night) */
const buildings = (site) => site.page.evaluate(() => {
  const v = theMap.canvas, z = parseFloat(v.style.width) / v.width, [, fx, fy] = /translate3d\((-?[\d.]+)px, (-?[\d.]+)px/.exec(v.style.transform).map(Number), out = {};
  const seen = document.createElement("canvas"), pen = ((seen.width = v.width), (seen.height = v.height), seen.getContext("2d", { willReadFrequently: true }));
  pen.drawImage(v, 0, 0);
  const map = pen.getImageData(0, 0, v.width, v.height).data;
  for (const [id, name] of [["home", "home0"], ...MEMORIES.landmarks.map((l) => [l.id, l.sprite])]) {
    const c = theMap.sprite(name, 1), at = theMap.spot(id), by = c.getContext("2d", { willReadFrequently: true }).getImageData(0, 0, c.width, c.height).data;
    const x0 = Math.round((at.x - fx) / z - c.width / 2), y0 = Math.round((at.y - fy) / z);
    if (at.x < c.width * z || at.x > innerWidth - c.width * z || at.y < 0 || at.y + at.h > innerHeight) continue;
    let ink = 0, dark = 0, red = 0, blue = 0;
    for (let y = 0; y < c.height; y++)
      for (let x = 0; x < c.width; x++) {
        const i = (y * c.width + x) * 4, k = ((y + y0) * v.width + x + x0) * 4;
        if (!by[i + 3]) continue;
        if (by[i] < 60 && by[i + 1] < 60 && by[i + 2] < 95) (ink++, Math.max(map[k], map[k + 1]) < 64 && dark++);
        else (red += map[k]), (blue += map[k + 2]);
      }
    out[id] = { dark: dark / ink, warm: red / blue };
  }
  return out;
});

test("at night the light falls on the ground, and every building keeps its dark outline", async ({ visit }) => {
  for (const season of ["winter", "summer"]) {
    const site = await visit({ at: "?season=" + season, size: DESK });
    await site.click("#night", 9000);
    const all = Object.entries(await buildings(site));
    expect(all.length).toBeGreaterThan(8);
    expect(all.filter(([, q]) => q.dark < 0.6).map(([id, q]) => [id, q.dark.toFixed(2)]), season + ": washed out").toEqual([]);
    expect(all.filter(([, q]) => q.warm < 1).map(([id, q]) => [id, q.warm.toFixed(2)]), season + ": no lamp").toEqual([]);
  }
});

test("the lights go on one after the other, beginning at our house", async ({ visit }) => {
  const site = await visit({ at: "?season=summer", size: DESK });
  await site.page.evaluate(() => theMap.select("neuschwanstein")); // from here London and our house are both in view
  await site.run(3000);
  await site.click("#night", 1200);
  const dusk = await buildings(site);
  await site.run(4000);
  const late = await buildings(site), share = (id) => dusk[id].warm / late[id].warm;
  expect(share("home"), "somebody is home").toBeGreaterThan(0.9);
  expect(share("london"), "and London still waits").toBeLessThan(0.7);
});

test("a shooting star stops for whoever catches it", async ({ visit }) => {
  const site = await visit({ at: "?season=winter" }), star = () => site.page.evaluate(() => { const q = theMap.surprises().find((q) => q.wishes != null); return q && { ...theMap.spot(q), wishes: q.wishes }; });
  await site.run(20000);
  expect(await star(), "none by day").toBeFalsy();
  await site.click("#night", 1500);
  const said = [];
  for (let n = 0; n < 3; n++) {
    let at = null;
    for (let i = 0; i < 200 && !at; i++) (await site.run(120), (at = await star()));
    expect(at, "one comes by").toBeTruthy();
    await site.hit(at.x, at.y + at.h / 2);
    await site.run(60);
    said.push(await site.eyes("said"));
    expect(await site.eyes("outside", "#bubble")).toEqual([]);
    expect((await star()).wishes).toBe(n + 1);
    await site.run(4000);
  }
  expect(said[0]).toBe("Make a wish!");
  expect(new Set(said).size, "three wishes, as in a fairy tale").toBe(3);
});

test("nothing moves for those who asked for calm", async ({ visit }) => {
  const site = await visit({ calm: true }), look = () => site.page.evaluate(() => document.querySelector(".world").toDataURL());
  await site.run(400);
  const a = await look();
  await site.run(9000);
  expect(await look()).toBe(a);
  await site.click("#night");
  const b = await look();
  await site.run(9000);
  expect(await look(), "and no star falls").toBe(b);
  await site.page.evaluate(() => (location.hash = "#neuschwanstein")); // not every postcard has a photo
  await site.run(1500);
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
