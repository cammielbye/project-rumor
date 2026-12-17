// Card faces for the Branch D sandbox table (from Branch C's). Branch D adds the level, a numeral in a crisp disc at the
// top left (Claude's placement, for Cam to change).
// Card faces for the Branch C sandbox table, after the card art canvas (Dec 10): the locked landscape fills the card
// (full art, fading to dark at the foot), the name in Cinzel at the top, the affinity discs on the foot of the art
// (Cam's pick), one matte rarity border with a thin black line inside, a 2 mm corner (10 px on 320). Only the art is
// pixelated; the discs and lettering stay crisp. No rules text yet: Branch C's cards aren't designed.
import { card, sortPips } from "./state-d.js";

const GLYPH = {
  water: ["M3.5 5 H20.5 L12 20.5 Z", "#7FA7B5"],
  earth: ["M3.5 5 H20.5 L12 20.5 Z M3 11.5 H21", "#A88F6B"],
  fire: ["M12 3.5 L20.5 19 H3.5 Z", "#D0663F"],
  air: ["M12 3.5 L20.5 19 H3.5 Z M3 12.5 H21", "#D5D8CC"],
};
export const RCOL = { C: "#85837D", B: "#86A08C", A: "#A88FB0", S: "#C99C62" };
export const RWORD = { C: "common", B: "uncommon", A: "rare", S: "pinnacle" };
const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));

const glyph = (el, sc, dx = 0) => {
  const [d, c] = GLYPH[el];
  return `<g transform="translate(${(16 - 12 * sc + dx).toFixed(2)} ${(16.4 - 12 * sc).toFixed(2)}) scale(${sc})" fill="none" stroke="${c}" stroke-width="2.1" stroke-linejoin="miter" stroke-miterlimit="10" stroke-linecap="butt"><path d="${d}"/></g>`;
};
// The wildcard ("any") pip, Cam's pick on Dec 16 ("I think I like two bars close the best"): fire's up triangle and
// water's down triangle drawn in one square, each split between its two elements (the up one fire and air, the down one
// water and earth, in evened colours so none is louder), each tip stopping at the other triangle's base, with two close
// bars, earth's brown above air's light. Replaces the black square. Made in tools/cards/face/anyglyph.mjs (option K9).
const ANY = (() => {
  const EV = { water: "#8AA3AC", earth: "#A88F6B", fire: "#B07560", air: "#C4C7BC" };
  const s = (c) => `fill="none" stroke="${c}" stroke-width="1.8" stroke-linejoin="miter" stroke-miterlimit="10" stroke-linecap="butt"`;
  const U = "M16 8.73 L24.3 24.4 H7.7 Z", D = "M7.7 7.6 H24.3 L16 23.27 Z";
  return `<defs><clipPath id="anyL"><rect x="0" y="0" width="16" height="32"/></clipPath><clipPath id="anyR"><rect x="16" y="0" width="16" height="32"/></clipPath></defs>` +
    `<path d="${U}" ${s(EV.fire)} clip-path="url(#anyL)"/><path d="${U}" ${s(EV.air)} clip-path="url(#anyR)"/>` +
    `<path d="${D}" ${s(EV.water)} clip-path="url(#anyL)"/><path d="${D}" ${s(EV.earth)} clip-path="url(#anyR)"/>` +
    `<path d="M7.2 14.2 H24.8" ${s(EV.earth)}/><path d="M7.2 17.8 H24.8" ${s(EV.air)}/>`;
})();
// One disc per pip. "water|earth" counts as either: both symbols, side by side. "any" is ANY above.
function disc(p) {
  let inner;
  if (p === "any") inner = ANY;
  else if (p.includes("|")) { const [a, b] = p.split("|"); inner = glyph(a, 0.5, -5.2) + glyph(b, 0.5, 5.2); }
  else inner = glyph(p, 0.78);
  return `<svg class="disc" viewBox="0 0 32 32" role="img" aria-label="${esc(p.replace("|", " or "))}"><circle cx="16" cy="16" r="15.4" fill="rgba(10,11,10,0.84)"/><circle cx="16" cy="16" r="14.6" fill="none" stroke="#E6E1D3" stroke-width="1.1"/>${inner}</svg>`;
}

export const artSrc = (c) => `../img/landscapes/${c.img}_1x.png`;
export function face(no) {
  const c = card(no);
  return `<div class="face" style="--rc:${RCOL[c.r]}"><div class="art"><img src="${artSrc(c)}" alt="" draggable="false"></div><div class="nm">${esc(c.n)}</div><div class="lv" aria-label="level ${c.lv}">${c.lv}</div><div class="pips">${sortPips(c.p).map(disc).join("")}</div><div class="ring"></div></div>`;
}
export const back = () => `<div class="face back"><img src="img/back.png" alt="" draggable="false"></div>`;
export const levelWord = (no) => `level ${card(no).lv}`;
export const pipWords = (no) => { const p = sortPips(card(no).p); return p.length ? p.map((x) => x.replace("|", " or ")).join(", ") : "no pips"; };
