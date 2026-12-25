// Two-phone check for Branch E's test match by link (Dec 22 check-in). Branch E's doc flagged that two-player by link
// had only been tried between two browser tabs by hand, and on Dec 22 the turn changed (several cards locked in at
// once). Cam (Dec 17): "Lets assume the shared link is how every test will be played and design with that in mind."
//
// This opens Branch E twice at phone size, linked the way the texted link links them, and plays whole contests
// through the screen:
//   - one phone picks "Friend", a book, and "Start a table"; the other opens the link,
//     picks a book and sits down;
//   - each move is chosen by the computer player from that phone's own view, then tapped in: Book, the card,
//     "Put it down", the spot; "Lock in" or "Pass"; "Say it" for meta cards; the buttons and spots an effect asks for;
//   - between rounds, "Next round"; at the end the winner takes the stake (one card, more after Raise) through "Take it".
// Checked on every move: neither phone can see the other's face-down cards (in its own state, on the table, or by
// name in the message line), except while Eavesdrop lets it; both phones agree on round, turn and world points;
// both show the end and the card taken; no page errors.
// The phones are linked with ?net=local (two tabs of one browser, the same messages as the internet link), so this
// runs without the internet; it does not stand in for two real phones on two networks.
// Run: node scripts/test-branch-e-link.mjs [contests, default 6]
//
// With --relay (Dec 25 check-in), the phones link the second way instead, through a message relay (relay.js), the
// route added on Dec 25 after Cam's dad reached the lobby and the game errored. The direct link is pointed at a
// server that isn't there, so it fails the way it can between two phones on two networks; a stand-in relay on this
// computer (scripts/lib/stand-in-relay.mjs) carries every message. Once in each contest, a few moves in, the relay
// drops every connection at once, and the phones must find each other again and carry on. Default 3 contests.
// It still doesn't stand in for the real public relays or two real phones.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { execSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { CARDS, BINDERS } from "../branch-e/js/cards.js";
import { startRelay } from "./lib/stand-in-relay.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); }
catch { ({ chromium } = createRequire(path.join(execSync("npm root -g").toString().trim(), "x"))("playwright")); }

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".woff": "font/woff", ".woff2": "font/woff2", ".webmanifest": "application/manifest+json", ".json": "application/json", ".svg": "image/svg+xml" };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
  if (p.endsWith("/")) p += "index.html";
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const BASE = `http://localhost:${server.address().port}/branch-e/`;

let fails = 0, n = 0;
const ok = (cond, what) => { n++; if (!cond) { fails++; console.log("FAIL", what); } };
const NAME = Object.fromEntries(CARDS.map((c) => [c.no, c.n]));
const RELAY = process.argv.includes("--relay");
const CONTESTS = Number(process.argv.slice(2).find((a) => /^\d+$/.test(a))) || (RELAY ? 3 : 6);
const relay = RELAY ? await startRelay() : null;
// the relay route: no direct link (a PeerJS server that isn't there), and the stand-in relay instead of the public ones
const VIA = RELAY ? `peerhost=localhost&peerport=9&relay=${encodeURIComponent(relay.url)}` : "net=local";
const WAIT = RELAY ? 250 : 60; // a relay is slower than two tabs of one browser, and slower again while it reconnects
// host's book, guest's book: the starting book against itself, then the five 24-card books
const PAIRS = [["starter", "starter"], ["tides", "embers"], ["roots", "gales"], ["compass", "tides"], ["embers", "roots"], ["gales", "compass"]];
const T = { timeout: 4000 };

