// Branch D sandbox table (Dec 14). Branch D splits from Branch C and keeps its settled rules (single-sided cards, 2x2
// worlds, an open binder with no drawing, one binder for all rounds with a void, returns to the owner's binder, the
// stake, conceding any time). Cam's Dec 14 rules, enforced here:
//   - Cards have levels 1 to 5. On turn N you may play cards whose levels add up to N, so more than one card a turn.
//   - A turn goes back and forth one card at a time (Dec 18, by voice, "Let's lock that in for the moment"): "any time
//     that any player plays a card, it goes back to the opponent, for a chance to play to respond. Basically, but
//     there's no stack. It's all one card at a time". "if player 1 passes during their turn and then player 2 passes
//     during their turn, the turn ends. If player 1 passes during their turn and then player 2 plays a card, player 1
//     gets a chance to play a card again." Cards go down face down and all turn face up at the end of the turn ("maybe
//     we stick to flipped at the end of turn").
//   - The player who goes first alternates each turn. A pass is only for that turn, never the round.
//   - "The player with the most world points at the end of turn 5 wins the round."
//   - Balanced worlds (Dec 16, chosen for the holiday table): a world scores only when its pips are exactly four of one
//     element or exactly one of each, with no extra pips ("only exactly 4 of the same or one of each of 4 pips make a
//     balanced world"); an unbalanced world scores nothing.
//   - A tie on world points goes to the player with fewer places on the table (Dec 16: "I like fewer places wins tie
//     breaks. that gives more powerful cards a benefit on top of their efficiency in the binder. let's go with that for
//     now until we test it."). Still equal: a tied round. (The most-pips tie-break was removed from every branch, Dec 16.)
// Levels add up across the whole turn (Dec 18: "definitely just total of 3 for the turn"), however many moves it takes.
// Claude's readings, not Cam's: a card you've put down can be taken back until you press Play, which hands the move
// over; levels add up to at most the turn's number; a pip that is either of two elements, or
// any, counts as whichever helps; cards go only into your own worlds; when a round ends its cards go to their owner's void; best of three;
// the alternation carries on across rounds; binders by stage (early 15, mid 20, late 24).
// Pure functions, no DOM, so scripts/test-branch-d.mjs can run it.
import { CARDS } from "./cards-d.js";

export const ORDER = ["water", "earth", "fire", "air"]; // pip order is always water, earth, fire, air
export const card = (no) => CARDS.find((c) => c.no === no);
const pipRank = (p) => (p === "any" ? 4 : ORDER.indexOf(p.split("|")[0]) + (p.includes("|") ? 0.5 : 0));
export const sortPips = (ps) => [...ps].sort((a, b) => pipRank(a) - pipRank(b));
export const MIN_BINDER = 15, MAX_BINDER = 24, WORLD_SIZE = 4, TURNS = 5, ROUNDS_TO_WIN = 2;

function shuffle(a, rng) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

// Binders by stage, by level (Claude's reading of Cam, Dec 9: new players start with 15, mostly single-pip cards).
export function binderFor(stage, rng = Math.random) {
  const by = (f) => shuffle(CARDS.filter(f), rng).map((c) => c.no);
  if (stage === "early") return [...by((c) => c.lv === 1).slice(0, 12), ...by((c) => c.lv === 2).slice(0, 3)];
  if (stage === "late") return by(() => true).slice(0, MAX_BINDER);
  return [...by((c) => c.lv === 1).slice(0, 9), ...by((c) => c.lv === 2).slice(0, 6), ...by((c) => c.lv === 3).slice(0, 4), ...by((c) => c.lv === 4).slice(0, 1)];
}

const emptyWorld = () => Array(WORLD_SIZE).fill(null);
export const otherOf = (x) => 1 - x;

export function newContest({ stage = "mid", first = 0, names = ["Player 1", "Player 2"], rng = Math.random, binders = null } = {}) {
  const P = [0, 1].map((x) => ({ name: names[x], binder: (binders ? binders[x] : binderFor(stage, rng)).slice(), voidPile: [], worlds: [emptyWorld()], played: [] }));
  for (const p of P) if (p.binder.length < MIN_BINDER || p.binder.length > MAX_BINDER) throw new Error(`a binder holds 15 to 24 cards, not ${p.binder.length}`);
  const s = { between: false, stage, round: 1, turn: 1, lead: first, toMove: first, draft: null, streak: 0, last: null, wins: [0, 0], rounds: [], P, seq: 0, over: null, pending: [[], []], log: [] };
  s.log.unshift(`Round 1, turn 1. ${names[first]} goes first.`);
  return s;
}

// Whose move it is. The turn's first player starts; every play or pass hands the move to the other player.
export const active = (s) => s.toMove;
export const budgetUsed = (s, x) => s.pending[x].reduce((n, id) => n + card(locate(s, id).t.no).lv, 0);
export const budgetLeft = (s, x) => s.turn - budgetUsed(s, x);

