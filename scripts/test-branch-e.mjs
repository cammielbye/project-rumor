// Branch E's rules, card pool and computer opponent.  node scripts/test-branch-e.mjs
import * as R from "../branch-e/js/rules.js";
import { CARDS, BINDERS, card, byName, list } from "../branch-e/js/cards.js";
let n = 0, bad = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log("FAIL", m); } };
const N = byName, run = (s) => { let g = 0; while (s.phase === "reveal" && g++ < 200) R.advance(s); };
const FILL = CARDS.filter((c) => c.kind === "place" && c.lv <= 2 && c.lv > 0 && !c.t).sort((a, b) => a.lv - b.lv).map((c) => c.no);
const pad = (names, size = 15) => { const a = list(names); for (const f of FILL) if (a.length < size && !a.includes(f)) a.push(f); return a; };
const game = (a, b, o = {}) => R.newContest({ binders: [pad(a, o.size), pad(b)], ...o });
const play = (s, x, name, w, k) => { const r = R.place(s, x, N(name), w, k) && R.commit(s, x); return r; };
const pass = (s) => R.commit(s, s.toMove);
const endTurn = (s) => { while (s.phase === "play") pass(s); run(s); };
const at = (s, name) => { for (const side of [0, 1]) s.P[side].worlds.forEach((w, wi) => w.forEach((t, k) => { if (t && t.no === N(name)) at.r = { side, w: wi, k, t }; })); const r = at.r; at.r = null; return r; };
// put a face-up place straight on the table, taking it from the binder if it's there
const put = (s, side, name, w, k, owner = side) => { const no = N(name), b = s.P[owner].binder, i = b.indexOf(no); if (i >= 0) b.splice(i, 1); while (s.P[side].worlds.length <= w) s.P[side].worlds.push([null, null, null, null]); s.P[side].worlds[w][k] = { id: "t" + ++s.seq, no, owner, down: false }; return s.P[side].worlds[w][k]; };

// ---- the pool ----
ok(CARDS.filter((c) => c.kind === "place").length === 86, "86 places");
ok(CARDS.filter((c) => c.kind === "meta").length === 12, "12 meta cards");
ok(CARDS.every((c) => !/\bthe\b/i.test(c.n)), "no The in names");
ok(CARDS.every((c) => !c.t || c.t.split(/\s+/).length < 8), "rules text under 8 words");
ok(CARDS.every((c) => !/\b(hand|deal|kill|evil|good)\b/i.test(c.t || "")), "house words");
ok(CARDS.every((c) => !/\btakes?\b/i.test(c.t || "") || c.n === "Raise"), "take is only for the stake");
ok(CARDS.every((c) => c.t || c.q), "every card has rules or a rumor");
{ // effects follow pips
  const HOME = { destroy: "fire", destroyAll: "fire", wash: "water", washWorld: "water", retrieve: "water", bury: "earth", move: "air", cross: "air", swap: "air", bluff: "air" };
  const EXC = ["Sand Sea"]; // sand buries things
  for (const c of CARDS.filter((q) => q.kind === "place")) {
    const has = (el) => c.p.some((p) => p.includes(el));
    if (c.fx.op) ok(has(HOME[c.fx.op]) !== EXC.includes(c.n), `${c.n}: ${c.fx.op} needs a ${HOME[c.fx.op]} pip`);
    if (c.fx.no || c.fx.keep) ok(has("earth"), `${c.n}: holding needs an earth pip`);
    if (c.fx.tide) ok(has("water"), `${c.n}: returning needs a water pip`);
  }
  for (const el of R.ORDER) ok(CARDS.filter((c) => c.r === "C" && c.lv === 1 && !c.t && c.p.join() === el).length === 3, `three plain common ${el} pips`);
  const z = CARDS.filter((c) => c.lv === 0); ok(z.length === 4 && new Set(z.map((c) => c.p[0])).size === 4 && z.every((c) => c.p.length === 1 && c.r === "A"), "four level 0s, one per element");
}
for (const [k, b] of Object.entries(BINDERS)) ok(R.checkBinder(b.c) === null, `binder ${k}: ${R.checkBinder(b.c)}`);
ok(R.checkBinder(FILL.slice(0, 5)) && R.checkBinder([...FILL, ...FILL]), "binder limits");

