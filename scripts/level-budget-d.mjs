// Branch D level budget (Dec 15 check-in, for the reopened binder-size question; Cam, Dec 14: "We'll have to look at
// binder size again because this changes that balance dramatically."). Not a simulation of play: no opponent and no
// choices about worlds. It asks one thing: if a player spends every level each turn allows (1, 2, 3, 4, 5 = 15 a
// round) and played cards leave for the void at round end, how long does each stage's binder last?
// Uses the table's own binders by stage (Claude's placeholders: early 15, mid 20, late 24) and Claude's draft levels.
// Run: node scripts/level-budget-d.mjs [contests per stage, default 2000]
import * as D from "../branch-d/js/state-d.js";

let seed = 20261215; const rng = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

// The cards whose levels add up to as much of the turn as possible (most levels; then fewest cards; ties random order).
export function bestSpend(levels, budget) {
  let best = { sum: 0, pick: [] };
  const n = levels.length;
  const go = (i, sum, pick) => {
    if (sum > best.sum || (sum === best.sum && pick.length < best.pick.length)) best = { sum, pick: pick.slice() };
    if (best.sum === budget && best.pick.length === 1) return;
    for (let j = i; j < n; j++) if (sum + levels[j] <= budget) { pick.push(j); go(j + 1, sum + levels[j], pick); pick.pop(); }
  };
  go(0, 0, []);
  return best;
}

// One player's contest of up to three rounds, spending all they can each turn.
export function spendContest(binder, rounds = 3) {
  let left = binder.map((no) => D.card(no).lv);
  const out = [];
  for (let r = 0; r < rounds; r++) {
    let levels = 0, cards = 0, fullTurns = 0;
    for (let t = 1; t <= D.TURNS; t++) {
      const s = bestSpend(left, t);
      levels += s.sum; cards += s.pick.length; if (s.sum === t) fullTurns++;
      const drop = new Set(s.pick); left = left.filter((_, i) => !drop.has(i));
    }
    out.push({ levels, cards, fullTurns });
  }
  return out;
}

const isMain = import.meta.url === `file://${process.argv[1]}`;
if (isMain) {
  const N = Number(process.argv[2]) || 2000;
  console.log(`Branch D level budget, ${N} binders per stage. A round can spend at most 15 levels (turns 1 to 5).`);
  console.log("stage | cards | levels in binder | levels spent: round 1 / 2 / 3 | cards played: round 1 / 2 / 3 | full turns: r1 / r2 / r3");
  for (const stage of ["early", "mid", "late"]) {
    const acc = { lv: 0, cards: 0, r: [0, 1, 2].map(() => ({ levels: 0, cards: 0, fullTurns: 0 })) };
    for (let k = 0; k < N; k++) {
      const b = D.binderFor(stage, rng);
      acc.cards += b.length; acc.lv += b.reduce((a, no) => a + D.card(no).lv, 0);
      spendContest(b).forEach((x, i) => { for (const key in x) acc.r[i][key] += x[key]; });
    }
    const f = (v) => (v / N).toFixed(1);
    console.log(`${stage} | ${f(acc.cards)} | ${f(acc.lv)} | ${acc.r.map((x) => f(x.levels)).join(" / ")} | ${acc.r.map((x) => f(x.cards)).join(" / ")} | ${acc.r.map((x) => f(x.fullTurns)).join(" / ")}`);
  }
}
