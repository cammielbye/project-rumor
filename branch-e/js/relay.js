// The second way for two phones to reach each other (Dec 25: Cam's dad reached the table, then it errored and the game
// never started). A direct link can fail when the two are on different networks. This one passes every message through
// free public message relays (MQTT over a secure WebSocket), which works anywhere a web page does. It talks to all of
// them at once, so any one being up is enough. Nothing personal is sent: only card numbers and moves.
export const RELAYS = ["wss://broker.emqx.io:8084/mqtt", "wss://broker.hivemq.com:8884/mqtt", "wss://test.mosquitto.org:8081/mqtt"];
const enc = new TextEncoder(), dec = new TextDecoder(), rid = () => Math.random().toString(36).slice(2, 10);

// ---- just enough MQTT 3.1.1: connect, subscribe to one topic, publish, stay alive ----
const str = (s) => { const b = enc.encode(s); return [b.length >> 8, b.length & 255, ...b]; };
const packet = (head, body) => { const len = []; let n = body.length; do { let d = n % 128; n = Math.floor(n / 128); if (n) d |= 128; len.push(d); } while (n); const p = new Uint8Array(1 + len.length + body.length); p[0] = head; p.set(len, 1); p.set(body, 1 + len.length); return p; };
function line(url, topicIn, topicOut, onText, onUp) {
  let ws = null, up = false, dead = false, buf = new Uint8Array(0), ping = null, again = null, wait = 1500, heard = 0;
  const down = () => { up = false; clearInterval(ping); onUp(); if (dead) return; clearTimeout(again); again = setTimeout(open, wait); wait = Math.min(wait * 1.6, 15000); };
  function open() {
    if (dead) return; buf = new Uint8Array(0); let w; try { w = new WebSocket(url, "mqtt"); } catch { return down(); } ws = w; w.binaryType = "arraybuffer";
    w.onopen = () => w.send(packet(0x10, [...str("MQTT"), 4, 2, 0, 40, ...str("rumor" + rid() + rid())]));
    w.onclose = () => { if (ws === w) down(); }; w.onerror = () => {};
    w.onmessage = (e) => { if (ws !== w) return; heard = Date.now(); const a = new Uint8Array(e.data), j = new Uint8Array(buf.length + a.length); j.set(buf); j.set(a, buf.length); buf = j; read(); };
  }
  function read() {
    for (;;) {
      if (buf.length < 2) return; let n = 0, m = 1, i = 1; for (;;) { if (i >= buf.length) return; const d = buf[i++]; n += (d & 127) * m; m *= 128; if (!(d & 128)) break; if (i > 4) return ws.close(); }
      if (buf.length < i + n) return; const type = buf[0] >> 4, body = buf.slice(i, i + n); buf = buf.slice(i + n);
      if (type === 2) { if (body[1] !== 0) return ws.close(); ws.send(packet(0x82, [0, 1, ...str(topicIn), 0])); ping = setInterval(() => { if (Date.now() - heard > 50000) return ws.close(); try { ws.send(new Uint8Array([0xc0, 0])); } catch { /* it's closing */ } }, 20000); }
      else if (type === 9) { up = true; wait = 1500; onUp(); }
      else if (type === 3) { const t = (body[0] << 8) | body[1]; try { onText(dec.decode(body.subarray(2 + t))); } catch { /* not ours */ } }
    }
  }
  open();
  return { get up() { return up; }, send: (text) => { if (up && ws.readyState === 1) ws.send(packet(0x30, new Uint8Array([...str(topicOut), ...enc.encode(text)]))); }, wake: () => { if (!up && !dead) { clearTimeout(again); const w = ws; ws = null; try { w && w.close(); } catch { /* fine */ } open(); } }, close: () => { dead = true; clearInterval(ping); clearTimeout(again); try { ws && ws.close(); } catch { /* fine */ } } };
}

// ---- a dependable link on top: every message numbered, repeated until the other side says it has it ----
export function createRelay({ mode, room, who, urls = RELAYS, onMessage, onLinked, onLost, onBusy, onStall = () => {}, mayJoin = () => true }) {
  const me = rid(), base = "rumor-e/v1/" + room + "/", other = mode === "host" ? "guest" : "host";
  let peer = null, peerWho = null, heard = 0, outN = 0, inN = 0, box = [], shut = false, beat = 0, lastUp = Date.now(), stalled = false;
  let lines = null; lines = urls.map((u) => line(u, base + mode, base + other, take, () => { if (!peer) hello(); }));
  const put = (m) => { const t = JSON.stringify({ s: me, ...m }); for (const l of lines) l.send(t); };
  // The guest asks for a seat. A host with nobody at the table says it's open, so a guest whose host reloaded asks again at once.
  const hello = () => { if (lines) put({ k: mode === "guest" ? "hi" : "new", who }); };
  const meet = (id, w) => { peer = id; peerWho = w; heard = Date.now(); outN = inN = 0; box = []; onLinked(w); };
  // Only the same host, or any host once ours has gone quiet: another page can't take a guest out of a live match.
  const fresh = (w) => !peer || w === peerWho || Date.now() - heard > 9000;
  function take(text) {
    let m; try { m = JSON.parse(text); } catch { return; } if (shut || !m || typeof m !== "object" || typeof m.s !== "string") return;
    if (m.k === "hi" && mode === "host") {
      if (!mayJoin(m.who)) return put({ k: "busy", to: m.s });
      put({ k: "yo", to: m.s, who }); if (m.s !== peer) meet(m.s, m.who); else heard = Date.now(); return;
    }
    if (m.k === "new" && mode === "guest") { if (m.s !== peer && fresh(m.who)) hello(); return; }
    if (m.to !== me) return;
    if (m.k === "busy") return onBusy();
    if (m.k === "yo" && mode === "guest") { if (m.s !== peer && fresh(m.who)) meet(m.s, m.who); return; }
    if (m.s !== peer) return; heard = Date.now();
    if (typeof m.a === "number") box = box.filter((q) => q.n > m.a);
    if (m.k === "d") { if (m.n === inN + 1) { inN = m.n; put({ k: "a", to: peer, a: inN }); onMessage(m.d); } else if (m.n <= inN) put({ k: "a", to: peer, a: inN }); }
    if (m.k === "bye") lose();
  }
  const lose = () => { if (!peer) return; peer = null; box = []; onLost(); };
  const tick = setInterval(() => {
    if (lines.some((l) => l.up)) { lastUp = Date.now(); stalled = false; }
    if (!peer) { hello(); return; }
    if (!stalled && Date.now() - lastUp > 2500) { stalled = true; onStall(); }
    if (Date.now() - heard > 20000) return lose();
    if (box.length) for (const q of box.slice(0, 4)) { if (Date.now() - q.t > 1400) { q.t = Date.now(); put({ k: "d", to: peer, a: inN, n: q.n, d: q.d }); } }
    else if (++beat % 3 === 0) put({ k: "a", to: peer, a: inN });
  }, 1500);
  return {
    isOpen: () => !!peer, up: () => lines.some((l) => l.up),
    send: (d) => { if (!peer) return; const q = { n: ++outN, d, t: Date.now() }; box.push(q); put({ k: "d", to: peer, a: inN, n: q.n, d }); },
    wake: () => { for (const l of lines) l.wake(); if (!peer) hello(); },
    close: () => { if (peer) put({ k: "bye", to: peer }); shut = true; clearInterval(tick); setTimeout(() => lines.forEach((l) => l.close()), 150); },
  };
}
