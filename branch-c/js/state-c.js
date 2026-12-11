// Branch C sandbox table (Dec 11 check-in, for Cam's Dec 10 ask: "Lets get back to a playable state").
// It enforces only what Cam has settled for Branch C and leaves the rest to the players, by hand:
//   enforced: single-sided cards; 2x2 worlds (four places each); an open binder of 15 to 24 cards, no drawing;
//             one binder for all rounds, with a void; returns go only to the owner's binder; the stake (the winner
//             takes one card of their choice from the cards the loser played, DUEL-32); conceding at any time
//             pays as if you lost (Cam, Dec 10).
//   by hand:  who wins a round (no scoring yet), how many cards a turn, plays per round (a counter, default 5,
//             never blocks), whether a card goes face down, and anything a card does.
// Claude's readings, not Cam's: cards still on the table at the end of a round go to their owner's void; best of
// three; binders by stage (early 15, mid 20, late 24). Pure functions, no DOM, so scripts/test-branch-c.mjs can run it.
import { CARDS } from "./cards-c.js";

export const ORDER = ["water", "earth", "fire", "air"]; // pip order is always water, earth, fire, air
export const card = (no) => CARDS.find((c) => c.no === no);
const pipRank = (p) => (p === "any" ? 4 : ORDER.indexOf(p.split("|")[0]) + (p.includes("|") ? 0.5 : 0));
export const sortPips = (ps) => [...ps].sort((a, b) => pipRank(a) - pipRank(b));
export const MIN_BINDER = 15, MAX_BINDER = 24, WORLD_SIZE = 4;

function shuffle(a, rng) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const pipCount = (c) => c.p.length;

// Binders by stage (Claude's reading of Cam, Dec 9: new players start with 15, "a lot of permanences with just a
// single pip", "maybe they start the game with a couple double pip cards"; experienced players fill all 24).
export function binderFor(stage, rng = Math.random) {
  const by = (f) => shuffle(CARDS.filter(f), rng).map((c) => c.no);
  if (stage === "early") return [...by((c) => pipCount(c) <= 1 && c.r !== "S").slice(0, 13), ...by((c) => pipCount(c) === 2).slice(0, 2)];
  if (stage === "late") return by(() => true).slice(0, MAX_BINDER);
  return [...by((c) => pipCount(c) <= 1 && c.r !== "S").slice(0, 11), ...by((c) => pipCount(c) === 2).slice(0, 7), ...by((c) => pipCount(c) === 3).slice(0, 2)];
}

const emptyWorld = () => Array(WORLD_SIZE).fill(null);
export function newContest({ stage = "mid", first = 0, names = ["Player 1", "Player 2"], rng = Math.random, binders = null, limit = 5 } = {}) {
  const P = [0, 1].map((x) => ({ name: names[x], binder: (binders ? binders[x] : binderFor(stage, rng)).slice(), voidPile: [], worlds: [emptyWorld()], played: [], plays: 0 }));
  for (const p of P) if (p.binder.length < MIN_BINDER || p.binder.length > MAX_BINDER) throw new Error(`a binder holds 15 to 24 cards, not ${p.binder.length}`);
  return { stage, first, active: first, round: 1, wins: [0, 0], roundWinners: [], limit, P, seq: 0, over: null, log: [`Round 1. ${names[first]} goes first.`] };
}

export const otherOf = (x) => 1 - x;
export function locate(s, id) {
  for (const side of [0, 1]) for (let w = 0; w < s.P[side].worlds.length; w++) {
    const k = s.P[side].worlds[w].findIndex((t) => t && t.id === id);
    if (k >= 0) return { side, w, k, t: s.P[side].worlds[w][k] };
  }
  return null;
}

