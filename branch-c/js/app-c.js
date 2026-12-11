// Branch C sandbox table: two players on one screen, rules by hand except what Cam has settled (see state-c.js).
import * as C from "./state-c.js";
import { face, back, pipWords, RWORD } from "./face-c.js";

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* the table works without storage */ } },
};

let stage = store.get("bc:stage", "mid");
let S = store.get("bc:state", null);
let undo = [];
const ui = { sel: null, tableSel: null, moving: false, down: false, rules: false, voidOf: null };

function fresh() {
  S = C.newContest({ stage, first: Math.random() < 0.5 ? 0 : 1 });
  undo = []; Object.assign(ui, { sel: null, tableSel: null, moving: false, down: false, voidOf: null });
  save(); render();
}
const save = () => store.set("bc:state", S);
function act(f) {
  const snap = JSON.stringify(S);
  if (f()) { undo.push(snap); if (undo.length > 60) undo.shift(); }
  ui.sel = null; ui.tableSel = null; ui.moving = false;
  save(); render();
}

const A = () => S.active;
const label = (x) => S.P[x].name;
// Same screen: the player whose turn it is sees their own face-down cards; everyone else sees the back.
const shows = (t) => !t.down || t.owner === A();

function cardHTML(t, cls = "") {
  const seen = shows(t);
  return `<button class="tc ${cls} ${t.down ? "down" : ""} own${t.owner}" data-act="tcard" data-id="${t.id}" ${seen ? `data-no="${t.no}"` : ""} aria-label="${seen ? esc(C.card(t.no).n) : "a face-down card"}${t.down ? " (face down)" : ""}">${seen ? face(t.no) : back()}${t.down && seen ? '<span class="tag">face down</span>' : ""}</button>`;
}
function sideHTML(x) {
  const p = S.P[x], on = A() === x && !S.over;
  const worlds = p.worlds.map((w, wi) => `<div class="world" aria-label="${esc(label(x))}'s world ${wi + 1}">${w.map((t, k) => {
    if (t) return cardHTML(t, ui.tableSel === t.id ? "sel" : "");
    const target = ui.sel !== null || ui.moving;
    return `<button class="slot ${target ? "target" : ""}" data-act="slot" data-side="${x}" data-w="${wi}" data-k="${k}" aria-label="empty place"${target ? "" : " tabindex=-1"}></button>`;
  }).join("")}</div>`).join("");
  const over = p.plays > S.limit ? " over" : "";
  return `<div class="who p${x + 1} ${on ? "on" : ""}"><span class="nm">${esc(label(x))}</span>
    <span class="pts">Rounds won <b>${S.wins[x]}</b> · plays this round <b class="${over}">${p.plays}</b>/${S.limit} · binder ${p.binder.length} · <button class="link" data-act="void" data-side="${x}">void ${p.voidPile.length}</button></span></div>
    <div class="worlds">${worlds}<button class="addw" data-act="addw" data-side="${x}" title="Start another 2×2 world">+ world</button></div>`;
}

function barHTML() {
  if (S.over) return `<div class="say"><b>${esc(label(S.over.winner))}</b> won the contest${S.over.conceded ? ` (${esc(label(S.over.loser))} conceded)` : ""}.</div><div class="btns"><button data-act="new" class="go">New contest</button></div>`;
  if (ui.tableSel) {
    const at = C.locate(S, ui.tableSel), nm = shows(at.t) ? C.card(at.t.no).n : "this card";
    if (ui.moving) return `<div class="say">Choose an empty place for <b>${esc(nm)}</b>.</div><div class="btns"><button data-act="cancel">Cancel</button></div>`;
    return `<div class="say"><b>${esc(nm)}</b> (${esc(label(at.t.owner))}'s card)</div><div class="btns">
      <button data-act="flip">Turn face ${at.t.down ? "up" : "down"}</button><button data-act="ret">Return to ${esc(label(at.t.owner))}'s binder</button>
      <button data-act="tovoid">To the void</button><button data-act="move">Move</button><button data-act="cancel">Cancel</button></div>`;
  }
  if (ui.sel !== null) return `<div class="say">Choose an empty place for <b>${esc(C.card(ui.sel).n)}</b>, in any world${ui.down ? ", face down" : ""}.</div><div class="btns"><button data-act="cancel">Cancel</button></div>`;
  return `<div class="say">Round <b>${S.round}</b> · <b>${esc(label(A()))}</b>'s turn</div><div class="btns">
    <button data-act="end" class="go">End turn</button>
    <span class="grp">Round won by <button data-act="round" data-w="0">${esc(label(0))}</button><button data-act="round" data-w="1">${esc(label(1))}</button><button data-act="round" data-w="-1">Tie</button></span>
    <button data-act="concede" class="warn">${esc(label(A()))} concedes</button></div>`;
}

