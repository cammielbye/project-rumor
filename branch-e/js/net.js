// The connection between the two players' browsers (from the Branch B table's, Dec 16).
//
// PeerJS links the two browsers directly (WebRTC). PeerJS's free public
// broker only introduces them; game data then flows browser to browser.
// The host's browser keeps the shared table and sends it to the guest after
// every change; the guest sends its actions to the host.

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

export function createNet({ mode, room, peerOptions, onMessage, onStatus, local = false }) {
  if (local) return createLocalNet({ mode, room, onMessage, onStatus });
  const Peer = window.Peer;
  if (!Peer) {
    onStatus({ kind: "error", message: "The connection library didn't load." });
    return { send() {}, isOpen: () => false, close() {} };
  }

  let peer = null;
  let conn = null;
  let retryTimer = null;
  const isOpen = () => !!(conn && conn.open);

  const send = (msg) => {
    if (isOpen()) conn.send(msg);
  };

  const wire = (c) => {
    c.on("open", () => {
      onStatus({ kind: "linked" });
      onMessage({ type: "_linked" });
    });
    c.on("data", (d) => onMessage(d));
    c.on("close", () => {
      if (conn === c) conn = null;
      onStatus({ kind: "unlinked" });
      if (mode === "guest") scheduleGuestConnect(3000);
    });
    c.on("error", () => {});
  };

  // ---- host ---------------------------------------------------------------
  function startHost() {
    peer = new Peer(ID_PREFIX + room, peerOptions);
    peer.on("open", () => onStatus({ kind: "waiting" }));
    peer.on("connection", (c) => {
      if (isOpen()) {
        c.on("open", () => {
          c.send({ type: "busy" });
          setTimeout(() => c.close(), 500);
        });
        return;
      }
      conn = c;
      wire(c);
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
      }
    });
  }

  // ---- guest --------------------------------------------------------------
  function guestConnect() {
    if (!peer || peer.destroyed || peer.disconnected) return;
    if (isOpen()) return;
    onStatus({ kind: "connecting" });
    const c = peer.connect(ID_PREFIX + room, { reliable: true });
    conn = c;
    wire(c);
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
      }
    });
  }

  if (mode === "host") startHost();
  else startGuest();

  // Leaving a table frees its code, so it can be reopened at once and an old guest can't send moves into a new game.
  const close = () => { clearTimeout(retryTimer); try { conn && conn.close(); } catch { /* fine */ } try { peer && peer.destroy(); } catch { /* fine */ } conn = null; };
  return { send, isOpen, close };
}
