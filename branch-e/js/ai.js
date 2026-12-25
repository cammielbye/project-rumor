// The computer opponent. It gets the same view a person would (viewFor), so it never sees your binder or your face-down
// cards. step(view, me, style) returns the one action it takes now.
//
// How it thinks: it plans the rest of its turn with a small beam search over its own binder, scoring worlds by how
// close they are to balanced and what each effect would do to the table as it stands, less what a card is worth keeping
// for later rounds. Styles bend that:
//   thrift   how dear a card is (1 is normal; higher saves more for later rounds)
//   noise    how often it misjudges
//   eager    plays something every turn if anything fits, and passes only when it must
//   early    likes its best cards out early
//   slip     how often it just puts something down, anywhere it fits, the way people do
//   love     the element it reaches for, and takes when it wins
import { card } from "./cards.js";
import * as R from "./rules.js";

const DEF = { thrift: 1, noise: 4, eager: false, early: 0, slip: 0, love: null };
const rnd = (n) => (Math.random() - 0.5) * 2 * n;

// What a world is worth to its owner with `left` turns still to come.
function worldValue(w, left) {
  const ps = R.worldPips(w), room = w.filter((t) => !t).length, buried = w.filter((t) => t && t.buried).length;
  const pt = R.worldPoint(w); if (pt) return 100 * pt;
  if (!ps.length) return 0;
  if (!R.couldBalance(ps)) return -6;
  const need = 4 - ps.length;
  if (left <= 0) return 0;
  if (room + buried === 0) return 0;
  return [0, 6, 18, 40][ps.length] * (need <= left * 2 ? 1 : 0.4) * (left >= 2 ? 1 : 0.8);
}
const sideValue = (ws, left) => { let v = 0; for (const w of ws) { v += worldValue(w, left); for (const t of w) if (t) v -= 1; } return v; };
// The whole table from x's side.
export const standing = (s, x, left = s.turns - s.turn) => sideValue(s.P[x].worlds, left) - sideValue(s.P[1 - x].worlds, left);

// Rounds that could still follow this one, and so what a card in the binder is worth.
function keepWorth(s, x, no, st) {
  const later = s.over ? 0 : s.allin ? 0 : s.best === 1 ? 0 : Math.max(0, s.best - s.round);
  if (!later) return 0.5;
  const c = card(no), per = s.P[x].binder.length / (later + 1), tight = Math.min(2, Math.max(0.6, 6.5 / Math.max(1, per)));
  // Safely ahead already? A second point this round buys little, so cards are dearer.
  const o = s.P[1 - x], threats = o.worlds.filter((w) => R.worldPips(w).length >= 2 || w.filter((t) => t && t.down).length >= 2).length;
  const ahead = R.points(s, x) > threats ? 2.2 : 1;
  const mustWin = s.wins[1 - x] > s.wins[x] ? 0.5 : 1;
  if (c.fx.tide) return 0.5;
  return 4 * (3 + c.lv * 2.2 + (c.r === "S" ? 6 : 0)) * tight * ahead * st.thrift * mustWin * (later === 1 ? 0.8 : 1);
}

// Level 0 places are free, so the computer could empty them all onto the table on turn 1. It plays one a turn at most, from
// turn 2, which is easier to follow and keeps some back as last words.
function freeNow(s, x) { return s.turn > 1 && !s.P[x].worlds.flat().some((t) => t && t.no && t.down && !t.buried && card(t.no).lv === 0 && (s.queue.includes(t.id) || s.drafts.some((d) => d.id === t.id))); }

// ---- choosing targets ----
function bestChoice(s, x, st) {
  const base = standing(s, x); let best = null, bv = -1e9;
  for (const o of R.options(s)) {
    let v;
    if (s.ask.op === "retrieve") { const c = card(o.no); v = 5 + c.lv * 3 + (c.r === "S" ? 8 : 0); }
    else if (s.ask.op === "bluff") { const at = R.locate(s, s.ask.src); const t = JSON.parse(JSON.stringify(s)); t.P[at.side].worlds[at.w][at.k] = null; v = standing(t, x) - base + keepWorth(s, x, at.t.no, st); }
    else {
      const t = JSON.parse(JSON.stringify(s)); R.choose(t, x, o);
      if (t.phase === "choose" && t.ask && t.ask.pick) { // look one step further: where would it go?
        let inner = -1e9; for (const o2 of R.options(t)) { const u = JSON.parse(JSON.stringify(t)); R.choose(u, x, o2); inner = Math.max(inner, standing(u, x)); } v = inner - base;
      } else v = standing(t, x) - base;
      if (o.id) { const at = R.locate(s, o.id); const c = card(at.t.no); v += (at.t.owner === x ? -1 : 1) * (s.ask.op === "destroy" ? 2 + c.lv * 1.5 : s.ask.op === "wash" ? -0.5 : 1); if (at.t.owner === x && s.ask.op === "wash" && c.fx.op) v += 2; }
    }
    if (v > bv) { bv = v; best = o; }
  }
  return { o: best, v: bv };
}