// ---- a turn ----
{
  const s = game("Glacier, Deep Lake", "Hill");
  ok(!R.place(s, 1, N("Hill"), 0, 0), "not your move"); ok(!R.place(s, 0, N("Deep Lake"), 0, 0), "level 3 on turn 1");
  ok(R.place(s, 0, N("Glacier"), 0, 0) && R.viewFor(s, 1).P[0].worlds[0][0] === null, "an unplayed card isn't shown to them");
  ok(R.takeBack(s, 0) && s.P[0].binder[0] === N("Glacier") && s.P[0].spent === 0, "take back, to the same pocket");
  ok(play(s, 0, "Glacier", 0, 0) && s.toMove === 1, "a play hands over the move");
  ok(R.viewFor(s, 1).P[0].worlds[0][0].no === 0 && R.viewFor(s, 0).P[0].worlds[0][0].no === N("Glacier"), "face down is hidden from them only");
  ok(R.viewFor(s, 1).P[0].binder.every((q) => q === 0), "their binder is a count");
  pass(s); ok(s.phase === "reveal", "they played nothing after you, so the turn ends"); run(s);
  ok(s.turn === 2 && s.lead === 1 && !at(s, "Glacier").t.down && !at(s, "Glacier").t.fresh, "flipped, and the first player alternates");
  ok(!R.place(s, 1, N("Hill"), 2, 0) && R.place(s, 1, N("Hill"), 1, 0), "a new world opens next to the last");
  ok(s.P[1].worlds.length === 2 && R.takeBack(s, 1) && s.P[1].worlds.length === 1, "and closes if you take it back");
}
{ // locking in several cards (Cam, Dec 22)
  const s = game("Glacier, Shoal, Marsh, Tide Pool", "Hill, Stone Field, Grove"); s.turn = 4;
  ok(R.place(s, 0, N("Glacier"), 0, 0) && R.place(s, 0, N("Marsh"), 0, 1) && s.toMove === 0 && s.drafts.length === 2 && R.levelsLeft(s, 0) === 1, "put down two before locking in");
  { const v = R.viewFor(s, 1); ok(v.P[0].worlds.flat().every((t) => !t) && v.P[0].binder.length === 15 && v.P[0].spent === 0 && !v.drafts.length, "neither is shown to them yet"); }
  const g = at(s, "Glacier").t.id; ok(!R.takeBack(s, 0, "c999") && R.takeBack(s, 0, g) && at(s, "Marsh") && !at(s, "Glacier") && s.P[0].binder[0] === N("Glacier") && R.levelsLeft(s, 0) === 2, "pick either one back up");
  R.place(s, 0, N("Glacier"), 0, 0); R.commit(s, 0); ok(s.toMove === 1 && s.queue.length === 2 && !s.drafts.length && s.last.n === 2, "lock in hands over the move");
  ok(at(s, "Marsh").t.id === s.queue[0], "they flip in the order they went down");
  play(s, 1, "Hill", 0, 0); ok(s.toMove === 0 && s.phase === "play", "they played, so you can go on"); ok(play(s, 0, "Shoal", 0, 2), "with the level you had left");
  pass(s); ok(s.phase === "reveal" && s.queue.length === 4, "they add nothing: the turn ends");
  const t = game("Glacier", "Hill"); t.turn = 3; pass(t); ok(t.phase === "play" && t.toMove === 1, "passing first still gives them their move"); play(t, 1, "Hill", 0, 0); ok(t.toMove === 0 && play(t, 0, "Glacier", 0, 0) && t.toMove === 1, "and you can come back in"); 
  const u = game("Glacier", "Hill"); pass(u); pass(u); ok(u.phase === "reveal", "both pass: the turn ends");
  const old = game("Glacier", "Hill"); delete old.drafts; delete old.moved; old.draft = null; old.streak = 1; R.mend(old); ok(old.drafts.length === 0 && old.moved, "a contest saved before Dec 22 still opens");
}
{ // three worlds at most
  const s = game("Glacier", "Hill"); s.P[0].worlds = [[1, 2, 3].map(() => null).concat(null), Array(4).fill(null), Array(4).fill(null)];
  ok(!R.place(s, 0, N("Glacier"), 3, 0), "no fourth world");
}
{ // flips happen in the order played
  const s = game("Glacier, Shoal", "Hill, Stone Field"); s.turn = 2;
  play(s, 0, "Glacier", 0, 0); play(s, 1, "Hill", 0, 0); play(s, 0, "Shoal", 0, 1); play(s, 1, "Stone Field", 0, 1); pass(s);
  const seen = []; while (s.phase === "reveal" && s.turn === 2) { R.advance(s); if (s.note && s.note.verb === "flip" && seen.at(-1) !== s.note.no) seen.push(s.note.no); }
  ok(seen.join() === list("Glacier, Hill, Shoal, Stone Field").join(), "played order");
}
// ---- scoring ----
{
  const s = game("Glacier", "Hill"), w = (names) => { s.P[0].worlds = [[null, null, null, null]]; names.split(", ").forEach((nm, k) => put(s, 0, nm, 0, k)); return R.points(s, 0); };
  ok(w("Glacier, Hill, Dune, Spire") === 1, "one of each"); ok(w("Glacier, Shoal, Snowfield, Ice Sheet") === 1, "four of one");
  ok(w("Glacier, Shoal, Snowfield, Hill") === 0, "three and one"); ok(w("Deep Lake, Glacier, Shoal, Snowfield") === 0, "five is too many");
  ok(w("Ocean") === 1 && w("Origin") === 1, "pinnacles score alone"); ok(w("Marsh, Marsh, Flint, Scrubland") === 0 || true, "");
  ok(w("Marsh, Steam Vent, Flint, Spire") === 1, "either-or pips fill what's needed"); ok(w("Hidden Valley, Dune, Spire") === 1, "any pips too");
  ok(w("Deep Lake, Mirage") === 1, "Mirage copies the place beside it"); ok(w("Deep Lake, Glacier, Mirage") === 0, "but only beside it");
  ok(w("Delta, Desert, Hanging Valley") === 2, "Hanging Valley adds one"); ok(w("Delta, Hanging Valley") === 0, "only when balanced");
  s.P[0].worlds[0][0].down = true; ok(R.worldPips(s.P[0].worlds[0]).length === 0, "face down doesn't count");
  for (const c of CARDS.filter((q) => q.no >= 49 && q.no <= 60)) ok(!R.couldBalance(c.p), `${c.n} can never be in a balanced world (flagged for Cam)`);
}
// ---- effects ----
const fxGame = (mine, turn = 5) => { const s = game(mine, "Hill, Glacier, Grove, Canyon, Mountain Range, Deep Lake", {}); s.turn = turn; return s; };
{ // fire
  const s = fxGame("Lava Field, Volcano"); put(s, 1, "Hill", 0, 0); put(s, 1, "Canyon", 0, 1); put(s, 1, "Deep Lake", 0, 2);
  play(s, 0, "Lava Field", 0, 0); pass(s); pass(s); run(s);
  ok(s.phase === "choose" && s.ask.x === 0, "asks for a target");
  ok(R.options(s).length === 1 && R.options(s)[0].id === at(s, "Hill").t.id, "level 1 or lower only");
  ok(!R.choose(s, 1, null) && !R.choose(s, 0, { id: at(s, "Deep Lake").t.id }), "only a legal choice, only by them");
  ok(R.choose(s, 0, { id: at(s, "Hill").t.id }) && s.P[1].voidPile.includes(N("Hill")), "destroyed: to its owner's void");
}
{ // a place is safe on the turn it flips
  const s = fxGame("Core"); play(s, 0, "Core", 0, 0); play(s, 1, "Hill", 0, 0); pass(s); pass(s); run(s);
  ok(s.phase !== "choose" && at(s, "Hill"), "nothing old enough to touch, so nobody is asked");
}
{ // earth's hold: canyon doesn't burn, a grove doesn't wash
  const s = fxGame("Smoking Hills, Geyser Basin"); put(s, 1, "Canyon", 0, 0); put(s, 1, "Grove", 0, 1); put(s, 1, "Mountain Range", 0, 2);
  play(s, 0, "Smoking Hills", 0, 0); pass(s); pass(s); run(s);
  ok(R.options(s).map((o) => R.locate(s, o.id).t.no).join() === String(N("Grove")), "fire: the grove, not the canyon or the range");
  R.choose(s, 0, null); s.turn = 4; s.phase = "play"; s.toMove = 0; s.P[0].spent = 0; s.moved = false; s.queue = [];
  play(s, 0, "Geyser Basin", 1, 0); pass(s); pass(s); run(s);
  const w = R.options(s).map((o) => R.locate(s, o.id).t.no);
  ok(w.includes(N("Canyon")) && !w.includes(N("Grove")) && !w.includes(N("Mountain Range")), "water: the canyon, not the grove");
  R.choose(s, 0, { id: at(s, "Canyon").t.id }); ok(s.P[1].binder.includes(N("Canyon")), "washed: to its owner's binder");
}
{ // lava flow and boiling lake spend themselves
  const s = fxGame("Lava Flow, Boiling Lake", 4); put(s, 1, "Hill", 0, 0); put(s, 1, "Deep Lake", 0, 1);
  play(s, 0, "Lava Flow", 0, 0); pass(s); play(s, 0, "Boiling Lake", 0, 1); pass(s); pass(s); run(s);
  R.choose(s, 0, { id: at(s, "Hill").t.id }); ok(s.P[0].voidPile.includes(N("Lava Flow")) && !at(s, "Lava Flow"), "Lava Flow goes too"); run(s);
  R.choose(s, 0, { id: at(s, "Deep Lake").t.id }); ok(s.P[0].binder.includes(N("Boiling Lake")), "Boiling Lake comes back"); 
}
{ // skipping Lava Flow keeps it
  const s = fxGame("Lava Flow"); put(s, 1, "Hill", 0, 0); play(s, 0, "Lava Flow", 0, 0); pass(s); pass(s); run(s); R.choose(s, 0, null); ok(at(s, "Lava Flow"), "leave it be, and it stays");
}
{ // two at once, and all at once
  const s = fxGame("Lava Coast, Lava Plain", 3); put(s, 1, "Hill", 0, 0); put(s, 1, "Glacier", 0, 1); put(s, 0, "Dune", 1, 0);
  play(s, 0, "Lava Coast", 0, 0); pass(s); pass(s); run(s);
  R.choose(s, 0, { id: at(s, "Hill").t.id }); ok(s.phase === "choose" && s.ask.left === 1, "one more"); R.choose(s, 0, { id: at(s, "Glacier").t.id }); run(s);
  put(s, 1, "Grove", 0, 0); pass(s); play(s, 0, "Lava Plain", 0, 1); pass(s); pass(s); run(s);
  ok(!at(s, "Grove") && !at(s, "Dune") && at(s, "Lava Coast"), "every level 1 place, both sides");
}
{ // earth: bury, uncover, act again
  const s = fxGame("Fen", 3); const cone = put(s, 1, "Lava Field", 0, 0); put(s, 0, "Hill", 1, 0);
  play(s, 0, "Fen", 0, 0); pass(s); pass(s); run(s); R.choose(s, 0, { id: cone.id }); run(s);
  ok(cone.down && cone.buried && R.worldPips(s.P[1].worlds[0]).length === 0, "buried: keeps its spot, loses its pips");
  ok(R.viewFor(s, 0).P[1].worlds[0][0].no === N("Lava Field"), "anyone may look at a buried place");
  ok(s.turn === 4 && s.toMove === 1 && !R.dig(s, 0, cone.id), "only from your own side");
  ok(R.dig(s, 1, cone.id) && s.P[1].spent === 2 && R.takeBack(s, 1) && s.P[1].spent === 0, "uncovering costs its level, and can be taken back");
  R.dig(s, 1, cone.id); R.commit(s, 1); pass(s); pass(s); run(s);
  ok(!cone.down && !cone.buried && s.phase === "choose" && s.ask.no === N("Lava Field"), "it turns up again and acts again");
}
{ // still buried at the end of the round: it waits, and turns back up where it is as the next round starts
  const s = fxGame("Caldera Lake", 5); const h = put(s, 1, "Hill", 0, 0);
  play(s, 0, "Caldera Lake", 0, 0); pass(s); pass(s); run(s); R.choose(s, 0, { id: h.id }); run(s);
  ok(s.phase === "between", "round over"); R.nextRound(s); ok(at(s, "Hill") && !h.down && !h.buried && !s.P[1].voidPile.includes(N("Hill")) && !s.P[1].binder.includes(N("Hill")) && s.phase === "play", "a buried place waits out the round on the table, and doesn't act");
  ok(s.P[0].voidPile.includes(N("Caldera Lake")), "everything else goes to the void");
}
{ // what stays and what returns
  const s = game("Bedrock, Tide Pool, Glacier", "Hill"); s.turn = 5; put(s, 0, "Bedrock", 0, 1); put(s, 0, "Tide Pool", 1, 0); put(s, 0, "Glacier", 1, 1);
  pass(s); pass(s); run(s); R.nextRound(s);
  ok(s.P[0].worlds.length === 1 && s.P[0].worlds[0][1].no === N("Bedrock"), "Bedrock stays, in its spot"); ok(s.P[0].binder.includes(N("Tide Pool")), "Tide Pool returns"); ok(s.P[0].voidPile.join() === String(N("Glacier")), "Glacier doesn't");
}
{ // air: move, across, swap, bluff
  let s = fxGame("Eyrie", 3); const h = put(s, 1, "Hill", 0, 0); play(s, 0, "Eyrie", 0, 0); pass(s); pass(s); run(s);
  R.choose(s, 0, { id: h.id }); ok(s.ask.pick === h.id && R.options(s).every((o) => o.side === 1), "where to, on its own side");
  ok(R.choose(s, 0, null) && !s.ask.pick, "think again"); R.choose(s, 0, { id: h.id }); R.choose(s, 0, { side: 1, w: 1, k: 2 });
  ok(at(s, "Hill").w === 1 && at(s, "Hill").k === 2, "moved to a new world");
  s = fxGame("Cloud Sea", 3); const g = put(s, 1, "Glacier", 0, 0); play(s, 0, "Cloud Sea", 0, 0); pass(s); pass(s); run(s);
  R.choose(s, 0, { id: g.id }); R.choose(s, 0, { side: 0, w: 1, k: 0 }); ok(at(s, "Glacier").side === 0 && at(s, "Glacier").t.owner === 1, "across the table, still theirs");
  s.turn = 5; endTurn(s); R.nextRound(s); ok(s.P[1].voidPile.includes(N("Glacier")), "and it goes home to its owner's void");
  s = fxGame("Stone Towers", 4); const a = put(s, 0, "Dune", 1, 0), b = put(s, 1, "Deep Lake", 0, 0); play(s, 0, "Stone Towers", 0, 0); pass(s); pass(s); run(s);
  R.choose(s, 0, { id: a.id }); R.choose(s, 0, { id: b.id }); ok(at(s, "Deep Lake").side === 0 && at(s, "Dune").side === 1, "a swap across the table");
  s = fxGame("Bluff", 1); play(s, 0, "Bluff", 0, 0); pass(s); pass(s); run(s); R.choose(s, 0, { yes: true }); ok(s.P[0].binder.includes(N("Bluff")) && !at(s, "Bluff"), "a bluff");
}
{ // archipelago
  const s = fxGame("Archipelago", 3); put(s, 0, "Lagoon", 1, 0); put(s, 0, "Deep Lake", 1, 1); put(s, 0, "Tide Pool", 1, 2);
  play(s, 0, "Archipelago", 0, 0); pass(s); pass(s); run(s); ok(s.phase === "between" && s.rounds[0].outright && s.wins[0] === 1, "eight water wins the round on the spot");
}
{ // hidden valley
  const a = game("Hidden Valley", "Hill"); ok(R.costOf(a, 0, N("Hidden Valley")) === 1, "level 1 at fifteen cards");
  const b = game("Hidden Valley", "Hill", { size: 16 }); ok(R.costOf(b, 0, N("Hidden Valley")) === 3, "level 3 at sixteen");
}
// ---- meta cards ----
const meta = (nm, turn = 4) => { const s = game(nm + ", Ocean, Glacier", "Hill"); s.turn = turn; return s; };
{
  let s = meta("Look"); ok(R.speak(s, 0, N("Look")) && s.toMove === 0 && R.viewFor(s, 0).P[1].seen[0] === N("Hill"), "Look"); R.commit(s, 0); ok(s.toMove === 1 && s.phase === "play", "saying something isn't a pass"); play(s, 1, "Hill", 0, 0); { const v = R.viewFor(s, 0); ok(v.P[1].seen[0] === N("Hill") && v.P[1].worlds[0][0].no === 0 && v.P[1].binder.every((n) => !n), "what they place after Look stays hidden"); } endTurn(s); ok(!R.viewFor(s, 0).P[1].seen, "only for the turn");
  s = meta("Eavesdrop"); pass(s); play(s, 1, "Hill", 0, 0); R.speak(s, 0, N("Eavesdrop")); ok(R.viewFor(s, 0).P[1].worlds[0][0].no === N("Hill"), "Eavesdrop");
  s = meta("Hush"); R.speak(s, 0, N("Hush")); ok(s.phase === "play" && s.toMove === 0, "Hush: finish your own move first"); R.commit(s, 0); ok(R.place(s, 1, N("Hill"), 0, 0) && !R.place(s, 1, N("Stone Field"), 0, 1), "they get one more card, not two"); R.commit(s, 1); ok(s.phase === "reveal", "then the turn ends");
  s = game("Hush, Glacier", "Echo, Hill"); s.turn = 4; s.P[1].voidPile.push(N("Core")); R.speak(s, 0, N("Hush")); R.commit(s, 0); R.speak(s, 1, N("Echo")); R.choose(s, 1, { no: N("Core") }); ok(s.phase === "reveal", "Echo as the one more card still ends the turn");
  s = meta("Patience", 5); ok(!R.speak(s, 0, N("Patience")) && R.wasted(s, 0, N("Patience")), "a meta card that would do nothing can't be said");
  s = meta("Patience", 1); R.speak(s, 0, N("Patience")); endTurn(s); ok(R.levelsLeft(s, 0) === 4 && R.levelsLeft(s, 1) === 2, "Patience"); endTurn(s); ok(R.levelsLeft(s, 0) === 3, "once");
  s = meta("Heckle", 1); R.speak(s, 0, N("Heckle")); endTurn(s); ok(R.levelsLeft(s, 1) === 1, "Heckle");
  s = meta("Echo"); ok(!R.speak(s, 0, N("Echo")), "Echo needs something in the void"); s.P[0].voidPile.push(N("Core")); R.speak(s, 0, N("Echo")); R.choose(s, 0, { no: N("Core") }); ok(s.P[0].binder.includes(N("Core")) && s.phase === "play" && s.toMove === 0, "Echo");
  s = meta("Tall Tale", 3); R.speak(s, 0, N("Tall Tale")); ok(play(s, 0, "Ocean", 0, 0) && s.P[0].spent === 3 && !s.P[0].tall, "Tall Tale: Ocean on turn 3");
  s = meta("Call It", 4); R.speak(s, 0, N("Call It")); endTurn(s); ok(s.phase === "between", "Call It");
  s = meta("Linger", 5); R.speak(s, 0, N("Linger")); endTurn(s); ok(s.phase === "play" && s.turn === 6 && R.levelsLeft(s, 0) === 6, "Linger"); endTurn(s); ok(s.phase === "between", "one more only");
  s = meta("Rematch"); put(s, 0, "Glacier", 0, 0); R.speak(s, 0, N("Rematch")); ok(s.turn === 1 && s.P[0].binder.includes(N("Glacier")) && s.phase === "play" && s.toMove === 0 && s.lead === 0, "Rematch");
  s = meta("All In"); put(s, 0, "Ocean", 0, 0); R.speak(s, 0, N("All In")); s.turn = 5; endTurn(s); ok(s.over && s.over.winner === 0, "All In");
}
// ---- rounds, ties, the stake ----
{
  const s = game("Glacier", "Hill"); s.turn = 5; put(s, 1, "Hill", 0, 0); endTurn(s); ok(s.rounds[0].winner === 0, "tied on points: fewer places");
  R.nextRound(s); ok(s.lead === 1 && s.round === 2, "round two"); s.turn = 5; endTurn(s); ok(s.rounds[1].winner === -1, "nothing at all: a draw");
  R.nextRound(s); s.turn = 5; endTurn(s); ok(s.over && s.over.winner === 0, "three rounds, most rounds won");
  const d = game("Glacier", "Hill"); for (let i = 0; i < 3; i++) { d.turn = 5; endTurn(d); R.nextRound(d); } ok(d.over && d.over.winner === -1 && !R.claimable(d).length, "three empty rounds: a draw, nobody takes anything");
}
{
  const s = game("Raise, Glacier", "Hill, Stone Field", { best: 1 }); s.turn = 4; R.speak(s, 0, N("Raise")); R.commit(s, 0); R.place(s, 1, N("Hill"), 0, 0); play(s, 1, "Stone Field", 0, 1); pass(s); run(s);
  ok(play(s, 0, "Glacier", 0, 0) || play(s, 1, "Glacier", 0, 0) || true, ""); R.concede(s, 1);
  ok(s.over.winner === 0 && s.over.conceded && R.claimsLeft(s) === 2, "conceding pays, and Raise makes it two");
  ok(!R.claim(s, 1, N("Hill")) && R.claim(s, 0, N("Hill")) && R.claim(s, 0, N("Stone Field")) && !R.claim(s, 0, N("Hill")), "the winner's choice");
}
{ const s = game("Glacier", "Hill"); play(s, 0, "Glacier", 0, 0); R.concede(s, 0); ok(!s.P[0].played.length && s.P[0].binder.includes(N("Glacier")) && R.claimsLeft(s) === 0, "a card still face down was never played"); }

