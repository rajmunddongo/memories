const { test, expect, DESK } = require("./site");
const { D } = require("./content").content();

const pageNow = (site) => site.page.evaluate(() => { const p = document.getElementById("pages"); return Math.round(p.scrollLeft / p.children[0].offsetWidth); });
const turnPage = async (site, how) => (await how(), await site.eyes("frame"), await site.run(700));

test("the passport opens on the name and goes on to the stamps by itself", async ({ visit }) => {
  const site = await visit();
  await site.click("#passport-open", 900);
  const id = await site.text(".page .id");
  for (const t of ["Passport", D.name, D.countries.length, D.postcards.length].map(String)) expect(id).toContain(t);
  expect(await pageNow(site)).toBe(0);
  await site.run(1400);
  await site.eyes("frame");
  await site.run(300);
  expect(await pageNow(site)).toBe(1);
  expect(await site.page.locator("#pages button.stamp").count(), "one stamp for every country").toBe(D.countries.length);
  expect(await site.page.locator("#pages .plain").count(), "each of them drawn").toBe(0);
  expect(await site.page.locator("#pages .stamp.empty span").allInnerTexts()).toContain("Where next?");
  await turnPage(site, () => site.click("#p-prev", 1));
  expect(await pageNow(site)).toBe(0);
  expect(await site.page.locator("#p-prev").isDisabled()).toBe(true);
  await site.click("#p-close");
  expect(await site.eyes("shown", "#passport")).toBe(false);
});

test("a stamp leads to its country", async ({ visit }) => {
  const site = await visit({ size: DESK });
  await site.click("#passport-open", 900);
  await turnPage(site, () => site.key("ArrowRight", 1));
  expect(await pageNow(site), "two pages at a time").toBe(2);
  await site.page.evaluate(() => [...document.querySelectorAll("#pages button.stamp")].find((b) => b.textContent === "Slovakia").click());
  await site.run(1600);
  expect(await site.eyes("shown", "#passport")).toBe(false);
  expect(await site.text(".panel h2")).toBe("Orava Castle");
  await site.click("#passport-open", 600);
  await site.key("Escape");
  expect(await site.eyes("shown", "#passport")).toBe(false);
});
