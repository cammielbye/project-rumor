// Rumor, Branch D table, played on two phones (or computers) linked by a code or a link you text. Cam (Dec 17):
// "Passing the phone back and forth is going to be a bad experience, I think this game just isnt suited for it. Lets
// assume the shared link is how every test will be played and design with that in mind." The one-phone mode's code is
// still here but nothing opens it. The rules are in state-d.js; anything a card does is still up to the
// players (the cards have no rules text yet).
import * as D from "./state-d.js";
import { face, back, pipWords, RWORD } from "./face-d.js";
import { createNet, peerOptionsFromUrl } from "./net-d.js";

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* the table works without storage */ } },
  del(k) { try { localStorage.removeItem(k); } catch { /* fine */ } },
};
const params = new URLSearchParams(location.search);

// mode: null (the start screen), "pass" (one phone), "host" or "guest" (two phones)
let mode = null, S = null, undo = [], stage = store.get("bd:stage", "mid");
const F = { net: null, room: null, status: "", linked: false };
// screen: on a phone the table and the binder are two screens (Cam, Dec 16: "the binder and the table should be two different UIs, its too small a screen to share")
const ui = { sel: null, view: null, rules: false, voidOf: null, handover: true, claimSeen: false, join: false, screen: "table" };

const online = () => mode === "host" || mode === "guest";
const me = () => (mode === "host" ? 0 : mode === "guest" ? 1 : D.active(S));
const myMove = () => !!S && !S.over && (!online() || D.active(S) === me());
// Names: on two phones, "You" and "Them" label the sides; sentences use "You"/"They" with matching verbs.
const name = (x) => (online() ? (x === me() ? "You" : "Them") : S.P[x].name);
const subj = (x) => (online() ? (x === me() ? "You" : "They") : S.P[x].name);
const nameOf = (x) => (online() ? (x === me() ? "you" : "they") : S.P[x].name);
const v = (x, one, many) => (online() ? many : one); // "goes"/"go": on two phones both "You" and "They" take the plural verb

// ---- starting -------------------------------------------------------------------------------------------------
function startPass(resume) {
  stop(); mode = "pass";
  S = resume || D.newContest({ stage, first: Math.random() < 0.5 ? 0 : 1 });
  undo = []; Object.assign(ui, { sel: null, view: null, voidOf: null, handover: !S.over, claimSeen: false, join: false });
  save(); render();
}
const code = () => Array.from({ length: 4 }, () => "ABCDEFGHJKLMNPQRSTUVWXYZ"[Math.floor(Math.random() * 24)]).join("");
function startHost(resume) {
  stop(); mode = "host";
  F.room = (resume && resume.room) || code();
  S = (resume && resume.S) || D.newContest({ stage, first: Math.random() < 0.5 ? 0 : 1, names: ["Host", "Guest"] });
  Object.assign(ui, { sel: null, view: null, voidOf: null, handover: false, claimSeen: false, join: false });
  connect("host"); save(); render();
}
function startGuest(room) {
  stop(); mode = "guest"; F.room = room.toUpperCase(); S = null;
  history.replaceState(null, "", `${location.pathname}?join=${F.room}${params.get("net") === "local" ? "&net=local" : ""}`); // a refresh rejoins
  Object.assign(ui, { sel: null, view: null, voidOf: null, handover: false, claimSeen: false, join: false });
  connect("guest"); render();
}
const STATUS = { waiting: "Waiting for the other phone to join.", linked: "Linked.", unlinked: "The other phone dropped off. Waiting for it to come back.", connecting: "Connecting…", "host-missing": "Can't find that table yet. Still trying…", "busy-id": "Reopening the table…", "broker-lost": "Lost the internet for a moment. Reconnecting…" };
function connect(role) {
  F.linked = false; F.status = role === "host" ? "Starting the table…" : "Looking for the table…";
  F.net = createNet({
    mode: role, room: F.room, peerOptions: peerOptionsFromUrl(params), local: params.get("net") === "local",
    onStatus: (st) => {
      F.status = st.kind === "error" ? `Connection trouble (${st.message || "unknown"}). Check both phones are online.` : STATUS[st.kind] || F.status;
      if (st.kind === "linked") F.linked = true;
      if (st.kind === "unlinked" || st.kind === "error") F.linked = false;
      render();
    },
    onMessage: (m) => {
      if (!m || typeof m !== "object") return;
      if (mode === "host") {
        if (m.type === "_linked") return sendState();
        if (m.type === "act") { if (D.apply(S, 1, m.a)) { save(); render(); } sendState(); }
      } else if (mode === "guest") {
        if (m.type === "state" && m.v && m.v.P) { const was = S; S = m.v; if (was && was.over && !S.over) ui.claimSeen = false; render(); }
        if (m.type === "busy") { F.status = "That table already has two players."; render(); }
      }
    },
  });
}
const sendState = () => F.net && F.net.send({ type: "state", v: D.viewFor(S, 1) });
function stop() { if (F.net && F.net.close) F.net.close(); F.net = null; F.linked = false; F.status = ""; }
function save() {
  if (mode === "pass") store.set("bd:pass", S);
  if (mode === "host") store.set("bd:host", { room: F.room, S });
}

