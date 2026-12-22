// Branch E: the rules of a contest. Pure functions over a plain JSON state, no DOM, so the tests, the simulations, the
// computer opponent, a save file and a linked friend all use the same thing.
//
// CAM'S (Branch D's settled list): levels; levels add up to the turn's number across the whole turn; face down, back and
// forth, then everything flips; nobody is passed automatically; the first player alternates every turn; five turns a round; balanced worlds only; a tie goes to fewer
// places; best of three; one binder for all rounds; the void; the stake is what you played; conceding any time.
// Fire destroys (to the void), water washes back (to the owner's binder), earth buries (flipped over, uncovered by paying
// for it again or waiting for the next round), air moves; "you just can't bury a card that somebody only just played".
//
// BEING TRIED (Cam, Dec 22, after playing: "I kind of like the idea that I could 'lock in' more than one play at a time,
// then pass, then continue if my opponent played something"): on your move you put down as many cards as you like, then
// lock them in, which hands over the move. If the other player then plays something you can go on with the levels you
// have left; if they play nothing, the turn ends. Branch D still plays one card at a time.
//
// CLAUDE'S CALLS, to fill the gaps (each is listed in the Branch E doc):
//   1. Cards flip in the order they were played, so there is never a tie to break about what happens first.
//   2. A place can't be affected on the turn it flips. Cam's line about burying, made the rule for everything.
//   3. Every effect happens when its place turns face up, and is always a "may".
//   4. A buried place keeps its spot and its pips stop counting. Pay its level to turn it back up at the end of that
//      turn, when it acts again. Or wait: it stays on the table and turns back up, without acting, as the next round starts
//      (Cam: "pushes" it into the next round; "it's still on the table"; "either wait or like replay it"). Whoever's side
//      it's on does the paying.
//   5. At most three worlds a side.
//   6. Meta cards are said, not placed: face up, at once, for their level.
//   7. Three rounds at most. Even on rounds, the most world points over the whole contest wins; still even, it's a draw
//      and nobody takes a card.
import { card } from "./cards.js";

export const ORDER = ["water", "earth", "fire", "air"]; // pip order is always water, earth, fire, air
export const MIN_BINDER = 15, MAX_BINDER = 24, SPOTS = 4, TURNS = 5, WORLDS = 3;
export const otherOf = (x) => 1 - x;
const clone = (o) => JSON.parse(JSON.stringify(o));
const emptyWorld = () => Array(SPOTS).fill(null);
const pipRank = (p) => (p === "any" ? 4 : ORDER.indexOf(p.split("|")[0]) + (p.includes("|") ? 0.5 : 0));
export const sortPips = (ps) => [...ps].sort((a, b) => pipRank(a) - pipRank(b));

export function checkBinder(nos) {
  if (nos.length < MIN_BINDER) return `A book needs at least ${MIN_BINDER} cards.`;
  if (nos.length > MAX_BINDER) return `A book holds at most ${MAX_BINDER} cards.`;
  if (new Set(nos).size !== nos.length) return "One of each card in a book.";
  if (nos.some((n) => !card(n))) return "There's a card in here nobody has heard of.";
  return null;
}

// best: 3 for best of three, 1 for a single round.
export function newContest({ binders, names = ["Player 1", "Player 2"], first = 0, best = 3 }) {
  for (const b of binders) { const e = checkBinder(b); if (e) throw new Error(e); }
  const P = [0, 1].map((x) => ({ name: names[x], size: binders[x].length, book: [...binders[x]], binder: [...binders[x]], voidPile: [], worlds: [emptyWorld()], played: [],
    spent: 0, bonus: 0, nextBonus: 0, tall: false, look: false, eaves: false }));
  const s = { v: 1, best, round: 1, turn: 1, turns: TURNS, lead: first, lead0: first, toMove: first, phase: "play", drafts: [], said: 0, moved: false, last: null,
    queue: [], fx: null, ask: null, seq: 0, wins: [0, 0], total: [0, 0], rounds: [], stake: 1, call: false, allin: false, P, over: null, log: [], beat: 0, note: null };
  say(s, `Round 1, turn 1. ${names[first]} goes first.`);
  return s;
}
function say(s, t) { s.log.unshift(t); if (s.log.length > 120) s.log.length = 120; }
// The table's caption for what just happened: who, which card, what it did, and to whom.
function note(s, n) { s.beat++; s.note = { beat: s.beat, ...n }; }

