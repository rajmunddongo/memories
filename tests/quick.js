/* npm run quick: only the tests that belong to what has changed since the last commit. GitHub runs all of them after a push. */
const { execSync, spawnSync } = require("child_process");
const git = (what) => execSync("git " + what, { encoding: "utf8" }).split("\n").filter(Boolean);

const RULES = [
  [/^js\/places|^photos\/|^img\/(postcards|stamps)\//, "data", "postcards", "map"],
  [/^js\/(hungary|magyar)|^img\/hungary\//, "data", "hungary"],
  [/^js\/(budapest|pesti)|^img\/budapest\//, "data", "budapest"],
  [/^js\/backpack|^img\/home\//, "data", "backpack"],
  [/^js\/seasons|^img\/(fall|lane)/, "data", "seasons"],
  [/^js\/(events|happenings|wonders|props)|^img\/events/, "data", "events"],
  [/^js\/(world|sprites)|^img\/[^/]+$/, "data"],
  [/^js\/map/, "map", "hungary", "budapest"],
  [/^(js\/app|css\/|index)/, "screens", "postcards", "passport", "hungary", "budapest"],
  [/^tests\/(site|content)/, "map", "postcards"],
];
const changed = [...git("diff --name-only HEAD"), ...git("ls-files --others --exclude-standard")];
const specs = new Set(changed.flatMap((f) => RULES.filter(([r]) => r.test(f)).flatMap(([, ...s]) => s)));
for (const f of changed) if (/^tests\/(?!look)\w+\.spec\.js$/.test(f)) specs.add(f.slice(6, -8));
if (!specs.size) return console.log("Nothing has changed that a test looks at.");
console.log("Testing " + [...specs].join(", "));
const run = spawnSync("npx", ["playwright", "test", ...[...specs].map((s) => `tests/${s}.spec.js`), ...process.argv.slice(2)], { stdio: "inherit", env: { ...process.env, QUICK: "1" }, shell: process.platform === "win32" });
process.exitCode = run.status;