// What a phone knows, read from the page: its own view of the contest (the guest only ever holds a view).
const peek = (p) => p.evaluate(() => {
  const r = window.__rumor, m = r && r.match; if (!m || !m.S) return null;
  const v = m.kind === "guest" ? m.S : r.R.viewFor(m.S, m.x), x = m.x, o = 1 - x;
  const hidden = []; for (const w of v.P[o].worlds) for (const t of w) if (t && t.down && !t.buried) hidden.push(t.no);
  for (const w of v.P[x].worlds) for (const t of w) if (t && t.down && !t.buried && t.owner === o) hidden.push(t.no);
  return { x, phase: v.phase, round: v.round, turn: v.turn, toMove: v.toMove, ask: v.phase === "choose" ? v.ask.x : -1, beat: v.beat, top: v.log[0],
    over: !!v.over, winner: v.over ? v.over.winner : null, taken: v.over ? v.over.taken.length : 0, wins: v.wins, eaves: !!v.P[x].eaves,
    fp: [v.round, v.turn, v.phase, v.toMove, v.beat, v.log[0], !!v.over, v.over ? v.over.taken.length : 0, (v.drafts || []).length, v.P[x].spent, v.phase === "choose" ? v.ask.pick || "" : "", v.P[x].binder.length].join("|"),
    pts: [r.R.points(v, 0), r.R.points(v, 1)], theirDown: hidden, myDown: v.P[x].worlds.flat().filter((t) => t && t.down && !t.buried && t.owner === x).map((t) => t.no) };
});
const decide = (p) => p.evaluate(() => { const r = window.__rumor, m = r.match, v = m.kind === "guest" ? m.S : r.R.viewFor(m.S, m.x); return r.step(v, m.x); });
const key = (s) => s && [s.round, s.turn, s.phase, s.toMove, s.ask, s.beat, s.top, s.over, s.taken].join("|");

// Carry out an action by tapping the screen, the way a person on a phone would.
async function tap(p, a) {
  const go = async (sel) => { await p.click(sel, T); };
  if (a.t === "place" || a.t === "say") {
    if (await p.$('.mid [data-act="book"]')) await go('.mid [data-act="book"]');
    await go(`.shelf [data-act="pocket"][data-no="${a.no}"]`);
    if (a.t === "say") return go(`[data-act="say"][data-no="${a.no}"]`);
    await go(`[data-act="hold"][data-no="${a.no}"]`);
    return go(`.side.me [data-act="spot"][data-w="${a.w}"][data-k="${a.k}"]`);
  }
  if (a.t === "commit") return go('.mid [data-act="commit"]');
  if (a.t === "back") return go('.mid [data-act="back"]');
  if (a.t === "next") return go('.mid [data-act="next"]');
  if (a.t === "dig") { await go(`.tc[data-id="${a.id}"]`); return go(`[data-act="dig"][data-id="${a.id}"]`); }
  if (a.t === "choose") {
    const o = a.o;
    if (o === null) return go('[data-act="skip"]');
    if (o.yes) return go('[data-act="yes"]');
    if (o.no !== undefined) return go(`[data-act="bring"][data-no="${o.no}"]`);
    if (o.id) return go(`.tc[data-id="${o.id}"]`);
    const side = (await peek(p)).x === o.side ? ".side.me" : ".side.them";
    if (o.k !== undefined) return go(`${side} [data-act="spot"][data-w="${o.w}"][data-k="${o.k}"]`);
    return go(`${side} .world[data-w="${o.w}"]`);
  }
  throw new Error("no tap for " + JSON.stringify(a));
}

