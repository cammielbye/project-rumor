// The wildcard ("any") pip: options for a mark made of the four element marks merged (Cam, Dec 16: "let's see what the
// four marks merged together might look like, show a few options"). Writes _anyglyph.html at the repo root (served so
// ../img paths work) and screenshots it to /home/claude/faces/anyglyph.png. Run with NODE_PATH=$(npm root -g).
import { createRequire } from "module";
import http from "http"; import fs from "fs"; import path from "path";
import { CARDS } from "../../../branch-d/js/cards-d.js";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../../..");

const L = "#E6E1D3", C = { water: "#7FA7B5", earth: "#A88F6B", fire: "#D0663F", air: "#D5D8CC" };
const st = (c, w = 2.1) => `fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="miter" stroke-miterlimit="10" stroke-linecap="butt"`;
// small element glyphs (from face-d.js), placed at (x, y) with scale k
const G = { water: "M3.5 5 H20.5 L12 20.5 Z", earth: "M3.5 5 H20.5 L12 20.5 Z M3 11.5 H21", fire: "M12 3.5 L20.5 19 H3.5 Z", air: "M12 3.5 L20.5 19 H3.5 Z M3 12.5 H21" };
const small = (el, x, y, k) => `<g transform="translate(${x - 12 * k} ${y - 12 * k}) scale(${k})" ${st(C[el], 2.4)}><path d="${G[el]}"/></g>`;
const up = "M16 6.7 L24.2 20.9 H7.8 Z", down = "M7.8 11.5 H24.2 L16 25.7 Z";
// Round 1 (star, star in colours, diamond, hourglass, four small) and round 2 (diamond, diamond with two bars, stacked)
// didn't land; Cam (Dec 16): "none of those look good to me, show me some versions with the symbols more overlaid on top
// of one another symmetrically." Round 3: the four marks overlaid on one centre.
const lit = (el, c, k = 0.78, dy = 0) => `<g transform="translate(${16 - 12 * k} ${16.4 - 12 * k + dy}) scale(${k})" ${st(c)}><path d="${G[el]}"/></g>`;
// the up and down triangles centred on one point (the centre of the disc), side 16.4
const U = "M16 6.9 L24.2 21.1 H7.8 Z", Dn = "M7.8 11.7 H24.2 L16 25.9 Z";
const OPTIONS = [
  { k: "now", t: "Now: the black square", d: "For comparison.", svg: `<path d="M10 10 H22 V22 H10 Z" fill="#000" stroke="${L}" stroke-width="1.2" stroke-linejoin="miter"/>` },
  { k: "H", t: "H · Centred, both bars", d: "The two triangles centred on one point; air's bar across the upper triangle, earth's across the lower, each where its mark puts it.", svg: `<path d="${U} ${Dn} M9.3 14.2 H22.7 M9.3 18.6 H22.7" ${st(L, 1.6)}/>` },
  { k: "I", t: "I · Centred, both bars, in colour", d: "As H, each part in its element's colour: fire's and air's triangle, water's and earth's, air's bar, earth's bar.", svg: `<path d="${U}" ${st(C.fire, 1.6)}/><path d="${Dn}" ${st(C.water, 1.6)}/><path d="M10 14.6 H22" ${st(C.air, 1.6)}/><path d="M10 18.2 H22" ${st(C.earth, 1.6)}/>` },
  { k: "J", t: "J · One box", d: "Both triangles drawn in the same square, so their sides cross in the middle; one bar through the centre. One light colour.", svg: `<path d="M16 7.6 L24.3 24.4 H7.7 Z M7.7 7.6 H24.3 L16 24.4 Z M7.2 16 H24.8" ${st(L, 1.8)}/>` },
];
const RCOL = { C: "#85837D", B: "#86A08C", A: "#A88FB0", S: "#C99C62" };
const disc = (p, any) => {
  const ring = `<circle cx="16" cy="16" r="15.4" fill="rgba(10,11,10,0.84)"/><circle cx="16" cy="16" r="14.6" fill="none" stroke="${L}" stroke-width="1.1"/>`;
  const inner = p === "any" ? any : `<g transform="translate(${16 - 12 * 0.78} ${16.4 - 12 * 0.78}) scale(0.78)" ${st(C[p])}><path d="${G[p]}"/></g>`;
  return `<svg class="disc" viewBox="0 0 32 32">${ring}${inner}</svg>`;
};
const face = (name, any) => {
  const c = CARDS.find((x) => x.n === name);
  return `<div class="face" style="--rc:${RCOL[c.r]}"><div class="art"><img src="img/landscapes/${c.img}_1x.png"></div><div class="nm">${c.n}</div><div class="lv">${c.lv}</div><div class="pips">${c.p.map((p) => disc(p, any)).join("")}</div><div class="ring"></div></div>`;
};
const css = fs.readFileSync(path.join(root, "branch-d/css/d.css"), "utf8");
const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}
html, body { display: block; height: auto; overflow: visible; background: #151918; }
.sheet { padding: 28px 32px; width: 1480px; }
h1 { font: 400 30px Cinzel, serif; margin: 0 0 4px; color: #e8e3d6; } .lead { color: #9aa49d; margin: 0 0 18px; font: 15px "IBM Plex Sans", sans-serif; }
.row { display: grid; grid-template-columns: 280px 160px 192px 192px 330px; gap: 26px; align-items: center; padding: 18px 0; border-top: 1px solid rgba(255,240,210,.1); }
.row h2 { font: 400 22px Cinzel, serif; color: #e8e3d6; margin: 0 0 6px; } .row p { color: #9aa49d; margin: 0; font: 14px/1.45 "IBM Plex Sans", sans-serif; }
.big { width: 150px; height: 150px; } .big .disc { width: 150px; height: 150px; }
.c6 .face { zoom: .6; } .c3 { display: flex; gap: 6px; } .c3 .face { zoom: .3; }
.cap { color: #9aa49d; font: 12px "IBM Plex Sans", sans-serif; text-align: center; margin-top: 4px; }
</style></head><body><div class="sheet"><h1>The wildcard pip: the four marks overlaid</h1>
<p class="lead">Each option large, then on Wilderness (any) and Sky Isle (air, any) at card size, then at table size beside water, fire and air pips (Glacier, Lava Field, Summit). Claude's options, Dec 16, round 3: the marks overlaid.</p>
${OPTIONS.map((o) => `<div class="row"><div><h2>${o.t}</h2><p>${o.d}</p></div><div class="big">${disc("any", o.svg)}</div>
<div class="c6">${face("Wilderness", o.svg)}</div><div class="c6">${face("Sky Isle", o.svg)}</div>
<div><div class="c3">${face("Wilderness", o.svg)}${face("Glacier", o.svg)}${face("Lava Field", o.svg)}${face("Summit", o.svg)}</div><div class="cap">table size</div></div></div>`).join("")}
</div></body></html>`;
fs.writeFileSync(path.join(root, "_anyglyph.html"), html);
const types = { ".html": "text/html", ".png": "image/png", ".woff": "font/woff", ".css": "text/css" };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split("?")[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { "content-type": types[path.extname(p)] || "application/octet-stream" }); r.end(d); } }); }).listen(8766);
const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1540, height: 900 }, deviceScaleFactor: 2 });
await pg.route(/fonts\.(googleapis|gstatic)/, (r) => r.abort());
await pg.goto("http://localhost:8766/_anyglyph.html"); await pg.waitForTimeout(800);
fs.mkdirSync("/home/claude/faces", { recursive: true });
await (await pg.$(".sheet")).screenshot({ path: "/home/claude/faces/anyglyph.png" });
await b.close(); srv.close();
