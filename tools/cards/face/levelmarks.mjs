// How a card shows its level (Cam, Dec 17, by voice): "I want it to be at the top of the card." Not top right ("too
// similar to Magic's layout"); "the first thing I'd want to try is symbols underneath the name or in the top left
// corner. And if they're symbols that are in any way similar to stars, like in Yu-Gi-Oh, then I'd want them to be
// thematically somehow tied into the theme of the game here." Levels read as a place's scale (Dec 17).
// Claude's options; a reviewer dropped contour rings (a blur at table size, and map lines read as measurement) and
// diamonds (no tie to the theme, and they could pass for the four-element wildcard mark). Writes _levelmarks.html at the repo root and a sheet to /home/claude/faces/levelmarks.png.
// Run with NODE_PATH=$(npm root -g).
import { createRequire } from "module";
import http from "http"; import fs from "fs"; import path from "path";
import { CARDS } from "../../../branch-d/js/cards-d.js";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../../..");

const L = "#E6E1D3", C = { water: "#7FA7B5", earth: "#A88F6B", fire: "#D0663F", air: "#D5D8CC" };
const G = { water: "M3.5 5 H20.5 L12 20.5 Z", earth: "M3.5 5 H20.5 L12 20.5 Z M3 11.5 H21", fire: "M12 3.5 L20.5 19 H3.5 Z", air: "M12 3.5 L20.5 19 H3.5 Z M3 12.5 H21" };
const st = (c, w) => `fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="miter" stroke-miterlimit="10"`;
const disc = (p) => `<svg class="disc" viewBox="0 0 32 32"><circle cx="16" cy="16" r="15.4" fill="rgba(10,11,10,0.84)"/><circle cx="16" cy="16" r="14.6" fill="none" stroke="${L}" stroke-width="1.1"/>${p === "any" || p.includes("|") ? "" : `<g transform="translate(6.64 7.04) scale(0.78)" ${st(C[p], 2.1)}><path d="${G[p]}"/></g>`}</svg>`;

// --- the marks ---
// a cairn: stones stacked; a taller cairn is a bigger place. Waymarkers on a walk are cairns.
// filled, so they read as stones and not as zeros or rings (review, Dec 17)
const stone = (cx, cy, w, h) => `<ellipse cx="${cx}" cy="${cy}" rx="${w / 2}" ry="${h / 2}" fill="#CFC8B8" stroke="#141414" stroke-width="1.6"/>`;
function cairn(n) { // stacked, widest at the base, in a 46x70 box anchored top-left
  let s = "", y = 64;
  for (let i = 0; i < n; i++) { const w = 34 - i * 5, h = 11 - i * 0.5; y -= h + 1; s += stone(23, y + h / 2, w, h); } // spaced, so 3 and 5 stay countable
  return `<svg class="mark cairn" viewBox="0 ${64 - n * 12 - 4} 46 ${n * 12 + 6}" style="width:58px;height:${(n * 12 + 6) * 58 / 46}px">${s}</svg>`;
}
const stonesRow = (n) => `<svg class="mark mrow" viewBox="0 0 ${n * 22} 16" style="width:${n * 22 * 1.4}px;height:${16 * 1.4}px">${Array.from({ length: n }, (_, i) => stone(11 + i * 22, 8, 17, 11)).join("")}</svg>`;
// contour lines: a map's way of showing height; more rings, more ground
function contours(n) {
  let s = "";
  for (let i = 0; i < n; i++) { const r = 20 - i * 4; s += `<ellipse cx="22" cy="22" rx="${r}" ry="${r * 0.82}" fill="none" stroke="${L}" stroke-width="2"/>`; }
  return `<svg class="mark ring" viewBox="0 0 44 44"><circle cx="22" cy="22" r="21.5" fill="rgba(10,11,10,.7)"/>${s}</svg>`;
}
// small diamonds under the name, the shape the four element marks make when laid in one square
const diamonds = (n) => `<svg class="mark mrow" viewBox="0 0 ${n * 20} 16" style="width:${n * 20 * 1.4}px;height:${16 * 1.4}px">${Array.from({ length: n }, (_, i) => `<path d="M${10 + i * 20} 2 L${17 + i * 20} 8 L${10 + i * 20} 14 L${3 + i * 20} 8 Z" ${st(L, 1.8)} fill="rgba(10,11,10,.5)"/>`).join("")}</svg>`;
const numeral = (n) => `<div class="lvnum">${n}</div>`;