// ---- acting ---------------------------------------------------------------------------------------------------
function act(a, seat = me()) {
  const keep = a.t === "addWorld" ? ui.sel : null; // starting another world keeps the card you picked
  if (mode === "guest") { F.net && F.net.send({ type: "act", a }); ui.sel = keep; ui.view = null; render(); return; }
  const snap = JSON.stringify(S), who = D.active(S), step = S.step, turn = S.turn;
  if (!D.apply(S, seat, a)) { render(); return; }
  if (mode === "pass") {
    undo.push(snap); if (undo.length > 60) undo.shift();
    // Undo reaches only your own placements this move, so nobody steps back into the other player's hidden cards.
    if (S.over || D.active(S) !== who || S.step !== step || S.turn !== turn) undo = [];
    if (!S.over && D.active(S) !== who) ui.handover = true;
  }
  ui.sel = keep; ui.view = null;
  save(); if (mode === "host") sendState(); render();
}

// ---- drawing --------------------------------------------------------------------------------------------------
const seen = (t) => !!t.no && (!t.down || (t.owner === me() && (online() || !ui.handover)));
function cardHTML(t) {
  const v = seen(t);
  return `<button class="tc ${t.down ? "down" : ""} own${t.owner}" data-act="tcard" data-id="${t.id}" ${v ? `data-no="${t.no}"` : ""} aria-label="${v ? esc(D.card(t.no).n) : "a face-down card"}${t.down ? " (face down)" : ""}">${v ? face(t.no) : back()}${t.down && v && myMove() ? '<span class="tag">face down</span>' : ""}</button>`;
}
function sideHTML(x) {
  const p = S.P[x], mine = myMove() && x === me() && !(mode === "pass" && ui.handover);
  const worlds = p.worlds.map((w, wi) => {
    const pts = D.worldPoint(w), pips = D.worldPips(w);
    const note = pts ? '<span class="wn ok">balanced · 1 point</span>' : pips > 4 ? `<span class="wn bad">${pips} pips · unbalanced</span>` : pips ? `<span class="wn">${pips} of 4 pips</span>` : "";
    return `<div class="worldwrap"><div class="world" aria-label="${esc(name(x))}'s world ${wi + 1}">${w.map((t, k) => {
      if (t) return cardHTML(t);
      const target = mine && ui.sel !== null;
      return `<button class="slot ${target ? "target" : ""}" data-act="slot" data-side="${x}" data-w="${wi}" data-k="${k}" aria-label="empty place"${target ? "" : " tabindex=-1"}></button>`;
    }).join("")}</div>${note}</div>`;
  }).join("");
  const lead = S.lead === x && !S.over ? ` <span class="first">${online() ? "first this turn" : "goes first"}</span>` : "";
  const on = !S.over && D.active(S) === x;
  return `<div class="who p${x + 1} ${on ? "on" : ""}"><span class="nm">${esc(name(x))}</span>${lead}
    <span class="pts">points <b>${D.points(S, x)}</b> · rounds <b>${S.wins[x]}</b> · binder ${p.binder.length} · <button class="link" data-act="void" data-side="${x}">void ${p.voidPile.length}</button></span></div>
    <div class="worlds">${worlds}${mine ? `<button class="addw" data-act="addw" title="Start another 2×2 world">+ world</button>` : ""}</div>`;
}

