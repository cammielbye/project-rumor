// Branch D sandbox table: two players on one screen. Levels, turns, passing and scoring are Cam's Dec 14 rules
// (see state-d.js); anything a card does is still by hand.
import * as D from "./state-d.js";
import { face, back, pipWords, RWORD } from "./face-d.js";

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* the table works without storage */ } },
};

let stage = store.get("bd:stage", "mid");
let S = store.get("bd:state", null);
let undo = [];
// handover: the screen is covered until the player whose move it is says they're looking (one screen, hidden binders)
const ui = { sel: null, tableSel: null, rules: false, voidOf: null, handover: true, claimSeen: false };

function fresh() {
  S = D.newContest({ stage, first: Math.random() < 0.5 ? 0 : 1 });
  undo = []; Object.assign(ui, { sel: null, tableSel: null, voidOf: null, handover: true, claimSeen: false });
  save(); render();
}
const save = () => store.set("bd:state", S);
function act(f) {
  const snap = JSON.stringify(S), who = D.active(S);
  if (f()) { undo.push(snap); if (undo.length > 60) undo.shift(); }
  ui.sel = null; ui.tableSel = null;
  // Undo reaches only your own placements this move: once you lock in or the move changes hands, it's gone,
  // so nobody can step back into the other player's hidden cards.
  if (S.over || D.active(S) !== who || S.turn !== JSON.parse(snap).turn || S.step !== JSON.parse(snap).step) undo = [];
  if (!S.over && D.active(S) !== who) ui.handover = true;
  save(); render();
}

const A = () => D.active(S);
const label = (x) => S.P[x].name;
// Face-down cards: only their owner sees them, and only while it's their move.
const shows = (t) => !t.down || (t.owner === A() && !ui.handover);

function cardHTML(t, cls = "") {
  const seen = shows(t);
  return `<button class="tc ${cls} ${t.down ? "down" : ""} own${t.owner}" data-act="tcard" data-id="${t.id}" ${seen ? `data-no="${t.no}"` : ""} aria-label="${seen ? esc(D.card(t.no).n) : "a face-down card"}${t.down ? " (face down)" : ""}">${seen ? face(t.no) : back()}${t.down && seen ? '<span class="tag">face down · pick back up</span>' : ""}</button>`;
}
function sideHTML(x) {
  const p = S.P[x], on = A() === x && !S.over, mine = on && !ui.handover;
  const worlds = p.worlds.map((w, wi) => `<div class="world" aria-label="${esc(label(x))}'s world ${wi + 1}">${w.map((t, k) => {
    if (t) return cardHTML(t, ui.tableSel === t.id ? "sel" : "");
    const target = mine && ui.sel !== null;
    return `<button class="slot ${target ? "target" : ""}" data-act="slot" data-side="${x}" data-w="${wi}" data-k="${k}" aria-label="empty place"${target ? "" : " tabindex=-1"}></button>`;
  }).join("")}</div>`).join("");
  const lead = S.lead === x && !S.over ? ' <span class="first">goes first this turn</span>' : "";
  return `<div class="who p${x + 1} ${on ? "on" : ""}"><span class="nm">${esc(label(x))}</span>${lead}
    <span class="pts">World points <b>${D.points(S, x)}</b> · rounds won <b>${S.wins[x]}</b> · binder ${p.binder.length} · <button class="link" data-act="void" data-side="${x}">void ${p.voidPile.length}</button></span></div>
    <div class="worlds">${worlds}${mine ? `<button class="addw" data-act="addw" data-side="${x}" title="Start another 2×2 world">+ world</button>` : ""}</div>`;
}