// Play a card from your own binder into an empty place in a world, yours or your opponent's.
export function play(s, x, no, side, w, k, down = false) {
  if (s.over) return false;
  const i = s.P[x].binder.indexOf(no);
  const world = s.P[side]?.worlds[w];
  if (i < 0 || !world || k < 0 || k >= WORLD_SIZE || world[k]) return false;
  s.P[x].binder.splice(i, 1);
  world[k] = { id: "c" + ++s.seq, no, owner: x, down: !!down };
  if (!s.P[x].played.includes(no)) s.P[x].played.push(no);
  s.P[x].plays++;
  s.log.unshift(`${s.P[x].name} played ${down ? "a card face down" : card(no).n}${side !== x ? " on " + s.P[side].name + "'s world" : ""}.`);
  return true;
}
export function flip(s, id) {
  const at = locate(s, id); if (!at || s.over) return false;
  at.t.down = !at.t.down;
  s.log.unshift(`${s.P[at.t.owner].name}'s ${card(at.t.no).n} turned face ${at.t.down ? "down" : "up"}.`);
  return true;
}
// Returns put cards only into their owner's binder.
export function returnCard(s, id) {
  const at = locate(s, id); if (!at || s.over) return false;
  s.P[at.side].worlds[at.w][at.k] = null; s.P[at.t.owner].binder.push(at.t.no);
  s.log.unshift(`${card(at.t.no).n} returned to ${s.P[at.t.owner].name}'s binder.`);
  return true;
}
export function toVoid(s, id) {
  const at = locate(s, id); if (!at || s.over) return false;
  s.P[at.side].worlds[at.w][at.k] = null; s.P[at.t.owner].voidPile.push(at.t.no);
  s.log.unshift(`${card(at.t.no).n} went to ${s.P[at.t.owner].name}'s void.`);
  return true;
}
// From the void back to the binder, by hand (no card says so yet; the players decide).
export function fromVoid(s, x, no) {
  const i = s.P[x].voidPile.indexOf(no); if (i < 0 || s.over) return false;
  s.P[x].voidPile.splice(i, 1); s.P[x].binder.push(no);
  s.log.unshift(`${card(no).n} came back from ${s.P[x].name}'s void.`);
  return true;
}
export function move(s, id, side, w, k) {
  const at = locate(s, id); const world = s.P[side]?.worlds[w];
  if (!at || s.over || !world || k < 0 || k >= WORLD_SIZE || world[k]) return false;
  s.P[at.side].worlds[at.w][at.k] = null; world[k] = at.t;
  s.log.unshift(`${card(at.t.no).n} moved.`);
  return true;
}
export function addWorld(s, side) { if (s.over) return false; s.P[side].worlds.push(emptyWorld()); return true; }
export function endTurn(s) { if (s.over) return false; s.active = otherOf(s.active); s.log.unshift(`${s.P[s.active].name}'s turn.`); return true; }

const ROUNDS_TO_WIN = 2; // best of three (Cam's current idea, Dec 10; not settled)
// winner: 0, 1, or -1 for a tie. Cards still on the table go to their owner's void (Claude's reading).
export function endRound(s, winner) {
  if (s.over) return false;
  for (const side of [0, 1]) for (const w of s.P[side].worlds) w.forEach((t, k) => { if (t) { s.P[t.owner].voidPile.push(t.no); w[k] = null; } });
  for (const side of [0, 1]) { s.P[side].worlds = [emptyWorld()]; s.P[side].plays = 0; }
  s.roundWinners.push(winner);
  if (winner >= 0) s.wins[winner]++;
  s.log.unshift(winner < 0 ? `Round ${s.round} tied.` : `${s.P[winner].name} won round ${s.round}.`);
  if (winner >= 0 && s.wins[winner] >= ROUNDS_TO_WIN) return finish(s, winner, false);
  if (s.round >= 3 && s.wins[0] !== s.wins[1]) return finish(s, s.wins[0] > s.wins[1] ? 0 : 1, false);
  if (s.round >= 3) { s.round++; s.log.unshift("Three rounds and still even: play another round."); }
  else s.round++;
  s.active = s.first; s.log.unshift(`Round ${s.round}.`);
  return true;
}
// Conceding: any time, and it pays as if you lost, so the winner can take any card you played (Cam, Dec 10).
export function concede(s, x) { if (s.over) return false; s.log.unshift(`${s.P[x].name} conceded.`); return finish(s, otherOf(x), true); }
function finish(s, winner, conceded) {
  s.over = { winner, loser: otherOf(winner), conceded, claimed: null };
  s.log.unshift(`${s.P[winner].name} won the contest.`);
  return true;
}
// The stake (DUEL-32): one card of the winner's choice from the cards the loser played.
export const claimable = (s) => (s.over && s.over.claimed === null ? s.P[s.over.loser].played.slice() : []);
export function claim(s, no) {
  if (!claimable(s).includes(no)) return false;
  s.over.claimed = no;
  s.log.unshift(`${s.P[s.over.winner].name} claimed ${card(no).n} from ${s.P[s.over.loser].name}.`);
  return true;
}
export const onTable = (s, side) => s.P[side].worlds.flat().filter(Boolean);
