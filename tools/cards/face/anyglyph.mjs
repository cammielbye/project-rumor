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
// Round 3 (Dec 16): Cam: "hate the first two, they're just a star of david. the J option is nice. what color options could
// we do for it? and let's make sure the tips of the triangles don't extend beyond the top and bottom of the opposite
// triangle." Round 4: J in colours. Each tip is pulled in so its mitred point meets the outer edge of the other
// triangle's base, never past it.
const JU = "M16 8.73 L24.3 24.4 H7.7 Z", JD = "M7.7 7.6 H24.3 L16 23.27 Z", JB = "M7.2 16 H24.8", JBL = "M7.2 16 H16", JBR = "M16 16 H24.8";
const jw = 1.8;
const J = (u, d, bl, br = bl) => `<path d="${JU}" ${st(u, jw)}/><path d="${JD}" ${st(d, jw)}/><path d="${JBL}" ${st(bl, jw)}/><path d="${JBR}" ${st(br, jw)}/>`;
// Round 4 (Dec 16): Cam: "can't be gold cause earth is basically gold. the mixed colors are close but can't reconcile the
// blue and red balance with the white and brown/gold balance". Round 5: the four colours given equal weight. In the
// alchemical marks the up triangle is fire's and air's, the down triangle water's and earth's, so each triangle is split
// between its two elements. Clip paths keep the mitred corners whole where a colour changes.
const EV = { water: "#8AA3AC", earth: "#A88F6B", fire: "#B07560", air: "#C4C7BC" }; // evened: red and blue toned down, air dimmed
const clip = (id, x, y, w, h) => `<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}"/></clipPath>`;
const part = (d, c, id) => `<path d="${d}" ${st(c, jw)}${id ? ` clip-path="url(#${id})"` : ""}/>`;
// pairs: left half / right half of each triangle
const pairs = (P, tag) => `<defs>${clip(tag + "l", 0, 0, 16, 32)}${clip(tag + "r", 16, 0, 16, 32)}</defs>` +
  part(JU, P.fire, tag + "l") + part(JU, P.air, tag + "r") + part(JD, P.water, tag + "l") + part(JD, P.earth, tag + "r") + part(JB, L);
// sky and ground (K3, K4; dropped by the reviewer: the long sides make it read as fire and water): fire's rising sides and earth's ground line; water's falling sides and air's sky line
const skyGround = (P, tag) => `<defs>${clip(tag + "t", 0, 0, 32, 9.6)}${clip(tag + "m", 0, 9.6, 32, 12.8)}${clip(tag + "b", 0, 22.4, 32, 10)}</defs>` +
  part(JU, P.fire, tag + "t") + part(JU, P.fire, tag + "m") + part(JU, P.earth, tag + "b") +
  part(JD, P.air, tag + "t") + part(JD, P.water, tag + "m") + part(JD, P.water, tag + "b") + part(JB, L);
// Round 6 (Dec 16): Cam: "what's the middle white bar look like if the top half of it is brown and the bottom half white?"
// Then: "or two bars in the middle, the top brown and the bottom white, spaced evenly apart" (K8 to K10).
// Reviewer dropped K6 (white over brown: light beside earth, brown beside air), K7 and K10 (fire turns loud orange).
// The bar split along its length: two thin strokes, one above the other, together the bar's width.
const bar2 = (top, bottom, w = 2.0) => `<path d="M7.2 ${16 - w / 4} H24.8" ${st(top, w / 2)}/><path d="M7.2 ${16 + w / 4} H24.8" ${st(bottom, w / 2)}/>`;
const pairsNoBar = (P, tag) => `<defs>${clip(tag + "l", 0, 0, 16, 32)}${clip(tag + "r", 16, 0, 16, 32)}</defs>` +
  part(JU, P.fire, tag + "l") + part(JU, P.air, tag + "r") + part(JD, P.water, tag + "l") + part(JD, P.earth, tag + "r");
const OPTIONS = [
  { k: "K2", t: "K2 · Pairs, evened", d: "Last round's pick, with the light bar.", svg: pairs(EV, "k2") },
  { k: "K5", t: "K5 · Bar brown over white", d: "K2 with the bar split along its length: earth's brown on top, air's light colour underneath.", svg: pairsNoBar(EV, "k5") + bar2(EV.earth, EV.air) },
  { k: "K8", t: "K8 · Two bars, evenly spaced", d: "Two separate bars, brown above white, placed so the four lines across the mark (top edge, brown bar, white bar, bottom edge) are evenly spaced.", svg: pairsNoBar(EV, "k8") + `<path d="M7.2 13.2 H24.8" ${st(EV.earth, jw)}/><path d="M7.2 18.8 H24.8" ${st(EV.air, jw)}/>` },
  { k: "K9", t: "K9 · Two bars, close", d: "The same two bars nearer the middle, a bar's width apart.", svg: pairsNoBar(EV, "k9") + `<path d="M7.2 14.2 H24.8" ${st(EV.earth, jw)}/><path d="M7.2 17.8 H24.8" ${st(EV.air, jw)}/>` },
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
</style></head><body><div class="sheet"><h1>The wildcard pip: the bar in two colours</h1>
<p class="lead">Each option large, then on Wilderness (any) and Sky Isle (air, any) at card size, then at table size beside water, fire and air pips (Glacier, Lava Field, Summit). Claude's options, Dec 16, round 6: the bar in two colours, or two bars.</p>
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
