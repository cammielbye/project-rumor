// The connection between the two players' browsers (from the Branch B table's, Dec 16).
//
// PeerJS links the two browsers directly (WebRTC). PeerJS's free public
// broker only introduces them; game data then flows browser to browser.
// If a direct link can't be made, relay.js carries the same messages another way; both are tried at once.
// The host's browser keeps the shared table and sends it to the guest after
// every change; the guest sends its actions to the host.

import { createRelay, RELAYS } from "./relay.js";
const ID_PREFIX = "rumore-"; // Branch E tables, apart from the other tables' rooms

export function peerOptionsFromUrl(params) {
  const opts = { debug: Number(params.get("peerdebug") || 0) };
  if (params.get("peerhost")) {
    opts.host = params.get("peerhost");
    opts.port = Number(params.get("peerport") || 9000);
    opts.path = params.get("peerpath") || "/";
    opts.secure = params.get("peersecure") === "1";
    opts.key = "peerjs";
  }
  return opts;
}

// For testing in one browser without the internet: ?net=local links two tabs of the same browser through a
// BroadcastChannel, with the same messages and statuses as PeerJS.
function createLocalNet({ mode, room, onMessage, onStatus }) {
  const ch = new BroadcastChannel("rumore-" + room);
  let open = false;
  const linked = () => { if (!open) { open = true; onStatus({ kind: "linked" }); onMessage({ type: "_linked" }); } };
  ch.onmessage = (e) => {
    const m = e.data;
    if (m.k === "hello" && mode === "host") { ch.postMessage({ k: "welcome" }); linked(); }
    else if (m.k === "welcome" && mode === "guest") linked();
    else if (m.k === "msg" && m.from !== mode) onMessage(m.d);
  };
  if (mode === "host") onStatus({ kind: "waiting" });
  else { onStatus({ kind: "connecting" }); ch.postMessage({ k: "hello" }); }
  return { send: (d) => ch.postMessage({ k: "msg", from: mode, d }), isOpen: () => open, close: () => { open = false; ch.close(); } };
}

// Both ways at once: a direct link (createDirect) and the relays. Whichever links first is used, and if it drops the other
// takes over. The game only hears "linked" and "unlinked" once.
export function createNet({ mode, room, peerOptions, onMessage, onStatus, local = false, relays = null }) {
  if (local) return createLocalNet({ mode, room, onMessage, onStatus });
  // Who this browser tab is, so a phone that dropped off can take its own seat back while the host still thinks it's there.
  let who = null; try { who = sessionStorage.getItem("rumor-e:who"); if (!who) sessionStorage.setItem("rumor-e:who", who = Math.random().toString(36).slice(2)); } catch { who = Math.random().toString(36).slice(2); }
  let using = null, linked = false, closed = false, seat = null, busyAt = 0, q = 0, last = { s: null, q: 0 }, trouble = ""; const me = Math.random().toString(36).slice(2), t0 = Date.now();
  const mayJoin = (w) => !linked || w === seat; // the host's: a seat is taken until its player has gone
  const got = (k, m) => { if (closed || !m || typeof m !== "object") return; if (mode === "host" && links[k].isOpen()) using = k; /* answer the guest the way they're talking */ if (m.type === "state") { if (m._s === last.s && m._q <= last.q) return; last = { s: m._s, q: m._q }; } onMessage(m); };
  // Told the table is full. Ask again for half a minute, in case it's this player's own old seat, then stop.
  const full = () => { if (linked || closed) return; if (!busyAt) { busyAt = Date.now(); onMessage({ type: "busy" }); } else if (Date.now() - busyAt > 30000) api.close(); };
  const up = (k, w) => { if (closed) return; busyAt = 0; if (mode === "host" && w) seat = w; if (using && links[using].isOpen() && using !== k) return; using = k; const again = linked; linked = true; onStatus({ kind: "linked", via: k, again }); };
  const down = (k) => { if (closed || (using && using !== k)) return; const o = k === "direct" ? "relay" : "direct"; if (links[o] && links[o].isOpen()) { using = null; return up(o); } using = null; if (linked) { linked = false; onStatus({ kind: "unlinked" }); } };
  const links = {};
  links.direct = createDirect({ mode, room, peerOptions, who, mayJoin, onMessage: (m) => (m.type === "busy" ? full() : got("direct", m)), onStatus: (st) => {
    if (st.kind === "linked") return up("direct", st.who); if (st.kind === "unlinked") return down("direct"); if (linked || closed || busyAt) return;
    if (st.kind === "error" || st.kind === "blocked") { trouble = st.message || "no direct link"; return; } // the relays may still manage it
    onStatus(st);
  } });
  links.relay = createRelay({ mode, room, who, urls: relays || RELAYS, mayJoin, onMessage: (m) => got("relay", m), onLinked: (w) => up("relay", w), onLost: () => down("relay"), onBusy: full,
    onStall: () => { if (using === "relay" && links.direct.isOpen()) { using = null; up("direct"); } } });
  const watch = setInterval(() => { if (closed || linked || busyAt) return; const secs = (Date.now() - t0) / 1000; if (mode === "host") { if (links.relay.up() || links.direct.ready()) onStatus({ kind: "waiting" }); else if (secs > 12) onStatus({ kind: "error", message: trouble || "offline" }); } else if (secs > 20) onStatus(links.relay.up() || links.direct.ready() ? { kind: "host-missing" } : { kind: "error", message: trouble || "offline" }); }, 3000);
  // Phones cut connections when you switch apps or lock the screen. Coming back, reconnect at once.
  const wake = () => { if (document.visibilityState !== "visible") return; links.direct.wake(); links.relay.wake(); };
  document.addEventListener("visibilitychange", wake); addEventListener("online", wake);
  const api = {
    isOpen: () => linked,
    send: (m) => { const x = m.type === "state" ? { ...m, _s: me, _q: ++q } : m; if (using && links[using].isOpen()) links[using].send(x); },
    // Leaving a table frees its code, so it can be reopened at once and an old guest can't send moves into a new game.
    close: () => { closed = true; clearInterval(watch); document.removeEventListener("visibilitychange", wake); removeEventListener("online", wake); links.direct.close(); links.relay.close(); },
    get via() { return using; },
  };
  return api;
}