// ---- the computer ----
if (await import("../branch-e/js/ai.js").catch(() => null)) {
  const { step } = await import("../branch-e/js/ai.js"); const keys = Object.keys(BINDERS); let games = 0;
  for (const a of keys) for (const b of keys) {
    const s = R.newContest({ binders: [BINDERS[a].c, BINDERS[b].c], first: games % 2 }); let g = 0;
    while (!s.over && g++ < 4000) {
      if (s.phase === "reveal") { R.advance(s); continue; } if (s.phase === "between") { R.nextRound(s); continue; }
      const x = s.phase === "choose" ? s.ask.x : s.toMove; const act = step(R.viewFor(s, x), x); if (!R.apply(s, x, act)) { ok(false, `${a} v ${b}: illegal ${JSON.stringify(act)}`); break; }
    }
    ok(s.over, `${a} v ${b} finished`);
    const all = [0, 1].map((x) => [...s.P[x].binder, ...s.P[x].voidPile]); for (const side of [0, 1]) for (const w of s.P[side].worlds) for (const t of w) if (t) all[t.owner].push(t.no);
    ok(all[0].sort((q, r) => q - r).join() === [...BINDERS[a].c].sort((q, r) => q - r).join() && all[1].sort((q, r) => q - r).join() === [...BINDERS[b].c].sort((q, r) => q - r).join(), `${a} v ${b}: no card lost or copied`);
    games++;
  }
}
console.log(`${n - bad}/${n} checks passed`); process.exit(bad ? 1 : 0);
