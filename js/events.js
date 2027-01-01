/* Things that only happen now and then. Whenever somebody opens the page the dice are rolled, and at most one of these happens.
 *
 *   days     real days: the first and the last one. On them it happens on every second visit. A single day: always.
 *   chance   without days: common, rare, legendary or mythic, see CHANCE. The mythic ones turn the whole map upside down
 *   land     the map it happens on; without it, the big one. "hungary", "budapest"
 *   name     stands under the counter while it happens
 *   hint     what the house on the big map says when it happens on one of the maps behind it
 *   still    it also makes sense for people who want no motion
 *
 * To look at one of them on any day, open the page with ?event=fog (or any other id); with ?event=none nothing happens.
 * What they do is in js/happenings.js, the mythic ones in js/wonders.js; how they look is in tools/events.py. All of this is only
 * fetched when something really happens.
 */
(function () {
  "use strict";

  const CHANCE = { real: 1 / 2, common: 1 / 5, rare: 1 / 20, legendary: 1 / 100, mythic: 1 / 250 };

  const LIST = [
    /* ------------------------------------------------------------------ real days of 2027 */
    { id: "unix", days: ["2027-01-15"], name: { en: "Unix time: 1,800,000,000", hu: "Unix-idő: 1 800 000 000" } },
    { id: "falun", days: ["2027-02-24", "2027-03-07"], name: { en: "Ski jumping in Falun, Sweden", hu: "Síugrás Falunban, Svédországban" } },
    { id: "puskas", days: ["2027-04-01"], land: "hungary", name: { en: "Puskás would be 100 today. Kick the ball!", hu: "Puskás ma lenne 100 éves. Rúgd el a labdát!" }, hint: { en: "A golden ball is rolling around in here!", hu: "Idebent egy aranylabda gurul!" } },
    { id: "burgas", days: ["2027-05-11", "2027-05-15"], name: { en: "The song contest in Burgas", hu: "Dalfesztivál Burgaszban" } },
    { id: "danube", days: ["2027-06-26", "2027-07-18"], land: "budapest", name: { en: "World swimming championships in the Danube", hu: "Vizes világbajnokság a Dunán" }, hint: { en: "In Budapest they are swimming in the Danube!", hu: "Budapesten a Dunában úsznak!" } },
    { id: "cyclists", days: ["2027-07-02", "2027-07-25"], name: { en: "The cyclists are on their way to Paris", hu: "A kerékpárosok úton vannak Párizsba" } },
    { id: "race", days: ["2027-07-30", "2027-08-01"], land: "hungary", name: { en: "Racing weekend at the Hungaroring", hu: "Versenyhétvége a Hungaroringen" }, hint: { en: "Vrooom! There's a racing car in here!", hu: "Brrrm! Idebent egy versenyautó van!" } },
    { id: "eclipse", days: ["2027-08-02"], name: { en: "Total solar eclipse. Glasses on!", hu: "Teljes napfogyatkozás. Szemüveget fel!" } },
    { id: "asteroid", days: ["2027-08-07"], name: { en: "Asteroid 1999 AN10 says hello", hu: "Az 1999 AN10 kisbolygó beköszön" } },
    { id: "friday13", days: ["2027-08-13"], still: true, name: { en: "Friday the 13th. Stroke the cat!", hu: "Péntek 13. Simogasd meg a macskát!" } },
    { id: "handball", days: ["2027-11-30", "2027-12-19"], land: "hungary", name: { en: "Handball world championship in Hungary", hu: "Kézilabda-világbajnokság Magyarországon" }, hint: { en: "They're throwing goals in here!", hu: "Idebent gólokat dobálnak!" } },

    /* ------------------------------------------------------------------ any day */
    { id: "fog", chance: "common", still: true, name: { en: "Fog! Wipe it away.", hu: "Köd! Töröld le." } },
    { id: "sheep", chance: "common", name: { en: "Sheep on the line! Shoo them away.", hu: "Birkák a síneken! Hessegesd el őket." } },
    { id: "sausage", chance: "common", name: { en: "Cody has the sausages! Catch him three times.", hu: "Codynál a kolbász! Kapd el háromszor." } },
    { id: "powercut", chance: "rare", still: true, name: { en: "Power cut! Tap the house.", hu: "Áramszünet! Koppints a házra." } },
    { id: "oops", chance: "rare", still: true, name: { en: "Everything works again", hu: "Újra működik minden" } },
    { id: "giant", chance: "rare", name: { en: "Cody has grown a little", hu: "Cody nőtt egy kicsit" } },
    { id: "dragon", chance: "rare", name: { en: "The seven-headed dragon! Tap every head.", hu: "A hétfejű sárkány! Koppints minden fejére." } },
    { id: "ufo", chance: "legendary", name: { en: "Hey! That's not yours!", hu: "Hé! Az nem a tiétek!" } },

    /* ------------------------------------------------------------------ mythic: the whole map changes. Seven taps on the title bring one of them at once */
    { id: "ragnarok", chance: "mythic", name: { en: "Ragnarök!", hu: "Ragnarök!" } },
    { id: "starstorm", chance: "mythic", name: { en: "A star storm! Catch as many as you can.", hu: "Csillagvihar! Kapj el annyit, amennyit csak bírsz." } },
    { id: "dinosaurs", chance: "mythic", name: { en: "66 million years ago", hu: "66 millió évvel ezelőtt" } },
    { id: "iceage", chance: "mythic", name: { en: "Ice Age! Help him light the fire.", hu: "Jégkorszak! Segíts neki tüzet gyújtani." } },
    { id: "flood", chance: "mythic", name: { en: "Somebody left the tap running! Turn it off.", hu: "Valaki nyitva hagyta a csapot! Zárd el." } },
    { id: "rome", chance: "mythic", name: { en: "All roads lead to Rome", hu: "Minden út Rómába vezet" } },
    { id: "skytree", chance: "mythic", name: { en: "The sky-high tree", hu: "Az égig érő fa" } },
    { id: "embroidery", chance: "mythic", still: true, name: { en: "Grandma has embroidered the map", hu: "Nagymama kihímezte a térképet" } },
    { id: "japan", chance: "mythic", still: true, name: { en: "思い出 (omoide): memories", hu: "思い出 (omoide): emlékek" } },
    { id: "neon", chance: "mythic", still: true, name: { en: "Neon night", hu: "Neonéjszaka" } },
    { id: "film", chance: "mythic", name: { en: "At the pictures, 1927", hu: "Moziban, 1927" } },
    { id: "handheld", chance: "mythic", still: true, name: { en: "Batteries low", hu: "Merül az elem" } },
    { id: "pieces", chance: "mythic", name: { en: "The map has fallen to pieces! Tap two to swap them.", hu: "Darabokra hullott a térkép! Koppints kettőre, és helyet cserélnek." } },
    { id: "weightless", chance: "mythic", name: { en: "Somebody has switched off gravity", hu: "Valaki kikapcsolta a gravitációt" } },
    { id: "oldmap", chance: "mythic", still: true, name: { en: "Here be monsters", hu: "Itt szörnyek laknak" } },
  ];
  const find = (id) => LIST.find((e) => e.id === id) || null;

  /* One visit. day: "2027-08-02"; dice: gives numbers from 0 to 1; seen.first: nobody has been here before, seen.last: what happened the last time,
   * seen.calm: somebody who wants no motion */
  function roll(day, dice, seen = {}) {
    const list = LIST.filter((e) => !seen.calm || e.still), one = (list) => list[Math.min(list.length - 1, Math.floor(dice() * list.length))] || null;
    const real = list.filter((e) => e.days && day >= e.days[0] && day <= e.days[e.days.length - 1]), today = real.find((e) => e.days.length === 1);
    if (seen.first) return null; // whoever comes for the first time gets to know the map as it is
    if (today) return today;
    if (real.length && dice() < CHANCE.real) return one(real);
    let n = dice();
    for (const k of ["mythic", "legendary", "rare", "common"]) if ((n -= CHANCE[k]) < 0) return one(list.filter((e) => e.chance === k && e.id !== seen.last));
    return null;
  }
  /* one of the big ones; those that nobody has seen here yet come first */
  function wonder(dice, seen = {}) {
    const list = LIST.filter((e) => e.chance === "mythic" && (!seen.calm || e.still) && e.id !== seen.last), fresh = list.filter((e) => !(seen.all || []).includes(e.id)), from = fresh.length ? fresh : list;
    return from[Math.min(from.length - 1, Math.floor(dice() * from.length))];
  }

  /* the drawings and what they do: js/props.js, js/happenings.js, js/wonders.js, img/events.png */
  let props = null;
  const script = (src) =>
    new Promise((ok, no) => {
      const s = document.createElement("script");
      s.onload = ok;
      s.onerror = () => no(new Error("Could not load " + src));
      s.async = false; // one after the other
      s.src = src;
      document.head.append(s);
    });
  const image = (src) =>
    new Promise((ok, no) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = () => no(new Error("Could not load " + src));
      i.src = src;
    });
  const load = () => (props = props || Promise.all([image("img/events.png"), script("js/props.js"), script("js/happenings.js"), script("js/wonders.js")]).then(([sheet]) => ({ sheet, sprites: window.PROPS, plays: window.HAPPENINGS })).catch((e) => ((props = null), Promise.reject(e))));

  window.EVENTS = { list: LIST, chance: CHANCE, find, roll, wonder, load };
})();