function barHTML() {
  if (S.over) return `<div class="say"><b>${esc(subj(S.over.winner))}</b> won the contest${S.over.conceded ? ` (${esc(nameOf(S.over.loser))} conceded)` : ""}.</div>${mode !== "guest" ? '<div class="btns"><button data-act="menu" class="go">New contest</button></div>' : ""}`;
  if (S.between) {
    const r = S.rounds[S.rounds.length - 1], w = r.winner;
    const res = w < 0 ? `Round ${S.round} is a draw, ${r.points[0]}–${r.points[1]} in world points.` : `<b>${esc(subj(w))}</b> won round ${S.round}, ${r.points[w]}–${r.points[D.otherOf(w)]} in world points${r.points[0] === r.points[1] ? `, with fewer places (${r.places[w]} to ${r.places[D.otherOf(w)]})` : ""}.`;
    return `<div class="say">${res} Rounds ${S.wins[me()]}–${S.wins[D.otherOf(me())]}.</div><div class="btns"><button data-act="next" class="go">Next round</button></div>`;
  }
  const x = D.active(S), o = D.otherOf(x);
  const head = `Round <b>${S.round}</b> · turn <b>${S.turn}</b> of ${D.TURNS}`;
  if (mode === "pass" && ui.handover) return `<div class="say">${head} · <b>${esc(name(x))}</b>'s move</div>`;
  if (!myMove()) return `<div class="say">${head} · waiting for <b>${online() ? "them" : esc(name(x))}</b>…</div><div class="btns phone"><button data-act="screen" data-to="binder">Binder</button></div>`;
  const theirs = S.step === 1 ? (S.passed[o] ? `${esc(subj(o))} passed. ` : `${esc(subj(o))} placed ${S.pending[o].length} face down. `) : "";
  const used = D.budgetUsed(S, x), n = S.pending[x].length;
  const sel = ui.sel !== null ? D.card(ui.sel) : null;
  return `<div class="say">${theirs}${head} · levels <b>${used}</b> of ${S.turn}${sel ? `<br><b>${esc(sel.n)}</b> · level ${sel.lv} · ${esc(pipWords(sel.no))}: tap an empty place` : D.budgetLeft(S, x) > 0 ? '<span class="nudge"> · pick a card from your binder</span>' : ""}</div><div class="btns">
    <button data-act="screen" data-to="binder" class="phone">Binder</button>
    <button data-act="lock" class="go">${n ? `Lock in ${n}` : "Pass this turn"}</button>
    <button data-act="concede" class="warn">Concede</button></div>`;
}

