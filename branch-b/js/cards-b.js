// Branch B card faces in the framework set's look (Dec 1 check-in; the Framework Set page, tools/cards/pixel/page.py):
// pixel art, a 2 mm corner (10 px on the 320x448 face), one matte rarity border with a thin black line inside, sharp
// mitred pip symbols. The front is the landscape with its pips (vanilla, Nov 18); the back is the force, with its own
// pips and its text. Art is placeholder, from tools/cards/pixel/table_art.py, in img/pixel/table/.
import { CARDS } from "./rules-b.js";

const GLYPH = {
  water: ["M3.5 5 H20.5 L12 20.5 Z", "#7FA7B5"],
  earth: ["M3.5 5 H20.5 L12 20.5 Z M3 11.5 H21", "#A88F6B"],
  fire: ["M12 3.5 L20.5 19 H3.5 Z", "#D0663F"],
  air: ["M12 3.5 L20.5 19 H3.5 Z M3 12.5 H21", "#D5D8CC"],
  any: ["M4.5 4.5 H19.5 V19.5 H4.5 Z", "#FFFFFF"],
};
const ORDER = ["water", "earth", "fire", "air", "any"]; // pip order is always water, earth, fire, air
// Rarity borders (Cam, Nov 28): matte grey, green, purple, and gold with a hint of red.
const RCOL = { C: "#85837D", B: "#86A08C", A: "#A88FB0", S: "#C99C62" };
const RWORD = { C: "common", B: "uncommon", A: "rare", S: "pinnacle" };
// Pool cards carry their real rarity; the 24 test cards a placeholder by front pips (rules-b.js).
export const rarityOf = (c) => c.r || ["C", "C", "B", "A", "S"][Math.min(4, c.p.length)];

export const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
export function pipSvg(kind, size = 30) {
  const [d, col] = GLYPH[kind], sc = 0.78, t = `translate(${(16 - 12 * sc).toFixed(2)} ${(16.4 - 12 * sc).toFixed(2)}) scale(${sc})`;
  const own = kind === "any" ? ' fill="#000"' : "";
  return `<svg class="cf-pip" width="${size}" height="${size}" viewBox="0 0 32 32" role="img" aria-label="${kind} pip"><circle cx="16" cy="16" r="15" fill="#101211"/><circle cx="16" cy="16" r="14.3" fill="none" stroke="#C2C5B8" stroke-width="1.2"/><g transform="${t}" fill="none" stroke="${col}" stroke-width="${kind === "any" ? 1.1 : 1.9}" stroke-linejoin="miter" stroke-linecap="butt"><path d="${d}"${own}/></g></svg>`;
}
const sorted = (ps) => [...ps].sort((a, b) => ORDER.indexOf(a.split("|")[0]) - ORDER.indexOf(b.split("|")[0]));
// an either-or pip from the pool ("earth|fire"): the two symbols side by side, as on the Framework Set
const onePip = (p, size) => (p.includes("|") ? `<span class="cf-eo" role="img" aria-label="${p.replace("|", " or ")} pip">${p.split("|").map((q) => pipSvg(q, Math.round(size * 0.86))).join("<i>/</i>")}</span>` : pipSvg(p, size));
const pipRow = (ps, cls, size) => `<div class="${cls}">${ps.length ? sorted(ps).map((p) => onePip(p, size)).join("") : `<span class="cf-nopips">no pips</span>`}</div>`;
// pool cards use the Framework Set's art (img/pixel/NNN-*.png); test cards their own (img/pixel/table/NN-*.png)
const art = (c, side, cls) => `<img class="${cls}" src="img/pixel/${c.pool ? String(c.no).padStart(3, "0") : "table/" + String(c.no).padStart(2, "0")}-${side}.png" alt="" draggable="false">`;
function frame(c, inner) {
  const r = rarityOf(c), col = RCOL[r];
  return `<div class="cf" style="--rc:${col}"><div class="cf-ring"></div><div class="cf-plate"></div>${inner}<div class="cf-rule"></div><div class="cf-no">${c.no}/${c.pool ? 100 : 24}</div><span class="cf-rar" role="img" aria-label="Rarity: ${RWORD[r]}"><i></i><b>${r}</b></span></div>`;
}

export function frontHtml(c) {
  const text = c.ft ? `<div class="cf-ftxt">${esc(c.ft)}</div>` : "";
  return frame(c, `<div class="cf-nm">${esc(c.n)}</div>${art(c, "front", "cf-art")}${text}${pipRow(c.p, "cf-pips", 30)}`);
}
export function backHtml(c) {
  const fb = (c.fb ? `<span class="cf-fb">flips back</span>` : "") + (c.unread ? `<span class="cf-fb">not on the table yet</span>` : "");
  const t = c.t ? c.t.replace(" Next turn, flip this back.", "") || c.t : "";
  const text = t ? `<div class="cf-btxt">${fb}${esc(t)}</div>` : c.pool ? `<div class="cf-btxt quiet">No force yet.</div>` : `<div class="cf-btxt quiet">Its pips count as any element.</div>`;
  return frame(c, `<div class="cf-nm">${esc(c.b)}</div>${art(c, "back", "cf-art cf-art-b")}${pipRow(c.bp, "cf-pips cf-pips-b", 26)}${text}`);
}
// a face as a scaled token: size in px of the card's width
export function token(ci, back, w, extra = "") {
  const c = CARDS[ci], s = w / 320;
  return `<div class="tok${back ? " back" : ""} ${extra}" style="--s:${s.toFixed(4)}"><div class="face">${back ? backHtml(c) : frontHtml(c)}</div></div>`;
}
