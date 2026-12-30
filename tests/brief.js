/* Says what went wrong in as few words as possible. */
const path = require("path");
const plain = (s) => (s || "").replace(/\x1b\[[0-9;]*m/g, "");

module.exports = class {
  onBegin() {
    this.start = Date.now();
    this.count = { passed: 0, failed: 0, skipped: 0 };
    this.wrong = [];
  }
  onTestEnd(test, result) {
    if (result.status === "skipped") return void this.count.skipped++;
    if (result.status === "passed") return void this.count.passed++;
    if (result.retry < test.retries) return; // it gets another chance
    this.count.failed++;
    this.wrong.push([test, result]);
  }
  onEnd() {
    for (const [test, { errors }] of this.wrong) {
      console.log(`\n✗ ${path.basename(test.location.file)}: ${test.title}`);
      for (const e of errors.slice(0, 3)) {
        const lines = plain(e.message).split("\n").filter((l) => l.trim() && !/^\s*at |UtilityScript/.test(l));
        console.log(lines.slice(0, 14).map((l) => "    " + l.slice(0, 170)).join("\n") + (e.location ? `\n    line ${e.location.line}` : ""));
      }
    }
    const { passed, failed } = this.count;
    console.log(`${failed ? "\n" : ""}${passed} passed${failed ? `, ${failed} failed` : ""}, ${Math.round((Date.now() - this.start) / 1000)} s`);
  }
  printsToStdio() {
    return true;
  }
};
