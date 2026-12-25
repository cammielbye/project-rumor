// Branch E: everything around the table. The start screen, settings, save files, the map and its places, talking to
// people, your book and collection, Wendell's case, and two-player test matches over a link.
import * as R from "./rules.js";
import { CARDS, BINDERS, card, byName, list, RWORD } from "./cards.js";
import { face, esc, label, DEFS, setSecrets, disc } from "./face.js";
import { stepHTML } from "./learn.js";
import { Table, bookPages, closeUp, fitBook, RULES } from "./table.js";
import { step, takes } from "./ai.js";
import { PLACES, SPOTS, PEOPLE, TALK, HEARD, coach } from "./world.js";
import { createNet, peerOptionsFromUrl } from "./net.js";
import { play as sound, setSound, setRain, rain } from "./sound.js";

const app = document.getElementById("app"), over = document.getElementById("over"), toastEl = document.getElementById("toast");
document.body.insertAdjacentHTML("afterbegin", DEFS);
const params = new URLSearchParams(location.search), clone = (o) => JSON.parse(JSON.stringify(o));
const store = { get(k, d) { try { const v = localStorage.getItem("rumor-e:" + k); return v === null ? d : JSON.parse(v); } catch { return d; } }, set(k, v) { try { localStorage.setItem("rumor-e:" + k, JSON.stringify(v)); return true; } catch { return false; } }, del(k) { try { localStorage.removeItem("rumor-e:" + k); } catch { /* fine */ } } };
const SET = { sound: true, rain: true, speed: 1, big: false, ...store.get("settings", {}) };
const applySettings = () => { setSound(SET.sound); setRain(SET.rain); document.documentElement.classList.toggle("big", !!SET.big); store.set("settings", SET); };
const cap = (t) => t[0].toUpperCase() + t.slice(1), em = (t) => esc(t).replace(/\*(.+?)\*/g, "<em>$1</em>"), n = (k, one, many = one + "s") => `${k} ${k === 1 ? one : many}`;
const shuffle = (a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

let screen = { k: "title" }, g = null, match = null, table = null, mode = store.get("mode", "story"); // "story", "test" (a friend, by link) or "practice" (the computer)
const test = { mine: store.get("mine", "tides"), theirs: "compass", best: 3, hard: store.get("hard", false), get foe() { return mode === "practice" ? "cpu" : "friend"; } };

// ---- the saved game ----
const PRICE = { C: 10, B: 30, A: 90, S: 400, M: 25 }, SLOTS = 3;
const rec = (k) => ({ binder: [...PEOPLE[k].binder], played: 0, last: null, got: [], gave: [] });
class Game {
  constructor(slot, d) { this.slot = slot; Object.assign(this, d); this.heard = this.heard.filter((k) => HEARD[k]); /* notes from earlier versions that are gone */ setSecrets(this.secret || []); }
  static fresh(slot) {
    const st = BINDERS.starter.c, pool = (f, k) => shuffle(CARDS.filter((c) => f(c) && !st.includes(c.no) && c.no !== byName("Hidden Valley"))).slice(0, k).map((c) => c.no);
    return new Game(slot, { v: 1, name: "", at: Date.now(), gold: 30, col: [...st], book: [...st], pockets: 16, secret: [], npc: { milo: rec("milo"), dunstan: rec("dunstan"), vanessa: rec("vanessa") }, f: {}, heard: [], notes: "", place: "relics", contest: null,
      stock: [...pool((c) => c.r === "C", 4), ...pool((c) => c.r === "B", 3), ...pool((c) => c.kind === "meta", 2), ...pool((c) => c.r === "A" && c.lv > 0, 1)] });
  }
  save() { const d = { ...this, at: Date.now() }; delete d.slot; if (!store.set("slot" + this.slot, d) && !this.warned) { this.warned = true; toast("This browser won’t let the game save. You can still play."); } store.set("last", this.slot); }
  owned() { return new Set(this.col).size; } /* a spare copy can't fill a pocket */
  hear(k) { if (!this.heard.includes(k)) this.heard.push(k); }
  news(t) { toast(t); }
  talk(k) { startTalk(TALK[k](this)); } play(k) { startStory(k); } shop() { closeTalk(); screen = { k: "shop", tab: "buy" }; draw(); } looseBox() { closeTalk(); modalLoose(); }
  show(k) { SHOW[k](); }
  add(no, k = 1) { for (let i = 0; i < k; i++) this.col.push(no); }
  lose(no) { const i = this.col.indexOf(no); if (i < 0) return; this.col.splice(i, 1); if (!this.col.includes(no)) this.book = this.book.filter((q) => q !== no); if (no === byName("Hidden Valley")) this.secret = this.secret.filter((q) => q !== no || this.col.includes(no)); setSecrets(this.secret); }
}
const load = (slot) => { const d = store.get("slot" + slot, null); return d && d.v === 1 ? d : null; };
const begin = (game) => { g = game; unlock(g); mode = "story"; store.set("mode", mode); if (g.contest) return resumeStory(); if (!g.f.met) { go("place"); return startTalk(TALK.arrive(g)); } go("place"); };

// ---- small pieces of screen ----
let toastT = null; function toast(t) { toastEl.textContent = t; toastEl.classList.add("on"); clearTimeout(toastT); toastT = setTimeout(() => toastEl.classList.remove("on"), 3800); }
let onModal = null;
function modal(html, acts = {}, { wide = false, stay = false, cls = "" } = {}) { over.innerHTML = `<div class="box ${wide ? "wide" : ""} ${cls}" role="dialog" aria-modal="true">${html}</div>`; over.hidden = false; onModal = { acts, stay }; const f = over.querySelector("input, .go"); if (f) f.focus({ preventScroll: true }); }
function shut() { over.hidden = true; over.innerHTML = ""; onModal = null; }
over.addEventListener("click", (e) => { if (!onModal) return; const m = e.target.closest("[data-m]"); if (m) { const f = onModal.acts[m.dataset.m]; if (f) return f(m.dataset, m); return shut(); } if (e.target === over && !onModal.stay) shut(); });
over.addEventListener("submit", (e) => { e.preventDefault(); const f = onModal && onModal.acts.submit; if (f) f(new FormData(e.target)); });
addEventListener("keydown", (e) => { if (e.key === "Escape" && !over.hidden && onModal && !onModal.stay) { shut(); e.stopPropagation(); } });
const confirmBox = (t, sub, yes, act, cls = "warn") => modal(`<h2>${t}</h2><p>${sub}</p><div class="btns"><button data-m="no">Cancel</button><button data-m="yes" class="${cls}">${yes}</button></div>`, { no: shut, yes: () => { shut(); act(); } });

function go(k, more = {}) { screen = { k, ...more }; talk = null; draw(); }
function draw() {
  if (match) return; document.body.dataset.k = screen.k; rain(screen.k === "title" || screen.k === "bye" || screen.k === "lobby" || (screen.k === "place" && ["relics", "marrow"].includes(g.place)));
  app.innerHTML = { title: titleHTML, bye: byeHTML, lobby: lobbyHTML, map: mapHTML, place: placeHTML, book: bookHTML, shop: shopHTML }[screen.k](); after();
}
function after() { const s = app.querySelector(".fitbook"); if (s) { fitBook(s, innerWidth < 900); } 
  const sc = app.querySelector(".scene"); if (sc && sc.scrollWidth > sc.clientWidth + 4) { // on a phone the picture is wider than the screen: swipe it, and it turns to whoever is talking
    const who = talk && (Array.isArray(talk.say[talk.i]) ? talk.say[talk.i][0] : talk.who), q = who && SPOTS[g.place].find((z) => z.k === who), at = q ? q.x : g.place === "relics" && g.f.met && !g.npc.milo.played ? 12 : pan[g.place] ?? 50; // Wendell has just sent you to Milo
    sc.scrollLeft = (at / 100) * sc.scrollWidth - sc.clientWidth / 2; sc.addEventListener("scroll", () => { if (!talk) pan[g.place] = ((sc.scrollLeft + sc.clientWidth / 2) / sc.scrollWidth) * 100; }, { passive: true });
  } }
const pan = { relics: 40, docks: 42, tower: 62, marrow: 62 };
addEventListener("resize", () => { if (!match) after(); });

// ---- the start screen ----
const rainHTML = '<div class="rain" aria-hidden="true"></div><div class="rain two" aria-hidden="true"></div>';
function titleHTML() {
  const any = [1, 2, 3].map(load), last = load(store.get("last", 0)) ? store.get("last", 0) : any.findIndex(Boolean) + 1, L = last ? load(last) : null;
  const seg = (k, l) => `<button role="tab" aria-selected="${mode === k}" class="${mode === k ? "on" : ""}" data-a="mode" data-v="${k}">${l}</button>`;
  const story = `${L ? `<button data-a="continue" class="big first">Continue<small>${esc(L.name || "Not yet named")} · ${esc(PLACES[L.place].n)}</small></button>` : ""}<button data-a="new" class="big ${L ? "" : "first"}">New game</button><button data-a="load" class="big" ${any.some(Boolean) ? "" : "disabled"}>Load game</button>`;
  const pick = (id, cur) => `<label>${id === "mine" ? "Your book" : "Their book"}<select data-sel="${id}">${Object.entries(BINDERS).map(([k, b]) => `<option value="${k}" ${cur === k ? "selected" : ""}>${esc(b.n)} (${b.c.length})</option>`).join("")}</select></label>`;
  const two = `<div class="test"><p>${test.foe === "cpu" ? "Play the computer." : "You each play on your own phone or computer. You send them a link."} It doesn’t touch your story.</p>
    ${pick("mine", test.mine)}<p class="bd">${esc(BINDERS[test.mine].d)} <button class="link" data-a="peek" data-v="${test.mine}">See the cards</button></p>${test.foe === "cpu" ? pick("theirs", test.theirs) + `<div class="seg small" role="radiogroup" aria-label="How well it plays"><button data-a="hard" data-v="" class="${test.hard ? "" : "on"}">Easy</button><button data-a="hard" data-v="1" class="${test.hard ? "on" : ""}">Hard</button></div>` : ""}
    <div class="seg small" role="radiogroup" aria-label="Length"><button data-a="best" data-v="3" class="${test.best === 3 ? "on" : ""}">Best of three</button><button data-a="best" data-v="1" class="${test.best === 1 ? "on" : ""}">One round</button></div></div>
    ${test.foe === "cpu" ? '<button data-a="cpu" class="big first">Play</button>' : '<button data-a="host" class="big first">Start a table<small>Then send your friend the link</small></button><button data-a="join" class="big">Join a table</button>'}${store.get("host", null) && test.foe === "friend" ? '<button data-a="rehost" class="link">Reopen your last table</button>' : ""}`;
  return `<div class="title"><div class="street"></div>${rainHTML}<div class="menu"><h1>Rumor</h1><div class="seg" role="tablist">${seg("story", "Story")}${seg("test", "Friend")}${seg("practice", "Practice")}</div><div class="opts">${mode === "story" ? story : two}</div>
    <div class="low"><button data-a="settings">Settings</button><button data-a="rules">How to play</button><button data-a="exit">Exit game</button></div></div></div>`;
}
const byeHTML = () => `<div class="title"><div class="street"></div>${rainHTML}<div class="menu bye"><h1>Rumor</h1><p>Saved. You can close this now.</p><div class="opts"><button data-a="title" class="big first">Back to the start</button></div></div></div>`;
function settings() {
  const t = (k, l) => `<button class="row" data-m="t" data-v="${k}" role="switch" aria-checked="${!!SET[k]}"><span>${l}</span><i class="sw ${SET[k] ? "on" : ""}"></i></button>`, sp = [[1.6, "Slow"], [1, "Normal"], [0.5, "Quick"], [0, "None"]];
  modal(`<h2>Settings</h2>${t("sound", "Sounds")}${t("rain", "Rain")}${t("big", "Larger text")}<div class="row"><span>Card movement</span><div class="seg small">${sp.map(([v, l]) => `<button data-m="sp" data-v="${v}" class="${SET.speed === v ? "on" : ""}">${l}</button>`).join("")}</div></div>
    ${document.documentElement.requestFullscreen ? `<button class="row" data-m="full"><span>${document.fullscreenElement ? "Leave full screen" : "Full screen"}</span></button>` : ""}<button class="row danger" data-m="wipe"><span>Erase every saved game</span></button><div class="btns"><button data-m="ok" class="go">Done</button></div>`,
    { t: (d) => { SET[d.v] = !SET[d.v]; applySettings(); settings(); }, sp: (d) => { SET.speed = +d.v; applySettings(); settings(); }, full: () => { (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {}); shut(); }, wipe: () => confirmBox("Erase every saved game?", "All three slots go. There’s no way back from this one.", "Erase them", () => { for (let i = 1; i <= SLOTS; i++) store.del("slot" + i); store.del("last"); g = null; go("title"); toast("Erased."); }), ok: shut });
}
const ago = (t) => { const m = Math.round((Date.now() - t) / 60000); return m < 2 ? "just now" : m < 90 ? `${m} minutes ago` : m < 2160 ? `${Math.round(m / 60)} hours ago` : new Date(t).toLocaleDateString(); };
function slots(kind) {
  const row = (i) => { const d = load(i); return `<div class="slot ${d ? "" : "empty"}"><button data-m="pick" data-i="${i}" ${!d && kind === "load" ? "disabled" : ""}><b>${d ? esc(d.name || "Not yet named") : "Empty"}</b><small>${d ? `${esc(PLACES[d.place].n)} · ${n(d.col.length, "card")} · ${ago(d.at)}` : `Slot ${i}`}</small></button>${d ? `<button data-m="del" data-i="${i}" class="x" aria-label="Erase slot ${i}">✕</button>` : ""}</div>`; };
  modal(`<h2>${kind === "load" ? "Load game" : "New game"}</h2><p>${kind === "load" ? "The game saves itself as you go." : "Every slot is full. Choose one to write over."}</p>${[1, 2, 3].map(row).join("")}<div class="btns"><button data-m="no">Cancel</button></div>`,
    { pick: (d) => { const i = +d.i; shut(); if (kind === "load") begin(new Game(i, load(i))); else confirmBox("Write over this game?", `${esc(load(i).name || "This one")}’s story will be gone.`, "Start over it", () => newGame(i)); }, del: (d) => confirmBox("Erase this game?", "There’s no way back from this one.", "Erase it", () => { store.del("slot" + d.i); draw(); if ([1, 2, 3].some(load)) slots(kind); }), no: shut });
}
function newGame(slot) { g = Game.fresh(slot); g.save(); screen = { k: "intro", i: 0 }; intro(0); }
const INTRO = ["The last ferry drops you at Wick’s End in the rain. There isn’t another one till morning.", "There’s one light still on in the lane."];
function intro(i) { match = null; document.body.dataset.k = "title"; rain(true); app.innerHTML = `<div class="title intro"><div class="street"></div>${rainHTML}<button class="tell" data-a="intro" data-i="${i}"><p>${INTRO[i]}</p><small>${i + 1 < INTRO.length ? "Go on" : "Go in"}</small></button></div>`; }

// ---- the map and the places ----
const open = (k) => k === "relics" || !!g.f[k];
const bar = (title, back = "") => `<header class="top">${back}<h2>${title}</h2><span class="gold" aria-label="${g.gold} gold">${g.gold} gold</span><button data-a="book">Book</button><button data-a="pause" class="ic" aria-label="Menu">☰</button></header>`;
function mapHTML() {
  const pin = (k) => { const p = PLACES[k]; return `<button class="pin ${g.place === k ? "here" : ""}" style="left:${p.at[0]}%;top:${p.at[1]}%" data-a="goto" data-v="${k}"><i></i><span>${p.n}</span></button>`; }, ks = Object.keys(PLACES).filter(open);
  const next = nextThing(); return `<div class="world">${bar("The Greywater Reach")}<div class="mapwrap"><div class="map"><img src="img/map.png" alt="A map of the Greywater Reach">${[["The Grey Sea", 5.5, 60, -72], ["Thornwood", 34, 66, 0], ["River Ash", 77, 30, -46], ["The Spine", 87, 13, 0], ["The Drowned Vale", 64, 92, 0], ["Hollow Hills", 89, 80, 0]].map(([t, x, y, r]) => `<em style="left:${x}%;top:${y}%;transform:translate(-50%,-50%) rotate(${r}deg)">${t}</em>`).join("")}${ks.map(pin).join("")}</div></div>
    <div class="under"><p class="next">${next}</p><div class="list">${ks.map((k) => `<button data-a="goto" data-v="${k}" class="${g.place === k ? "here" : ""}"><b>${PLACES[k].n}</b><small>${PLACES[k].kind}${g.place === k ? " · you’re here" : ""}</small></button>`).join("")}</div></div></div>`;
}
const nextThing = () => { const h = g.heard.map((k) => HEARD[k]).filter((q) => !q.done(g)); return h.length ? `You’ve heard: ${esc(h.at(-1).t)}` : "There’s nothing you’ve heard about that you haven’t looked into."; };
function placeHTML() {
  const p = PLACES[g.place], sp = SPOTS[g.place].filter((q) => !q.if || q.if(g)), t = talk, img = t && t.img ? t.img : p.img;
  const met = g.f.met;
  return `<div class="world place">${met ? bar(p.n, '<button data-a="map">Map</button>') : ""}<div class="scene"><div class="pic" style="--ar:${p.w}/${t && t.img ? 200 : p.h}"><img src="${img}" alt="${esc(p.n)}">${t || !met ? "" : sp.map((q) => `<button class="hot" style="left:${q.x}%;top:${q.y}%" data-a="spot" data-v="${q.k}"><i></i><span>${q.l}</span></button>`).join("")}</div>${["relics", "marrow"].includes(g.place) || t?.img ? "" : ""}</div>
    ${t ? talkHTML() : `<div class="under"><p class="desc">${p.text}</p><div class="list row">${sp.map((q) => `<button data-a="spot" data-v="${q.k}"><b>${q.l}</b></button>`).join("")}</div></div>`}</div>`;
}
let talk = null;
function startTalk(t) { shut(); talk = { ...t, i: 0 }; if (screen.k !== "place") screen = { k: "place" }; draw(); }
function closeTalk() { talk = null; }
function talkHTML() {
  const t = talk, raw = t.say[t.i], who = Array.isArray(raw) ? raw[0] : t.who, line = Array.isArray(raw) ? raw[1] : raw, p = who && PEOPLE[who], lastLine = t.i === t.say.length - 1;
  const ask = lastLine && t.ask ? t.ask.map(([l], i) => `<button data-a="ask" data-i="${i}">${esc(l)}</button>`).join("") : lastLine && t.name ? `<form data-form="name"><input name="name" maxlength="16" autocomplete="off" aria-label="Your name" placeholder="Your name"><button class="go">Tell him</button></form>` : `<button data-a="say" class="go">${lastLine ? "All right" : "Go on"}</button>`;
  return `<div class="talk ${who ? "" : "tell"}">${p ? `<img class="face-pic" src="${p.pic}" alt="">` : ""}<div class="words">${p ? `<h3>${esc(p.n)}<small>${esc(p.tag)}</small></h3>` : ""}<p class="line">${em(line)}</p><div class="asks">${ask}</div></div></div>`;
}
function talkOn() { const t = talk; if (t.i < t.say.length - 1) { t.i++; return draw(); } if (t.ask || t.name) return; talk = null; if (t.end) t.end(g); if (!talk) draw(); }
const pocketsShown = (no) => `<div class="book lone"><div class="page"><div class="pg">${(no ? g.book.filter((q) => q !== no).slice(-3) : ["Shoal", "Grove", "Summit"].map(byName)).map((x) => `<div class="pocket full">${face(x, true)}</div>`).join("")}<div class="pocket ${no ? "full" : ""}">${no ? face(no, true) : ""}</div></div><div class="pno">4</div></div></div>`;
const SHOW = {
  label: () => modal(`<h2>The last page</h2>${pocketsShown()}<p>Three cards, and an empty pocket.</p><div class="btns"><button data-m="ok" class="go">Close the book</button></div>`, { ok: () => { shut(); g.talk("book2"); } }, { stay: true }),
  lights: () => startTalk(TALK.counted(g)),
  gem: () => {
    const hv = byName("Hidden Valley"); closeTalk(); setSecrets([hv]);
    const end = () => { if (!g.f.gem) { g.f.gem = true; g.add(hv); g.secret = [hv]; g.pockets = R.MAX_BINDER; if (g.book.length < 24 && !g.book.includes(hv)) g.book.push(hv); g.save(); } shut(); go("place"); modal(`<h2>That’s everything so far</h2><p>This is the end of what’s built. Everyone here will still play you as often as you like, and there may be something new in the case at Relics.</p><div class="btns"><button data-m="ok" class="go">Stay a while</button></div>`, { ok: shut }); };
    const s3 = () => modal(`<h2>The page won’t lie flat</h2>${pocketsShown(hv)}<p>${g.book.length > 15 ? "You move one of your own cards over to make room, and it" : "It"} slides in, but now the page won’t lie flat. There’s another one stuck to the back of it. You get a thumbnail in and work it loose, and there are two more pages behind it, all empty.</p><div class="btns"><button data-m="ok" class="go">Your book now holds 24 cards</button></div>`, { ok: end }, { stay: true });
    const s2 = () => { sound("win"); modal(closeUp(hv, '<button data-m="ok" class="go">Put it in your book</button>'), { ok: s3 }, { stay: true, cls: "wide" }); };
    modal(`<h2>The box</h2><p>It’s a cedar box with a cloth folded up inside it. There’s one card in the cloth, face down.</p><p>Vanessa has put her pen down.</p><div class="btns"><button data-m="ok" class="go">Turn it over</button></div>`, { ok: s2 }, { stay: true });
  },
};
function modalLoose() {
  const box = shuffle(CARDS.filter((c) => c.r === "C" && c.lv === 1 && !c.t && !g.col.includes(c.no))).slice(0, 8).map((c) => c.no), need = () => 15 - g.owned();
  const show = () => modal(`<h2>The loose box</h2><p>“You can’t play with less than fifteen. Go on, help yourself, I was going to throw half of these out. Don’t tell Milo.” ${need() > 0 ? `You need ${n(need(), "more card")}.` : "That’s fifteen."}</p><div class="grid">${box.filter((c) => !g.col.includes(c)).map((no) => `<button class="pocket full" data-m="get" data-no="${no}" aria-label="${esc(label(no))}">${face(no, true)}</button>`).join("")}</div><div class="btns"><button data-m="ok" class="go">Thanks, Wendell</button></div>`, { get: (d) => { if (need() <= 0) return; g.add(+d.no); if (g.book.length < 15) g.book.push(+d.no); g.save(); sound("place"); show(); }, ok: () => { shut(); draw(); } }, { wide: true }); show();
}

// ---- your book and collection ----
const EL = ["water", "earth", "fire", "air"];
const tally = (nos) => EL.map((e) => `<span>${disc(e)}${nos.reduce((k, no) => k + card(no).p.filter((p) => p === "any" || p.split("|").includes(e)).length, 0)}</span>`).join("");
function bookHTML() {
  const tab = screen.tab || "pages", t = (k, l) => `<button role="tab" aria-selected="${tab === k}" class="${tab === k ? "on" : ""}" data-a="tab" data-v="${k}">${l}</button>`;
  const err = g.book.length < 15 ? `<p class="err">You need ${15 - g.book.length} more in the book to play.${g.owned() < 15 ? " Wendell keeps a box of loose cards for this." : ""}</p>` : "";
  let body = "";
  if (tab === "pages") {
    const out = [...new Set(g.col)].filter((no) => !g.book.includes(no)).sort((a, b) => card(a).lv - card(b).lv || a - b), dup = [...new Set(g.col)].filter((no) => g.book.includes(no) && g.col.filter((q) => q === no).length > 1), cnt = (no) => g.col.filter((q) => q === no).length;
    body = `<div class="cols"><section class="fitbook inbook"><div class="shead"><h2>In your book</h2><span>${g.book.length} of ${g.pockets} pockets</span><button data-a="sort" class="link">Sort</button></div><div class="tally">${tally(g.book)}</div>${err}${bookPages(g.book, { size: g.pockets, act: "mine" }).replaceAll('data-act="mine"', 'data-a="mine"')}</section>
      <section class="outbook"><div class="shead"><h2>Everything else you own</h2><span>${n(out.length, "card")}</span></div>${out.length || dup.length ? `<div class="grid">${out.map((no) => `<button class="pocket full" data-a="mine" data-no="${no}" aria-label="${esc(label(no))}">${face(no, true)}${cnt(no) > 1 ? `<b class="x2">×${cnt(no)}</b>` : ""}</button>`).join("")}${dup.map((no) => `<button class="pocket full" data-a="mine" data-no="${no}">${face(no, true)}<b class="x2">spare ×${cnt(no) - 1}</b></button>`).join("")}</div>` : '<p class="hint">Nothing yet. Cards you win or buy that aren’t in your book turn up here.</p>'}</section></div>`;
  } else if (tab === "cover") body = `<div class="leaf cover"><div class="text">${RULES}</div><label class="notes">Your notes<textarea data-notes rows="6" maxlength="2000" placeholder="Anything you want to remember.">${esc(g.notes)}</textarea></label></div>`;
  else body = `<div class="leaf"><h2>What you’ve heard</h2>${g.heard.length ? `<ul class="heard">${[...g.heard].reverse().map((k) => `<li class="${HEARD[k].done(g) ? "done" : ""}">${esc(HEARD[k].t)}</li>`).join("")}</ul>` : '<p class="hint">Nothing yet. Talk to people.</p>'}</div>`;
  return `<div class="world bookscreen"><header class="top"><button data-a="closebook">Close</button><div class="seg small" role="tablist">${t("cover", "Inside cover")}${t("pages", "Pages")}${t("back", "Back page")}</div><span class="gold">${g.gold} gold</span></header>${body}</div>`;
}
function mine(no) {
  const inn = g.book.includes(no), full = g.book.length >= g.pockets, cnt = g.col.filter((q) => q === no).length;
  modal(closeUp(no, `${inn ? '<button data-m="out">Remove it</button>' : `<button data-m="in" class="go" ${full ? "disabled" : ""}>Put it in the book</button>`}<button data-m="no">Close</button>`, `${cnt > 1 ? `<p class="why">You own ${cnt}. A book holds one of each.</p>` : ""}${!inn && full ? '<p class="why">Every pocket is full. Remove something first.</p>' : ""}`), { out: () => { g.book = g.book.filter((q) => q !== no); g.save(); shut(); draw(); }, in: () => { g.book.push(no); g.save(); sound("place"); shut(); draw(); }, no: shut }, { cls: "wide" });
}
// ---- Wendell's case ----
const sells = (no) => Math.max(3, Math.round(PRICE[card(no).r] * 0.4));
function shopHTML() {
  const tab = screen.tab, spare = [...new Set(g.col)].filter((no) => !g.book.includes(no) || g.col.filter((q) => q === no).length > 1);
  const it = (no, p, a) => `<div class="ware"><button class="pocket full" data-a="${a}" data-no="${no}" aria-label="${esc(label(no))}, ${p} gold">${face(no, true)}</button><span>${p} gold</span></div>`;
  return `<div class="world shopscreen">${bar("The case", '<button data-a="leave">Back</button>')}<div class="seg small center"><button data-a="stab" data-v="buy" class="${tab === "buy" ? "on" : ""}">What’s in it</button><button data-a="stab" data-v="sell" class="${tab === "sell" ? "on" : ""}">Sell him something</button></div>
    <p class="hint center">${tab === "buy" ? (g.stock.length ? "“Don’t lean on the glass. Well, have you seen one you like?”" : "“That’s all of them. I’ll have to find something else to dust.”") : spare.length ? "“I can’t give you much. Don’t look at me like that, I can’t.”" : "“You’ve got nothing spare. If you want to sell one, get it out of your book first. And think about it.”"}</p><div class="grid case">${tab === "buy" ? g.stock.map((no) => it(no, PRICE[card(no).r], "buy")).join("") : spare.map((no) => it(no, sells(no), "sell")).join("")}</div></div>`;
}
function buy(no) { const p = PRICE[card(no).r], ok = g.gold >= p; modal(closeUp(no, `<button data-m="yes" class="go" ${ok ? "" : "disabled"}>Buy it for ${p} gold</button><button data-m="no">Close</button>`, ok ? "" : `<p class="why">You have ${g.gold} gold.</p>`), { yes: () => { g.gold -= p; g.stock = g.stock.filter((q) => q !== no); g.add(no); g.save(); shut(); draw(); toast(`${card(no).n} is yours.`); sound("place"); }, no: shut }, { cls: "wide" }); }
function sell(no) { const p = sells(no), low = g.owned() <= 15 && g.col.filter((q) => q === no).length < 2; modal(closeUp(no, `<button data-m="yes" ${low ? "disabled" : ""}>Sell it for ${p} gold</button><button data-m="no">Close</button>`, low ? '<p class="why">“No. You’d be under fifteen, and then you’d be back here wanting more off me.”</p>' : ""), { yes: () => { g.lose(no); g.gold += p; if (!g.stock.includes(no)) g.stock.push(no); g.save(); shut(); draw(); toast(`Sold for ${p} gold.`); }, no: shut }, { cls: "wide" }); }

// ---- playing: against someone in the story, the computer, or a friend ----
// match: { kind: "story"|"cpu"|"host"|"guest", S, x (your seat), npc, names, style }
let timer = null;
function openTable() {
  clearTimeout(timer); shut(); app.innerHTML = '<div id="tableroot"></div>'; document.body.dataset.k = "table"; rain(false);
  if (table) table.close(); const m = match;
  table = new Table(document.getElementById("tableroot"), { act: (a) => send(a), menu: tableMenu, speed: () => SET.speed, names: ["You", m.them], portrait: m.pic, waiting: m.kind === "host" || m.kind === "guest" ? `Waiting for ${m.them.toLowerCase()}…` : null, tip: m.coach || !store.get("coached", false) ? (s, x) => coach(s, x) : null }); // anyone's first match gets Wendell's tips, whoever it's against
  sync(); if (store.get("learned", false) || match.S.over) pump(); else learn("Play", () => { if (match === m) pump(); }); // the first time anyone sits down here
}
// How to read a card, one step at a time. The match waits for it, unless it's a friend's.
function learn(last, then) { const show = (i) => modal(stepHTML(i, last), { next: () => show(i + 1), prev: () => show(i - 1), done: () => { store.set("learned", true); shut(); then && then(); }, full: () => modal(`<div class="text">${RULES}</div><div class="btns"><button data-m="ok" class="go">Close</button></div>`, { ok: shut }) }, { stay: true }); show(0); }
const view = () => (match.kind === "guest" ? match.S : R.viewFor(match.S, match.x));
function sync() { if (!table || !match || !match.S) return; table.update(view(), match.x); if (match.kind === "host") match.net.send({ type: "state", v: R.viewFor(match.S, 1) }); keep(); if (match.S.over) ending(); else endShown = null; }
function keep() { const m = match; if (m.kind === "story") { g.contest = { npc: m.npc, S: m.S }; g.save(); } if (m.kind === "host") store.set("host", { room: m.room, S: m.S, best: m.best, mine: test.mine }); }
function send(a) {
  const m = match; if (!m) return; if (m.kind === "guest") { m.net.send({ type: "act", a }); return; }
  if (R.apply(m.S, m.x, a)) { sync(); pump(); } else table.draw();
}
// Runs whatever happens next by itself: cards turning up, and the computer's moves.
function pump() {
  clearTimeout(timer); const m = match; if (!m || !m.S || m.S.over || m.kind === "guest") return; const s = m.S, sp = SET.speed, wait = (ms, f) => { timer = setTimeout(() => { if (match === m) f(); }, ms); };
  if (s.phase === "reveal") return wait(sp ? (s.fx && s.note && s.note.verb === "flip" ? 1900 : s.note && s.note.verb === "none" ? 1300 : s.note && s.note.verb !== "flip" ? 1150 : 900) * sp : 80, () => { const b = s.beat; let k = 0; do R.advance(s); while (s.phase === "reveal" && s.beat === b && k++ < 20); sync(); pump(); });
  if (!m.style) return; const who = s.phase === "choose" ? s.ask.x : s.phase === "play" ? s.toMove : -1; if (who !== 1 - m.x) return;
  wait(sp ? (s.phase === "choose" ? 1500 : s.last && s.last.t === "say" && s.last.x === who ? 1700 : 800 + Math.random() * 600) * sp : 60, () => {
    let a, k = 0; do { a = step(R.viewFor(s, who), who, m.style); if (!R.apply(s, who, a)) { a = s.phase === "choose" ? { t: "choose", o: null } : { t: "commit" }; R.apply(s, who, a); } } while (s.phase === "play" && s.toMove === who && a.t !== "say" && a.t !== "commit" && a.t !== "choose" && k++ < 12); // everything it puts down arrives together, when it locks in
    sync(); pump(); });
}
function tableMenu() {
  const story = match.kind === "story"; modal(`<h2>Paused</h2><p>${story ? "The game is saved. You can come back to this table." : match.kind === "cpu" ? "Leaving ends this match." : "Your friend’s table stays open while you’re away."}</p><div class="stack"><button data-m="no" class="go">Back to the table</button><button data-m="set">Settings</button>${match.S.over ? "" : '<button data-m="con" class="warn">Concede</button>'}<button data-m="quit">${story ? "Save and go to the start screen" : "Leave the table"}</button></div>`, { no: shut, set: settings, con: () => { shut(); table.ask(); }, quit: () => { shut(); leave(); go("title"); } });
}
function leave() { clearTimeout(timer); endShown = null; if (table) { table.close(); table = null; } if (match && match.net) match.net.close(); match = null; if (awake) { awake.release().catch(() => {}); awake = null; } if (location.search.includes("join=")) history.replaceState(null, "", location.pathname + (params.get("net") === "local" ? "?net=local" : "")); }

function startStory(k) {
  if (g.book.length < 15) return modal(`<h2>Your book is short</h2><p>You need fifteen cards in it to play, and you have ${g.book.length}. ${g.owned() >= 15 ? "You own enough; put some more in." : "Wendell keeps a box of loose cards for this."}</p><div class="btns"><button data-m="no">Close</button>${g.owned() >= 15 ? '<button data-m="book" class="go">Open your book</button>' : g.place === "relics" ? '<button data-m="box" class="go">The loose box</button>' : ""}</div>`, { no: shut, book: () => { shut(); go("book", { back: "place" }); }, box: () => { closeTalk(); draw(); modalLoose(); } });
  closeTalk(); const p = PEOPLE[k], S = R.newContest({ binders: [g.book, g.npc[k].binder], names: [g.name, p.n.split(" ")[0]], first: g.npc[k].played ? Math.floor(Math.random() * 2) : 0, best: p.best }); setMatch(k, S); openTable();
}
function setMatch(k, S) { R.mend(S); const p = PEOPLE[k]; match = { kind: "story", S, x: 0, npc: k, them: p.n.split(" ")[0], pic: p.pic, style: p.style, coach: k === "milo" && !g.npc.milo.played }; }
function resumeStory() { setMatch(g.contest.npc, g.contest.S); openTable(); }

// The end of a contest: who won, and the stake.
let endShown = null;
function ending() {
  store.set("coached", true); const m = match, s = m.S, w = s.over.winner, me = w === m.x, story = m.kind === "story", net = m.kind === "host" || m.kind === "guest", key = `${s.over.taken.length}:${m.kind}`; if (endShown === key) return;
  const first = endShown === null; endShown = key; const leftN = R.claimsLeft(s), show = () => { if (match !== m || !s.over) return; if (first) sound(me ? "win" : "lose");
    const score = s.best > 1 ? `<p class="score">Rounds ${s.wins[m.x]}–${s.wins[1 - m.x]}${w >= 0 && s.wins[0] === s.wins[1] && !s.over.conceded ? `, settled on world points over the whole contest, ${s.total[w]} to ${s.total[1 - w]}` : ""}</p>` : "", took = s.over.taken;
    const done = story ? '<button data-m="on" class="go">Carry on</button>' : m.kind === "guest" ? '<button data-m="out">Leave the table</button>' : `<button data-m="out">Start screen</button><button data-m="again" class="go">${net ? "Another, same books" : "Play again"}</button>`;
    const acts = { on: settle, out: () => { shut(); if (m.kind === "host") store.del("host"); leave(); go("title"); }, again: () => { shut(); const S = R.newContest({ binders: m.binders, names: s.P.map((p) => p.name), first: Math.floor(Math.random() * 2), best: m.best }); m.S = S; endShown = null; sync(); pump(); }, claim: (d) => pickClaim(+d.no) };
    if (w < 0) return modal(`<h2>A draw</h2>${score}<p>Nobody takes a card.</p><div class="btns">${done}</div>`, acts, { stay: true });
    if (me && leftN > 0) return modal(`<h2>${s.over.conceded ? `${esc(m.them)} conceded` : "You won"}</h2>${score}<p>Take ${leftN > 1 ? `${leftN} cards` : "one card"} from what ${esc(m.them.replace("Your", "your").replace(/^Computer$/, "the computer"))} played.</p><div class="grid">${R.claimable(s).map((no) => `<div class="won"><button class="pocket full" data-m="claim" data-no="${no}" aria-label="${esc(label(no))}">${face(no, true)}</button>${story ? `<small>${g.col.includes(no) ? "you have it" : "new to you"}</small>` : ""}</div>`).join("")}</div>`, acts, { stay: true, wide: true });
    const cards = took.map((no) => `<div class="big">${face(no)}</div>`).join("");
    if (me) return modal(`<h2>${took.length ? `${took.map((q) => esc(card(q).n)).join(" and ")} ${took.length > 1 ? "are" : "is"} yours` : "You won"}</h2>${took.length ? `<div class="bigs">${cards}</div>` : `${score}<p>They hadn’t played anything, so there’s nothing to take.</p>`}<div class="btns">${done}</div>`, acts, { stay: true });
    if (leftN > 0) return modal(`<h2>${esc(m.them)} won</h2>${score}<p>${net ? "They’re choosing from" : `${esc(m.them)} is looking over`} the cards you played…</p>`, acts, { stay: true });
    modal(`<h2>${took.length ? `${esc(m.them) + " takes"} your ${took.map((q) => esc(card(q).n)).join(" and ")}` : `${esc(m.them)} won`}</h2>${took.length ? `<div class="bigs">${cards}</div>${story ? `<p>It stays with ${esc(m.them)} until you win it back.</p>` : ""}` : `<p>You hadn’t played anything, so there’s nothing to take.</p>`}<div class="btns">${done}</div>`, acts, { stay: true });
  };
  setTimeout(show, first ? 900 * (SET.speed || 0.1) : 0);
  if (m.style && w === 1 - m.x && leftN > 0) setTimeout(() => { if (match === m && R.claimsLeft(s) > 0) { R.claim(s, 1 - m.x, takes(s, m.style, (m.npc ? PEOPLE[m.npc].want : []).map(byName))); sync(); } }, first ? 2600 * (SET.speed || 0.1) + 300 : 900);
}
function pickClaim(no) { const m = match, s = m.S; modal(closeUp(no, `<button data-m="yes" class="go">Take it</button><button data-m="no">Look at the others</button>`), { yes: () => { endShown = m.kind === "guest" ? endShown : "x"; shut(); send({ t: "claim", no }); }, no: () => { endShown = "again"; ending(); } }, { stay: true, cls: "wide" }); void s; }
// What a contest opens up. Kept apart from the talk that follows, so leaving a talk early (or a reload) loses nothing.
function unlock(g) {
  if (g.npc.milo.played && !g.f.docks) { g.f.docks = true; g.hear("dunstan"); }
  if (g.npc.dunstan.played && !g.f.tower) { g.f.tower = true; g.hear("tower"); }
  if (g.npc.vanessa.gave.length + (g.npc.vanessa.last === "lost" ? 1 : 0) && !g.f.gem) g.f.wonBox = true;
}
// Put the result into the story: cards change owners, and people remember.
function settle() {
  const { npc: k, S: s, x } = match, r = g.npc[k], w = s.over.winner; shut(); leave(); r.played++; r.last = w < 0 ? "draw" : w === x ? "lost" : "won";
  for (const no of s.over.taken) { if (w === x) { g.add(no); r.binder = r.binder.filter((q) => q !== no); r.gave.push(no); } else { g.lose(no); if (!r.binder.includes(no)) r.binder.push(no); r.got.push(no); } }
  while (r.binder.length > 24) r.binder.splice(r.binder.findIndex((q) => card(q).lv <= 1 && card(q).r === "C"), 1);
  for (const c of shuffle(CARDS.filter((q) => q.r === "C" && q.kind === "place"))) if (r.binder.length < 15 && !r.binder.includes(c.no)) r.binder.push(c.no);
  unlock(g); g.contest = null; g.save(); go("place"); startTalk(TALK[k + "After"](g));
  if (g.book.length < 15) setTimeout(() => toast(g.owned() < 15 ? "You’re under fifteen cards. Wendell keeps a loose box at Relics." : "Your book is under fifteen cards. Put another one in before you play."), 400);
}

// ---- test matches ----
const HARD = { noise: 2 }, EASY = { noise: 22, thrift: 0.3, slip: 0.5 }; // how well the computer plays in Practice
function startCpu() { const b = [BINDERS[test.mine].c, BINDERS[test.theirs].c]; match = { kind: "cpu", S: R.newContest({ binders: b, names: ["You", "Computer"], first: Math.floor(Math.random() * 2), best: test.best }), x: 0, them: "Computer", binders: b, best: test.best, style: { ...(test.hard ? HARD : EASY) } }; endShown = null; openTable(); }
const roomCode = () => Array.from({ length: 4 }, () => "ABCDEFGHJKLMNPQRSTUVWXYZ"[Math.floor(Math.random() * 24)]).join("");
const linkFor = (room) => `${location.origin}${location.pathname}?${params.get("net") === "local" ? "net=local&" : ""}join=${room}`;
const ST = { waiting: "Waiting for your friend to join.", linked: "Linked.", unlinked: "Your friend dropped off. Waiting for them to come back.", connecting: "Connecting…", "host-missing": "Can’t find that table yet. Still trying…", blocked: "Your phones found each other but can’t link up. Put you both on the same Wi-Fi. Still trying…", "busy-id": "Reopening the table…", "broker-lost": "Lost the internet for a moment. Reconnecting…" };
let lobby = null;
const net = (kind, room, onMessage, onLink) => createNet({ mode: kind, room, peerOptions: peerOptionsFromUrl(params), local: params.get("net") === "local", onMessage, onStatus: (st) => { const t = st.kind === "error" ? `Connection trouble (${st.message || "unknown"}). Check you’re both online.` : ST[st.kind] || ""; if (lobby) { lobby.status = t; const e = app.querySelector(".status"); if (e) e.textContent = t; } else if (["unlinked", "error", "blocked"].includes(st.kind)) toast(t); if (st.kind === "linked") { onLink(); stayAwake(); } } });
// Keep both screens on during a linked match: a phone that goes to sleep drops off the table.
let awake = null; const stayAwake = () => { if (navigator.wakeLock && document.visibilityState === "visible") navigator.wakeLock.request("screen").then((l) => { if (awake) awake.release().catch(() => {}); awake = l; }).catch(() => {}); };
document.addEventListener("visibilitychange", () => { if (match && match.net) stayAwake(); });
function startHost(old = null) {
  const room = old ? old.room : roomCode(), best = old ? old.best : test.best; lobby = { kind: "host", room, status: "Starting the table…" }; screen = { k: "lobby" };
  const m = { kind: "host", S: old ? R.mend(old.S) : null, x: 0, them: "Your friend", room, best, binders: null };
  m.net = net("host", room, (msg) => { if (!msg || typeof msg !== "object") return;
    if (msg.type === "sit" && BINDERS[msg.key]) { m.binders = [BINDERS[old ? old.mine : test.mine].c, BINDERS[msg.key].c]; if (!m.S) m.S = R.newContest({ binders: m.binders, names: ["Host", "Guest"], first: Math.floor(Math.random() * 2), best }); lobby = null; if (match !== m) { match = m; endShown = null; openTable(); } else sync(); }
    if (msg.type === "act" && match === m && m.S && R.apply(m.S, 1, msg.a)) { sync(); pump(); } else if (msg.type === "act" && m.S) m.net.send({ type: "state", v: R.viewFor(m.S, 1) }); }, () => {});
  lobby.m = m; draw();
}
function startGuest(room) { lobby = { kind: "guest", room, status: "", sat: false }; go("lobby"); }
function sit() {
  const room = lobby.room, key = test.mine; lobby.sat = true; lobby.status = "Looking for the table…"; history.replaceState(null, "", linkFor(room)); const m = { kind: "guest", S: null, x: 1, them: "Your friend", room, best: 3 }; if (lobby.m) lobby.m.net.close(); lobby.m = m;
  m.net = net("guest", room, (msg) => { if (!msg) return; if (msg.type === "busy") { if (lobby) { lobby.status = "That table already has two players."; draw(); } } if (msg.type === "state" && msg.v && msg.v.P) { m.S = msg.v; if (!m.S.over) { if (!over.hidden && endShown !== null) shut(); endShown = null; } if (match !== m) { lobby = null; match = m; openTable(); } else sync(); } }, () => m.net.send({ type: "sit", key })); draw();
}
function lobbyHTML() {
  const l = lobby, link = linkFor(l.room); const host = `<h2>Table ${l.room}</h2><p>Send your friend this link. They pick a book, and you both start.</p><code class="code">${esc(link)}</code><div class="btns"><button data-a="cancel">Cancel</button><button data-a="share" class="go">${navigator.share ? "Share the link" : "Copy the link"}</button></div>`;
  const guest = l.sat ? `<h2>Joining ${l.room}</h2><div class="btns"><button data-a="cancel">Cancel</button></div>` : `<h2>Table ${l.room}</h2><p>Pick a book and sit down.</p><div class="books">${Object.entries(BINDERS).map(([k, b]) => `<button data-a="mine-book" data-v="${k}" class="${test.mine === k ? "on" : ""}"><b>${esc(b.n)}</b><small>${esc(b.d)}</small></button>`).join("")}</div><div class="btns"><button data-a="cancel">Cancel</button><button data-a="sit" class="go">Sit down</button></div>`;
  return `<div class="title"><div class="street"></div>${rainHTML}<div class="menu lobby">${l.kind === "host" ? host : guest}<p class="status" aria-live="polite">${esc(l.status)}</p></div></div>`;
}
const joinBox = () => modal(`<h2>Join a table</h2><p>Type the four letters your friend sees.</p><form><input name="code" maxlength="4" autocomplete="off" autocapitalize="characters" spellcheck="false" class="four" aria-label="Table code" placeholder="ABCD"><p class="err" aria-live="polite"></p><div class="btns"><button type="button" data-m="no">Cancel</button><button class="go">Join</button></div></form>`, { no: shut, submit: (f) => { const c = String(f.get("code") || "").trim().toUpperCase(); if (!/^[A-Z]{4}$/.test(c)) { over.querySelector(".err").textContent = "It’s four letters."; return; } shut(); startGuest(c); } });

// ---- clicks everywhere outside the table ----
const ACT = {
  mode: (d) => { mode = d.v; store.set("mode", mode); draw(); }, continue: () => begin(new Game(store.get("last", 0) && load(store.get("last", 0)) ? store.get("last", 0) : [1, 2, 3].find(load), load(load(store.get("last", 0)) ? store.get("last", 0) : [1, 2, 3].find(load)))),
  new: () => { const i = [1, 2, 3].find((q) => !load(q)); if (i) newGame(i); else slots("new"); }, load: () => slots("load"), settings, rules: () => learn("Close"),
  exit: () => { if (g) g.save(); go("bye"); setTimeout(() => window.close(), 50); }, title: () => go("title"), intro: (d) => { const i = +d.i + 1; if (i < INTRO.length) intro(i); else begin(g); },
  best: (d) => { test.best = +d.v; draw(); }, hard: (d) => { test.hard = !!d.v; store.set("hard", test.hard); draw(); }, cpu: startCpu, host: () => startHost(), rehost: () => startHost(store.get("host", null)), join: joinBox, sit, "mine-book": (d) => { test.mine = d.v; store.set("mine", d.v); draw(); },
  cancel: () => { if (lobby && lobby.m) lobby.m.net.close(); lobby = null; history.replaceState(null, "", location.pathname + (params.get("net") === "local" ? "?net=local" : "")); go("title"); },
  share: () => { const url = linkFor(lobby.room); if (navigator.share) navigator.share({ title: "Rumor", text: `Join my table (${lobby.room}):`, url }).catch(() => {}); else (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(() => toast("Copied."), () => toast("Select the link and copy it.")); },
  peek: (d) => { const b = BINDERS[d.v], show = () => modal(`<h2>${esc(b.n)}</h2><p>${esc(b.d)}</p><div class="grid">${b.c.map((no) => `<button class="pocket full" data-m="see" data-no="${no}" aria-label="${esc(label(no))}">${face(no, true)}</button>`).join("")}</div><div class="btns"><button data-m="ok" class="go">Close</button></div>`, { see: (q) => modal(closeUp(+q.no, '<button data-m="b" class="go">Back</button>'), { b: show }, { cls: "wide" }), ok: shut }, { wide: true }); show(); },
  map: () => go("map"), goto: (d) => { g.place = d.v; g.save(); sound("page"); go("place"); }, book: () => { sound("page"); go("book", { back: screen.k === "shop" ? "place" : screen.k }); }, closebook: () => go(screen.back || "place"), tab: (d) => { screen.tab = d.v; sound("page"); draw(); }, mine: (d) => mine(+d.no),
  sort: () => { g.book.sort((a, b) => { const e = (no) => { const p = card(no).p; return p.length ? Math.min(...p.map((q) => (q === "any" ? 4 : EL.indexOf(q.split("|")[0])))) : 5; }; return e(a) - e(b) || card(a).lv - card(b).lv || a - b; }); g.save(); draw(); },
  leave: () => go("place"), stab: (d) => { screen.tab = d.v; draw(); }, buy: (d) => buy(+d.no), sell: (d) => sell(+d.no),
  spot: (d) => { if (d.v === "case") return g.shop(); if (d.v === "box") return modalLoose(); startTalk(TALK[d.v](g)); }, say: talkOn, ask: (d) => { const f = talk.ask[+d.i][1], end = talk.end; if (end) end(g); if (!f) { talk = null; return draw(); } f(g); },
  pause: () => modal(`<h2>${esc(g.name)}</h2><p>Saved as you go, in slot ${g.slot}.</p><div class="stack"><button data-m="no" class="go">Back to it</button><button data-m="set">Settings</button><button data-m="rules">How to play</button><button data-m="quit">Start screen</button></div>`, { no: shut, set: settings, rules: ACT.rules, quit: () => { shut(); g.save(); go("title"); } }),
};
app.addEventListener("click", (e) => { if (match) return; const b = e.target.closest("[data-a]"); if (b && ACT[b.dataset.a]) ACT[b.dataset.a](b.dataset); });
app.addEventListener("change", (e) => { const s = e.target.dataset.sel; if (s) { test[s] = e.target.value; if (s === "mine") store.set("mine", test.mine); draw(); } });
app.addEventListener("input", (e) => { if (e.target.dataset.notes !== undefined) { g.notes = e.target.value; g.save(); } });
app.addEventListener("submit", (e) => { if (e.target.dataset.form !== "name") return; e.preventDefault(); g.name = (new FormData(e.target).get("name") || "").trim().slice(0, 16) || "Stranger"; g.save(); startTalk(TALK.book(g)); });

applySettings();
const jc = (params.get("join") || "").toUpperCase(); if (/^[A-Z]{4}$/.test(jc)) startGuest(jc); else draw();
if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});
// For the tests: look at the game from outside. Nothing in the game uses it.
window.__rumor = { get g() { return g; }, get match() { return match; }, R, step, card, byName, list, RWORD, cap, clone };