function panelHTML() {
  const x = A(), b = S.P[x].binder, pages = Math.max(1, Math.ceil(b.length / 4));
  const touch = matchMedia("(hover: none)").matches;
  const pocket = (no) => no === undefined ? '<div class="pocket"></div>'
    : `<button class="pocket card ${ui.sel === no ? "sel" : ""}" data-act="bcard" data-no="${no}" aria-label="${esc(C.card(no).n)}, ${pipWords(no)}">${face(no)}</button>`;
  const page = (i) => `<div class="page"><div class="pg">${[0, 1, 2, 3].map((k) => pocket(b[i * 4 + k])).join("")}</div><div class="pno">page ${i + 1}</div></div>`;
  return `<h2>${esc(label(x))}'s binder <span>${b.length} cards, ${pages} page${pages === 1 ? "" : "s"}</span></h2>
    <p class="hint">${S.over ? "The contest is over." : `${touch ? "Tap" : "Click"} a card, then an empty place in any world.${touch ? "" : " Hover a card to see it large."}`}</p>
    <label class="down"><input type="checkbox" data-act="down" ${ui.down ? "checked" : ""} ${S.over ? "disabled" : ""}> Play face down</label>
    <div class="book">${Array.from({ length: pages }, (_, i) => page(i)).join("")}</div>
    <h3>What happened, latest first</h3><ul class="log">${S.log.slice(0, 40).map((l) => `<li>${esc(l)}</li>`).join("")}</ul>`;
}

function overlayHTML() {
  if (ui.rules) return `<div class="box"><h2>How this table works</h2>
    <p>Two players, one screen. The table keeps the rules that are settled; you agree on everything else as you play.</p>
    <h3>The table keeps these</h3><ul>
      <li>Single-sided cards: the 86 locked landscapes, with their locked paintings.</li>
      <li>2×2 worlds: four places each. Start another world with “+ world”.</li>
      <li>An open binder of 15 to 24 cards. No drawing: play any card in your binder, any turn.</li>
      <li>One binder for all rounds, and a void.</li>
      <li>Returns go only to the card's owner's binder.</li>
      <li>The stake: the winner takes one card of their choice from the cards the loser played.</li>
      <li>Concede any time; it pays as if you lost.</li></ul>
    <h3>You decide these between you</h3><ul>
      <li>Who wins a round: there's no scoring yet. Use “Round won by”.</li>
      <li>How many cards a turn, and plays per round: the counter shows 5 and never stops you.</li>
      <li>Whether to play face down, and when to turn a card face up.</li>
      <li>Anything a card does: the cards have no rules text yet.</li></ul>
    <h3>Placeholders</h3><ul>
      <li>Pips and rarities come from the Nov 23 pool.</li>
      <li>Binders: early 15 (thirteen with one pip or none, two with two), mid 20, late 24 from the whole pool. Copies can turn up in both binders.</li>
      <li>Best of three. Cards still on the table at the end of a round go to their owner's void.</li>
      <li>On one screen, the player whose turn it is sees their own face-down cards.</li></ul>
    <div class="btns"><button data-act="close" class="go">Close</button></div></div>`;
  if (ui.voidOf !== null) {
    const v = S.P[ui.voidOf].voidPile;
    return `<div class="box wide"><h2>${esc(label(ui.voidOf))}'s void <span>${v.length}</span></h2>
      <p>${v.length ? "Click a card to put it back in its owner's binder, by hand." : "Empty."}</p>
      <div class="grid">${v.map((no) => `<button class="pocket card" data-act="unvoid" data-no="${no}" ${S.over ? "disabled" : ""}>${face(no)}</button>`).join("")}</div>
      <div class="btns"><button data-act="close" class="go">Close</button></div></div>`;
  }
  if (S.over && S.over.claimed === null) {
    const w = S.over.winner, opts = C.claimable(S);
    return `<div class="box wide"><h2>${esc(label(w))} won</h2><p>Take one card of your choice from the cards ${esc(label(S.over.loser))} played.</p>
      <div class="grid">${opts.map((no) => `<button class="pocket card" data-act="claim" data-no="${no}">${face(no)}</button>`).join("")}</div>
      ${opts.length ? "" : `<p>${esc(label(S.over.loser))} played nothing, so there's nothing to take.</p><div class="btns"><button data-act="new" class="go">New contest</button></div>`}</div>`;
  }
  if (S.over && S.over.claimed !== null && !ui.claimSeen) {
    return `<div class="box"><h2>${esc(label(S.over.winner))} takes ${esc(C.card(S.over.claimed).n)}</h2><div class="one">${face(S.over.claimed)}</div>
      <div class="btns"><button data-act="seen">Back to the table</button><button data-act="new" class="go">New contest</button></div></div>`;
  }
  return "";
}

