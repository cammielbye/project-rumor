// The table: draws one contest from one player's side and turns taps, clicks and drags into actions. It never changes
// the game itself. It works the same against the computer, a linked friend, or from a save.
//
// Kept from what Cam has settled for tables: your side at the bottom, walnut, worn leather, side-loading clear pockets,
// no rings, the Cinzel back, world notes, tap a card to see it large, and on a phone the table and the book are two
// screens. New here: everything fits the screen without scrolling, cards are sized to the space, and things move.
import * as R from "./rules.js";
import { card, RWORD } from "./cards.js";
import { face, back, esc, stones, explain, pipWords, label } from "./face.js";
import { play as sound } from "./sound.js";

const phone = () => innerWidth < 900 || innerHeight < 560;
const hoverable = () => matchMedia("(hover: hover) and (pointer: fine)").matches;

// A book page: four side-loading pockets.
export function bookPages(order, { has = () => true, cls = () => "", act = "pocket", size = null, start = 0 } = {}) {
  const n = Math.max(size || 0, order.length), pages = Math.ceil(n / 4) || 1;
  return `<div class="book">${Array.from({ length: pages }, (_, i) => `<div class="page"><div class="pg">${[0, 1, 2, 3].map((k) => {
    const at = i * 4 + k, no = order[at];
    if (at >= n && size) return '<div class="pocket shut"></div>';
    return no && has(no) ? `<button class="pocket full ${cls(no)}" data-act="${act}" data-no="${no}" aria-label="${esc(label(no))}">${face(no, true)}</button>` : `<div class="pocket"></div>`;
  }).join("")}</div><div class="pno">${start + i + 1}</div></div>`).join("")}</div>`;
}
// A card up close, with its rules spelled out.
export function closeUp(no, actions = "", extra = "") {
  const c = card(no), ex = explain(no);
  return `<div class="closeup"><div class="big">${face(no)}</div><div class="about"><h2>${esc(c.n)}</h2><p class="kind">level ${c.lv} · ${RWORD[c.r]}${c.kind === "meta" ? "" : " · " + esc(pipWords(no))}</p>
    ${c.t ? `<p class="rules">${esc(c.t)}</p><p class="ex">${esc(ex)}</p>` : ""}${c.q ? `<p class="rumor">${c.kind === "meta" ? esc(c.q).replace(/\*(.+?)\*/g, "<em>$1</em>") : esc(c.q)}</p>` : ""}${extra}<div class="btns">${actions}</div></div></div>`;
}

export const RULES = `<h2>How a contest goes</h2>
  <h3>Winning</h3><p>Fill a world so it shows exactly four pips: four of one element, or one of each. That world is balanced, and it's worth a world point. One pip too many and it's worth nothing. Most world points after turn 5 wins the round. If it's tied, fewer places on the table wins. Best of three rounds, unless you've agreed on one.</p>
  <h3>A turn</h3><p>On turn 3 you have three levels to spend: one level 3 card, three level 1s, and so on. The stones under a card's name are its level. On your move, put down as many cards as you like, face down, then lock them in. Now it’s the other player’s move. If they play something, you can go again with any levels you have left. If they play nothing, the turn ends. Then everything turns face up in the order it was played, and each place does what it says.</p>
  <h3>What the elements do</h3><ul><li><b>Fire destroys.</b> The place goes to its owner's void.</li><li><b>Water washes.</b> The place goes back to its owner's book, to be played again.</li><li><b>Earth buries.</b> The place turns face down where it is and stops counting. Whoever’s side it’s on can pay its level to uncover it, and it acts again. Or it waits, and turns back up when the next round starts. Earth also holds: some places can't be destroyed, or washed.</li><li><b>Air moves.</b></li></ul><p>A place can't be touched on the turn it turns face up. You never have to use an effect.</p>
  <h3>Meta cards</h3><p>Cards with no symbols. You say these instead of placing them. They happen at once, cost their level, and bend the game rather than the places.</p>
  <h3>Your book</h3><p>Fifteen to twenty-four cards, one of each, and no drawing: everything in it is yours to play from the start. The same book has to last every round. What you played goes to your void when the round ends.</p>
  <h3>The stake</h3><p>The winner takes one card of their choice from the cards the loser played. So what you play is what you risk. You can concede at any time, and it counts as losing.</p>`;

