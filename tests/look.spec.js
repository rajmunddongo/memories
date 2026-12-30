/* npm run look -- "?season=winter#hungary": one picture of a page on a phone, a phone held sideways and a computer, saved as look.png. Not a test. */
const { test, PHONE, SIDEWAYS, DESK } = require("./site");

test("look", async ({ visit }) => {
  test.skip(process.env.LOOK == null, "only when somebody asks for it");
  test.setTimeout(60000);
  const shots = [];
  for (const [size, lang] of [[PHONE, "en-GB"], [DESK, "hu-HU"], [SIDEWAYS, "en-GB"]]) {
    const site = await visit({ size, lang, at: process.env.LOOK, dpr: 2 });
    await site.run(3000);
    if (process.env.TAP) await site.pick(process.env.TAP);
    shots.push([(await site.page.screenshot()).toString("base64"), size]);
  }
  const { page } = await visit({ size: [1900, 860], dpr: 1, forgive: /favicon/ }), [a, b, c] = shots.map(([s]) => `data:image/png;base64,${s}`);
  await page.setContent(`<body style="margin:8px;display:flex;gap:8px;background:#222"><img src="${a}" height=844><div><img src="${b}" height=540 style="display:block;margin-bottom:8px"><img src="${c}" height=296></div>`);
  await page.screenshot({ path: "look.png" });
});