// A contest saved before Dec 22 held one card at a time.
export function mend(s) { if (s && !s.drafts) { s.drafts = s.draft ? [s.draft] : []; delete s.draft; s.said = 0; s.moved = !!s.queue.length || !!s.streak; delete s.streak; } return s; }

// ---- reading the table ----
export function locate(s, id) {
  for (const side of [0, 1]) for (let w = 0; w < s.P[side].worlds.length; w++) {
    const k = s.P[side].worlds[w].findIndex((t) => t && t.id === id);
    if (k >= 0) return { side, w, k, t: s.P[side].worlds[w][k] };
  }
  return null;
}
export const levelsFor = (s, x) => Math.max(0, s.turn + s.P[x].bonus);
export const levelsLeft = (s, x) => levelsFor(s, x) - s.P[x].spent;
export function costOf(s, x, no) {
  const c = card(no);
  if (c.kind === "place" && s.P[x].tall) return Math.min(1, c.lv);
  if (c.fx.small && s.P[x].size === MIN_BINDER) return 1;
  return c.lv;
}
const can = (pip, el) => pip === "any" || pip.split("|").includes(el);
// The pips a world shows: face-up places only; Mirage shows what's beside it (the other place in its row).
export function pipsAt(world, k) {
  const t = world[k]; if (!t || t.down || !t.no) return [];
  const c = card(t.no); if (!c.fx.copy) return c.p;
  const b = world[k ^ 1]; if (!b || b.down || !b.no) return [];
  const bc = card(b.no); return bc.fx.copy ? [] : bc.p;
}
export const worldPips = (world) => world.flatMap((_, k) => pipsAt(world, k));
const PERMS = (() => { const out = []; const go = (a, r) => { if (!r.length) out.push(a); r.forEach((x, i) => go([...a, x], [...r.slice(0, i), ...r.slice(i + 1)])); }; go([], ORDER); return out; })();
const isMono = (ps) => ORDER.some((el) => ps.every((p) => can(p, el)));
const isEach = (ps) => PERMS.some((perm) => ps.every((p, i) => can(p, perm[i])));
export const balanced = (ps) => ps.length === 4 && (isMono(ps) || isEach(ps));
export const couldBalance = (ps) => ps.length <= 4 && (isMono(ps) || isEach(ps)); // nothing here spoils it yet
export function worldPoint(world) {
  if (!balanced(worldPips(world))) return 0;
  return 1 + world.reduce((n, t) => n + (t && !t.down && t.no ? card(t.no).fx.bonus || 0 : 0), 0);
}
export const points = (s, x) => s.P[x].worlds.reduce((n, w) => n + worldPoint(w), 0);
export const placesOn = (s, x) => s.P[x].worlds.reduce((n, w) => n + w.filter(Boolean).length, 0);
export const countEl = (s, x, el) => s.P[x].worlds.reduce((n, w) => n + worldPips(w).filter((p) => can(p, el)).length, 0);
export const immune = (t, verb) => !t.down && (card(t.no).fx.no || []).includes(verb);

// ---- moves ----
const openMove = (s, x) => !s.over && s.phase === "play" && s.toMove === x;
// After Hush the other player gets one more card, whatever it is.
export const roomFor = (s, x) => s.hush !== x || !s.drafts.length;
// A spot in one of your worlds; w one past the end starts a new world, up to three.
const openSpot = (s, side, w, k) => {
  const ws = s.P[side].worlds; if (k < 0 || k >= SPOTS || w < 0) return false;
  return w === ws.length ? ws.length < WORLDS : !!ws[w] && !ws[w][k];
};
function putAt(s, side, w, k, t) { const ws = s.P[side].worlds; if (w === ws.length) ws.push(emptyWorld()); ws[w][k] = t; }
function tidy(s, side) { const ws = s.P[side].worlds; while (ws.length > 1 && ws[ws.length - 1].every((t) => !t)) ws.pop(); }

