// Stamps branch-e/ with a new version, so browsers fetch fresh files, and rebuilds its service worker's file list.
//   node scripts/stamp-branch-e.mjs 2026-12-21b
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const v = process.argv[2]; if (!/^\d{4}-\d\d-\d\d[a-z]$/.test(v || "")) { console.error("Give a stamp like 2026-12-21b"); process.exit(1); }
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), E = path.join(root, "branch-e"), idx = path.join(E, "index.html");
fs.writeFileSync(idx, fs.readFileSync(idx, "utf8").replace(/\?v=\d{4}-\d\d-\d\d[a-z]/g, "?v=" + v));
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((f) => f.isDirectory() ? walk(path.join(d, f.name)) : [path.relative(E, path.join(d, f.name))]);
const { CARDS } = await import(path.join(E, "js/cards.js"));
const art = CARDS.filter((c) => c.img).map((c) => `../img/landscapes/${c.img}_1x.png`).filter((f) => fs.existsSync(path.join(E, f)));
const files = ["./", ...walk(E).filter((f) => f !== "sw.js").sort(), "../img/table-wood.jpg", "../img/binder-leather-worn.jpg", ...art];
fs.writeFileSync(path.join(E, "sw.js"), `// Rumor, Branch E: works without signal once it has been opened once. Made by scripts/stamp-branch-e.mjs; don't edit by hand.
// Pages and code: the network first, so updates arrive; the saved copy when there's no signal. Pictures and fonts: the saved copy first.
const VERSION = "rumor-e-${v}";
const FILES = ${JSON.stringify(files, null, 0).replace(/,/g, ",\n")};
self.addEventListener("install", (e) => { e.waitUntil(caches.open(VERSION).then((c) => Promise.all(FILES.map((f) => c.add(new Request(f, { cache: "reload" })).catch(() => {})))).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith("rumor-e-") && k !== VERSION).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url), keep = (res) => { const copy = res.clone(); caches.open(VERSION).then((c) => c.put(req, copy)); return res; };
  if (/\\.(png|jpg|woff2?)$/.test(url.pathname) || url.host.includes("fonts.g")) { e.respondWith(caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req).then((res) => (res.ok || res.type === "opaque" ? keep(res) : res)))); return; }
  if (url.origin !== location.origin) return; // the connection broker for linked play: always live
  e.respondWith(fetch(req, { cache: "no-cache" }).then((res) => (res.ok ? keep(res) : res)).catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || caches.match("index.html"))));
});
`);
console.log(files.length, "files,", v);