export class Table { // ask() opens the concede question from the pause menu
  ask() { this.ui.modal = "concede"; this.draw(); }
  constructor(root, hooks) { // hooks: act(a), menu(), speed(), names: [you, them], portrait, tip(view, x), quiet
    this.root = root; this.h = hooks; this.s = null; this.x = 0;
    this.ui = { sel: null, view: null, screen: "table", modal: null, tip: null, seen: new Set() }; this.rects = new Map(); this.beat = 0;
    root.innerHTML = `<div class="tbl" data-screen="table"><header class="thead"></header><section class="board" aria-label="Table"><div class="side them"></div><div class="mid"></div><div class="side me"></div></section><aside class="shelf" aria-label="Your book"></aside><div class="peek" hidden></div><div class="show" hidden aria-hidden="true"></div><div class="modal" hidden></div><div class="live" aria-live="polite"></div></div>`;
    this.el = (q) => root.querySelector(q);
    this.click = (e) => this.onClick(e); this.over = (e) => this.onOver(e); this.key = (e) => this.onKey(e); this.size = () => { this.fit(); }; this.down = (e) => this.onDown(e);
    root.addEventListener("click", this.click); root.addEventListener("mouseover", this.over); root.addEventListener("pointerdown", this.down); addEventListener("keydown", this.key); addEventListener("resize", this.size);
  }
  close() { this.root.removeEventListener("click", this.click); this.root.removeEventListener("mouseover", this.over); this.root.removeEventListener("pointerdown", this.down); removeEventListener("keydown", this.key); removeEventListener("resize", this.size); document.querySelectorAll(".ghost").forEach((g) => g.remove()); this.root.innerHTML = ""; }
  get them() { return 1 - this.x; }
  name(x, cap = true) { const n = this.h.names[x === this.x ? 0 : 1]; return cap ? n : n === "You" ? "you" : n; }
  myMove() { const s = this.s; return !s.over && ((s.phase === "play" && s.toMove === this.x)); }
  asked() { const s = this.s; return s.phase === "choose" && s.ask && s.ask.x === this.x; }