export function place(s, x, no, w, k) {
  const p = s.P[x], i = p.binder.indexOf(no), c = card(no);
  if (!openMove(s, x) || !roomFor(s, x) || i < 0 || c.kind !== "place" || !openSpot(s, x, w, k)) return false;
  const cost = costOf(s, x, no); if (cost > levelsLeft(s, x)) return false;
  p.binder.splice(i, 1);
  const id = "c" + ++s.seq;
  putAt(s, x, w, k, { id, no, owner: x, down: true });
  p.spent += cost; s.drafts.push({ id, cost, at: i, tall: p.tall }); p.tall = false;
  return true;
}
// Uncover one of the buried places on your side: pay its level, and it turns face up with this turn's cards.
export function dig(s, x, id) {
  const at = locate(s, id);
  if (!openMove(s, x) || !roomFor(s, x) || !at || at.side !== x || !at.t.buried || at.t.dig) return false;
  const cost = costOf(s, x, at.t.no); if (cost > levelsLeft(s, x)) return false;
  at.t.dig = true; s.P[x].spent += cost; s.drafts.push({ id, cost, dig: true, tall: s.P[x].tall }); s.P[x].tall = false;
  return true;
}
// Undo a card you've put down but not locked in: the one named, or the last.
export function takeBack(s, x, id = null) {
  if (!openMove(s, x) || !s.drafts.length) return false;
  const i = id ? s.drafts.findIndex((q) => q.id === id) : s.drafts.length - 1; if (i < 0) return false;
  const d = s.drafts[i], at = locate(s, d.id), p = s.P[x];
  if (d.dig) delete at.t.dig; else { p.worlds[at.w][at.k] = null; p.binder.splice(d.at, 0, at.t.no); tidy(s, x); }
  p.spent -= d.cost; if (d.tall) p.tall = true; s.drafts.splice(i, 1);
  return true;
}
// Lock in what you've put down and hand over the move, or pass if you've put nothing down. A pass ends the turn, unless
// it's the turn's first move: then the other player still gets theirs.
export function commit(s, x) {
  if (!openMove(s, x)) return false;
  const n = s.drafts.length, digs = s.drafts.filter((d) => d.dig), put = n - digs.length, acted = n || s.said, first = !s.moved;
  for (const d of digs) say(s, `${s.P[x].name} started uncovering ${card(locate(s, d.id).t.no).n}.`);
  if (put) say(s, `${s.P[x].name} placed ${put === 1 ? "a card" : `${put} cards`} face down.`);
  if (!acted) say(s, `${s.P[x].name} passed.`);
  s.queue.push(...s.drafts.map((d) => d.id)); s.last = n ? { x, t: put ? "play" : "dig", n: put || n } : s.said ? { ...s.last } : { x, t: "pass" };
  s.drafts = []; s.said = 0; s.moved = true; s.beat++;
  if ((!acted && !first) || s.hush === x) return endPlays(s);
  s.toMove = otherOf(x);
  return true;
}
// Why saying this meta card now would do nothing at all, or null if it would do something.
export function wasted(s, x, no) {
  const say = card(no).fx.say, last = s.turn >= s.turns || s.call;
  if (say === "echo" && !s.P[x].voidPile.some((n) => card(n).kind === "place")) return "Your void has no places in it yet.";
  if ((say === "patience" || say === "heckle") && last) return "There’s no next turn this round.";
  if (say === "call" && last) return "The round already ends after this turn.";
  if (say === "allin" && (s.allin || s.round >= s.best)) return "This round already decides the contest.";
  if (say === "hush" && s.hush !== undefined && s.hush !== null) return "This turn is already ending.";
  return null;
}
// Say a meta card: face up, at once. It's still your move afterwards.
export function speak(s, x, no) {
  const p = s.P[x], i = p.binder.indexOf(no), c = card(no), o = otherOf(x);
  if (!openMove(s, x) || !roomFor(s, x) || i < 0 || c.kind !== "meta" || c.lv > levelsLeft(s, x)) return false;
  if (wasted(s, x, no)) return false;
  p.binder.splice(i, 1); p.voidPile.push(no); p.spent += c.lv; if (!p.played.includes(no)) p.played.push(no);
  s.said++; s.last = { x, t: "say", no };
  say(s, `${p.name} said ${c.n}: ${c.t}`); note(s, { x, no, verb: "say" });
  switch (c.fx.say) {
    case "look": p.look = s.P[o].binder.filter(Boolean); break; // their book as it is now: what they place afterwards stays hidden
    case "eaves": p.eaves = true; break;
    case "patience": p.nextBonus += 2; break;
    case "heckle": s.P[o].nextBonus -= 1; break;
    case "raise": s.stake++; break;
    case "tall": p.tall = true; break;
    case "call": s.call = true; break;
    case "linger": s.turns++; break;
    case "allin": s.allin = true; break;
    case "hush": s.hush = o; break;
    case "echo": s.phase = "choose"; s.ask = { x, no, op: "retrieve", left: 1, meta: true }; return true;
    case "rematch": startOver(s); return true;
  }
  if (s.hush === x) return endPlays(s);
  return true;
}
function startOver(s) {
  for (const side of [0, 1]) for (const w of s.P[side].worlds) for (const t of w) if (t) { s.P[t.owner].binder.push(t.no); }
  for (const p of s.P) Object.assign(p, { worlds: [emptyWorld()], spent: 0, bonus: 0, nextBonus: 0, tall: false, look: false, eaves: false });
  Object.assign(s, { turn: 1, turns: TURNS, queue: [], drafts: [], said: 0, moved: false, call: false, hush: null, phase: "play", toMove: s.lead0 });
  s.lead = s.toMove;
  say(s, `Round ${s.round} starts over. ${s.P[s.lead].name} goes first.`);
}
function endPlays(s) { s.phase = "reveal"; s.said = 0; s.note = null; return true; }