// A guess at what a card's effect would do if it flipped now.
const memo = { key: null, m: new Map() };
function effectValue(s, x, no) {
  const f = card(no).fx; if (!f.op || f.op === "bluff") return 0;
  if (memo.key !== s) { memo.key = s; memo.m = new Map(); }
  if (memo.m.has(no)) return memo.m.get(no);
  const left = s.turns - s.turn; let v = 0;
  if (f.op === "retrieve") { const vs = s.P[x].voidPile.filter((n) => card(n).kind === "place").map((n) => card(n).lv); v = s.best > 1 && s.round < s.best && vs.length ? 5 + Math.max(...vs) * 2 : 0; }
  else {
    const t = JSON.parse(JSON.stringify(s)); for (const p of t.P) for (const w of p.worlds) for (const q of w) if (q && q.down && !q.no) q.no = 0;
    const id = "ghost", side = t.P[x]; t.phase = "reveal"; t.fx = { id, no, x }; t.drafts = [];
    const base = standing(t, x, left);
    R.advance(t); let g = 0;
    while (t.phase === "choose" && g++ < 6) { const b = pick(t, x); if (!b || b.v <= 0.5) break; if (!R.choose(t, x, b.o)) break; if (t.ask && t.ask.pick) { const b2 = pick(t, x); if (!b2) break; R.choose(t, x, b2.o); } }
    v = standing(t, x, left) - base;
    void side;
  }
  memo.m.set(no, v); return v;
}
function pick(t, x) {
  const base = standing(t, x); let best = null, bv = -1e9;
  for (const o of R.options(t)) {
    const u = JSON.parse(JSON.stringify(t)); R.choose(u, x, o); let v;
    if (u.ask && u.ask.pick && u.phase === "choose") { v = -1e9; for (const o2 of R.options(u)) { const w = JSON.parse(JSON.stringify(u)); R.choose(w, x, o2); v = Math.max(v, standing(w, x) - base); } } else v = standing(u, x) - base;
    if (v > bv) { bv = v; best = o; }
  }
  return best ? { o: best, v: bv } : null;
}

// ---- planning the rest of the turn ----
function plan(s, x, st) {
  const p = s.P[x], left = s.turns - s.turn, budget = R.levelsLeft(s, x);
  // my table as it will be: my own face-down cards count as face up
  const ws0 = p.worlds.map((w) => w.map((t) => (t ? { ...t, down: !!t.buried && !t.dig } : null)));
  const base = sideValue(ws0, left);
  const zero = freeNow(s, x), cards = p.binder.filter((no) => no && card(no).kind === "place" && (card(no).lv > 0 || zero));
  let beam = [{ ws: ws0, spent: 0, v: 0, first: null, used: [], dug: [] }], best = { v: 0, first: null, n: 0 };
  const lateLove = (c) => (st.love && c.p.some((q) => q.includes(st.love)) ? 3 : 0);
  for (let depth = 0; depth < 4; depth++) {
    const next = [];
    for (const b of beam) {
      const add = (ws, no, first, extra, cost) => {
        const val = sideValue(ws, left) - base + b.ev + extra; next.push({ ws, spent: b.spent + cost, ev: b.ev + extra, v: val, first: b.first || first, used: [...b.used, no], dug: b.dug });
      };
      b.ev = b.ev || 0;
      for (const no of cards) {
        if (b.used.includes(no)) continue;
        const cost = R.costOf(s, x, no); if (cost > budget - b.spent) continue;
        const c = card(no), ev = effectValue(s, x, no) * (left > 0 || true ? 0.85 : 1) - keepWorth(s, x, no, st) + (st.early ? st.early * c.lv : 0) + lateLove(c) + rnd(st.noise) * 0.5 - (c.fx.op && effectValue(s, x, no) < 6 && left > 0 ? 5 : 0);
        const spots = [];
        b.ws.forEach((w, wi) => { const pos = c.fx.copy || w.some((t) => t && card(t.no || 1).fx.copy); let done = false; for (let k = 0; k < 4; k++) if (!w[k] && (!done || pos)) { spots.push([wi, k]); done = true; } });
        if (b.ws.length < R.WORLDS && !b.ws.some((w) => w.every((t) => !t))) spots.push([b.ws.length, 0]);
        for (const [w, k] of spots) {
          const ws = b.ws.map((q) => q.slice()); if (w === ws.length) ws.push([null, null, null, null]); ws[w][k] = { no, owner: x, down: false };
          add(ws, no, { t: "place", no, w, k }, ev, cost);
        }
      }
      p.worlds.forEach((w, wi) => w.forEach((t, k) => { // uncovering
        if (!t || !t.buried || t.dig || b.dug.includes(t.id)) return; const cost = R.costOf(s, x, t.no); if (cost > budget - b.spent) return;
        const ws = b.ws.map((q) => q.slice()); ws[wi][k] = { ...t, down: false }; const l = next.length; add(ws, "d" + t.id, { t: "dig", id: t.id }, effectValue(s, x, t.no) * 0.8, cost); next[l].dug = [...b.dug, t.id];
      }));
    }
    if (!next.length) break;
    next.sort((a, b) => b.v - a.v); beam = next.slice(0, 14);
    if (beam[0].v > best.v + 0.01 || (!best.first && st.eager)) best = { v: beam[0].v, first: beam[0].first, n: depth + 1 };
  }
  return best;
}