function panelHTML() {
  if (mode === "pass" && ui.handover && !S.over) return `<h2>${esc(name(D.active(S)))}'s binder <span>hidden</span></h2><p class="hint">Hand the phone to ${esc(name(D.active(S)))}.</p>${logHTML()}`;
  const x = me(), b = S.P[x].binder, pages = Math.max(1, Math.ceil(b.length / 4));
  const can = myMove(), left = can ? D.budgetLeft(S, x) : 0;
  const pocket = (no) => {
    if (no === undefined) return '<div class="pocket"></div>';
    const fits = can && D.card(no).lv <= left;
    return `<button class="pocket card ${ui.sel === no ? "sel" : ""} ${fits ? "" : "dim"}" data-act="bcard" data-no="${no}" aria-label="${esc(D.card(no).n)}, level ${D.card(no).lv}, ${pipWords(no)}">${face(no)}</button>`;
  };
  const page = (i) => `<div class="page"><div class="pg">${[0, 1, 2, 3].map((k) => pocket(b[i * 4 + k])).join("")}</div><div class="pno">page ${i + 1}</div></div>`;
  const hint = S.over ? "The contest is over." : can ? `Levels left this turn: <b>${left}</b>. Tap a card, then an empty place in your world; it goes face down. Tap a card again to see it large.` : "Not your move. Tap a card to see it large.";
  return `<button data-act="screen" data-to="table" class="phone back">Back to the table</button><h2>${online() ? "Your" : esc(name(x)) + "'s"} binder <span>${b.length} cards</span></h2><p class="hint">${hint}</p>
    <div class="book">${Array.from({ length: pages }, (_, i) => page(i)).join("")}</div>${logHTML()}`;
}
// On two phones the log says You and They, not Host and Guest.
function told(l) {
  if (!online()) return l;
  const mine = S.P[me()].name, theirs = S.P[D.otherOf(me())].name, who = (n) => (n === mine ? "You" : "They");
  return l.replace(new RegExp(`\\b(${mine}|${theirs}) goes first`, "g"), (_, n) => `${who(n)} go first`)
    .replace(new RegExp(`\\b(${mine}|${theirs})\\b`, "g"), (n) => who(n)).replace(/ from You\b/g, " from you").replace(/ from They\b/g, " from them");
}
const logHTML = () => `<h3>What happened, latest first</h3><ul class="log">${S.log.slice(0, 40).map((l) => `<li>${esc(told(l))}</li>`).join("")}</ul>`;

const RULES = `<div class="box"><h2>How to play</h2>
  <h3>A turn</h3><ul>
    <li>Every card has a level, 1 to 5. On turn 3 you can play cards whose levels add up to 3: one level 3, a 2 and a 1, or three 1s.</li>
    <li>The player going first places their cards face down where they'll go, or passes. Then the other player does the same. Then every card turns face up.</li>
    <li>Who goes first switches every turn. A pass is only for that turn.</li></ul>
  <h3>A round</h3><ul>
    <li>Five turns. Most world points at the end of turn 5 wins the round.</li>
    <li>A world is 2×2. It scores one point when it's balanced: its pips are exactly four of one element, or exactly one of each. An extra pip spoils it. Start another world with “+ world”.</li>
    <li>A pip with two elements, or the four-element mark, counts as whichever you need.</li>
    <li>On a tie, fewer places on the table wins. Still tied, the round is a draw.</li>
    <li>Best of three. One binder for every round; the round's cards go to the void.</li></ul>
  <h3>Binders and the stake</h3><ul>
    <li>Your binder is open: no drawing, every card is there to choose from.</li>
    <li>The winner takes one card of their choice from the cards the loser played. You can concede any time; it counts as losing.</li></ul>
  <h3>Still rough</h3><ul>
    <li>The cards have no rules text yet. Levels are a first draft.</li></ul>
  <div class="btns"><button data-act="close" class="go">Close</button></div></div>`;

function startHTML() {
  const host = store.get("bd:host", null);
  const st = (k, l, d) => `<button data-act="stage" data-stage="${k}" class="${stage === k ? "on" : ""}">${l}<small>${d}</small></button>`;
  if (ui.join) return `<div class="box"><h2>Join a table</h2><p>Type the four letters from the other phone.</p>
    <input id="joincode" maxlength="4" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="ABCD" aria-label="Table code">
    <p class="err" id="joinerr" aria-live="polite"></p>
    <div class="btns"><button data-act="back">Back</button><button data-act="joingo" class="go">Join</button></div></div>`;
  return `<div class="box start"><h2>Rumor</h2><p class="sub">A two-player contest · Branch D</p>
    <h3>Binders</h3><div class="stages">${st("early", "Early", "15 cards")}${st("mid", "Mid", "20 cards")}${st("late", "Late", "24 cards")}</div>
    <h3>Play</h3>
    <div class="choices">
      <button data-act="host" class="go big">Start a table<small>Then text the link to the other player</small></button>
      <button data-act="join" class="big">Join a table<small>Have a code? Type it in</small></button>
    </div>
    ${host && host.S && !host.S.over ? `<p><button data-act="rehost" class="link">Reopen your two-phone table (${esc(host.room)})</button></p>` : ""}
    <p class="sub"><button data-act="rules" class="link">How to play</button></p></div>`;
}