// ---- the end of a turn: cards flip one at a time, in the order they were played ----
// Each call does one visible thing. The table calls it on a timer; tests and simulations call it in a loop.
export function advance(s) {
  if (s.over || s.phase !== "reveal") return false;
  if (s.fx) { startEffect(s); return true; }
  if (s.queue.length) {
    const at = locate(s, s.queue.shift()); if (!at) return true;
    const t = at.t, again = !!t.buried;
    t.down = false; delete t.buried; delete t.dig; t.fresh = true;
    if (!s.P[t.owner].played.includes(t.no)) s.P[t.owner].played.push(t.no);
    say(s, `${s.P[at.side].name}: ${card(t.no).n}${again ? ", uncovered" : ""}.`); note(s, { x: at.side, no: t.no, verb: "flip", id: t.id });
    if (card(t.no).fx.op) s.fx = { id: t.id, no: t.no, x: at.side };
    return true;
  }
  endTurn(s); return true;
}
function startEffect(s) {
  const { id, no, x } = s.fx, f = card(no).fx; s.fx = null;
  if (f.op === "destroyAll") {
    for (const side of [0, 1]) for (const w of s.P[side].worlds) for (const t of [...w]) if (t && t.id !== id && touchable(t, "destroy", f.max)) hit(s, "destroy", t.id, { x, no });
    return;
  }
  s.ask = { x, no, src: id, op: f.op, max: f.max ?? null, own: !!f.own, left: f.count || 1, self: f.self || null, pick: null };
  if (!options(s).length) { s.ask = null; note(s, { x, no, verb: "none", op: f.op }); return; }
  s.phase = "choose";
}
const VERB = { destroy: "destroy", wash: "wash", bury: "bury", move: "move", cross: "move", swap: "move", washWorld: "wash" };
// Can this place be affected at all? Face up, not turned up this turn, low enough, and not proof against it.
const touchable = (t, verb, max) => !!t && !t.down && !t.fresh && !!t.no && (max === null || max === undefined || card(t.no).lv <= max) && !immune(t, verb);