function barHTML() {
  if (S.over) return `<div class="say"><b>${esc(label(S.over.winner))}</b> won the contest${S.over.conceded ? ` (${esc(label(S.over.loser))} conceded)` : ""}.</div><div class="btns"><button data-act="new" class="go">New contest</button></div>`;
  if (ui.tableSel) {
    const at = D.locate(S, ui.tableSel), nm = D.card(at.t.no).n;
    return `<div class="say"><b>${esc(nm)}</b> (${esc(label(at.t.owner))}'s card), yourselves, for a card effect</div><div class="btns">
      <button data-act="ret">Return to ${esc(label(at.t.owner))}'s binder</button><button data-act="tovoid">To the void</button><button data-act="cancel">Cancel</button></div>`;
  }
  const x = A(), used = D.budgetUsed(S, x), n = S.pending[x].length;
  if (ui.handover) return `<div class="say">Round <b>${S.round}</b> · turn <b>${S.turn}</b> of ${D.TURNS} · <b>${esc(label(x))}</b>'s move</div>`;
  const other = D.otherOf(x), theirs = S.step === 1 ? (S.passed[other] ? `${esc(label(other))} passed. ` : `${esc(label(other))} placed ${S.pending[other].length} face down. `) : "";
  return `<div class="say">${theirs}Round <b>${S.round}</b> · turn <b>${S.turn}</b> of ${D.TURNS} · <b>${esc(label(x))}</b>: levels <b>${used}</b> of ${S.turn}${ui.sel !== null ? ` · choose a place in your worlds for <b>${esc(D.card(ui.sel).n)}</b>` : ""}</div><div class="btns">
    <button data-act="lock" class="go">${n ? `Lock in ${n} card${n > 1 ? "s" : ""}` : "Pass this turn"}</button>
    <button data-act="concede" class="warn">${esc(label(x))} concedes</button></div>`;
}

function panelHTML() {
  const x = A();
  if (ui.handover && !S.over) return `<h2>${esc(label(x))}'s binder <span>hidden</span></h2><p class="hint">Give the screen to ${esc(label(x))}.</p>${logHTML()}`;
  const b = S.P[x].binder, pages = Math.max(1, Math.ceil(b.length / 4)), left = D.budgetLeft(S, x);
  const touch = matchMedia("(hover: none)").matches;
  const pocket = (no) => {
    if (no === undefined) return '<div class="pocket"></div>';
    const fits = D.card(no).lv <= left;
    return `<button class="pocket card ${ui.sel === no ? "sel" : ""} ${fits ? "" : "dim"}" data-act="bcard" data-no="${no}" ${fits && !S.over ? "" : "disabled"} aria-label="${esc(D.card(no).n)}, level ${D.card(no).lv}, ${pipWords(no)}">${face(no)}</button>`;
  };
  const page = (i) => `<div class="page"><div class="pg">${[0, 1, 2, 3].map((k) => pocket(b[i * 4 + k])).join("")}</div><div class="pno">page ${i + 1}</div></div>`;
  return `<h2>${esc(label(x))}'s binder <span>${b.length} cards, ${pages} page${pages === 1 ? "" : "s"}</span></h2>
    <p class="hint">${S.over ? "The contest is over." : `Levels left this turn: <b>${left}</b>. ${touch ? "Tap" : "Click"} a card, then an empty place in your worlds; it goes face down. ${touch ? "Tap" : "Click"} a face-down card to pick it back up.`}</p>
    <div class="book">${Array.from({ length: pages }, (_, i) => page(i)).join("")}</div>${logHTML()}`;
}
const logHTML = () => `<h3>What happened, latest first</h3><ul class="log">${S.log.slice(0, 40).map((l) => `<li>${esc(l)}</li>`).join("")}</ul>`;

