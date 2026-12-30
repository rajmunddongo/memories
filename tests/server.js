/* The smallest web server that can show the site: node tests/server.js [port] */
const http = require("http"), fs = require("fs"), path = require("path");

const ROOT = path.join(__dirname, "..");
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };

http
  .createServer((q, r) => {
    const file = path.join(ROOT, decodeURIComponent(new URL(q.url, "http://x").pathname).replace(/\/$/, "/index.html"));
    fs.readFile(file, (e, data) => {
      if (e || !file.startsWith(ROOT)) return r.writeHead(404).end("Not here");
      r.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream" }).end(data);
    });
  })
  .listen(+process.argv[2] || 4173, () => console.log("http://localhost:" + (process.argv[2] || 4173)));