const browser = await chromium.launch();
const totals = { moves: 0, taps: 0, rounds: 0, cuts: 0 };
try {
  for (let c = 0; c < CONTESTS; c++) {
    const [hb, gb] = PAIRS[(c + Number(process.env.FROM || 0)) % PAIRS.length];
    const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, hasTouch: true });
    await ctx.route(/^https?:\/\/(?!localhost)/, (r) => r.abort()); // offline: web fonts and the like aren't needed
    await ctx.addInitScript(() => { try { localStorage.setItem("rumor-e:learned", "true"); localStorage.setItem("rumor-e:coached", "true"); localStorage.setItem("rumor-e:settings", JSON.stringify({ sound: false, rain: false, speed: 0 })); } catch { /* fine */ } });
    const errors = [];
    const open = async () => { const p = await ctx.newPage(); p.on("pageerror", (e) => errors.push(e.message)); return p; };
    const host = await open(), guest = await open();

    // the host starts a table
    await host.goto(BASE + "?" + VIA);
    await host.click('[data-a="mode"][data-v="test"]', T);
    await host.selectOption('[data-sel="mine"]', hb);
    await host.click('[data-a="host"]', T);
    const room = (await host.textContent(".menu.lobby h2", T)).replace("Table", "").trim();
    ok(/^[A-Z]{4}$/.test(room), `contest ${c + 1}: the table shows four letters (${room})`);
    const link = await host.textContent(".menu.lobby code");
    ok(link.includes("join=" + room), `contest ${c + 1}: the link carries the table's letters`);
    // the friend opens the link, picks a book and sits down
    await guest.goto(RELAY ? link + "&" + VIA : link);
    await guest.click(`[data-a="mine-book"][data-v="${gb}"]`, T);
    await guest.click('[data-a="sit"]', T);
    await host.waitForFunction(() => window.__rumor.match && window.__rumor.match.S, null, T);
    await guest.waitForFunction(() => window.__rumor.match && window.__rumor.match.S, null, T);
    ok(true, "linked");

    const phones = [host, guest];
    let moves = 0, taps = 0, rounds = 0, lastRound = 1, stuck = 0, seenRoundEnd = false, cut = false, connectsAtCut = 0;
    const delivered0 = relay ? relay.stats.delivered : 0;
    for (let guard = 0; guard < 1500; guard++) {
      // wait until both phones show the same moment
      let [h, g] = [await peek(host), await peek(guest)];
      for (let w = 0; w < WAIT && (key(h) !== key(g) || h.phase === "reveal"); w++) { await host.waitForTimeout(40); [h, g] = [await peek(host), await peek(guest)]; }
      if (key(h) !== key(g)) { if (++stuck > 3) { ok(false, `contest ${c + 1}: the phones stopped agreeing (${key(h)} | ${key(g)})`); break; } continue; }
      stuck = 0;
      ok(h.round === g.round && h.turn === g.turn && h.pts.join() === g.pts.join() && h.wins.join() === g.wins.join(), `contest ${c + 1} move ${moves}: both phones agree on round, turn, points and rounds won`);
      if (h.round !== lastRound) { rounds++; lastRound = h.round; }
      // nothing face down of theirs is known to either phone, on its state or by name on the screen
      for (const [p, s] of [[host, h], [guest, g]]) {
        if (s.eaves) continue; // Eavesdrop: "See their face-down cards this turn."
        ok(s.theirDown.every((no) => !no), `contest ${c + 1} move ${moves}: phone ${s.x + 1} doesn't know the other's face-down cards`);
        const leak = await p.$$eval(".side.them .tc.down:not(.buried)", (els) => els.filter((e) => e.dataset.no).length);
        ok(leak === 0, `contest ${c + 1} move ${moves}: phone ${s.x + 1} shows no face-down card of theirs`);
      }
      // (a card that's also in the viewer's own book can rightly be named there, so only the others are checked)
      const own = [new Set(BINDERS[hb].c), new Set(BINDERS[gb].c)];
      const hiddenNames = [[h, guest, 1], [g, host, 0]].flatMap(([owner, viewer, vx]) => owner.myDown.filter((no) => !own[vx].has(no)).map((no) => [viewer, NAME[no]]));
      for (const [viewer, nm] of hiddenNames) { const say = await viewer.textContent(".mid .say").catch(() => ""), bare = CARDS.filter((q) => q.n !== nm && q.n.includes(nm)).reduce((t, q) => t.split(q.n).join(""), say); ok(!bare.includes(nm), `contest ${c + 1} move ${moves}: ${nm} stays hidden in the other phone's message line (${say})`); }

      if (h.over) break;
      // the relay goes down for a moment, a few moves in; the agreement checks above then show they found each other again
      if (relay && !cut && moves >= 4) { cut = true; connectsAtCut = relay.stats.connects; relay.dropAll(); totals.cuts++; }
      if (h.phase === "between") {
        if (!seenRoundEnd) { seenRoundEnd = true; ok(!!(await guest.$('.mid [data-act="next"]')), `contest ${c + 1}: both phones show the round's end`); }
        await tap(host, { t: "next" }); taps++; continue;
      }
      const who = h.phase === "choose" ? h.ask : h.toMove; if (who !== 0 && who !== 1) { await host.waitForTimeout(40); continue; }
      const p = phones[who], a = await decide(p);
      try { await tap(p, a); taps++; } catch (e) { ok(false, `contest ${c + 1}: couldn't tap ${JSON.stringify(a)} (${e.message.split("\n")[0]})`); break; }
      if (a.t === "commit" || a.t === "say" || a.t === "choose") moves++;
      // the move went through: the state changed on the moving phone
      const before = who === 0 ? h : g;
      let changed = false;
      for (let w = 0; w < 80 && !changed; w++) { const now = await peek(p); changed = !now || now.fp !== before.fp; if (!changed) await p.waitForTimeout(30); }
      ok(changed, `contest ${c + 1}: ${JSON.stringify(a)} went through (${before.fp})`);
    }

    // the end: both phones show it; the winner takes the stake through "Take it"; the other phone sees what was taken
    const [h, g] = [await peek(host), await peek(guest)];
    ok(h.over && g.over, `contest ${c + 1}: both phones show the contest over`);
    const result = h.winner < 0 ? "a draw" : h.winner === 0 ? "the host won" : "the friend won";
    if (h.winner >= 0) {
      const winner = phones[h.winner], loser = phones[1 - h.winner];
      // the stake can be more than one card (Raise), so take until there's nothing left to take
      const took = [];
      for (let k = 0; k < 4; k++) {
        const claim = await winner.waitForSelector('#over [data-m="claim"]', { timeout: k ? 2500 : 6000 }).catch(() => null);
        if (!claim) break;
        const no = +(await claim.getAttribute("data-no")); took.push(NAME[no]);
        await claim.click(); await winner.click('#over [data-m="yes"]', T);
        await winner.waitForFunction((nm) => !document.querySelector(`#over [data-m="claim"][data-no="${nm}"]`), no, T).catch(() => {});
      }
      if (took.length) {
        const shows = (p) => p.waitForFunction((names) => names.every((nm) => document.getElementById("over").textContent.includes(nm)) && !document.querySelector('#over [data-m="claim"]'), took, { timeout: 6000 }).then(() => true, () => false);
        ok(await shows(loser), `contest ${c + 1}: the other phone sees ${took.join(" and ")} taken`);
        ok(await shows(winner), `contest ${c + 1}: the winner's phone shows ${took.join(" and ")} as theirs`);
        const [left, stake] = await host.evaluate(() => [window.__rumor.R.claimsLeft(window.__rumor.match.S), window.__rumor.match.S.stake]);
        ok(left === 0, `contest ${c + 1}: the winner took the whole stake (${took.length}, stake ${stake})`);
      } else ok(await host.evaluate(() => window.__rumor.R.claimable(window.__rumor.match.S).length === 0), `contest ${c + 1}: the winner's phone offers a card to take`);
    } else {
      const both = await Promise.all(phones.map((p) => p.waitForFunction(() => /draw/i.test(document.getElementById("over").textContent), null, { timeout: 6000 }).then(() => true, () => false)));
      ok(both.every(Boolean), `contest ${c + 1}: both phones show the draw`);
    }
    if (relay) {
      ok(relay.stats.delivered > delivered0, `contest ${c + 1}: the moves went through the relay`);
      ok(cut, `contest ${c + 1}: the relay was cut once during play`);
      ok(relay.stats.connects >= connectsAtCut + 2, `contest ${c + 1}: both phones reconnected to the relay after the cut`);
    }
    ok(errors.length === 0, `contest ${c + 1}: no page errors${errors.length ? " (" + errors[0] + ")" : ""}`);
    console.log(`contest ${c + 1} (${hb} v ${gb}): ${result}, rounds ${h.wins.join("–")}, ${moves} moves, ${taps} taps`);
    totals.moves += moves; totals.taps += taps; totals.rounds += rounds + 1;
    await ctx.close();
  }
} finally {
  await browser.close();
  server.close();
  if (relay) await relay.close();
}
console.log(`${RELAY ? "Through the stand-in relay, cut " + totals.cuts + " times: " : ""}${CONTESTS} contests, ${totals.rounds} rounds, ${totals.moves} moves, ${totals.taps} taps`);
console.log(fails ? `${fails} of ${n} checks failed` : `${n}/${n} checks passed`);
process.exit(fails ? 1 : 0);