// Meta cards, by rule of thumb.
function sayWhat(s, x, st, planned) {
  const p = s.P[x], left = s.turns - s.turn, free = R.levelsLeft(s, x), lead = R.points(s, x) - R.points(s, 1 - x);
  const mine = p.worlds.reduce((n, w) => n + worldValue(w, left), 0), have = (say) => p.binder.find((no) => no && card(no).fx.say === say && card(no).lv <= free && !R.wasted(s, x, no));
  const spare = (no) => free - card(no).lv >= 0 && (!planned.first || planned.v < 12);
  let c;
  if ((c = have("call")) && lead > 0 && left > 0 && !s.P[1 - x].worlds.some((w) => w.some((t) => t && t.down))) return c;
  if ((c = have("hush")) && lead > 0 && left === 0 && R.levelsLeft(s, 1 - x) > 1) return c;
  if ((c = have("linger")) && left === 0 && lead < 0) return c;
  if ((c = have("rematch")) && left <= 1 && lead < 0 && p.binder.length > 5) return c;
  if ((c = have("allin")) && lead > 0 && left <= 1 && s.best > 1) return c;
  if ((c = have("patience")) && left > 0 && spare(c) && p.binder.some((no) => no && card(no).lv > s.turn + 1)) return c;
  if ((c = have("heckle")) && left > 0 && spare(c)) return c;
  if ((c = have("echo")) && s.round < s.best && p.voidPile.filter((n) => card(n).kind === "place").length > 2 && spare(c)) return c;
  if ((c = have("raise")) && lead > 0 && s.round >= 2 && spare(c)) return c;
  if ((c = have("tall")) && s.turn >= 2 && s.turn <= 4 && !p.tall && mine < 60 && p.binder.some((no) => no && card(no).r === "S")) return c;
  return null;
}

export function step(s, x, style = {}) {
  const st = { ...DEF, ...style };
  if (s.phase === "choose") {
    if (s.ask.op === "retrieve") return { t: "choose", o: bestChoice(s, x, st).o };
    const b = bestChoice(s, x, st);
    if (s.ask.pick && s.ask.op !== "swap") return { t: "choose", o: b.o };
    return { t: "choose", o: b.o && b.v > (s.ask.self ? 4 : 0.5) ? b.o : null };
  }
  // Locking in with levels left is only worth it to answer the other player, and they may not play again. So it puts down
  // everything it wants, then locks in.
  if (!R.roomFor(s, x)) return { t: "commit" };
  // Nothing left to gain: they've passed and I'm safely ahead with no more turns, so I pass too.
  const left = s.turns - s.turn, them = s.P[1 - x], hidden = them.worlds.some((w) => w.some((t) => t && t.down && !t.buried));
  if (left === 0 && s.last && s.last.x !== x && s.last.t === "pass" && !hidden && R.points(s, x) > R.points(s, 1 - x) && !st.eager && !s.queue.length && !s.drafts.length) return { t: "commit" };
  if (st.slip && Math.random() < st.slip) {
    const p = s.P[x], can = p.binder.filter((no) => no && card(no).kind === "place" && (card(no).lv > 0 || freeNow(s, x)) && R.costOf(s, x, no) <= R.levelsLeft(s, x)), spots = p.worlds.flatMap((w, wi) => w.flatMap((t, k) => (t ? [] : [[wi, k]])));
    if (!spots.length && p.worlds.length < R.WORLDS) spots.push([p.worlds.length, 0]);
    if (can.length && spots.length) { const sp = spots[Math.floor(Math.random() * spots.length)], loved = can.filter((no) => st.love && card(no).p.some((q) => q.includes(st.love))), from = loved.length ? loved : can; return { t: "place", no: from[Math.floor(Math.random() * from.length)], w: sp[0], k: sp[1] }; }
  }
  const pl = plan(s, x, st), meta = sayWhat(s, x, st, pl);
  if (meta) return { t: "say", no: meta };
  // The last turn, behind, with nothing that catches up: save the cards for the next round.
  if (left === 0 && s.best > 1 && s.round < s.best && !st.eager && !s.queue.length && !s.drafts.length && R.points(s, x) < R.points(s, 1 - x) && pl.v < 60) return { t: "commit" };
  if (pl.first && (pl.v > 1 || st.eager)) return pl.first;
  return { t: "commit" };
}

// What it takes when it wins: its favourite element first, then the card worth most (Cam, Dec 17: "informed by the NPCs
// preferences ... Even if maybe those aren't the most powerful cards in your deck").
export function takes(s, style = {}, want = []) {
  const score = (no) => { const c = card(no); return (want.includes(no) ? 100 : 0) + (style.love && c.p.some((q) => q.includes(style.love)) ? 20 : 0) + c.lv * 2 + { C: 0, B: 4, A: 9, S: 20, M: 3 }[c.r]; };
  return [...R.claimable(s)].sort((a, b) => score(b) - score(a))[0];
}