function overlayHTML() {
  if (ui.rules) return `<div class="box"><h2>How this table works</h2>
    <p>Branch D. Two players, one screen.</p>
    <h3>A turn</h3><ul>
      <li>Every card has a level, 1 to 5. On turn 3 you can play cards whose levels add up to 3: one level 3, a 2 and a 1, or three 1s.</li>
      <li>The player going first places their cards face down where they'd be played, or passes. Then the other player does the same. Then every card turns face up.</li>
      <li>The player who goes first switches every turn. A pass is only for that turn.</li></ul>
    <h3>A round</h3><ul>
      <li>Five turns. The player with the most world points at the end of turn 5 wins the round.</li>
      <li>A world is 2×2. It scores one point if it holds four of one element, or one of each. Start another world with “+ world”.</li>
      <li>Best of three. One binder for every round; the round's cards go to the void.</li></ul>
    <h3>Kept from Branch C</h3><ul>
      <li>An open binder of 15 to 24 cards, no drawing. Returns go only to the card's owner's binder.</li>
      <li>The stake: the winner takes one card of their choice from the cards the loser played. Concede any time; it pays as if you lost.</li></ul>
    <h3>Placeholders, not decided</h3><ul>
      <li>Levels are Claude's first draft: pips set them, and rarity doesn't change them yet (an open question). Pips and rarities come from the Nov 23 pool. The cards have no rules text yet; return or void a card yourselves if you agree an effect.</li>
      <li>Levels add up to at most the turn's number. A tie on points goes to the most pips of one element, then the round is tied.</li>
      <li>Binders: early 15, mid 20, late 24.</li></ul>
    <div class="btns"><button data-act="close" class="go">Close</button></div></div>`;
  if (ui.voidOf !== null) {
    const v = S.P[ui.voidOf].voidPile;
    return `<div class="box wide"><h2>${esc(label(ui.voidOf))}'s void <span>${v.length}</span></h2>
      <p>${v.length ? "Click a card to put it back in its owner's binder yourselves." : "Empty."}</p>
      <div class="grid">${v.map((no) => `<button class="pocket card" data-act="unvoid" data-no="${no}" ${S.over ? "disabled" : ""}>${face(no)}</button>`).join("")}</div>
      <div class="btns"><button data-act="close" class="go">Close</button></div></div>`;
  }
  if (S.over && S.over.claimed === null) {
    const w = S.over.winner, opts = D.claimable(S);
    return `<div class="box wide"><h2>${esc(label(w))} won</h2><p>Take one card of your choice from the cards ${esc(label(S.over.loser))} played.</p>
      <div class="grid">${opts.map((no) => `<button class="pocket card" data-act="claim" data-no="${no}">${face(no)}</button>`).join("")}</div>
      ${opts.length ? "" : `<p>${esc(label(S.over.loser))} played nothing, so there's nothing to take.</p><div class="btns"><button data-act="new" class="go">New contest</button></div>`}</div>`;
  }
  if (S.over && S.over.claimed !== null && !ui.claimSeen) {
    return `<div class="box"><h2>${esc(label(S.over.winner))} takes ${esc(D.card(S.over.claimed).n)}</h2><div class="one">${face(S.over.claimed)}</div>
      <div class="btns"><button data-act="seen">Back to the table</button><button data-act="new" class="go">New contest</button></div></div>`;
  }
  if (ui.handover && !S.over) {
    const x = A(), o = D.otherOf(x);
    const what = S.step === 1 ? (S.passed[o] ? `${esc(label(o))} passed this turn.` : `${esc(label(o))} placed ${S.pending[o].length} card${S.pending[o].length === 1 ? "" : "s"} face down.`) : `Turn ${S.turn}: ${esc(label(x))} goes first.`;
    return `<div class="box"><h2>${esc(label(x))}'s move</h2><p>${what}</p><p>Give the screen to ${esc(label(x))}.</p>
      <div class="btns"><button data-act="look" class="go">I'm ${esc(label(x))}: show my binder</button></div></div>`;
  }
  return "";
}

