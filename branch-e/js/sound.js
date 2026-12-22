// Small sounds made on the spot, no files: a card set down, a flip, stone, fire, water, a chime for a balanced world,
// and rain on the start screen. Off until the first tap, as browsers require.
let ac = null, on = true, rainOn = true, rainNode = null, wantRain = false;
const ctx = () => { if (!ac) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return null; ac = new A(); } if (ac.state === "suspended") ac.resume().catch(() => {}); return ac; };
export const setSound = (v) => { on = v; }; export const setRain = (v) => { rainOn = v; rain(wantRain); };
function noise(dur, { f = 1000, q = 0.8, g = 0.2, type = "bandpass", to = null, at = 0 } = {}) {
  const c = ctx(); if (!c) return; const n = Math.floor(c.sampleRate * dur), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2;
  const s = c.createBufferSource(), fl = c.createBiquadFilter(), v = c.createGain(), t = c.currentTime + at; s.buffer = b; fl.type = type; fl.frequency.setValueAtTime(f, t); if (to) fl.frequency.exponentialRampToValueAtTime(to, t + dur); fl.Q.value = q; v.gain.value = g; s.connect(fl).connect(v).connect(c.destination); s.start(t);
}
function tone(freq, dur, g = 0.06, at = 0, type = "sine") {
  const c = ctx(); if (!c) return; const o = c.createOscillator(), v = c.createGain(), t = c.currentTime + at; o.type = type; o.frequency.value = freq; v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + 0.01); v.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(v).connect(c.destination); o.start(t); o.stop(t + dur + 0.05);
}
const S = {
  place: () => { noise(0.09, { f: 420, q: 0.6, g: 0.5 }); noise(0.05, { f: 1800, g: 0.12 }); }, flip: () => { noise(0.07, { f: 2400, g: 0.16 }); noise(0.08, { f: 700, g: 0.25, at: 0.09 }); },
  destroy: () => { noise(0.7, { f: 900, to: 180, q: 0.5, g: 0.5 }); noise(0.4, { f: 3200, to: 900, g: 0.12 }); }, wash: () => noise(0.8, { f: 380, to: 1500, q: 0.7, g: 0.35 }), bury: () => { noise(0.28, { f: 130, q: 0.7, g: 1.1, type: "lowpass" }); noise(0.3, { f: 500, g: 0.15, at: 0.05 }); },
  move: () => noise(0.45, { f: 900, to: 2600, q: 1.6, g: 0.16 }), say: () => { tone(330, 0.25, 0.04); tone(415, 0.3, 0.035, 0.07); }, pass: () => noise(0.05, { f: 300, g: 0.3 }), chime: () => [523, 659, 784].forEach((f, i) => tone(f, 1.1, 0.045, i * 0.09)),
  win: () => [392, 523, 659, 784].forEach((f, i) => tone(f, 1.4, 0.05, i * 0.13)), lose: () => [392, 349, 294].forEach((f, i) => tone(f, 1.2, 0.045, i * 0.18)), page: () => noise(0.16, { f: 1500, to: 3200, q: 0.5, g: 0.14 }), tap: () => noise(0.03, { f: 1200, g: 0.1 }),
};
export const play = (k) => { if (on && S[k] && ac) try { S[k](); } catch { /* silence is fine */ } };
export function rain(v) {
  wantRain = v; const want = v && rainOn; if (!want) { if (rainNode) { try { rainNode.stop(); } catch { /* already stopped */ } rainNode = null; } return; }
  if (rainNode || !ac) return; const c = ctx(), n = c.sampleRate * 3, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { l = l * 0.96 + (Math.random() * 2 - 1) * 0.04; d[i] = l * 3 + (Math.random() < 0.0012 ? (Math.random() - 0.5) * 0.9 : 0); }
  const s = c.createBufferSource(), g = c.createGain(), f = c.createBiquadFilter(); s.buffer = b; s.loop = true; f.type = "highpass"; f.frequency.value = 350; g.gain.value = 0.16; s.connect(f).connect(g).connect(c.destination); s.start(); rainNode = s;
}
addEventListener("pointerdown", () => { ctx(); if (wantRain) rain(true); }, { passive: true });
