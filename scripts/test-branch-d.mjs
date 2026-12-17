// Checks for the Branch D sandbox table (branch-d/js/state-d.js). Run: node scripts/test-branch-d.mjs
import * as D from "../branch-d/js/state-d.js";
import { CARDS } from "../branch-d/js/cards-d.js";

let fails = 0, n = 0;
const ok = (cond, what) => { n++; if (!cond) { fails++; console.log("FAIL", what); } };
let seed = 11; const rng = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const byLv = (lv) => CARDS.filter((c) => c.lv === lv).map((c) => c.no);

// the pool: the 86 locked landscapes, each with a level from 1 to 5
ok(CARDS.length === 86, "86 landscapes");
ok(CARDS.every((c) => Number.isInteger(c.lv) && c.lv >= 1 && c.lv <= 5), "levels 1 to 5");
ok(D.card(96).lv === 5 && D.card(100).lv === 5, "pinnacles are level 5");
ok(D.card(1).lv === 1 && D.card(20).lv === 2 && D.card(40).lv === 3 && D.card(61).lv === 4, "draft levels follow pips");

// binders
for (const stage of ["early", "mid", "late"]) for (let t = 0; t < 30; t++) {
  const b = D.binderFor(stage, rng);
  ok(b.length === { early: 15, mid: 20, late: 24 }[stage], `${stage} binder size`);
  ok(new Set(b).size === b.length, `${stage} binder has no repeats`);
}

// binders with known cards: ones, twos and threes for both players, no card in common
const ones = byLv(1), twos = byLv(2), threes = byLv(3);
const B0 = [...ones.slice(0, 10), ...twos.slice(0, 5), ...threes.slice(0, 5)];
const B1 = [...ones.slice(10, 20), ...twos.slice(5, 10), ...threes.slice(5, 10)];
const fresh = () => D.newContest({ binders: [B0, B1], first: 0 });

// turn 1: one level; the first player places face down, then the other, then both turn up
{
  const s = fresh();
  ok(D.active(s) === 0, "player going first moves first");
  ok(!D.place(s, twos[0], 0, 0), "a level 2 card won't fit turn 1");
  ok(D.place(s, ones[0], 0, 0), "a level 1 card fits turn 1");
  ok(!D.place(s, ones[1], 0, 1), "turn 1 allows one level in all");
  ok(D.locate(s, s.pending[0][0]).t.down, "placed face down");
  ok(!D.place(s, ones[10], 0, 0), "the other player can't place out of turn");
  D.lock(s);
  ok(D.active(s) === 1 && s.step === 1, "then the other player");
  ok(s.P[0].worlds[0][0].down, "still face down while the other player chooses");
  ok(!D.place(s, ones[1], 0, 1), "can't place in the other player's world");
  ok(D.place(s, ones[10], 0, 2), "the other player places in their own world");
  D.lock(s);
  ok(!s.P[0].worlds[0][0].down && !s.P[1].worlds[0][2].down, "both turn face up together");
  ok(s.turn === 2 && s.lead === 1 && D.active(s) === 1, "turn 2: the other player goes first");
}

// several cards a turn; take one back before locking in
{
  const s = fresh();
  D.lock(s); D.lock(s); // both pass turn 1
  ok(s.turn === 2 && s.P[0].worlds[0].every((t) => !t), "passing places nothing");
  ok(D.place(s, ones[10], 0, 0) && D.place(s, ones[11], 0, 1), "two level 1 cards on turn 2");
  ok(D.budgetLeft(s, 1) === 0, "turn 2 is spent");
  const id = s.pending[1][1];
  ok(D.unplace(s, id) && s.P[1].binder.includes(ones[11]) && D.budgetLeft(s, 1) === 1, "take a card back before locking in");
  ok(D.place(s, ones[11], 0, 1), "and place it again");
  D.lock(s);
  ok(D.place(s, twos[0], 0, 0), "a level 2 on turn 2");
  D.lock(s);
  ok(s.turn === 3 && s.lead === 0, "turn 3: back to the first player");
  // passed turns 1 and 2? a pass is only for that turn: three level 1 cards on turn 3
  ok(D.place(s, ones[0], 0, 1) && D.place(s, ones[1], 0, 2) && D.place(s, ones[2], 0, 3), "three level 1 cards on turn 3");
}