export function locate(s, id) {
  for (const side of [0, 1]) for (let w = 0; w < s.P[side].worlds.length; w++) {
    const k = s.P[side].worlds[w].findIndex((t) => t && t.id === id);
    if (k >= 0) return { side, w, k, t: s.P[side].worlds[w][k] };
  }
  return null;
}

// Place a card face down from your binder into an empty place in one of your own worlds, within the turn's levels.
export function place(s, no, w, k) {
  if (s.over || s.between) return false;
  const x = active(s), p = s.P[x], i = p.binder.indexOf(no), world = p.worlds[w];
  if (s.draft || i < 0 || !world || k < 0 || k >= WORLD_SIZE || world[k]) return false; // one card at a time
  if (card(no).lv > budgetLeft(s, x)) return false;
  p.binder.splice(i, 1);
  world[k] = { id: "c" + ++s.seq, no, owner: x, down: true };
  s.pending[x].push(world[k].id); s.draft = world[k].id;
  return true;
}
// Take back the card you just put down, before you press Play.
export function unplace(s, id) {
  const x = active(s), at = locate(s, id);
  if (s.over || !at || s.draft !== id) return false;
  s.P[x].worlds[at.w][at.k] = null; s.P[x].binder.push(at.t.no);
  s.pending[x] = s.pending[x].filter((q) => q !== id); s.draft = null;
  return true;
}

// Play the card you put down, or pass if you put none down. Either way the move goes to the other player; two passes
// in a row end the turn, and everything placed this turn turns face up.
export function lock(s) {
  if (s.over || s.between) return false;
  const x = active(s);
  if (s.draft) { s.draft = null; s.streak = 0; s.last = { x, t: "play" }; s.log.unshift(`${s.P[x].name} placed a card face down.`); }
  else { s.streak++; s.last = { x, t: "pass" }; s.log.unshift(`${s.P[x].name} passed.`); }
  if (s.streak >= 2) { reveal(s); return true; }
  s.toMove = otherOf(x);
  return true;
}
function reveal(s) {
  for (const x of [s.lead, otherOf(s.lead)]) { // the turn's first player's cards turn up first
    const names = [];
    for (const id of s.pending[x]) { const at = locate(s, id); at.t.down = false; names.push(card(at.t.no).n); if (!s.P[x].played.includes(at.t.no)) s.P[x].played.push(at.t.no); }
    if (names.length) s.log.unshift(`${s.P[x].name}: ${names.join(", ")}.`);
  }
  s.pending = [[], []];
  if (s.turn >= TURNS) return endRound(s);
  s.turn++; s.lead = otherOf(s.lead); s.toMove = s.lead; s.draft = null; s.streak = 0; s.last = null;
  s.log.unshift(`Turn ${s.turn}. ${s.P[s.lead].name} goes first.`);
}

// World points (DUEL-33), balanced (Dec 16): a world scores one point when its face-up pips are exactly four, and they
// make four of one element or one of each. A pip that is either of two elements, or any, counts as whichever helps.
// Face-down cards don't count.
const can = (pip, el) => pip === "any" || pip.split("|").includes(el);
export function worldPoint(cards) {
  const pips = cards.filter((t) => t && !t.down).flatMap((t) => card(t.no).p);
  if (pips.length !== 4) return 0;
  if (ORDER.some((el) => pips.every((p) => can(p, el)))) return 1;
  const pick = (i, used) => i === ORDER.length || pips.some((p, j) => !used.has(j) && can(p, ORDER[i]) && pick(i + 1, new Set([...used, j])));
  return pick(0, new Set()) ? 1 : 0;
}
// How a world stands, for the table to show: its face-up pip count, and whether it's balanced.
export const worldPips = (cards) => cards.filter((t) => t && !t.down).flatMap((t) => card(t.no).p).length;
export const points = (s, x) => s.P[x].worlds.reduce((n, w) => n + worldPoint(w), 0);
// Places on the table: face-up cards across your worlds.
export const placesOnTable = (s, x) => s.P[x].worlds.flat().filter((t) => t && !t.down).length;
export function roundWinner(s) {
  const [a, b] = [points(s, 0), points(s, 1)];
  if (a !== b) return a > b ? 0 : 1;
  const [c, d] = [placesOnTable(s, 0), placesOnTable(s, 1)];
  return c === d ? -1 : c < d ? 0 : 1;
}