// What the player being asked may choose right now.
export function options(s) {
  const a = s.ask; if (!a) return [];
  const out = [], each = (fn) => { for (const side of [0, 1]) s.P[side].worlds.forEach((w, wi) => w.forEach((t, k) => fn(side, wi, k, t))); };
  if (a.op === "bluff") return [{ yes: true }];
  if (a.op === "retrieve") return s.P[a.x].voidPile.filter((n) => card(n).kind === "place").map((no) => ({ no }));
  if (a.op === "washWorld") { for (const side of [0, 1]) s.P[side].worlds.forEach((w, wi) => { if (w.some((t) => touchable(t, "wash"))) out.push({ side, w: wi }); }); return out; }
  if ((a.op === "move" || a.op === "cross") && a.pick) { // where to?
    const at = locate(s, a.pick); if (!at) return [];
    const side = a.op === "cross" ? otherOf(at.side) : at.side, ws = s.P[side].worlds;
    for (let w = 0; w <= ws.length; w++) for (let k = 0; k < SPOTS; k++) if (openSpot(s, side, w, k)) out.push({ side, w, k });
    return out;
  }
  each((side, w, k, t) => {
    if (!touchable(t, VERB[a.op], a.max) || t.id === a.pick || (a.own && side !== a.x)) return;
    if (a.op === "cross" && !roomOn(s, otherOf(side))) return;
    out.push({ id: t.id });
  });
  if (a.op === "swap" && !a.pick && out.length < 2) return [];
  return out;
}
const roomOn = (s, side) => s.P[side].worlds.length < WORLDS || s.P[side].worlds.some((w) => w.some((t) => !t));
const same = (a, b) => a.id === b.id && a.no === b.no && a.side === b.side && a.w === b.w && a.k === b.k && a.yes === b.yes;

// Choose one of options(s), or null to leave it.
export function choose(s, x, o) {
  const a = s.ask;
  if (s.phase !== "choose" || !a || a.x !== x) return false;
  if (o === null || o === undefined) {
    if (a.pick && a.op !== "swap") { a.pick = null; return true; } // not there after all: pick a different place
    say(s, `${s.P[x].name} let ${card(a.no).n} be.`); return doneAsking(s, false);
  }
  if (!options(s).some((q) => same(q, o))) return false;
  const by = { x, no: a.no };
  if (a.op === "bluff") { const at = locate(s, a.src); s.P[at.side].worlds[at.w][at.k] = null; s.P[at.t.owner].binder.push(at.t.no); tidy(s, at.side); say(s, `${s.P[x].name} was bluffing. Bluff went back to the book.`); note(s, { ...by, verb: "wash", hits: [at.t.no] }); return doneAsking(s, true); }
  if (a.op === "retrieve") { const v = s.P[x].voidPile; v.splice(v.indexOf(o.no), 1); s.P[x].binder.push(o.no); say(s, `${card(o.no).n} came back from ${s.P[x].name}'s void.`); note(s, { ...by, verb: "retrieve", hits: [o.no] }); return doneAsking(s, true); }
  if (a.op === "washWorld") { for (const t of [...s.P[o.side].worlds[o.w]]) if (touchable(t, "wash")) hit(s, "wash", t.id, by); return doneAsking(s, true); }
  if (a.op === "move" || a.op === "cross") {
    if (!a.pick) { a.pick = o.id; return true; }
    const at = locate(s, a.pick), t = at.t;
    s.P[at.side].worlds[at.w][at.k] = null; putAt(s, o.side, o.w, o.k, t); tidy(s, at.side); tidy(s, o.side);
    say(s, `${card(a.no).n} moved ${card(t.no).n}${o.side !== at.side ? " across the table" : ""}.`); note(s, { ...by, verb: "move", id: t.id, hits: [t.no] });
    a.pick = null; a.done = [...(a.done || []), t.id];
    return again(s);
  }
  if (a.op === "swap") {
    if (!a.pick) { a.pick = o.id; return true; }
    const p = locate(s, a.pick), q = locate(s, o.id);
    s.P[p.side].worlds[p.w][p.k] = q.t; s.P[q.side].worlds[q.w][q.k] = p.t;
    say(s, `${card(a.no).n} swapped ${card(p.t.no).n} and ${card(q.t.no).n}.`); note(s, { ...by, verb: "move", hits: [p.t.no, q.t.no] });
    return doneAsking(s, true);
  }
  hit(s, a.op, o.id, by);
  return again(s);
}
function again(s) { const a = s.ask; a.left--; if (a.left > 0 && options(s).length) return true; return doneAsking(s, true); }
function doneAsking(s, did) {
  const a = s.ask; s.ask = null;
  if (a.self && did) { const at = locate(s, a.src); if (at) hit(s, a.self, at.t.id, { x: a.x, no: a.no }, true); }
  if (a.meta && s.hush === a.x) endPlays(s); else if (a.meta) s.phase = "play"; else s.phase = "reveal";
  return true;
}
function hit(s, verb, id, by) {
  const at = locate(s, id); if (!at) return;
  const t = at.t, name = card(t.no).n;
  if (verb === "bury") { t.down = true; t.buried = true; }
  else { s.P[at.side].worlds[at.w][at.k] = null; (verb === "destroy" ? s.P[t.owner].voidPile : s.P[t.owner].binder).push(t.no); tidy(s, at.side); }
  const past = { destroy: "destroyed", wash: "washed away", bury: "buried" }[verb];
  say(s, by.no === t.no ? `${name} ${past === "destroyed" ? "burned itself out" : "washed itself back"}.` : `${card(by.no).n} ${past} ${name}.`);
  note(s, { ...by, verb, id, hits: [t.no] });
}