function render() {
  document.querySelectorAll("#stages button").forEach((b) => b.classList.toggle("on", b.dataset.stage === stage));
  $("stages").title = S.stage !== stage ? `This contest uses ${S.stage}-game binders; the next one uses ${stage}-game binders.` : "Binders for the next contest";
  const st = `<b>${esc(S.stage[0].toUpperCase() + S.stage.slice(1))}</b> binders · `;
  $("status").innerHTML = S.over ? st + `contest over: <b>${esc(label(S.over.winner))}</b> won${S.over.conceded ? ` (${esc(label(S.over.loser))} conceded)` : ` ${S.wins[S.over.winner]}–${S.wins[S.over.loser]}`}`
    : st + `round ${S.round} · turn ${S.turn} of ${D.TURNS} · rounds won ${S.wins[0]}–${S.wins[1]}`;
  $("undoBtn").disabled = !undo.length;
  $("side1").innerHTML = sideHTML(1); $("side0").innerHTML = sideHTML(0);
  $("bar").innerHTML = barHTML(); $("panel").innerHTML = panelHTML();
  const o = overlayHTML(); $("overlay").innerHTML = o; $("overlay").hidden = !o;
  if (o) $("preview").hidden = true;
}

document.addEventListener("click", (e) => {
  const t = e.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act, d = t.dataset;
  if (a === "stage") { stage = d.stage; store.set("bd:stage", stage); render(); return; }
  if (a === "new") { if (S.over || confirm("Start a new contest? This one ends.")) fresh(); return; }
  if (a === "undo") { if (undo.length) { S = JSON.parse(undo.pop()); ui.sel = ui.tableSel = null; save(); render(); } return; }
  if (a === "rules") { ui.rules = true; render(); return; }
  if (a === "close") { ui.rules = false; ui.voidOf = null; render(); return; }
  if (a === "look") { ui.handover = false; render(); return; }
  if (a === "seen") { ui.claimSeen = true; render(); return; }
  if (a === "void") { ui.voidOf = +d.side; render(); return; }
  if (a === "unvoid") { const x = ui.voidOf; return act(() => D.fromVoid(S, x, +d.no)); }
  if (a === "claim") { ui.claimSeen = false; return act(() => D.claim(S, +d.no)); }
  if (S.over || ui.handover) return;
  if (a === "bcard") { ui.sel = ui.sel === +d.no ? null : +d.no; ui.tableSel = null; render(); return; }
  if (a === "tcard") {
    const at = D.locate(S, d.id); if (!at || ui.sel !== null) return;
    if (at.t.down) { if (at.t.owner === A()) return act(() => D.unplace(S, d.id)); return; }
    ui.tableSel = ui.tableSel === d.id ? null : d.id; render(); return;
  }
  if (a === "cancel") { ui.sel = ui.tableSel = null; render(); return; }
  if (a === "slot") { if (ui.sel !== null && +d.side === A()) { const no = ui.sel; return act(() => D.place(S, no, +d.w, +d.k)); } return; }
  if (a === "ret") { const id = ui.tableSel; return act(() => D.returnCard(S, id)); }
  if (a === "tovoid") { const id = ui.tableSel; return act(() => D.toVoid(S, id)); }
  if (a === "addw") return act(() => D.addWorld(S, +d.side));
  if (a === "lock") return act(() => D.lock(S));
  if (a === "concede") { if (confirm(`${label(A())} concedes the contest?`)) { const x = A(); act(() => D.concede(S, x)); } return; }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") { ui.sel = ui.tableSel = null; ui.rules = false; ui.voidOf = null; render(); } });

// Hover a card to see it large.
document.addEventListener("mouseover", (e) => {
  const t = e.target.closest("[data-no]"), pv = $("preview");
  if (!t || !t.closest(".tc, .pocket") || !$("overlay").hidden) { pv.hidden = true; return; }
  const no = +t.dataset.no, c = D.card(no);
  pv.innerHTML = `${face(no)}<div class="cap"><b>${esc(c.n)}</b> · level ${c.lv} · ${RWORD[c.r]} · ${esc(pipWords(no))}</div>`; pv.hidden = false;
});

try { if (!S || !S.P || S.P.length !== 2 || !S.pending) S = null; } catch { S = null; }
if (!S) fresh(); else { ui.handover = !S.over; render(); }
