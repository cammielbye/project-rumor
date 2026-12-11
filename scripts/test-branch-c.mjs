// Checks for the Branch C sandbox table (branch-c/js/state-c.js). Run: node scripts/test-branch-c.mjs
import * as C from "../branch-c/js/state-c.js";
import { CARDS } from "../branch-c/js/cards-c.js";

let fails = 0, n = 0;
const ok = (cond, what) => { n++; if (!cond) { fails++; console.log("FAIL", what); } };
let seed = 7; const rng = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

// the pool: the 86 locked landscapes
ok(CARDS.length === 86, "86 landscapes");
ok(new Set(CARDS.map((c) => c.n)).size === 86, "names unique");

// binders: 15 to 24, open, no duplicates, by stage
for (const [stage, size] of [["early", 15], ["mid", 20], ["late", 24]]) {
  for (let t = 0; t < 50; t++) {
    const b = C.binderFor(stage, rng);
    ok(b.length === size, `${stage} binder holds ${size}`);
    ok(new Set(b).size === b.length, `${stage} binder has no repeats`);
  }
}
ok(C.binderFor("early", rng).every((no) => C.card(no).p.length <= 2), "early binders: one and two pips");
ok(C.binderFor("early", rng).filter((no) => C.card(no).p.length === 2).length === 2, "early binders: two double-pip cards");
let threw = false; try { C.newContest({ binders: [[1, 2, 3], C.binderFor("mid", rng)] }); } catch { threw = true; }
ok(threw, "a binder under 15 is refused");

// pip order is water, earth, fire, air
ok(C.sortPips(["air", "fire", "water", "earth"]).join() === "water,earth,fire,air", "pip order");
ok(C.sortPips(["any", "air", "water|earth"]).join() === "water|earth,air,any", "hybrid and any pips sort");

// two binders with no card in common, so a card's owner is plain in the checks below
const apart = () => { const all = CARDS.map((c) => c.no); return [all.slice(0, 20), all.slice(40, 60)]; };

// playing: from your own binder into an empty place of a 2x2 world
{
  const s = C.newContest({ binders: apart(), first: 0 });
  const a = s.P[0].binder[0], b = s.P[0].binder[1];
  ok(C.play(s, 0, a, 0, 0, 0), "play into a world");
  ok(!s.P[0].binder.includes(a), "it leaves the binder");
  ok(!C.play(s, 0, b, 0, 0, 0), "a place holds one card");
  ok(!C.play(s, 0, s.P[1].binder[0], 0, 0, 1), "can't play from the other binder");
  ok(!C.play(s, 0, b, 0, 0, 4), "a world has four places");
  for (let k = 1; k < 4; k++) C.play(s, 0, s.P[0].binder[0], 0, 0, k);
  ok(C.onTable(s, 0).length === 4, "a full 2x2 world");
  ok(C.addWorld(s, 0) && s.P[0].worlds.length === 2, "start another world");
  ok(s.P[0].plays === 4, "plays counted");
  ok(C.play(s, 0, s.P[0].binder[0], 0, 1, 0) && s.P[0].plays === 5, "the counter never blocks at the limit");
  ok(C.play(s, 0, s.P[0].binder[0], 0, 1, 1) && s.P[0].plays === 6, "a sixth play is allowed, by hand");
}

// face down, flipping, returns to the owner's binder, the void
{
  const s = C.newContest({ binders: apart(), first: 1 });
  const mine = s.P[1].binder[0];
  ok(C.play(s, 1, mine, 0, 0, 0, true), "play face down on the opponent's world");
  const t = s.P[0].worlds[0][0];
  ok(t.down && t.owner === 1, "face down, owned by player 2");
  ok(C.flip(s, t.id) && !t.down, "flip face up");
  ok(C.returnCard(s, t.id) && s.P[1].binder.includes(mine) && !s.P[0].binder.includes(mine), "returns go to the owner's binder");
  C.play(s, 1, mine, 1, 0, 2);
  const u = s.P[1].worlds[0][2];
  ok(C.move(s, u.id, 1, 0, 3) && s.P[1].worlds[0][3] === u && !s.P[1].worlds[0][2], "move within a world");
  ok(C.toVoid(s, u.id) && s.P[1].voidPile.includes(mine), "to the void");
  ok(C.fromVoid(s, 1, mine) && s.P[1].binder.includes(mine), "back from the void, by hand");
}

// rounds: one binder for all rounds; cards on the table go to their owner's void; best of three
{
  const s = C.newContest({ stage: "mid", rng, first: 0 });
  const start = s.P[0].binder.length;
  C.play(s, 0, s.P[0].binder[0], 0, 0, 0); C.play(s, 1, s.P[1].binder[0], 0, 0, 1);
  ok(C.endRound(s, 0) && s.round === 2 && s.wins[0] === 1, "round 1 to player 1");
  ok(s.P[0].voidPile.length === 1 && s.P[1].voidPile.length === 1 && C.onTable(s, 0).length === 0, "the table clears into each owner's void");
  ok(s.P[0].binder.length === start - 1, "the binder carries over, one card down");
  ok(s.P[0].plays === 0 && s.active === 0, "a fresh round");
  C.endRound(s, -1);
  ok(s.round === 3 && !s.over, "a tie counts for nobody");
  C.endRound(s, 0);
  ok(s.over && s.over.winner === 0 && !s.over.conceded, "two rounds win the contest");
  ok(!C.play(s, 0, s.P[0].binder[0], 0, 0, 0), "nothing moves after the contest");
}
{
  const s = C.newContest({ stage: "mid", rng, first: 0 });
  C.endRound(s, 0); C.endRound(s, 1); C.endRound(s, -1);
  ok(!s.over && s.round === 4, "even after three: another round");
}

// the stake and conceding
{
  const s = C.newContest({ stage: "mid", rng, first: 0 });
  const p = s.P[1].binder[0], q = s.P[1].binder[1];
  C.play(s, 1, p, 1, 0, 0); C.endRound(s, 0);
  C.play(s, 1, q, 1, 0, 0);
  ok(C.claimable(s).length === 0, "nothing to claim mid-contest");
  ok(C.concede(s, 1) && s.over.winner === 0 && s.over.conceded, "conceding any time, the other player wins");
  ok(C.claimable(s).sort().join() === [p, q].sort().join(), "the winner can take any card the loser played, across rounds");
  ok(!C.claim(s, s.P[1].binder[0]), "not a card they didn't play");
  ok(C.claim(s, q) && s.over.claimed === q, "claim one");
  ok(!C.claim(s, p), "only one");
}

console.log(`${n - fails}/${n} checks passed`);
process.exit(fails ? 1 : 0);