function render() {
  document.querySelectorAll("#stages button").forEach((b) => b.classList.toggle("on", b.dataset.stage === stage));
  $("stages").title = S.stage !== stage ? `This contest uses ${S.stage}-game binders; the next one uses ${stage}-game binders.` : "Binders for the next contest";
  const st = `<b>${esc(S.stage[0].toUpperCase() + S.stage.slice(1))}</b> binders · `;
  $("status").innerHTML = S.over ? st + `contest over: <b>${esc(label(S.over.winner))}</b> won${S.over.conceded ? ` (${esc(label(S.over.loser))} conceded)` : ` ${S.wins[S.over.winner]}–${S.wins[S.over.loser]}`}`
    : st + `round ${S.round} · rounds won ${S.wins[0]}–${S.wins[1]}`;
  $("undoBtn").disabled = !undo.length;
  $("side1").innerHTML = sideHTML(1); $("side0").innerHTML = sideHTML(0);
  $("bar").innerHTML = barHTML(); $("panel").innerHTML = panelHTML();
  const o = overlayHTML(); $("overlay").innerHTML = o; $("overlay").hidden = !o;
  if (o) $("preview").hidden = true;
}

document.addEventListener("click", (e) => {
  const t = e.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act, d = t.dataset;
  if (a === "stage") { stage = d.stage; store.set("bc:stage", stage); render(); return; }
  if (a === "new") { if (S.over || confirm("Start a new contest? This one ends.")) { ui.claimSeen = false; fresh(); } return; }
  if (a === "undo") { if (undo.length) { S = JSON.parse(undo.pop()); ui.sel = ui.tableSel = null; ui.moving = false; save(); render(); } return; }
  if (a === "rules") { ui.rules = true; render(); return; }
  if (a === "close") { ui.rules = false; ui.voidOf = null; render(); return; }
  if (a === "seen") { ui.claimSeen = true; render(); return; }
  if (a === "void") { ui.voidOf = +d.side; render(); return; }
  if (a === "unvoid") { const x = ui.voidOf; return act(() => C.fromVoid(S, x, +d.no)); }
  if (a === "claim") { ui.claimSeen = false; return act(() => C.claim(S, +d.no)); }
  if (S.over) return;
  if (a === "down") { ui.down = t.checked; return; }
  if (a === "bcard") { ui.sel = ui.sel === +d.no ? null : +d.no; ui.tableSel = null; ui.moving = false; render(); return; }
  if (a === "tcard") { if (ui.sel !== null || ui.moving) return; ui.tableSel = ui.tableSel === d.id ? null : d.id; render(); return; }
  if (a === "cancel") { ui.sel = ui.tableSel = null; ui.moving = false; render(); return; }
  if (a === "slot") {
    if (ui.sel !== null) { const no = ui.sel, down = ui.down; return act(() => C.play(S, A(), no, +d.side, +d.w, +d.k, down)); }
    if (ui.moving) { const id = ui.tableSel; return act(() => C.move(S, id, +d.side, +d.w, +d.k)); }
    return;
  }
  if (a === "flip") { const id = ui.tableSel; return act(() => C.flip(S, id)); }
  if (a === "ret") { const id = ui.tableSel; return act(() => C.returnCard(S, id)); }
  if (a === "tovoid") { const id = ui.tableSel; return act(() => C.toVoid(S, id)); }
  if (a === "move") { ui.moving = true; render(); return; }
  if (a === "addw") return act(() => C.addWorld(S, +d.side));
  if (a === "end") return act(() => C.endTurn(S));
  if (a === "round") { const w = +d.w; return act(() => C.endRound(S, w)); }
  if (a === "concede") { if (confirm(`${label(A())} concedes the contest?`)) { const x = A(); act(() => C.concede(S, x)); } return; }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") { ui.sel = ui.tableSel = null; ui.moving = false; ui.rules = false; ui.voidOf = null; render(); } });

// Hover a card to see it large.
document.addEventListener("mouseover", (e) => {
  const t = e.target.closest("[data-no]"), pv = $("preview");
  if (!t || !t.closest(".tc, .pocket") || !$("overlay").hidden) { pv.hidden = true; return; }
  const no = +t.dataset.no, c = C.card(no);
  pv.innerHTML = `${face(no)}<div class="cap"><b>${esc(c.n)}</b> · ${RWORD[c.r]} · ${esc(pipWords(no))}</div>`; pv.hidden = false;
});

try { if (!S || !S.P || S.P.length !== 2) S = null; } catch { S = null; }
if (!S) fresh(); else render();