// world points (DUEL-33): four of one element, or one of each; a world scores one point at most
{
  const t = (no) => ({ no, down: false });
  const find = (pips) => CARDS.find((c) => c.p.join() === pips.join()).no;
  const W = find(["water"]), E = find(["earth"]), F = find(["fire"]), A = find(["air"]);
  ok(D.worldPoint([t(W), t(E), t(F), t(A)]) === 1, "one of each element");
  const Ws = CARDS.filter((c) => c.p.join() === "water").map((c) => c.no);
  ok(D.worldPoint(Ws.slice(0, 4).map(t)) === 1, "four of one element");
  ok(D.worldPoint([t(W), t(W), t(E), t(F)]) === 0, "neither scores nothing");
  ok(D.worldPoint([t(find(["water", "water"])), t(find(["water", "water"]))]) === 1, "pips count, not cards");
  ok(D.worldPoint([t(W), t(E), t(F), { no: A, down: true }]) === 0, "face-down cards don't count");
  ok(D.worldPoint([t(W), t(E), t(F), t(find(["any"]))]) === 1, "an any pip fills the gap");
  ok(D.worldPoint([t(W), t(E), t(find(["fire|air"])), t(A)]) === 1, "an either-or pip counts as whichever helps");
}

// balanced worlds (Dec 16): exactly four pips, no extras
{
  const t = (no) => ({ no, down: false });
  const find = (pips) => CARDS.find((c) => c.p.join() === pips.join()).no;
  const Ws = CARDS.filter((c) => c.p.join() === "water").map((c) => c.no);
  ok(D.worldPoint([...Ws.slice(0, 3).map(t), t(find(["water", "water"]))]) === 0, "five waters: an extra pip spoils it");
  ok(D.worldPoint([t(Ws[0]), t(find(["earth"])), t(find(["fire"])), t(find(["water", "air"]))]) === 0, "one of each plus an extra water: unbalanced");
  ok(D.worldPoint([t(find(["water", "water"])), t(Ws[0]), t(Ws[1])]) === 1, "four waters in three places");
  ok(D.worldPoint([t(Ws[0]), t(Ws[1]), t(Ws[2])]) === 0, "three is not enough");
  ok(D.worldPips([t(Ws[0]), t(Ws[1]), { no: Ws[2], down: true }]) === 2, "pip count leaves out face-down cards");
}

// two-phone play: only the seat whose move it is may act; each seat sees only its own binder and face-down cards
{
  const s = fresh();
  ok(!D.apply(s, 1, { t: "place", no: ones[10], w: 0, k: 0 }), "the other seat can't move out of turn");
  ok(D.apply(s, 0, { t: "place", no: ones[0], w: 0, k: 0 }), "the seat whose move it is can");
  const v1 = D.viewFor(s, 1);
  ok(v1.P[0].binder.every((no) => no === 0) && v1.P[0].binder.length === s.P[0].binder.length, "the other binder is only a count");
  ok(v1.P[0].worlds[0][0].no === 0 && v1.P[0].worlds[0][0].down, "the other player's face-down card has no name");
  ok(D.viewFor(s, 0).P[0].worlds[0][0].no === ones[0], "your own face-down card keeps its name");
  ok(s.P[0].worlds[0][0].no === ones[0], "the view is a copy; the game is untouched");
  ok(D.apply(s, 0, { t: "lock" }) && D.apply(s, 1, { t: "lock" }), "lock in, then the other seat");
  ok(D.viewFor(s, 1).P[0].worlds[0][0].no === ones[0], "once it turns up, both see it");
  ok(!D.apply(s, 0, { t: "nonsense" }) && !D.apply(s, 0, null), "unknown actions do nothing");
  ok(D.apply(s, 1, { t: "concede" }) && s.over.winner === 0, "either seat can concede");
  ok(!D.apply(s, 1, { t: "claim", no: ones[0] }), "only the winner claims");
}