function endTurn(s) {
  for (const p of s.P) { for (const w of p.worlds) for (const t of w) if (t) delete t.fresh; p.look = p.eaves = false; } s.hush = null;
  // Archipelago: eight water on your side wins the round outright (a second way to win, DUEL-26).
  const flood = [0, 1].filter((x) => s.P[x].worlds.some((w) => w.some((t) => t && !t.down && card(t.no).fx.win && countEl(s, x, card(t.no).fx.win.el) >= card(t.no).fx.win.n)));
  if (flood.length === 1) return endRound(s, flood[0]);
  if (s.turn >= s.turns || s.call) return endRound(s);
  s.turn++; s.lead = otherOf(s.lead); s.toMove = s.lead; s.last = null; s.said = 0; s.moved = false; s.phase = "play";
  for (const p of s.P) { p.spent = 0; p.bonus = p.nextBonus; p.nextBonus = 0; }
  say(s, `Turn ${s.turn}. ${s.P[s.lead].name} goes first.`); s.beat++;
}
function endRound(s, outright = -1) {
  const pt = [points(s, 0), points(s, 1)], pl = [placesOn(s, 0), placesOn(s, 1)];
  const w = outright >= 0 ? outright : pt[0] !== pt[1] ? (pt[0] > pt[1] ? 0 : 1) : pl[0] !== pl[1] ? (pl[0] < pl[1] ? 0 : 1) : -1;
  s.rounds.push({ winner: w, points: pt, places: pl, outright: outright >= 0 });
  s.total[0] += pt[0]; s.total[1] += pt[1]; if (w >= 0) s.wins[w]++;
  say(s, w < 0 ? `Round ${s.round} is a draw.` : `${s.P[w].name} won round ${s.round}${outright >= 0 ? " with Archipelago" : ""}.`); s.beat++;
  const need = Math.ceil(s.best / 2);
  if (s.allin && w >= 0) return finish(s, w);
  if (w >= 0 && s.wins[w] >= need) return finish(s, w);
  if (s.round >= s.best) return finish(s, s.wins[0] !== s.wins[1] ? (s.wins[0] > s.wins[1] ? 0 : 1) : s.total[0] !== s.total[1] ? (s.total[0] > s.total[1] ? 0 : 1) : -1);
  s.phase = "between"; s.allin = false;
}
// The next round. What was on the table goes to its owner's void, except: places that stay, places that return, and
// places still buried, which waited it out: they turn back up where they are, and don't act.
export function nextRound(s) {
  if (s.over || s.phase !== "between") return false;
  for (const side of [0, 1]) {
    const kept = [];
    for (const w of s.P[side].worlds) {
      const keep = w.map((t) => {
        if (!t) return null; const c = card(t.no), o = s.P[t.owner];
        if (t.buried) { t.down = false; delete t.buried; delete t.dig; return t; }
        if (c.fx.tide) { o.binder.push(t.no); return null; }
        if (c.fx.keep) return t;
        o.voidPile.push(t.no); return null;
      });
      if (keep.some(Boolean)) kept.push(keep);
    }
    s.P[side].worlds = kept.length ? kept : [emptyWorld()];
    Object.assign(s.P[side], { spent: 0, bonus: 0, nextBonus: 0, tall: false, look: false, eaves: false });
  }
  s.round++; s.turn = 1; s.turns = TURNS; s.call = false; s.lead = otherOf(s.lead); s.lead0 = s.lead; s.toMove = s.lead; s.queue = []; s.last = null; s.said = 0; s.moved = false; s.phase = "play";
  say(s, `Round ${s.round}, turn 1. ${s.P[s.lead].name} goes first.`); s.beat++;
  return true;
}
export function concede(s, x) {
  if (s.over) return false;
  say(s, `${s.P[x].name} conceded.`);
  // a card still face down was never played, so it goes back to its owner's binder
  for (const side of [0, 1]) for (const w of s.P[side].worlds) w.forEach((t, k) => { if (t && t.down && !t.buried) { s.P[t.owner].binder.push(t.no); w[k] = null; } });
  s.queue = []; s.drafts = []; s.fx = null; s.ask = null;
  finish(s, otherOf(x)); s.over.conceded = true; return true;
}
function finish(s, winner) {
  s.phase = "over";
  s.over = { winner, loser: winner < 0 ? -1 : otherOf(winner), conceded: false, taken: [] };
  say(s, winner < 0 ? "The contest is a draw. Nobody takes a card." : `${s.P[winner].name} won the contest.`); s.beat++;
  return true;
}
// The stake: the winner takes a card of their choice from what the loser played (one more for each Raise).
export const claimable = (s) => (s.over && s.over.winner >= 0 ? s.P[s.over.loser].played.filter((n) => !s.over.taken.includes(n)) : []);
export const claimsLeft = (s) => (s.over ? Math.min(s.stake - s.over.taken.length, claimable(s).length) : 0);
export function claim(s, x, no) {
  if (!s.over || s.over.winner !== x || claimsLeft(s) < 1 || !claimable(s).includes(no)) return false;
  s.over.taken.push(no); say(s, `${s.P[x].name} took ${card(no).n}.`); s.beat++;
  return true;
}