const OPTIONS = [
  { k: "now", t: "Now: a number, top left", d: "For comparison: the numeral in a disc the table uses today.", at: "tl", f: numeral },
  { k: "A", t: "A · Cairn, top left", d: "Stones stacked, like the cairns that mark a place on a walk. One stone for a pond, five for an ocean: a bigger place, a taller cairn.", at: "tl", f: cairn },
  { k: "B", t: "B · Stones under the name", d: "The same stones in a row under the name, counted like Yu-Gi-Oh's stars.", at: "under", f: stonesRow },
];
const RCOL = { C: "#85837D", B: "#86A08C", A: "#A88FB0", S: "#C99C62" };
const face = (name, o) => {
  const c = CARDS.find((x) => x.n === name);
  const mark = `<div class="lvm ${o.at}">${o.f(c.lv)}</div>`;
  return `<div class="face" style="--rc:${RCOL[c.r]}"><div class="art"><img src="img/landscapes/${c.img}_1x.png"></div><div class="nm ${o.at === "under" ? "hasrow" : ""}">${c.n}</div>${mark}<div class="pips">${c.p.map(disc).join("")}</div><div class="ring"></div></div>`;
};
const css = fs.readFileSync(path.join(root, "branch-d/css/d.css"), "utf8");
const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}
html, body { display: block; height: auto; overflow: visible; background: #151918; }
.sheet { padding: 28px 32px; width: 1480px; }
h1 { font: 400 30px Cinzel, serif; margin: 0 0 4px; color: #e8e3d6; } .lead { color: #9aa49d; margin: 0 0 18px; font: 15px "IBM Plex Sans", sans-serif; }
.row { display: grid; grid-template-columns: 260px 192px 192px 192px 300px; gap: 26px; align-items: center; padding: 18px 0; border-top: 1px solid rgba(255,240,210,.1); }
.row h2 { font: 400 21px Cinzel, serif; color: #e8e3d6; margin: 0 0 6px; } .row p { color: #9aa49d; margin: 0; font: 14px/1.45 "IBM Plex Sans", sans-serif; }
.c6 .face { zoom: .6; } .c3 { display: flex; gap: 6px; } .c3 .face { zoom: .28; }
.cap { color: #9aa49d; font: 12px "IBM Plex Sans", sans-serif; text-align: center; margin-top: 4px; }
.face .lvm { position: absolute; z-index: 4; }
.face .lvm.tl { top: 12px; left: 12px; }
.face .lvm.under { top: 52px; left: 0; right: 0; display: flex; justify-content: center; }
.face .nm.hasrow { height: 48px; padding: 0 16px; }
.mark { display: block; }  .mark.ring { width: 56px; height: 56px; } .mark.cairn { width: 46px; }
.lvnum { width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; background: rgba(10,11,10,.84); box-shadow: inset 0 0 0 1.5px ${L}; font: 400 24px/1 Cinzel, serif; color: #EDE3CC; }
</style></head><body><div class="sheet"><h1>Where the level goes, and what it looks like</h1>
<p class="lead">Each option on Glacier (level 1), Deep Lake (level 3) and Ocean (level 5), then at table size. Claude's options, Dec 17.</p>
${OPTIONS.map((o) => `<div class="row"><div><h2>${o.t}</h2><p>${o.d}</p></div>
<div class="c6">${face("Glacier", o)}</div><div class="c6">${face("Deep Lake", o)}</div><div class="c6">${face("Ocean", o)}</div>
<div><div class="c3">${face("Glacier", o)}${face("Deep Lake", o)}${face("Ocean", o)}</div><div class="cap">table size</div></div></div>`).join("")}
</div></body></html>`;
fs.writeFileSync(path.join(root, "_levelmarks.html"), html);
const types = { ".html": "text/html", ".png": "image/png", ".woff": "font/woff", ".css": "text/css" };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split("?")[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { "content-type": types[path.extname(p)] || "application/octet-stream" }); r.end(d); } }); }).listen(8767);
const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1540, height: 900 }, deviceScaleFactor: 2 });
await pg.route(/fonts\.(googleapis|gstatic)/, (r) => r.abort());
await pg.goto("http://localhost:8767/_levelmarks.html"); await pg.waitForTimeout(800);
fs.mkdirSync("/home/claude/faces", { recursive: true });
await (await pg.$(".sheet")).screenshot({ path: "/home/claude/faces/levelmarks.png" });
await b.close(); srv.close();