  // ---- drawing ----
  update(view, x) {
    const was = this.s; this.s = view; this.x = x; if (view.P[1 - x].seen && !(was && was.P[1 - x].seen)) this.ui.modal = "their"; // Look opens their book
    if (this.ui.sel !== null && (!this.myMove() || !view.P[x].binder.includes(this.ui.sel) || !R.roomFor(view, x))) this.ui.sel = null;
    if (!this.myMove() && !this.asked() && this.ui.screen === "book" && phone() && was && was.toMove !== view.toMove) { /* reading your book while they think is fine */ }
    if (this.asked() && this.s.ask.op !== "retrieve") { this.ui.screen = "table"; this.ui.view = null; }
    if (this.h.tip) { const t = this.h.tip(view, x); this.ui.tip = t && !this.ui.seen.has(t.key) ? t : null; }
    this.draw(was);
  }
  draw(was = null) {
    const s = this.s; if (!s) return;
    const old = this.measure(); const T = this.el(".tbl"); T.dataset.screen = phone() ? this.ui.screen : "both";
    const opts = this.asked() ? R.options(s) : []; this.opts = opts;
    this.el(".thead").innerHTML = this.headHTML(); this.el(".side.them").innerHTML = this.sideHTML(this.them); this.el(".side.me").innerHTML = this.sideHTML(this.x);
    this.el(".mid").innerHTML = this.midHTML(); this.el(".shelf").innerHTML = this.shelfHTML(); this.modal(); this.fit(); this.show(); this.animate(old, was); this.el(".peek").hidden = true;
  }
  // The whole card, large, while its effect happens (Cam, Dec 22: "when a card flips and its ability is activated, it shows
  // the full size card on the screen while its effect is taking place"). On a PC it sits over the book, so the table
  // stays clear. A phone has no such room: it's up before the effect, then steps aside so you can see or choose.
  show() {
    const s = this.s, n = s.note, e = this.el(".show"), me = this.x; let no = null, big = true;
    if (s.phase === "choose") { no = s.ask.no; big = s.ask.x !== me; }
    else if (s.phase === "reveal" && n && n.verb === "flip") no = s.fx ? n.no : null;
    else if (s.phase === "reveal" && n) { no = n.no; big = n.verb === "none"; }
    else if (s.phase === "play" && n && n.verb === "say" && n.x !== me && s.last && s.last.t === "say" && this.said !== n.beat) no = n.no;
    clearTimeout(this.showing); if (s.over || this.h.speed() === 0) no = null;
    if (no === null) { e.hidden = true; e.dataset.no = ""; return; }
    e.classList.toggle("aside", !big); e.hidden = false; if (e.dataset.no !== String(no)) { e.dataset.no = no; e.innerHTML = `<div class="big">${face(no)}</div>`; }
    if (s.phase === "play") this.showing = setTimeout(() => { this.said = n.beat; e.hidden = true; e.dataset.no = ""; }, 2200 * this.h.speed());
  }
  headHTML() {
    const s = this.s, best = s.best, dots = (x) => Array.from({ length: Math.ceil(best / 2) }, (_, i) => `<i class="${i < s.wins[x] ? "on" : ""}"></i>`).join("");
    return `<button data-act="menu" class="ic" aria-label="Menu">☰</button><div class="rd"><b>${best > 1 ? `Round ${Math.min(s.round, best)}` : "One round"}</b>${best > 1 ? `<span class="dots" aria-label="rounds won: you ${s.wins[this.x]}, them ${s.wins[this.them]}">you ${dots(this.x)} ${dots(this.them)} them</span>` : ""}${s.stake > 1 ? `<span class="stk">stake: ${s.stake} cards</span>` : ""}${s.allin ? '<span class="stk">all in</span>' : ""}</div>
      <div class="tools"><button data-act="log">Log</button><button data-act="rules">Rules</button>${s.over ? "" : `<button data-act="concede" class="warn pc-only">Concede</button>`}</div>`;
  }
  infoHTML(x) {
    const s = this.s, p = s.P[x], mine = x === this.x, on = !s.over && ((s.phase === "play" && s.toMove === x) || (s.phase === "choose" && s.ask.x === x));
    const lv = R.levelsFor(s, x), left = Math.max(0, R.levelsLeft(s, x)), shown = !mine && p.seen;
    return `<div class="info ${on ? "on" : ""} ${mine ? "mine" : ""}">${!mine && this.h.portrait ? `<img class="pic" src="${this.h.portrait}" alt="">` : ""}<span class="who">${esc(this.name(x))}</span>
      <span class="pt" title="world points this round">${R.points(s, x)} <small>${R.points(s, x) === 1 ? "point" : "points"}</small></span>
      ${s.phase === "play" || s.phase === "choose" ? `<span class="lv" aria-label="${left} of ${lv} levels left this turn">${stones(lv, lv - left) || "<small>no levels</small>"}</span>` : ""}${s.lead === x && s.phase === "play" ? `<span class="lead">${phone() ? "first" : "first this turn"}</span>` : ""}
      <span class="cnt">${shown ? `<button class="link" data-act="peekbinder">book ${p.binder.length}</button>` : `book ${p.binder.length}`} · <button class="link" data-act="void" data-x="${x}">void ${p.voidPile.length}</button></span></div>`;
  }
  sideHTML(x) {
    const s = this.s, ws = s.P[x].worlds, mine = x === this.x, holding = mine && this.ui.sel !== null && this.myMove();
    const spotOpt = (w, k) => this.opts.some((o) => o.w === w && o.k === k && o.side === x), cardOpt = (id) => this.opts.some((o) => o.id === id), worldOpt = (w) => this.opts.some((o) => o.side === x && o.w === w && o.k === undefined);
    const newOpt = spotOpt(ws.length, 0), ghost = ws.length < R.WORLDS && (newOpt || (mine && !s.over && s.phase !== "between" && (holding || !phone())) );
    const spot = (w, k) => { const t = holding || spotOpt(w, k); return `<button class="spot ${t ? "open" : ""}" data-act="spot" data-x="${x}" data-w="${w}" data-k="${k}" ${t ? "" : "tabindex=-1"} aria-label="empty spot${w === ws.length ? " in a new world" : ""}"></button>`; };
    const world = (w, wi) => {
      const pt = R.worldPoint(w), ps = R.worldPips(w), n = ps.length, bad = n && !R.couldBalance(ps);
      const note = pt ? `<span class="note ok">balanced · ${pt} point${pt > 1 ? "s" : ""}</span>` : n > 4 ? `<span class="note bad">${n} pips · too many</span>` : bad ? '<span class="note bad">won’t balance</span>' : n ? `<span class="note">${n} of 4 pips</span>` : "";
      return `<div class="world ${pt ? "lit" : ""} ${worldOpt(wi) ? "opt" : ""}" data-w="${wi}" ${worldOpt(wi) ? `data-act="world" data-x="${x}" role="button" tabindex="0"` : ""}>${w.map((t, k) => (t ? this.cardHTML(t, x, cardOpt(t.id)) : spot(wi, k))).join("")}${note}</div>`;
    };
    const cols = ws.length + (ghost ? 1 : 0);
    const worlds = `<div class="worlds" style="--cols:${cols}">${ws.map(world).join("")}${ghost ? `<div class="world new">${[0, 1, 2, 3].map((k) => spot(ws.length, k)).join("")}<span class="note">new world</span></div>` : ""}</div>`;
    return mine ? worlds + this.infoHTML(x) : this.infoHTML(x) + worlds;
  }
  cardHTML(t, x, opt) {
    const s = this.s, known = !!t.no, draft = s.drafts.some((d) => d.id === t.id), foreign = t.owner !== x, picked = s.ask && s.ask.pick === t.id;
    const nm = known ? card(t.no).n : "a face-down card";
    const inner = t.buried ? `<img class="under" src="img/back.png" alt=""><span class="tag">${t.dig ? "uncovering" : "buried"} · ${esc(nm)}</span>` : t.down ? (known ? face(t.no, true) + '<span class="tag">face down</span>' : back()) : face(t.no, true);
    return `<button class="tc ${t.down ? "down" : ""} ${t.buried ? "buried" : ""} ${opt ? "opt" : ""} ${picked ? "picked" : ""} ${draft ? "draft" : ""} ${foreign ? "foreign" : ""}" data-act="card" data-id="${t.id}" ${known ? `data-no="${t.no}"` : ""} aria-label="${esc(nm)}${t.buried ? ", buried" : t.down ? ", face down" : ""}">${inner}</button>`;
  }
  midHTML() {
    const s = this.s, track = `<div class="track" aria-label="turn ${s.turn} of ${s.turns}">${Array.from({ length: s.turns }, (_, i) => `<i class="${i + 1 < s.turn ? "done" : i + 1 === s.turn ? "now" : ""}">${i + 1}</i>`).join("")}${s.call ? '<em>last</em>' : ""}</div>`;
    const [say, btns] = this.sayWhat(); return `${track}<div class="say">${say}</div><div class="btns">${btns}</div>`;
  }
  // What the last beat was, in a sentence.
  noteText(n) {
    if (!n) return ""; const c = card(n.no), who = this.name(n.x), hits = (n.hits || []).map((h) => esc(card(h).n)).join(" and "), nm = `<b>${esc(c.n)}</b>`, itself = n.hits && n.hits[0] === n.no;
    return { flip: `${esc(who)}: ${nm}${c.t ? `<small>${esc(c.t)}</small>` : ""}`, destroy: itself ? `${nm} burns itself out.` : `${nm} destroys <b>${hits}</b>.`, wash: itself ? `${nm} goes back to the book.` : `${nm} washes <b>${hits}</b> back.`, bury: `${nm} buries <b>${hits}</b>.`, move: `${nm} moves <b>${hits}</b>.`, retrieve: `${nm} brings back <b>${hits}</b>.`, none: `${nm} finds nothing to ${{ destroy: "destroy", destroyAll: "destroy", wash: "wash back", washWorld: "wash back", bury: "bury", retrieve: "bring back" }[n.op] || "move"}.`, say: `${esc(who)}: ${nm}<small>${esc(c.t)}</small>` }[n.verb] || "";
  }
  sayWhat() {
    const s = this.s, me = this.x, them = this.name(this.them), book = `<button data-act="book" class="phone-only">Book</button>`;
    if (s.over) return [s.over.winner < 0 ? "The contest is a draw." : `<b>${esc(this.name(s.over.winner))}</b> won the contest.`, ""];
    if (s.phase === "between") {
      const r = s.rounds.at(-1), w = r.winner, a = r.points[me], b = r.points[this.them];
      const t = w < 0 ? `Round ${s.round} is a draw, ${a}–${b}.` : `<b>${esc(this.name(w))}</b> won round ${s.round}, ${r.points[w]}–${r.points[1 - w]}${r.outright ? " with Archipelago" : a === b ? ", with fewer places" : ""}.`;
      return [t, `<button data-act="next" class="go">Next round</button>`];
    }
    if (s.phase === "reveal") return [this.noteText(s.note && s.note.beat >= this.beatTurn() ? s.note : null) || "Turning them up…", ""];
    if (s.phase === "choose") {
      const a = s.ask, c = card(a.no); if (a.x !== me) return [`${esc(them)} is deciding what <b>${esc(c.n)}</b> does…`, ""];
      if (a.op === "bluff") return [`<b>Bluff</b> can go straight back to your book.`, `<button data-act="yes" class="go">Return it</button><button data-act="skip">Leave it</button>`];
      if (a.pick && a.op !== "swap") return [`Where should <b>${esc(card(R.locate(s, a.pick).t.no).n)}</b> go?`, `<button data-act="skip">A different place</button>`];
      const ask = a.op === "swap" && a.pick ? `Swap <b>${esc(card(R.locate(s, a.pick).t.no).n)}</b> with which?` : `<b>${esc(c.n)}</b><small>${esc(c.t)}${a.left > 1 ? " Choose the first." : ""}</small>`;
      return [ask, `<button data-act="skip">Leave it</button>`];
    }
    const last = s.last && s.last.x !== me ? (s.last.t === "pass" ? `${esc(them)} passed.` : s.last.t === "say" ? this.noteText(s.note) : s.last.t === "dig" ? `${esc(them)} is uncovering a place.` : `${esc(them)} placed ${s.last.n > 1 ? `${s.last.n} cards` : "a card"}.`) : "";
    if (s.toMove !== me) return [s.last && s.last.x === me && s.last.t === "say" ? `${this.noteText(s.note)}` : `${this.h.waiting || `${esc(them)} is thinking…`}`, book];
    if (this.ui.sel !== null) return [`<b>${esc(card(this.ui.sel).n)}</b><small>Choose a spot.</small>`, `<button data-act="unsel">Put it back</button>`];
    if (s.drafts.length) {
      const n = s.drafts.length, left = R.levelsLeft(s, me), nm = (d) => `<b>${esc(card(R.locate(s, d.id).t.no).n)}</b>`, d0 = s.drafts[0], more = R.roomFor(s, me) && s.P[me].binder.some((no) => this.playable(no));
      return [`${n === 1 ? (d0.dig ? `Uncovering ${nm(d0)}.` : `${nm(d0)} is down.`) : `<b>${n} cards</b> down.`}<small>${left > 0 && more ? `${left} level${left === 1 ? "" : "s"} left. Put down more, or lock in.` : "Tap a card on the table to pick it back up."}</small>`, `${more ? '<button data-act="book" class="phone-only">Book</button>' : ""}<button data-act="back">Undo</button><button data-act="commit" class="go">Lock in${n > 1 ? ` ${n}` : ""}</button>`];
    }
    const left = R.levelsLeft(s, me), ends = s.moved, tall = s.P[me].tall ? " Your next place costs one level at most." : "";
    return [`${last ? last + " " : ""}${last.includes("<small>") ? "" : `<small>${left ? `Your move, ${left} level${left === 1 ? "" : "s"} left.` : "Your move. No levels left."}${tall}</small>`}`, `<button data-act="book" class="phone-only go">Book</button><button data-act="commit" class="${phone() ? "" : "go"}">${s.said ? "Done" : ends ? "End the turn" : "Pass"}</button>`];
  }
  beatTurn() { return 0; }
  playable(no) { const s = this.s; if (!this.myMove() || !R.roomFor(s, this.x)) return false; const c = card(no); return R.costOf(s, this.x, no) <= R.levelsLeft(s, this.x) && !(c.kind === "meta" && R.wasted(s, this.x, no)); }
  shelfHTML() {
    const s = this.s, p = s.P[this.x], order = p.book && p.book.length ? p.book : p.binder, mine = this.myMove() && R.roomFor(s, this.x), left = R.levelsLeft(s, this.x);
    const why = s.over ? "" : mine ? (left > 0 ? `${left} level${left === 1 ? "" : "s"} to spend this turn. Bright cards fit.` : "No levels left this turn.") : this.asked() ? "Choose on the table first." : "Have a look while you wait.";
    return `<div class="shead"><button data-act="table" class="phone-only">Back to the table</button><h2>Your book</h2><span>${p.binder.length} left</span></div><p class="hint">${why}</p>${bookPages(order, { has: (no) => p.binder.includes(no), cls: (no) => (this.ui.sel === no ? "sel" : "") + (mine && !this.playable(no) ? " dim" : "") + (this.playable(no) ? " can" : "") })}`;
  }
  modal() {
    const m = this.el(".modal"), s = this.s, u = this.ui; let h = "", wide = false;
    if (u.view !== null) {
      const no = u.view.no, c = card(no), inBook = u.view.from === "book" && s.P[this.x].binder.includes(no), t = u.view.id ? R.locate(s, u.view.id) : null; let a = "", x = "";
      if (inBook && this.playable(no)) a = c.kind === "meta" ? `<button data-act="say" data-no="${no}" class="go">Say it</button>` : `<button data-act="hold" data-no="${no}" class="go">Put it down</button>`;
      else if (inBook && !s.over) { const cost = R.costOf(s, this.x, no), left = R.levelsLeft(s, this.x); x = `<p class="why">${!this.myMove() ? "It isn’t your move." : !R.roomFor(s, this.x) ? "They said Hush, so you get one more card. Lock it in, or undo it." : cost > left ? `Needs ${cost} level${cost === 1 ? "" : "s"}. You have ${Math.max(0, left)} left this turn.` : R.wasted(s, this.x, no) || ""}</p>`; }
      if (t && t.t.buried && t.side === this.x && !t.t.dig) { const cost = R.costOf(s, this.x, no); if (this.myMove() && R.roomFor(s, this.x) && cost <= R.levelsLeft(s, this.x)) a = `<button data-act="dig" data-id="${t.t.id}" class="go">Uncover it, ${cost} level${cost === 1 ? "" : "s"}</button>`; else x = `<p class="why">Buried. You can uncover it for ${cost} level${cost === 1 ? "" : "s"} on your move, or it turns back up by itself when the next round starts.</p>`; }
      h = closeUp(no, a + '<button data-act="shut">Close</button>', x);
    } else if (this.asked() && s.ask.op === "retrieve") { wide = true; h = `<h2>${esc(card(s.ask.no).n)}</h2><p>Choose a place from your void. It goes back in your book.</p><div class="grid">${this.opts.map((o) => `<button class="pocket full" data-act="bring" data-no="${o.no}" aria-label="${esc(label(o.no))}">${face(o.no, true)}</button>`).join("")}</div><div class="btns"><button data-act="skip">Leave it</button></div>`; }
    else if (u.modal === "rules") h = `<div class="text">${RULES}</div><div class="btns"><button data-act="shut" class="go">Close</button></div>`;
    else if (u.modal === "log") h = `<h2>What happened</h2><ul class="log">${s.log.map((l) => `<li>${esc(this.told(l))}</li>`).join("")}</ul><div class="btns"><button data-act="shut" class="go">Close</button></div>`;
    else if (u.modal === "concede") h = `<h2>Concede?</h2><p>It counts as losing. ${s.P[this.x].played.length ? `They take ${Math.min(s.stake, s.P[this.x].played.length) > 1 ? s.stake + " cards" : "a card"} from the ones you’ve played so far.` : "You haven’t played anything yet, so there’s nothing for them to take."}</p><div class="btns"><button data-act="shut">Keep playing</button><button data-act="concede2" class="warn">Concede</button></div>`;
    else if (u.modal && u.modal.void !== undefined) { const v = s.P[u.modal.void].voidPile; wide = true; h = `<h2>${u.modal.void === this.x ? "Your void" : esc(this.name(u.modal.void)) + "’s void"}</h2><p>${v.length ? "Cards that have left play." : "Nothing yet."}</p><div class="grid">${v.map((no) => `<button class="pocket full" data-act="see" data-no="${no}" aria-label="${esc(label(no))}">${face(no, true)}</button>`).join("")}</div><div class="btns"><button data-act="shut" class="go">Close</button></div>`; }
    else if (u.modal === "their") { const v = s.P[this.them].seen || []; wide = true; h = `<h2>${esc(this.name(this.them))}’s book</h2><p>What was in it when you looked. You can open this again from their name until the turn ends.</p><div class="grid">${v.map((no) => `<button class="pocket full" data-act="see" data-no="${no}">${face(no, true)}</button>`).join("")}</div><div class="btns"><button data-act="shut" class="go">Close</button></div>`; }
    const tip = !h && u.tip && !(phone() && u.screen === "book" && !u.tip.book); m.hidden = !h; m.className = "modal"; m.innerHTML = h ? `<div class="box ${wide ? "wide" : ""}" role="dialog" aria-modal="true">${h}</div>` : "";
    let tp = this.el(".tip"); if (tip) { if (!tp) { tp = document.createElement("div"); tp.className = "tip"; this.el(".tbl").append(tp); } if (tp.dataset.key !== u.tip.key) { tp.dataset.key = u.tip.key; tp.innerHTML = `<img src="${u.tip.pic}" alt=""><p>${u.tip.text}</p><button data-act="tipok">Got it</button>`; } } else if (tp) tp.remove();
  }
  told(l) { const s = this.s, a = s.P[this.x].name, b = s.P[this.them].name, re = (n) => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); if (this.h.names[0] !== "You") return l; return l.replace(new RegExp(`\\b${re(a)}'s`, "g"), "your").replace(new RegExp(`\\b${re(a)} goes`, "g"), "You go").replace(new RegExp(`\\b${re(a)} was`, "g"), "You were").replace(new RegExp(`\\b${re(a)}\\b`, "g"), "You").replace(new RegExp(`\\b${re(b)}\\b`, "g"), this.h.names[1]); }

  // ---- sizes: everything on one screen, no scrolling ----
  fit() {
    const T = this.el(".tbl"), B = this.el(".board"); if (!B || !this.s) return; const p = phone(), flat = innerHeight < 560 && innerWidth >= 700, st = T.style, W = B.clientWidth - (flat ? 200 : 0), H = B.clientHeight;
    if (W && H) {
      const cols = (q) => +(this.el(`.side.${q} .worlds`)?.style.getPropertyValue("--cols") || 1), used = (flat ? 0 : this.el(".mid").offsetHeight) + [...B.querySelectorAll(".info")].reduce((n, e) => n + e.offsetHeight, 0);
      const room = H - used - (p ? 58 : 76), pad = p ? 10 : 16, gap = 4, wg = p ? 8 : 18;
      const width = (n) => ((W - (p ? 16 : 40) - (n - 1) * wg) / n - pad - gap) / 2, high = (share) => ((room * share - pad - gap) / 2) / 1.4;
      const nm = Math.max(p ? 2 : 3, cols("me")), nt = Math.max(p ? 2 : 3, cols("them")), mine = Math.max(30, Math.min(width(nm), high(p ? 0.54 : 0.5), 168)), theirs = Math.max(28, Math.min(width(nt), high(p ? 0.46 : 0.5), 168));
      st.setProperty("--me", (mine / 320).toFixed(4)); st.setProperty("--them", (theirs / 320).toFixed(4)); T.classList.toggle("tiny", mine < 74);
    }
    fitBook(this.el(".shelf"), p);
  }

  // ---- movement: compare where every card was with where it is ----
  measure() { const m = new Map(); for (const e of this.root.querySelectorAll(".tc")) { const r = e.getBoundingClientRect(); if (r.width) m.set(e.dataset.id, { r, html: e.innerHTML, cls: e.className, z: getComputedStyle(e).getPropertyValue("--z"), me: !!e.closest(".me") }); } return m; }
  animate(old, was) {
    const s = this.s, sp = this.h.speed(); this.beat = s.beat; if (!was || was === s) return;
    const verb = s.note && (!was.note || was.note.beat !== s.note.beat) ? s.note.verb : null, now = new Set(), still = sp === 0 || matchMedia("(prefers-reduced-motion: reduce)").matches, d = (ms) => ms * (sp || 1);
    const before = new Map(); for (const p of was.P) for (const w of p.worlds) for (const t of w) if (t) before.set(t.id, t);
    const cur = new Map(); for (const p of s.P) for (const w of p.worlds) for (const t of w) if (t) cur.set(t.id, t);
    let snd = null, late = 0;
    for (const e of this.root.querySelectorAll(".tc")) {
      const id = e.dataset.id, o = old.get(id), t = cur.get(id), b = before.get(id); now.add(id); if (!t) continue;
      if (!b) { snd = snd || "place"; if (!still) e.animate([{ transform: "translateY(-14px) scale(1.18)", opacity: 0, filter: "drop-shadow(0 18px 12px rgba(0,0,0,.6))" }, { transform: "none", opacity: 1, filter: "drop-shadow(0 0 0 rgba(0,0,0,0))" }], { duration: d(220), delay: d(110) * late++, fill: "backwards", easing: "cubic-bezier(.3,1.4,.5,1)" }); continue; }
      const flippedUp = b.down && !t.down, flippedDown = !b.down && t.down; if (flippedUp) snd = "flip"; if (flippedDown) snd = "bury";
      if (still || !o) continue; const r = e.getBoundingClientRect(); if (!r.width) continue;
      if (flippedUp || flippedDown) { ghost(o, [{ transform: "rotateY(0)" }, { transform: "rotateY(90deg)" }], d(150)); e.animate([{ transform: "rotateY(-90deg) scale(1.08)", opacity: 0 }, { transform: "rotateY(-90deg) scale(1.08)", opacity: 1, offset: 0.4 }, { transform: "none", opacity: 1 }], { duration: d(420), easing: "ease-out" }); }
      else if (Math.abs(o.r.left - r.left) + Math.abs(o.r.top - r.top) > 3 || Math.abs(o.r.width - r.width) > 2) e.animate([{ transform: `translate(${o.r.left - r.left}px, ${o.r.top - r.top}px) scale(${o.r.width / r.width})`, transformOrigin: "0 0", zIndex: 5 }, { transform: "none", transformOrigin: "0 0", zIndex: 5 }], { duration: d(verb === "move" ? 520 : 240), easing: "cubic-bezier(.4,.1,.2,1)" });
    }
    for (const [id, o] of old) if (!now.has(id) && before.has(id)) {
      if (verb === "destroy") { snd = "destroy"; if (!still) ghost(o, [{ filter: "none", opacity: 1 }, { filter: "sepia(1) saturate(4) hue-rotate(-18deg) brightness(1.5)", opacity: 1, offset: 0.35 }, { filter: "grayscale(1) brightness(.25) blur(2px)", opacity: 0, transform: "scale(.9) translateY(-10px)" }], d(620)); }
      else if (verb === "wash") { snd = "wash"; if (!still) ghost(o, [{ filter: "none", opacity: 1 }, { filter: "hue-rotate(20deg) saturate(1.4) brightness(1.15)", opacity: 0.9, offset: 0.3 }, { transform: `translateY(${o.me ? 160 : -160}px) scale(.8)`, opacity: 0 }], d(620)); }
      else if (!still) ghost(o, [{ opacity: 1 }, { opacity: 0, transform: `translateY(${o.me ? 40 : -40}px)` }], d(300));
    }
    const lit = (q) => q.P.map((_, x) => R.points(q, x)), a = lit(was), b = lit(s), up = b.some((n, i) => n > a[i]) && was.round === s.round;
    if (verb === "say") snd = "say"; else if (verb === "move") snd = "move"; if (!snd && s.last && s.last.t === "pass" && s.beat !== was.beat && s.phase === "play") snd = "pass";
    if (snd) sound(snd); if (up) setTimeout(() => sound("chime"), 180 * (sp || 0));
    if (!still && up) for (const e of this.root.querySelectorAll(".world.lit")) e.classList.add("pulse");
    if (verb && s.note) this.el(".live").textContent = this.el(".say").textContent;
  }

  // ---- input ----
  act(a) { this.ui.view = null; this.ui.modal = null; this.h.act(a); }
  onKey(e) {
    if (!this.s || e.target.matches?.("input, textarea")) return;
    if (e.key === "Escape") { if (this.ui.view || this.ui.modal) { this.ui.view = null; this.ui.modal = null; } else this.ui.sel = null; this.draw(); }
    if ((e.key === "Enter" || e.key === " ") && e.target.matches?.(".world.opt")) { e.preventDefault(); e.target.click(); }
  }
  onOver(e) {
    const p = this.el(".peek"), t = e.target.closest("[data-no]"); if (!t || !t.closest(".tc, .pocket") || phone() || !hoverable() || !this.el(".modal").hidden) { p.hidden = true; return; }
    const no = +t.dataset.no, c = card(no); p.innerHTML = `${face(no)}${c.t ? `<p>${esc(explain(no))}</p>` : ""}`; p.hidden = false;
    p.classList.toggle("book", !!t.closest(".shelf"));
  }
  // Drag a card from the book to a spot (mouse). Taps and clicks go through onClick.
  onDown(e) {
    const pk = e.target.closest(".shelf .pocket.can"); if (!pk || e.pointerType !== "mouse" || e.button) return; const no = +pk.dataset.no; if (card(no).kind !== "place") return;
    const x0 = e.clientX, y0 = e.clientY; let g = null; const r = pk.getBoundingClientRect();
    const mv = (ev) => {
      if (!g && Math.hypot(ev.clientX - x0, ev.clientY - y0) > 7) { this.ui.sel = no; this.draw(); this.dragged = true; this.el(".peek").hidden = true; g = document.createElement("div"); g.className = "ghost drag"; g.innerHTML = face(no, true); g.style.cssText = `width:${r.width}px;height:${r.height}px;--z:${r.width / 320}`; document.body.append(g); }
      if (g) { g.style.left = ev.clientX - r.width / 2 + "px"; g.style.top = ev.clientY - r.height / 2 + "px"; this.root.querySelectorAll(".spot.hot").forEach((q) => q.classList.remove("hot")); const sp = document.elementFromPoint(ev.clientX, ev.clientY)?.closest(".spot.open"); if (sp) sp.classList.add("hot"); }
    };
    const up = (ev) => { removeEventListener("pointermove", mv); removeEventListener("pointerup", up); if (!g) return; g.remove(); const sp = document.elementFromPoint(ev.clientX, ev.clientY)?.closest(".spot.open"); setTimeout(() => { this.dragged = false; }, 0); if (sp) { const no2 = this.ui.sel; this.ui.sel = null; this.act({ t: "place", no: no2, w: +sp.dataset.w, k: +sp.dataset.k }); } else { this.ui.sel = null; this.draw(); } };
    addEventListener("pointermove", mv); addEventListener("pointerup", up);
  }
  onClick(e) {
    if (this.dragged) return; const m = e.target.closest("[data-act]"); if (!m) { if (e.target.classList.contains("modal") && !(this.asked() && this.s.ask.op === "retrieve")) { this.ui.view = null; this.ui.modal = null; this.draw(); } return; }
    const a = m.dataset.act, d = m.dataset, u = this.ui, s = this.s;
    switch (a) {
      case "menu": return this.h.menu();
      case "tipok": u.seen.add(u.tip.key); u.tip = null; return this.update(s, this.x);
      case "log": case "rules": case "concede": u.modal = a; return this.draw();
      case "concede2": return this.act({ t: "concede" });
      case "peekbinder": u.modal = "their"; return this.draw();
      case "void": u.modal = { void: +d.x }; return this.draw();
      case "shut": if (u.view && u.view.back) { u.modal = u.view.back; u.view = null; } else { u.view = null; u.modal = null; } return this.draw();
      case "see": u.view = { no: +d.no, back: u.modal }; return this.draw();
      case "book": u.screen = "book"; sound("page"); return this.draw();
      case "table": u.screen = "table"; sound("page"); return this.draw();
      case "next": return this.act({ t: "next" });
      case "commit": return this.act({ t: "commit" });
      case "back": return this.act({ t: "back" });
      case "unsel": u.sel = null; return this.draw();
      case "skip": return this.act({ t: "choose", o: null });
      case "yes": return this.act({ t: "choose", o: { yes: true } });
      case "bring": return this.act({ t: "choose", o: { no: +d.no } });
      case "dig": u.screen = "table"; return this.act({ t: "dig", id: d.id });
      case "say": u.screen = "table"; return this.act({ t: "say", no: +d.no });
      case "hold": u.view = null; u.sel = +d.no; u.screen = "table"; return this.draw();
      case "pocket": { const no = +d.no; if (!phone() && this.playable(no) && card(no).kind === "place") { u.sel = u.sel === no ? null : no; sound("tap"); return this.draw(); } u.view = { no, from: "book" }; return this.draw(); }
      case "world": return this.act({ t: "choose", o: { side: +d.x, w: +d.w } });
      case "spot": if (this.asked()) { const o = { side: +d.x, w: +d.w, k: +d.k }; if (this.opts.some((q) => q.side === o.side && q.w === o.w && q.k === o.k)) return this.act({ t: "choose", o }); return; }
        if (u.sel !== null && +d.x === this.x && this.myMove()) { const no = u.sel; u.sel = null; return this.act({ t: "place", no, w: +d.w, k: +d.k }); } return;
      case "card": if (m.closest(".world.opt")) return this.act({ t: "choose", o: { side: +m.closest(".world").dataset.x, w: +m.closest(".world").dataset.w } });
        if (this.asked() && this.opts.some((o) => o.id === d.id)) return this.act({ t: "choose", o: { id: d.id } });
        if (this.myMove() && s.drafts.some((q) => q.id === d.id)) return this.act({ t: "back", id: d.id });
        if (d.no) { u.view = { no: +d.no, id: d.id }; return this.draw(); } return;
    }
  }
}
function ghost(o, frames, ms) { const g = document.createElement("div"); g.className = "ghost " + o.cls; g.innerHTML = o.html; g.style.cssText = `left:${o.r.left}px;top:${o.r.top}px;width:${o.r.width}px;height:${o.r.height}px;--z:${o.r.width / 320}`; document.body.append(g); g.animate(frames, { duration: ms, easing: "ease-in", fill: "forwards" }).onfinish = () => g.remove(); }
// Size a book's cards so the whole book fits its shelf, two pages side by side.
export function fitBook(shelf, p) {
  const b = shelf && shelf.querySelector(".book"); if (!b) return; const pages = b.children.length, W = shelf.clientWidth - (p ? 12 : 28), H = shelf.clientHeight - b.offsetTop + shelf.scrollTop - 14, extra = p ? 10 : 14; if (W < 40) return;
  const size = (across) => { const rows = Math.ceil(pages / across), w = (W - 12 - (across - 1) * 8) / across, cw = (w - 2 * extra - 8) / 2 - 6, ch = ((H - 12 - (rows - 1) * 8) / rows - 2 * extra - 22) / 2 - 6; return Math.min(cw, p ? Infinity : ch / 1.4); };
  const across = W > 700 && p ? 3 : 2, wide = ((W - 12 - (across - 1) * 8) / across - 2 * extra - 8) / 2 - 6, cw = Math.max(p ? 60 : Math.min(wide, 82), Math.min(size(across), p ? 150 : 128)); shelf.style.setProperty("--bk", (cw / 320).toFixed(4)); b.style.setProperty("--across", across);
}