function overlayHTML() {
  if (ui.rules) return RULES;
  if (!mode) return startHTML();
  if (mode === "host" && !F.linked) {
    const link = `${location.origin}${location.pathname}?join=${F.room}`;
    return `<div class="box"><h2>Table ${esc(F.room)}</h2><p>Text this link to the other player, or have them choose “Join a table” and type <b>${esc(F.room)}</b>.</p>
      <p><code class="link-code">${esc(link)}</code></p><p class="sub" aria-live="polite">${esc(F.status)}</p>
      <div class="btns"><button data-act="menu">Cancel</button><button data-act="share" class="go">${navigator.share ? "Share the link" : "Copy the link"}</button></div><p class="sub" id="copied" aria-live="polite"></p></div>`;
  }
  if (mode === "guest" && (!F.linked || !S)) return `<div class="box"><h2>Joining ${esc(F.room)}</h2><p aria-live="polite">${esc(F.status || "Connecting…")}</p><div class="btns"><button data-act="menu">Cancel</button></div></div>`;
  if (ui.view !== null) {
    const c = D.card(ui.view);
    return `<div class="box"><div class="one">${face(ui.view)}</div><p class="cap"><b>${esc(c.n)}</b> · level ${c.lv} · ${RWORD[c.r]} · ${esc(pipWords(c.no))}</p><div class="btns"><button data-act="close" class="go">Close</button></div></div>`;
  }
  if (ui.voidOf !== null) {
    const v = S.P[ui.voidOf].voidPile;
    return `<div class="box wide"><h2>${online() && ui.voidOf === me() ? "Your" : esc(name(ui.voidOf)) + "'s"} void <span>${v.length}</span></h2>
      <p>${v.length ? "Cards that have left play." : "Empty."}</p>
      <div class="grid">${v.map((no) => `<div class="pocket card">${face(no)}</div>`).join("")}</div>
      <div class="btns"><button data-act="close" class="go">Close</button></div></div>`;
  }
  if (S.over && S.over.claimed === null) {
    const w = S.over.winner, opts = D.claimable(S), mine = !online() || w === me();
    if (!mine) return ui.claimSeen ? "" : `<div class="box"><h2>They won</h2><p>They're choosing one of the cards you played to take.</p><div class="btns"><button data-act="seen">Back to the table</button></div></div>`;
    return `<div class="box wide"><h2>${esc(subj(w))} won</h2><p>Take one card of your choice from the cards ${esc(nameOf(S.over.loser))} played.</p>
      <div class="grid">${opts.map((no) => `<button class="pocket card" data-act="claim" data-no="${no}">${face(no)}</button>`).join("")}</div>
      ${opts.length ? "" : `<p>Nothing was played, so there's nothing to take.</p><div class="btns"><button data-act="menu" class="go">New contest</button></div>`}</div>`;
  }
  if (S.over && D.nothingTaken(S) && !ui.claimSeen) {
    return `<div class="box"><h2>${esc(subj(S.over.winner))} won</h2><p>Nothing was played, so there's nothing to take.</p>
      <div class="btns"><button data-act="seen">Back to the table</button>${mode !== "guest" ? '<button data-act="menu" class="go">New contest</button>' : ""}</div></div>`;
  }
  if (S.over && S.over.claimed && !ui.claimSeen) {
    return `<div class="box"><h2>${esc(subj(S.over.winner))} ${v(S.over.winner, "takes", "take")} ${esc(D.card(S.over.claimed).n)}</h2><div class="one">${face(S.over.claimed)}</div>
      <div class="btns"><button data-act="seen">Back to the table</button>${mode !== "guest" ? '<button data-act="menu" class="go">New contest</button>' : ""}</div></div>`;
  }
  if (mode === "pass" && ui.handover && !S.over) {
    const x = D.active(S), o = D.otherOf(x);
    const what = S.step === 1 ? (S.passed[o] ? `${esc(name(o))} passed this turn.` : `${esc(name(o))} placed ${S.pending[o].length} card${S.pending[o].length === 1 ? "" : "s"} face down.`) : `Turn ${S.turn}: ${esc(name(x))} goes first.`;
    return `<div class="box"><h2>${esc(name(x))}'s move</h2><p>${what}</p><p>Hand the phone to ${esc(name(x))}.</p>
      <div class="btns"><button data-act="look" class="go">I'm ${esc(name(x))}: show my binder</button></div></div>`;
  }
  return "";
}

