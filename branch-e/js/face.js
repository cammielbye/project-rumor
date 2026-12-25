// Card faces for Branch E. The Dec 10 face Cam picked (full art fading to dark, Cinzel name, element discs on the art's
// foot, one matte rarity border), with two things his notes asked for that no table had yet:
//   - rules text, and a rumor in its place on cards without rules ("rumors in place of flavor text"), set so the two
//     never look alike: rules upright and bright on a faint plate, rumors smaller, dim and italic;
//   - the level as stones in a row under the name (Dec 17: "symbols underneath the name"), counted like Yu-Gi-Oh's
//     stars. Level 0 shows no stones at all.
// "mini" is the same card at table and book size: bigger pips and stones, no text.
import { card, RWORD } from "./cards.js";
import { sortPips } from "./rules.js";
export const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
export const RCOL = { C: "#85837D", B: "#86A08C", A: "#A88FB0", S: "#C99C62", M: "#0B0B0B" };
const GLYPH = {
  water: ["M3.5 5 H20.5 L12 20.5 Z", "#7FA7B5"], earth: ["M3.5 5 H20.5 L12 20.5 Z M3 11.5 H21", "#A88F6B"],
  fire: ["M12 3.5 L20.5 19 H3.5 Z", "#D0663F"], air: ["M12 3.5 L20.5 19 H3.5 Z M3 12.5 H21", "#D5D8CC"],
};
const glyph = (el, sc, dx = 0) => `<g transform="translate(${(16 - 12 * sc + dx).toFixed(2)} ${(16.4 - 12 * sc).toFixed(2)}) scale(${sc})" fill="none" stroke="${GLYPH[el][1]}" stroke-width="2.1" stroke-linejoin="miter" stroke-miterlimit="10"><path d="${GLYPH[el][0]}"/></g>`;
const ANY = (() => { // Cam's wildcard, Dec 16: option K2
  const EV = { water: "#8AA3AC", earth: "#A88F6B", fire: "#B07560", air: "#C4C7BC" }, s = (c) => `fill="none" stroke="${c}" stroke-width="1.8" stroke-linejoin="miter" stroke-miterlimit="10"`;
  const U = "M16 8.73 L24.3 24.4 H7.7 Z", D = "M7.7 7.6 H24.3 L16 23.27 Z";
  return `<path d="${U}" ${s(EV.fire)} clip-path="url(#anyL)"/><path d="${U}" ${s(EV.air)} clip-path="url(#anyR)"/><path d="${D}" ${s(EV.water)} clip-path="url(#anyL)"/><path d="${D}" ${s(EV.earth)} clip-path="url(#anyR)"/><path d="M7.2 16 H24.8" ${s("#E6E1D3")}/>`;
})();
export const DEFS = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><clipPath id="anyL"><rect width="16" height="32"/></clipPath><clipPath id="anyR"><rect x="16" width="16" height="32"/></clipPath></defs></svg>';
export function disc(p) {
  const inner = p === "any" ? ANY : p.includes("|") ? glyph(p.split("|")[0], 0.5, -5.2) + glyph(p.split("|")[1], 0.5, 5.2) : glyph(p, 0.78);
  return `<svg class="disc" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15.4" fill="rgba(10,11,10,0.86)"/><circle cx="16" cy="16" r="14.6" fill="none" stroke="#E6E1D3" stroke-width="1.1"/>${inner}</svg>`;
}
// Level stones. `spent` draws that many as hollow, for the levels a player has left this turn.
export const stones = (n, spent = 0) => { const m = n; return m <= 0 ? "" : `<svg class="stones" viewBox="0 0 ${m * 22} 16" style="--n:${m}" aria-hidden="true">${Array.from({ length: m }, (_, i) => `<ellipse cx="${11 + i * 22}" cy="8" rx="8.4" ry="5.6" ${i >= n - spent ? 'fill="rgba(10,11,10,.55)" stroke="#8d8778" stroke-width="1.4"' : 'fill="#CFC8B8" stroke="#141414" stroke-width="1.4"'}/>`).join("")}</svg>`; };
export const artSrc = (c, secret) => (c.kind === "meta" ? `img/${c.img}.png` : secret ? "img/039-hidden-valley-b.png" : `../img/landscapes/${c.img}_1x.png`);
let secrets = new Set(); export const setSecrets = (nos) => { secrets = new Set(nos); };
export function face(no, mini = false) {
  const c = card(no), tx = mini ? "" : c.t ? `<div class="tx rule"><span>${esc(c.t)}</span></div>` : c.q ? `<div class="tx rumor"><span>${esc(c.q)}</span></div>` : "";
  const long = c.n.length > 12 ? " long" : "";
  return `<div class="face${mini ? " mini" : ""}${c.kind === "meta" ? " meta" : ""}" style="--rc:${RCOL[c.r]}"><div class="art"><img src="${artSrc(c, secrets.has(no))}" alt="" draggable="false" decoding="sync"></div><div class="nm${long}"><span>${esc(c.n)}</span></div>${stones(c.lv)}<div class="pips n${c.p.length}">${sortPips(c.p).map(disc).join("")}</div>${tx}${mini && c.t && c.kind === "place" ? '<div class="has"></div>' : ""}<div class="ring"></div></div>`;
}
export const back = () => '<div class="face back"><img src="img/back.png" alt="" draggable="false" decoding="sync"></div>';
export const pipWords = (no) => { const p = sortPips(card(no).p); if (card(no).kind === "meta") return "meta"; return p.length ? p.map((x) => x.replace("|", " or ")).join(", ") : "no symbols"; };
export const label = (no) => { const c = card(no); return `${c.n}, level ${c.lv}, ${RWORD[c.r]}, ${pipWords(no)}${c.t ? ". " + c.t : ""}`; };

