const fs = require("fs");

// any Chrome that is already there will do; otherwise: npx playwright install chromium
const chrome = [process.env.CHROME, "/opt/google/chrome/chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"].find((f) => f && fs.existsSync(f));
const PORT = 4173;

module.exports = {
  testDir: "tests",
  fullyParallel: true,
  workers: process.env.WORKERS ? +process.env.WORKERS : "100%",
  timeout: 20000,
  expect: { timeout: 3000 },
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [["github"], ["list"]] : [["./tests/brief.js"]],
  use: { baseURL: `http://localhost:${PORT}`, launchOptions: { executablePath: chrome }, screenshot: "only-on-failure", trace: "off" },
  webServer: { command: `node tests/server.js ${PORT}`, port: PORT, reuseExistingServer: !process.env.CI },
};
