// A stand-in for the free public message relays Branch E falls back on when two phones can't link directly
// (branch-e/js/relay.js, Dec 25). It speaks just enough MQTT 3.1.1 over a WebSocket for that file: connect, subscribe,
// publish (passed on to everyone subscribed to the same topic), ping, disconnect. Tests only: nothing is kept.
//
//   const relay = await startRelay();   // relay.url is ws://localhost:<port>/mqtt
//   relay.dropAll();                    // cut every connection at once, like a relay going down for a moment
//   relay.stats                         // { connects, published, delivered }
//   await relay.close();
import http from "node:http";
import crypto from "node:crypto";

const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";

export async function startRelay() {
  const clients = new Set();
  const stats = { connects: 0, published: 0, delivered: 0 };
  const server = http.createServer((req, res) => { res.writeHead(426); res.end(); });

  server.on("upgrade", (req, socket) => {
    const key = req.headers["sec-websocket-key"];
    if (!key) return socket.destroy();
    const accept = crypto.createHash("sha1").update(key + GUID).digest("base64");
    const proto = (req.headers["sec-websocket-protocol"] || "").split(",").map((s) => s.trim()).includes("mqtt") ? "Sec-WebSocket-Protocol: mqtt\r\n" : "";
    socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n${proto}\r\n`);
    socket.setNoDelay(true);
    const c = { socket, topics: new Set(), ws: Buffer.alloc(0), mq: Buffer.alloc(0) };
    clients.add(c);
    const gone = () => clients.delete(c);
    socket.on("close", gone); socket.on("error", gone);
    socket.on("data", (d) => { c.ws = Buffer.concat([c.ws, d]); frames(c); });
  });

  // WebSocket frames from a browser (always masked); binary data goes on to MQTT
  function frames(c) {
    for (;;) {
      const b = c.ws; if (b.length < 2) return;
      const op = b[0] & 15, masked = b[1] & 128; let len = b[1] & 127, at = 2;
      if (len === 126) { if (b.length < 4) return; len = b.readUInt16BE(2); at = 4; }
      else if (len === 127) { if (b.length < 10) return; len = Number(b.readBigUInt64BE(2)); at = 10; }
      const mask = masked ? b.subarray(at, at + 4) : null; if (masked) at += 4;
      if (b.length < at + len) return;
      const body = Buffer.from(b.subarray(at, at + len)); if (mask) for (let i = 0; i < body.length; i++) body[i] ^= mask[i & 3];
      c.ws = b.subarray(at + len);
      if (op === 8) { c.socket.end(); return; }
      if (op === 9) { send(c, body, 10); continue; }
      if (op === 0 || op === 1 || op === 2) { c.mq = Buffer.concat([c.mq, body]); mqtt(c); }
    }
  }
  function send(c, data, op = 2) {
    const n = data.length, head = n < 126 ? Buffer.from([128 | op, n]) : n < 65536 ? Buffer.from([128 | op, 126, n >> 8, n & 255]) : (() => { const h = Buffer.alloc(10); h[0] = 128 | op; h[1] = 127; h.writeBigUInt64BE(BigInt(n), 2); return h; })();
    if (!c.socket.destroyed) c.socket.write(Buffer.concat([head, data]));
  }

  // MQTT packets: just what relay.js sends
  function mqtt(c) {
    for (;;) {
      const b = c.mq; if (b.length < 2) return;
      let n = 0, m = 1, i = 1;
      for (;;) { if (i >= b.length) return; const d = b[i++]; n += (d & 127) * m; m *= 128; if (!(d & 128)) break; if (i > 4) return c.socket.destroy(); }
      if (b.length < i + n) return;
      const whole = Buffer.from(b.subarray(0, i + n)), body = whole.subarray(i), type = b[0] >> 4;
      c.mq = b.subarray(i + n);
      if (type === 1) { stats.connects++; send(c, Buffer.from([0x20, 2, 0, 0])); }
      else if (type === 8) {
        const id = body.readUInt16BE(0); let at = 2; const codes = [];
        while (at < body.length) { const tl = body.readUInt16BE(at); c.topics.add(body.subarray(at + 2, at + 2 + tl).toString()); at += 2 + tl + 1; codes.push(0); }
        send(c, Buffer.from([0x90, 2 + codes.length, id >> 8, id & 255, ...codes]));
      } else if (type === 3) {
        const tl = body.readUInt16BE(0), topic = body.subarray(2, 2 + tl).toString(); stats.published++;
        for (const o of clients) if (o.topics.has(topic)) { send(o, whole); stats.delivered++; }
      } else if (type === 12) send(c, Buffer.from([0xd0, 0]));
      else if (type === 14) c.socket.end();
    }
  }

  await new Promise((r) => server.listen(0, r));
  return {
    url: `ws://localhost:${server.address().port}/mqtt`,
    stats,
    dropAll: () => { for (const c of [...clients]) c.socket.destroy(); clients.clear(); },
    close: () => new Promise((r) => { for (const c of clients) c.socket.destroy(); server.close(() => r()); }),
  };
}