// The long version of a card's rules, for the close-up.
const MAX = (f) => (f.max === undefined ? "" : f.max === 0 ? " that's level 0" : ` that's level ${f.max} or lower`);
const TAIL = "It can't reach a place that turned face up this turn.";
export function explain(no) {
  const c = card(no), f = c.fx, one = f.count === 2 ? "up to two places" : "a place";
  if (c.kind === "meta") return { look: "You see every card in their book right now. Anything they play after that is still face down to you.", eaves: "You see what they've played face down, and anything else they play face down, until the turn ends.", hush: "After you lock in, they can play one more card. Then everything turns face up.", patience: "On your next turn you can spend two levels more than the turn's number.", heckle: "On their next turn they can spend one level less than the turn's number.",
    echo: "Pick a place in your void. It goes back in your book.", raise: "When the contest ends, the winner chooses one more card from what the loser played. It works for either of you.", tall: "Whatever level it really is, the next place you play costs one level.", call: "When this turn's cards have turned face up, count the world points. That's the round.", linger: "One more turn after the last one, with one more level to spend.",
    rematch: "Every place on the table goes back to its owner's book, and the round starts again from turn 1.", allin: "Whoever wins this round wins the contest, whatever the score. A drawn round decides nothing." }[f.say];
  if (f.no) return f.no.length === 4 ? "It can't be destroyed, washed, buried or moved, by anyone. That includes you." : `${{ destroy: "Fire", wash: "Water" }[f.no[0]]} does nothing to it. ${{ destroy: "It can still be washed, buried or moved.", wash: "It can still be destroyed, buried or moved." }[f.no[0]]}`;
  if (f.keep) return "When the round ends it stays on the table, in its spot, for the next one.";
  if (f.tide) return "When the round ends it goes back to your book. Everything else goes to your void.";
  if (f.copy) return "It shows the symbols of the place beside it, in the same row, for as long as that place is face up.";
  if (f.bonus) return "It has no symbols. While its world is balanced, that world scores one more point.";
  if (f.small) return "If your book started this contest with exactly 15 cards, it costs one level.";
  if (f.win) return "If you have eight water symbols face up on your side when a turn ends, you win the round there and then. They don't need to be in one world.";
  switch (f.op) {
    case "destroy": return `When it turns face up, you may destroy ${one}${MAX(f)}. It goes to its owner's void.${f.self ? " If you do, this goes too." : ""} ${TAIL}`;
    case "destroyAll": return `When it turns face up, every place${MAX(f)} is destroyed, on both sides. ${TAIL}`;
    case "wash": return `When it turns face up, you may wash ${one}${MAX(f)} back to its owner's book. They can play it again.${f.self ? " If you do, this goes back to yours." : ""} ${TAIL}`;
    case "washWorld": return `When it turns face up, you may wash every place in one world back to its owner's book. ${TAIL}`;
    case "bury": return `When it turns face up, you may bury ${one}${MAX(f)}. It turns face down and keeps its spot, and its symbols stop counting. Whoever's side it's on can pay its level to uncover it, or wait for it to turn back up next round. ${TAIL}`;
    case "move": return `When it turns face up, you may move ${f.own ? "one of your places" : one}${MAX(f)} to any empty spot on the same side, or start a new world with it. ${TAIL}`;
    case "cross": return `When it turns face up, you may move a place to an empty spot on the other side of the table. It still belongs to whoever played it. ${TAIL}`;
    case "swap": return `When it turns face up, you may swap any two places on the table, even across it. ${TAIL}`;
    case "retrieve": return "When it turns face up, you may pick a place in your void. It goes back in your book.";
    case "bluff": return "When it turns face up, you may put it straight back in your book.";
  }
  return "";
}
