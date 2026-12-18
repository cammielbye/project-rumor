// Two-phone check for the Branch D table (Dec 18 check-in). Cam (Dec 17): "Lets assume the shared link is how every
// test will be played and design with that in mind." This opens the table twice, as two phones linked the way the
// real link links them, and plays whole contests through the screen, the way people tap it:
//   - one phone starts a table, the other joins with its four letters;
//   - each move: open the binder, tap a card that fits, tap an empty place, lock in (or pass when nothing fits);
//   - between rounds, "Next round"; at the end the winner takes a card.
// Checked on every move: neither phone ever shows the other's face-down cards (not on the table, not in the log,
// not in the page's text); both phones agree on round, turn, points and rounds won; no page errors.
// It also reports (without failing) a contest where both binders run dry with the rounds even: the rules as they
// stand play another round with nothing to play, so only a concession ends it. Open question for Cam.
// The two phones are linked with ?net=local (two tabs of one browser, the same messages as the internet link), so
// this runs without the internet. Run: node scripts/test-branch-d-link.mjs [contests, default 3]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { execSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { CARDS } from "../branch-d/js/cards-d.js";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); }
catch { ({ chromium } = createRequire(path.join(execSync("npm root -g").toString().trim(), "x"))("playwright")); }

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".woff": "font/woff", ".webmanifest": "application/manifest+json", ".json": "application/json" };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
  if (p.endsWith("/")) p += "index.html";
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const BASE = `http://localhost:${server.address().port}/branch-d/`;

let fails = 0, n = 0, stalls = 0;
const ok = (cond, what) => { n++; if (!cond) { fails++; console.log("FAIL", what); } };
const NAME = Object.fromEntries(CARDS.map((c) => [c.no, c.n]));
const CONTESTS = Number(process.argv[2]) || 3;
const STAGES = ["early", "mid", "late"];