function endRound(s) {
  const w = roundWinner(s), pts = [points(s, 0), points(s, 1)];
  s.rounds.push({ winner: w, points: pts, places: [placesOnTable(s, 0), placesOnTable(s, 1)] });
  if (w >= 0) s.wins[w]++;
  s.log.unshift(w < 0 ? `Round ${s.round} tied, ${pts[0]}–${pts[1]} in world points.` : `${s.P[w].name} won round ${s.round}, ${pts[w]}–${pts[otherOf(w)]} in world points${pts[0] === pts[1] ? `, with fewer places on the table (${placesOnTable(s, w)} to ${placesOnTable(s, otherOf(w))})` : ""}.`);
  if (w >= 0 && s.wins[w] >= ROUNDS_TO_WIN) return finish(s, w, false);
  if (s.round >= 3 && s.wins[0] !== s.wins[1]) return finish(s, s.wins[0] > s.wins[1] ? 0 : 1, false);
  // The round's last table stays in view until a player moves on (nextRound), so both can see how it ended.
  s.between = true;
  return true;
}
// After a round: its cards go to their owner's void and the next round starts.
export function nextRound(s) {
  if (!s.between || s.over) return false;
  s.between = false;
  for (const side of [0, 1]) { for (const world of s.P[side].worlds) for (const t of world) if (t) s.P[t.owner].voidPile.push(t.no); s.P[side].worlds = [emptyWorld()]; }
  if (s.round >= 3) s.log.unshift("Three rounds and still even: play another round.");
  s.round++; s.turn = 1; s.lead = otherOf(s.lead); s.toMove = s.lead; s.draft = null; s.streak = 0; s.last = null;
  s.log.unshift(`Round ${s.round}, turn 1. ${s.P[s.lead].name} goes first.`);
  return true;
}

// By hand, for card effects to come (the cards have no rules text yet).
export function returnCard(s, id) {
  const at = locate(s, id); if (!at || s.over || at.t.down) return false;
  s.P[at.side].worlds[at.w][at.k] = null; s.P[at.t.owner].binder.push(at.t.no);
  s.log.unshift(`${card(at.t.no).n} returned to ${s.P[at.t.owner].name}'s binder.`);
  return true;
}
export function toVoid(s, id) {
  const at = locate(s, id); if (!at || s.over || at.t.down) return false;
  s.P[at.side].worlds[at.w][at.k] = null; s.P[at.t.owner].voidPile.push(at.t.no);
  s.log.unshift(`${card(at.t.no).n} went to ${s.P[at.t.owner].name}'s void.`);
  return true;
}
export function fromVoid(s, x, no) {
  const i = s.P[x].voidPile.indexOf(no); if (i < 0 || s.over) return false;
  s.P[x].voidPile.splice(i, 1); s.P[x].binder.push(no);
  s.log.unshift(`${card(no).n} came back from ${s.P[x].name}'s void.`);
  return true;
}
export function addWorld(s, x) { if (s.over) return false; s.P[x].worlds.push(emptyWorld()); return true; }

// Conceding: any time, and it pays as if you lost (Cam, Dec 10).
export function concede(s, x) { if (s.over) return false; s.log.unshift(`${s.P[x].name} conceded.`); return finish(s, otherOf(x), true); }
function finish(s, winner, conceded) {
  // a card still face down was never played, so it goes back to its owner's binder
  for (const x of [0, 1]) for (const id of s.pending[x]) { const at = locate(s, id); if (at) { s.P[x].worlds[at.w][at.k] = null; s.P[x].binder.push(at.t.no); } }
  s.pending = [[], []]; s.draft = null;
  s.over = { winner, loser: otherOf(winner), conceded, claimed: null };
  if (!s.P[s.over.loser].played.length) s.over.claimed = 0; // nothing was played, so nothing to take: the stake is settled
  s.log.unshift(`${s.P[winner].name} won the contest.`);
  return true;
}
// The stake (DUEL-32): one card of the winner's choice from the cards the loser played.
export const claimable = (s) => (s.over && s.over.claimed === null ? s.P[s.over.loser].played.slice() : []);
export const nothingTaken = (s) => !!s.over && s.over.claimed === 0;
export function claim(s, no) {
  if (!claimable(s).includes(no)) return false;
  s.over.claimed = no;
  s.log.unshift(`${s.P[s.over.winner].name} claimed ${card(no).n} from ${s.P[s.over.loser].name}.`);
  return true;
}

// ---- Two-phone play (Dec 16, for the holidays): one browser, the host's, keeps the game; the other sends actions. ----
// Every action names the seat that sent it; the host applies it only if that seat may act now.
export function apply(s, seat, a) {
  if (!a || typeof a.t !== "string") return false;
  const mine = !s.over && !s.between && active(s) === seat;
  switch (a.t) {
    case "place": return mine && place(s, a.no, a.w, a.k);
    case "unplace": return mine && unplace(s, a.id);
    case "lock": return mine && lock(s);
    case "addWorld": return !s.over && !s.between && addWorld(s, seat);
    case "next": return nextRound(s);
    case "concede": return concede(s, seat);
    case "claim": return !!s.over && s.over.winner === seat && claim(s, a.no);
    case "return": { const at = locate(s, a.id); return !!at && returnCard(s, a.id); }
    case "void": { const at = locate(s, a.id); return !!at && toVoid(s, a.id); }
    case "unvoid": return fromVoid(s, a.side, a.no);
    default: return false;
  }
}
// What one seat may see: the other player's binder becomes a count, and the other player's face-down cards lose their
// names until they turn up. (Their void and the cards they've played are public.)
export function viewFor(s, seat) {
  const v = JSON.parse(JSON.stringify(s));
  const o = otherOf(seat);
  v.P[o].binder = v.P[o].binder.map(() => 0);
  for (const w of v.P[o].worlds) for (const t of w) if (t && t.down) t.no = 0;
  v.seat = seat;
  return v;
}
