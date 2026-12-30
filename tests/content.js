/* What is written in js/, read the way the page reads it, so that the tests need no change when a postcard or a country is added.
 *
 *   content().latest                        the newest postcard
 *   content({ on: "2027-03-01" }).Y.now     the season on that day
 */
const fs = require("fs"), path = require("path"), vm = require("vm");

const ROOT = path.join(__dirname, "..");
const read = (f) => fs.readFileSync(path.join(ROOT, f), "utf8");

function content({ on, search = "", change = (text) => text } = {}) {
  const window = {};
  class Day extends Date {
    constructor(...a) {
      super(...(a.length || !on ? a : [on + "T12:00"]));
    }
  }
  const box = vm.createContext({ window, document: { documentElement: { dataset: {} } }, location: { search }, URLSearchParams, Date: Day });
  for (const f of ["world", "sprites", "backpack", "places", "seasons", "hungary", "magyar", "budapest", "pesti"]) vm.runInContext(f === "places" ? change(read("js/places.js")) : read(`js/${f}.js`), box);
  const { MEMORIES: D, SPRITES: S, SEASONS: Y, WORLD: W, HUNGARY: H, MAGYAR: M, BUDAPEST: C, PESTI: P, BACKPACK: B, STAMPS } = window;
  const cards = D.postcards.slice().sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0)), i = (id) => cards.findIndex((c) => c.id === id);
  return { D, S, Y, W, H, M, C, P, B, STAMPS, cards, latest: cards[cards.length - 1].id, newer: (id) => cards[i(id) + 1].id, older: (id) => cards[i(id) - 1].id };
}

module.exports = { ROOT, read, content };