const browser = await chromium.launch();
try {
  for (let c = 0; c < CONTESTS; c++) {
    const stage = STAGES[c % 3];
    const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, hasTouch: true }); // a phone
    const errors = [];
    const open = async () => { const p = await ctx.newPage(); p.on("pageerror", (e) => errors.push(e.message)); p.on("dialog", (d) => d.accept()); return p; };
    const host = await open(), guest = await open();

    // one phone starts a table (the binder stage picked first), the other joins with its letters
    await host.goto(BASE + "?net=local");
    await host.click(`[data-act="stage"][data-stage="${stage}"]`);
    await host.click('[data-act="host"]');
    const room = (await host.textContent(".box h2")).replace("Table ", "").trim();
    ok(/^[A-Z]{4}$/.test(room), `contest ${c + 1}: the table shows four letters (${room})`);
    await guest.goto(BASE + "?net=local");
    await guest.click('[data-act="join"]');
    await guest.fill("#joincode", room);
    await guest.click('[data-act="joingo"]');
    await host.waitForFunction(() => document.getElementById("overlay").hidden);
    await guest.waitForFunction(() => document.getElementById("overlay").hidden);
    ok(true, "linked");

    const phones = [host, guest];
    const myMove = (p) => p.$('#bar [data-act="lock"]').then(Boolean);
    // the names of this phone's own face-down cards, and what this phone can see of the other's
    const downMine = (p) => p.$$eval("#side0 .tc.down[data-no]", (els) => els.map((e) => +e.dataset.no));
    const leaks = (p) => p.$$eval("#side1 .tc.down", (els) => els.filter((e) => e.dataset.no || !/face-down/.test(e.getAttribute("aria-label"))).length);
    const header = (p) => p.textContent("#status");
    const pts = (p) => p.$$eval(".who .pts b", (els) => els.map((e) => e.textContent));

    let moves = 0, placed = 0, passes = 0, rounds = 0, stalled = false;
    for (let guard = 0; guard < 400; guard++) {
      // between rounds: the host moves on (either phone may)
      if (await host.$('#bar [data-act="next"]')) {
        rounds++;
        // Both binders spent and the rounds still even: the table plays another round, and another, with nothing left
        // to play. Only a concession ends it. Not a failure of the table (it follows the rules as they stand); reported.
        const binders = await host.$$eval(".who .pts", (els) => els.map((e) => +/binder (\d+)/.exec(e.textContent)[1]));
        if (rounds >= 3 && binders.every((b) => b === 0) && !stalled) {
          stalled = true; console.log(`contest ${c + 1}: both binders empty after round ${rounds}, rounds even; only conceding ends it`);
          await host.click('#bar [data-act="next"]'); await host.waitForFunction(() => !!document.querySelector('#bar [data-act="concede"]'), null, { timeout: 5000 }).catch(() => {});
          const p = (await myMove(host)) ? host : guest; await p.click('#bar [data-act="concede"]');
          await host.waitForTimeout(100); continue;
        }
        ok(!!(await guest.$('#bar [data-act="next"]')), "both phones show the round's end");
        await host.click('#bar [data-act="next"]');
        await guest.waitForFunction(() => !document.querySelector('#bar [data-act="next"]'));
        continue;
      }
      if (await host.$("#overlay:not([hidden]) [data-act='claim'], #overlay:not([hidden]) [data-act='seen']") ||
          await guest.$("#overlay:not([hidden]) [data-act='claim']")) break;
      const who = (await myMove(host)) ? 0 : (await myMove(guest)) ? 1 : -1;
      if (who < 0) { await host.waitForTimeout(50); continue; }
      const p = phones[who], q = phones[1 - who];
      // place every card that still fits, biggest first, then lock in
      for (let k = 0; k < 6; k++) {
        await p.click('#bar [data-act="screen"][data-to="binder"]');
        const fits = await p.$$eval('#panel [data-act="bcard"]:not(.dim)', (els) => els.map((e) => ({ no: +e.dataset.no, lv: +/level (\d)/.exec(e.getAttribute("aria-label"))[1] })));
        if (!fits.length) { await p.click('[data-act="screen"][data-to="table"]'); break; }
        fits.sort((a, b) => b.lv - a.lv);
        await p.click(`#panel [data-act="bcard"][data-no="${fits[0].no}"]`);
        if (!(await p.$("#side0 .slot.target"))) await p.click('#side0 [data-act="addw"]');
        await p.click("#side0 .slot.target");
        placed++;
      }
      const hidden = await downMine(p);
      const lockText = await p.textContent('#bar [data-act="lock"]');
      if (/Pass/.test(lockText)) passes++;
      await p.click('#bar [data-act="lock"]');
      moves++;
      await q.waitForTimeout(30);
      // the other phone: no face-down card of this player shows, by picture, label or name anywhere on the page
      ok((await leaks(q)) === 0, `move ${moves}: the other phone can't see face-down cards`);
      // ...nor by name on their side of the table, the message line, a pop-up or the log's lines about them. (Both
      // binders may hold the same card, so "You: ..." lines and the other phone's own binder are left out.)
      const text = await q.evaluate(() => ["side1", "status", "overlay"].map((id) => document.getElementById(id).innerHTML).join(" ") + (document.querySelector("#bar .say") || {}).textContent + [...document.querySelectorAll("#panel .log li")].map((l) => l.textContent).filter((t) => !/^You\b/.test(t)).join(" "));
      const still = await downMine(p); // after the second lock-in everything turns up, and names may show
      for (const no of hidden.filter((x) => still.includes(x))) ok(!text.includes(NAME[no]), `move ${moves}: ${NAME[no]} stays hidden from the other phone`);
      // both phones agree on the round and turn
      const [h, g] = [await header(host), await header(guest)];
      const same = (t) => t.replace(/rounds \d–\d/, "").replace(/(you|they) won/, "· won");
      ok(same(h) === same(g), `move ${moves}: both phones agree (${h} | ${g})`);
      const [ph, pg] = [await pts(host), await pts(guest)];
      ok(ph.length === 4 && pg.length === 4 && ph[0] === pg[2] && ph[2] === pg[0] && ph[1] === pg[3] && ph[3] === pg[1], `move ${moves}: points and rounds match on both phones`);
    }

    // the end: both phones say the contest is over; the winner takes a card; both see what was taken
    const [h, g] = [await header(host), await header(guest)];
    ok(/contest over/.test(h) && /contest over/.test(g), `contest ${c + 1}: both phones show the contest over`);
    const winner = (await host.$("#overlay [data-act='claim']")) ? host : (await guest.$("#overlay [data-act='claim']")) ? guest : null;
    if (winner) {
      const loser = winner === host ? guest : host;
      const no = await winner.getAttribute("#overlay [data-act='claim']", "data-no");
      await winner.click(`#overlay [data-act='claim'][data-no="${no}"]`);
      const seen = await loser.waitForFunction((nm) => document.getElementById("overlay").textContent.includes(nm), NAME[no], { timeout: 3000 }).then(() => true, () => false);
      ok(seen, `contest ${c + 1}: the losing phone sees ${NAME[no]} taken`);
    } else ok(!!(await host.$("#overlay [data-act='seen']")), `contest ${c + 1}: nothing played, nothing to take`);
    ok(rounds >= 1, `contest ${c + 1}: the round ends showed on both phones (${rounds})`);
    if (stalled) stalls++;
    ok(errors.length === 0, `contest ${c + 1}: no page errors${errors.length ? " (" + errors[0] + ")" : ""}`);
    console.log(`contest ${c + 1} (${stage} binders): ${rounds} rounds, ${moves} moves, ${placed} cards placed, ${passes} passes; ${h.trim()}`);
    await ctx.close();
  }
} finally {
  await browser.close();
  server.close();
}
if (stalls) console.log(`${stalls} of ${CONTESTS} contests ran out of cards with the rounds even; only a concession ended them`);
console.log(fails ? `${fails} of ${n} checks failed` : `${n}/${n} checks passed`);
process.exit(fails ? 1 : 0);