// ---- one door in, for the table, the computer and a linked friend ----
export function apply(s, x, a) {
  if (!a || typeof a.t !== "string") return false;
  switch (a.t) {
    case "place": return place(s, x, a.no, a.w, a.k);
    case "dig": return dig(s, x, a.id);
    case "back": return takeBack(s, x, a.id ?? null);
    case "commit": return commit(s, x);
    case "say": return speak(s, x, a.no);
    case "choose": return choose(s, x, a.o ?? null);
    case "next": return nextRound(s);
    case "concede": return concede(s, x);
    case "claim": return claim(s, x, a.no);
    default: return false;
  }
}
// What one player may see. The other binder is a count unless they've looked; the other player's face-down cards have no
// name unless they've eavesdropped; cards the other player hasn't locked in yet aren't there at all.
export function viewFor(s, x) {
  const v = clone(s), o = otherOf(x), me = v.P[x], them = v.P[o];
  const peek = me.look; them.seen = peek || null; them.binder = them.binder.map(() => 0); for (const p of v.P) p.look = !!p.look;
  if (v.toMove === o) for (const d of v.drafts.splice(0)) {
    const at = locate(v, d.id); if (!at) continue;
    if (d.dig) delete at.t.dig; else { them.worlds[at.w][at.k] = null; tidy(v, o); them.binder.push(0); }
    them.spent -= d.cost; if (d.tall) them.tall = true;
  }
  for (const p of v.P) for (const w of p.worlds) for (const t of w) if (t && t.down && !t.buried && t.owner === o && !me.eaves) t.no = 0;
  them.book = [];
  v.seat = x;
  return v;
}