function createDirect({ mode, room, peerOptions, who, mayJoin, onMessage, onStatus }) {
  const Peer = window.Peer;
  if (!Peer) {
    onStatus({ kind: "error", message: "The connection library didn't load." });
    return { send() {}, isOpen: () => false, ready: () => false, wake() {}, close() {} };
  }

  let peer = null;
  let conn = null;
  let retryTimer = null, slowTimer = null, tries = 0;
  let closed = false;
  // Some errors make PeerJS throw the whole connection away. It used to stay that way; now it starts over.
  const revive = () => { if (closed) return; clearTimeout(retryTimer); retryTimer = setTimeout(() => { if (closed || (peer && !peer.destroyed)) return; if (mode === "host") startHost(); else startGuest(); }, 3000); };
  const isOpen = () => !!(conn && conn.open && conn.ok);

  const send = (msg) => {
    if (isOpen()) conn.send(msg);
  };

  const wire = (c) => {
    // The host says whether there's a seat; until then a guest isn't linked.
    let ok = false; const yes = () => { if (ok || conn !== c) return; ok = c.ok = true; clearTimeout(slowTimer); onStatus({ kind: "linked", who: c.metadata && c.metadata.who }); };
    c.on("open", () => { if (mode === "host") { c.send({ type: "_ok" }); yes(); } });
    c.on("data", (d) => { if (mode === "guest" && !ok) { if (d && d.type === "busy") { onMessage(d); return; } yes(); } if (!d || d.type !== "_ok") onMessage(d); });
    c.on("close", () => {
      if (conn !== c) return; // an old link that has already been replaced
      conn = null;
      if (ok) onStatus({ kind: "unlinked" });
      if (mode === "guest") scheduleGuestConnect(3000);
    });
    c.on("error", () => {});
  };

  // ---- host ---------------------------------------------------------------
  function startHost() {
    peer = new Peer(ID_PREFIX + room, peerOptions);
    peer.on("open", () => onStatus({ kind: "waiting" }));
    peer.on("connection", (c) => {
      if (!mayJoin(c.metadata && c.metadata.who)) {
        c.on("open", () => {
          c.send({ type: "busy" });
          setTimeout(() => c.close(), 500);
        });
        return;
      }
      const old = conn; conn = c;
      wire(c);
      if (old) try { old.close(); } catch { /* it was gone already */ }
    });
    peer.on("disconnected", () => {
      onStatus({ kind: "broker-lost" });
      setTimeout(() => peer && !peer.destroyed && peer.reconnect(), 2000);
    });
    peer.on("error", (err) => {
      if (err.type === "unavailable-id") {
        // The room code is still held by a previous visit; try again shortly.
        onStatus({ kind: "busy-id" });
        peer.destroy();
        clearTimeout(retryTimer);
        retryTimer = setTimeout(startHost, 4000);
      } else if (err.type !== "peer-unavailable") {
        onStatus({ kind: "error", message: err.type || String(err) });
        if (peer.destroyed) revive();
      }
    });
  }

  // ---- guest --------------------------------------------------------------
  function guestConnect() {
    if (!peer || peer.destroyed || peer.disconnected) return;
    if (isOpen()) return;
    onStatus({ kind: "connecting" });
    const c = peer.connect(ID_PREFIX + room, { reliable: true, metadata: { who } });
    conn = c;
    wire(c);
    // The two phones can find each other and still not manage to link. Say so, and keep trying.
    clearTimeout(slowTimer);
    slowTimer = setTimeout(() => { if (conn !== c || c.ok) return; conn = null; try { c.close(); } catch { /* fine */ } if (++tries >= 2) onStatus({ kind: "blocked" }); scheduleGuestConnect(tries >= 2 ? 2500 : 300); }, 12000);
  }

  function scheduleGuestConnect(ms) {
    clearTimeout(retryTimer);
    retryTimer = setTimeout(guestConnect, ms);
  }

  function startGuest() {
    peer = new Peer(undefined, peerOptions);
    peer.on("open", () => guestConnect());
    peer.on("disconnected", () => {
      setTimeout(() => peer && !peer.destroyed && peer.reconnect(), 2000);
    });
    peer.on("error", (err) => {
      if (err.type === "peer-unavailable") {
        onStatus({ kind: "host-missing" });
        conn = null;
        scheduleGuestConnect(4000);
      } else {
        onStatus({ kind: "error", message: err.type || String(err) });
        if (peer.destroyed) revive();
      }
    });
  }

  if (mode === "host") startHost();
  else startGuest();

  const wake = () => {
    if (!peer) return; if (peer.destroyed) return revive();
    if (peer.disconnected && !peer.destroyed) try { peer.reconnect(); } catch { /* the retry timer has it */ }
    if (mode === "guest" && !isOpen()) scheduleGuestConnect(600);
  };

  const close = () => { closed = true; clearTimeout(retryTimer); clearTimeout(slowTimer); try { conn && conn.close(); } catch { /* fine */ } try { peer && peer.destroy(); } catch { /* fine */ } conn = null; };
  return { send, isOpen, close, wake, ready: () => !!(peer && peer.open) };
}