function render() {
  const o = overlayHTML();
  $("overlay").innerHTML = o; $("overlay").hidden = !o;
  $("preview").hidden = true;
  if (!S || !mode) { $("status").innerHTML = ""; for (const id of ["side0", "side1", "bar", "panel"]) $(id).innerHTML = ""; $("undoBtn").hidden = true; $("menuBtn").hidden = true; return; }
  // your own side is always at the bottom; on one phone that is whoever is moving
  const bottom = online() || !S.over ? me() : 0, top = D.otherOf(bottom);
  $("status").innerHTML = (S.over ? `contest over · ${esc(nameOf(S.over.winner))} won` : `round ${S.round} · turn ${S.turn}/${D.TURNS} · rounds ${S.wins[bottom]}–${S.wins[top]}`) + (online() ? ` · table ${esc(F.room)}${F.linked ? "" : " · <b>not linked</b>"}` : "");
  $("undoBtn").hidden = mode !== "pass"; $("undoBtn").disabled = !undo.length; $("menuBtn").hidden = false;
  $("side1").innerHTML = sideHTML(top); $("side0").innerHTML = sideHTML(bottom);
  $("bar").innerHTML = barHTML(); $("panel").innerHTML = panelHTML();
  document.body.dataset.screen = mode === "pass" && ui.handover ? "table" : ui.screen;
}

// ---- input ----------------------------------------------------------------------------------------------------
document.addEventListener("click", (e) => {
  const t = e.target.closest("[data-act]"); if (!t) return;
  const a = t.dataset.act, d = t.dataset;
  if (a === "stage") { stage = d.stage; store.set("bd:stage", stage); render(); return; }
  if (a === "pass") return startPass();
  if (a === "resume") return startPass(store.get("bd:pass", null));
  if (a === "host") { store.del("bd:host"); return startHost(); }
  if (a === "rehost") return startHost(store.get("bd:host", null));
  if (a === "join") { ui.join = true; render(); setTimeout(() => $("joincode") && $("joincode").focus(), 50); return; }
  if (a === "back") { ui.join = false; render(); return; }
  if (a === "joingo") { const c = ($("joincode").value || "").trim().toUpperCase(); if (!/^[A-Z]{4}$/.test(c)) { $("joinerr").textContent = "Type the four letters shown on the other phone."; return; } return startGuest(c); }
  if (a === "menu") {
    if (S && !S.over && mode === "guest" && !confirm("Leave this table?")) return;
    if (S && !S.over && mode !== "guest" && !confirm("Leave this contest? You can carry it on later from the start screen.")) return;
    mode = null; S = null; stop(); ui.join = false; history.replaceState(null, "", location.pathname); render(); return;
  }
  if (a === "share") {
    const link = `${location.origin}${location.pathname}?join=${F.room}`;
    if (navigator.share) navigator.share({ title: "Rumor", text: `Join my Rumor table (${F.room}):`, url: link }).catch(() => {});
    else navigator.clipboard?.writeText(link).then(() => { $("copied").textContent = "Copied."; }, () => { $("copied").textContent = "Select the link above and copy it."; });
    return;
  }
  if (a === "undo") { if (mode === "pass" && undo.length) { S = JSON.parse(undo.pop()); ui.sel = null; save(); render(); } return; }
  if (a === "rules") { ui.rules = true; render(); return; }
  if (a === "screen") { ui.screen = d.to === "binder" ? "binder" : "table"; render(); scrollTo(0, 0); return; }
  if (a === "close") { ui.rules = false; ui.voidOf = null; ui.view = null; render(); return; }
  if (a === "look") { ui.handover = false; render(); return; }
  if (a === "seen") { ui.claimSeen = true; render(); return; }
  if (!S) return;
  if (a === "void") { ui.voidOf = +d.side; render(); return; }
  if (a === "claim") { ui.claimSeen = false; return act({ t: "claim", no: +d.no }, S.over.winner); }
  if (a === "bcard") {
    const no = +d.no;
    // tap once to pick a card that fits; tap it again (or tap one that doesn't fit) to see it large
    if (ui.sel === no || !myMove() || D.card(no).lv > D.budgetLeft(S, me())) { ui.view = no; if (ui.sel === no) ui.sel = null; render(); return; }
    ui.sel = no; ui.screen = "table"; render(); scrollTo(0, 0); return; // picked: back to the table to choose its place
  }
  if (a === "next") return act({ t: "next" });
  if (S.over || (mode === "pass" && ui.handover)) return;
  if (a === "tcard") {
    const at = D.locate(S, d.id); if (!at) return;
    if (at.t.down) { if (at.t.owner === me() && myMove() && ui.sel === null) act({ t: "unplace", id: d.id }); return; }
    if (at.t.no) { ui.view = at.t.no; render(); }
    return;
  }
  if (a === "slot") { if (ui.sel !== null && +d.side === me() && myMove()) act({ t: "place", no: ui.sel, w: +d.w, k: +d.k }); return; }
  if (a === "addw") return act({ t: "addWorld" });
  if (a === "next") return act({ t: "next" });
  if (a === "lock") return act({ t: "lock" });
  if (a === "concede") { if (confirm("Concede the contest? It counts as losing.")) act({ t: "concede" }); return; }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { ui.sel = null; ui.rules = false; ui.voidOf = null; ui.view = null; render(); }
  if (e.key === "Enter" && $("joincode") && document.activeElement === $("joincode")) document.querySelector('[data-act="joingo"]').click();
});