// a whole round: five turns, then the most world points wins it
{
  const s = fresh();
  const w = CARDS.filter((c) => c.p.join() === "water").map((c) => c.no);
  const e = CARDS.filter((c) => c.p.join() === "earth").map((c) => c.no);
  s.P[0].binder = [...w.slice(0, 4), ...ones.filter((no) => !w.includes(no) && !e.includes(no)).slice(0, 11)];
  s.P[1].binder = [...e.slice(0, 3), ...ones.filter((no) => !w.includes(no) && !e.includes(no)).slice(11, 23)];
  // turn 1 (lead 0): 0 plays a water; 1 passes
  D.place(s, w[0], 0, 0); D.lock(s); D.lock(s);
  // turn 2 (lead 1): 1 passes; 0 plays two waters
  D.lock(s); D.place(s, w[1], 0, 1); D.place(s, w[2], 0, 2); D.lock(s);
  ok(D.points(s, 0) === 0, "three waters aren't a point yet");
  // turn 3 (lead 0): 0 plays the fourth water; 1 plays three earths
  D.place(s, w[3], 0, 3); D.lock(s);
  D.place(s, e[0], 0, 0); D.place(s, e[1], 0, 1); D.place(s, e[2], 0, 2); D.lock(s);
  ok(D.points(s, 0) === 1 && D.points(s, 1) === 0, "four waters score a point");
  D.lock(s); D.lock(s); // turn 4
  ok(s.round === 1 && s.turn === 5, "five turns to a round");
  D.lock(s); D.lock(s); // turn 5
  ok(s.wins[0] === 1 && s.between, "most world points at the end of turn 5 wins the round");
  ok(s.P[0].worlds[0].filter(Boolean).length === 4, "the last table stays in view until the players move on");
  ok(!D.apply(s, D.active(s), { t: "lock" }), "no moves between rounds");
  ok(D.apply(s, 1, { t: "next" }) && s.round === 2 && !s.between, "either player moves on to the next round");
  ok(s.P[0].worlds.length === 1 && s.P[0].worlds[0].every((x) => !x), "the table clears for the next round");
  ok(s.P[0].voidPile.length === 4 && s.P[1].voidPile.length === 3, "the round's cards go to the void");
  ok(s.turn === 1 && s.lead === 1, "the alternation carries on into the next round");
  ok(s.P[0].played.length === 4, "played cards are on record for the stake");
}

// ties: fewer places on the table wins (Dec 16); still equal, a tied round
{
  const s = fresh();
  for (let k = 0; k < 10; k++) { D.lock(s); }
  D.nextRound(s);
  ok(s.round === 2 && s.wins[0] === 0 && s.wins[1] === 0 && s.rounds[0].winner === -1, "nothing played: a tied round");
}

{
  const s = fresh();
  const w = CARDS.filter((c) => c.p.join() === "water").map((c) => c.no);
  s.P[0].binder = [...w.slice(0, 2), ...ones.filter((no) => !w.includes(no)).slice(0, 13)];
  // turn 1: player 1 plays a water; turn 2: player 2 plays two level 1s; both worlds score nothing
  D.place(s, w[0], 0, 0); D.lock(s); D.lock(s);
  D.place(s, s.P[1].binder.find((no) => D.card(no).lv === 1), 0, 0); D.place(s, s.P[1].binder.filter((no) => D.card(no).lv === 1)[1], 0, 1); D.lock(s); D.lock(s);
  for (let k = 0; k < 6; k++) D.lock(s);
  ok(s.rounds[0].winner === 0, "0-0 in world points: fewer places on the table wins");
}

// best of three, conceding and the stake
{
  const s = fresh();
  D.place(s, ones[0], 0, 0); D.lock(s);
  ok(D.concede(s, 1), "concede any time, even mid-turn");
  ok(s.over.winner === 0 && s.over.conceded, "conceding pays as if you lost");
  ok(s.P[0].binder.includes(ones[0]) && !s.P[0].played.includes(ones[0]), "a card still face down was never played");
  ok(D.claimable(s).length === 0 && D.nothingTaken(s), "the loser played nothing, so nothing to take, and the stake is settled");
}
{
  const s = fresh();
  D.place(s, ones[0], 0, 0); D.lock(s); D.place(s, ones[10], 0, 0); D.lock(s);
  D.concede(s, 1);
  ok(D.claimable(s).join() === String(ones[10]), "the winner takes from what the loser played");
  ok(D.claim(s, ones[10]) && s.over.claimed === ones[10], "the claim");
}

// returns go only to the owner's binder; by hand only for face-up cards
{
  const s = fresh();
  D.place(s, ones[0], 0, 0); D.lock(s);
  ok(!D.returnCard(s, s.P[0].worlds[0][0].id), "a face-down card can't be touched by hand");
  D.lock(s);
  ok(D.returnCard(s, s.P[0].worlds[0][0].id) && s.P[0].binder.includes(ones[0]), "returns go to the owner's binder");
}

// the level budget tool (scripts/level-budget-d.mjs)
{
  const { bestSpend, spendContest } = await import("./level-budget-d.mjs");
  ok(bestSpend([1, 1, 2], 3).sum === 3 && bestSpend([1, 1, 2], 3).pick.length === 2, "budget: fills the turn with fewest cards");
  ok(bestSpend([3, 4], 2).sum === 0, "budget: nothing fits, nothing played");
  const r = spendContest([...ones.slice(0, 12), ...twos.slice(0, 3)]);
  ok(r[0].levels === 15 && r[1].levels === 3 && r[2].levels === 0, "budget: an early binder of 18 levels runs dry in round 2");
  ok(spendContest(B0).every((x) => x.levels <= 15), "budget: no round spends more than 15 levels");
}

console.log(`${n - fails}/${n} checks passed`);
process.exit(fails ? 1 : 0);
