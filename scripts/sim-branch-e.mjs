// Computer against computer on Branch E, in Cam's three batches: early, mid and late game, on the current pool.
//   node scripts/sim-branch-e.mjs [contests per batch] [--cards]
import * as R from "../branch-e/js/rules.js"; import { CARDS, card } from "../branch-e/js/cards.js"; import { step } from "../branch-e/js/ai.js";
const N = +(process.argv[2] || 600), showCards = process.argv.includes("--cards");
const sh = (a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const of = (f) => sh(CARDS.filter(f)).map((c) => c.no), pl = (c) => c.kind === "place";
const STAGE = {
  early: () => [...of((c) => pl(c) && c.lv === 1 && c.r === "C").slice(0, 11), ...of((c) => pl(c) && c.lv === 2).slice(0, 3), ...of((c) => c.kind === "meta" && c.lv === 1).slice(0, 1)],
  mid: () => [...of((c) => pl(c) && c.lv <= 1).slice(0, 8), ...of((c) => pl(c) && c.lv === 2).slice(0, 6), ...of((c) => pl(c) && c.lv === 3).slice(0, 4), ...of((c) => c.kind === "meta" && c.lv <= 2).slice(0, 2)],
  late: () => of(() => true).slice(0, 24),
};
const pc = (a, b) => (100 * a / Math.max(1, b)).toFixed(0) + "%";
for (const [stage, mk] of Object.entries(STAGE)) {
  const T = { first: 0, win: 0, draw: 0, rounds: 0, rd: 0, tie: 0, t5: 0, pts: [0, 0, 0, 0], left: 0, plays: 0, turns: 0, by: {}, r: [0, 0, 0], r3: 0, last: 0, lastN: 0, arch: 0 }, C = new Map();
  for (let i = 0; i < N; i++) {
    const bs = [mk(), mk()], first = i % 2, s = R.newContest({ binders: bs, first }); let g = 0, lead4 = null, lastFx = null;
    while (!s.over && g++ < 6000) {
      if (s.phase === "reveal") {
        const r0 = s.rounds.length, t0 = s.turn; const pre = R.points(s, 0) - R.points(s, 1); if (s.turn === s.turns && lead4 === null) lead4 = pre;
        R.advance(s); if (s.note && s.note !== lastFx) { lastFx = s.note; T.by[s.note.verb] = (T.by[s.note.verb] || 0) + 1; }
        if (s.rounds.length > r0) { const q = s.rounds.at(-1); T.rounds++; T.turns += t0; if (q.winner < 0) T.rd++; else if (q.points[0] === q.points[1]) T.tie++; if (q.outright) T.arch++; for (const p of q.points) T.pts[Math.min(3, p)]++; T.r[s.rounds.length - 1]++;
          const f = Math.sign(q.points[0] - q.points[1]); if (lead4 !== null && f !== Math.sign(lead4)) T.t5++; lead4 = null; }
        continue;
      }
      if (s.phase === "between") { R.nextRound(s); lead4 = null; continue; }
      const x = s.phase === "choose" ? s.ask.x : s.toMove, a = step(R.viewFor(s, x), x); if (a.t === "place" || a.t === "dig") T.plays++; if (a.t === "say") T.by["say " + card(a.no).n] = (T.by["say " + card(a.no).n] || 0) + 1;
      if (!R.apply(s, x, a)) throw new Error("illegal " + JSON.stringify(a));
    }
    if (s.over.winner < 0) T.draw++; else { T.win++; if (s.over.winner === first) T.first++; for (const x of [0, 1]) for (const no of s.P[x].played) { const c = C.get(no) || [0, 0]; c[0]++; if (s.over.winner === x) c[1]++; C.set(no, c); } }
    T.left += s.P[0].binder.length + s.P[1].binder.length;
  }
  console.log(`\n${stage.toUpperCase()}  ${N} contests, ${T.rounds} rounds`);
  console.log(`  whoever went first in round 1 won ${pc(T.first, T.win)}; contests drawn ${pc(T.draw, N)}; went to round 3 ${pc(T.r[2], N)}`);
  console.log(`  world points a side per round: 0 ${pc(T.pts[0], 2 * T.rounds)}, 1 ${pc(T.pts[1], 2 * T.rounds)}, 2 ${pc(T.pts[2], 2 * T.rounds)}, 3+ ${pc(T.pts[3], 2 * T.rounds)}`);
  console.log(`  rounds settled by the fewer-places tie-break ${pc(T.tie, T.rounds)}, drawn ${pc(T.rd, T.rounds)}; the last turn changed who was ahead in ${pc(T.t5, T.rounds)}`);
  console.log(`  places played a side per round ${(T.plays / T.rounds / 2).toFixed(1)}; cards left in a binder at the end ${(T.left / N / 2).toFixed(1)}; Archipelago wins ${T.arch}`);
  const b = T.by, per = (k) => ((b[k] || 0) / N).toFixed(2); console.log(`  per contest: destroyed ${per("destroy")}, washed ${per("wash")}, buried ${per("bury")}, moved ${per("move")}, brought back ${per("retrieve")}, said ${(Object.keys(b).filter((k) => k.startsWith("say ")).reduce((n, k) => n + b[k], 0) / N).toFixed(2)}`);
  if (showCards) { const rows = [...C].filter(([, v]) => v[0] >= N * 0.03).map(([no, v]) => [card(no).n, card(no).lv, v[0], v[1] / v[0]]).sort((p, q) => q[3] - p[3]);
    const f = (r) => r.map((q) => `${q[0]} L${q[1]} ${(100 * q[3]).toFixed(0)}% (${q[2]})`).join(", "); console.log("  best:", f(rows.slice(0, 14))); console.log("  worst:", f(rows.slice(-14)));
    // How far each card's rate can wobble by chance (95%, normal approximation). Only cards whose whole range sits off 50% are named as clear.
    const m = (q) => 1.96 * Math.sqrt(q[3] * (1 - q[3]) / q[2]), g = (r) => r.map((q) => `${q[0]} L${q[1]} ${(100 * q[3]).toFixed(0)}% ±${(100 * m(q)).toFixed(0)}`).join(", ") || "none";
    console.log("  clearly above even:", g(rows.filter((q) => q[3] - m(q) > 0.5))); console.log("  clearly below even:", g(rows.filter((q) => q[3] + m(q) < 0.5).reverse()));
    console.log(`  typical wobble on a card's rate: ±${(100 * rows.map(m).sort((p, q) => p - q)[rows.length >> 1]).toFixed(0)} points`); }
}