// Hover a card to see it large (computers only; on a phone, tap).
document.addEventListener("mouseover", (e) => {
  const t = e.target.closest("[data-no]"), pv = $("preview");
  if (!t || !t.closest(".tc, .pocket") || !$("overlay").hidden || matchMedia("(hover: none)").matches) { pv.hidden = true; return; }
  const no = +t.dataset.no, c = D.card(no);
  pv.innerHTML = `${face(no)}<div class="cap"><b>${esc(c.n)}</b> · level ${c.lv} · ${RWORD[c.r]} · ${esc(pipWords(no))}</div>`; pv.hidden = false;
});

// Fit the cards to the screen on phones and folding phones, closed or open (Cam, Dec 16, on a Samsung Fold).
function fit() {
  const r = document.documentElement.style, W = document.documentElement.clientWidth, H = window.innerHeight;
  if (W > 1000) { for (const k of ["--tz", "--tz-top", "--bz", "--pages"]) r.removeProperty(k); return; }
  // your world: two cards across in about 60% of the width, two rows in about 36% of the height
  const mine = Math.min((W * 0.6) / 646, (H * 0.36) / 902, 0.5);
  const theirs = Math.min(mine * 0.75, (H * 0.22) / 902);
  // the binder: one page across on a narrow screen, two side by side on a wide one
  const pages = W >= 640 ? 2 : 1;
  const bz = Math.min((W - 40 - pages * 64 - (pages - 1) * 10) / (pages * 640), (H * 0.72) / 940, 0.6);
  r.setProperty("--tz", mine.toFixed(3)); r.setProperty("--tz-top", theirs.toFixed(3));
  r.setProperty("--bz", bz.toFixed(3)); r.setProperty("--pages", String(pages));
}
addEventListener("resize", fit); addEventListener("orientationchange", fit); fit();

// Installable, and usable without signal once loaded (two-phone play still needs the internet).
if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});

const joinCode = (params.get("join") || "").toUpperCase();
if (/^[A-Z]{4}$/.test(joinCode)) startGuest(joinCode);
else render();
