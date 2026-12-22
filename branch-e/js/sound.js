// Small, soft sounds made on the spot, no files. Off until the first tap, as browsers require.
// Dec 22, Cam: "Playing a card is a sharp and awful noise. The rain is also way too abrasive and loud, it should be soft
// and subtle background noise." So: every sound fades in as well as out (a hard start is what reads as a click), nothing
// bright gets through (one gentle low-pass over everything), and the rain is smooth, low and slow to arrive.
let ac = null, bus = null, on = true, rainOn = true, rainNode = null, wantRain = false;
// Where everything meets: soften the top, then out.
export function makeBus(c, level = 0.7) { const f = c.createBiquadFilter(), v = c.createGain(); f.type = "lowpass"; f.frequency.value = 2600; f.Q.value = 0.4; v.gain.value = level; f.connect(v).connect(c.destination); return f; }
const ctx = () => { if (!ac) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return null; ac = new A(); bus = makeBus(ac); } if (ac.state === "suspended") ac.resume().catch(() => {}); return ac; };
export const setSound = (v) => { on = v; }; export const setRain = (v) => { rainOn = v; rain(wantRain); };
// A breath of noise: rises over `up` seconds, then falls away.
function hush(c, out, dur, { f = 600, to = null, q = 0.5, g = 0.1, up = 0.02, at = 0, type = "lowpass" } = {}) {
  const n = Math.floor(c.sampleRate * dur), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0), a = Math.max(1, up * c.sampleRate); let l = 0;
  for (let i = 0; i < n; i++) { l = l * 0.6 + (Math.random() * 2 - 1) * 0.4; const rise = i < a ? 0.5 - 0.5 * Math.cos(Math.PI * i / a) : 1, fall = i < a ? 1 : (0.5 + 0.5 * Math.cos(Math.PI * (i - a) / (n - a))) ** 2; d[i] = l * rise * fall; }
  const s = c.createBufferSource(), fl = c.createBiquadFilter(), v = c.createGain(), t = c.currentTime + at; s.buffer = b; fl.type = type; fl.frequency.setValueAtTime(f, t); if (to) fl.frequency.exponentialRampToValueAtTime(to, t + dur); fl.Q.value = q; v.gain.value = g; s.connect(fl).connect(v).connect(out); s.start(t);
}
// A soft low note: a card's weight on wood, or a quiet bell.
function tone(c, out, freq, dur, { g = 0.05, to = null, up = 0.02, at = 0 } = {}) {
  const o = c.createOscillator(), v = c.createGain(), t = c.currentTime + at; o.type = "sine"; o.frequency.setValueAtTime(freq, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
  v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + up); v.gain.setTargetAtTime(0, t + up, dur / 4); o.connect(v).connect(out); o.start(t); o.stop(t + dur * 1.6);
}
export const SOUNDS = {
  place: (c, o) => { hush(c, o, 0.14, { f: 900, g: 0.3, up: 0.03 }); tone(c, o, 118, 0.16, { to: 82, g: 0.13, up: 0.016, at: 0.035 }); },
  flip: (c, o) => { hush(c, o, 0.17, { f: 700, to: 1300, g: 0.13, up: 0.06 }); tone(c, o, 105, 0.12, { to: 84, g: 0.06, up: 0.016, at: 0.12 }); },
  destroy: (c, o) => { hush(c, o, 0.9, { f: 800, to: 170, g: 0.24, up: 0.09 }); tone(c, o, 78, 0.6, { to: 46, g: 0.1, up: 0.05 }); },
  wash: (c, o) => hush(c, o, 1.1, { f: 320, to: 1100, g: 0.2, up: 0.4 }),
  bury: (c, o) => { hush(c, o, 0.5, { f: 300, to: 150, g: 0.4, up: 0.05 }); tone(c, o, 72, 0.35, { to: 50, g: 0.13, up: 0.025, at: 0.04 }); },
  move: (c, o) => hush(c, o, 0.6, { f: 500, to: 1300, g: 0.12, up: 0.24 }),
  say: (c, o) => { tone(c, o, 220, 0.5, { g: 0.045, up: 0.04 }); tone(c, o, 277, 0.6, { g: 0.035, up: 0.05, at: 0.09 }); },
  pass: (c, o) => tone(c, o, 110, 0.14, { to: 92, g: 0.07, up: 0.018 }),
  chime: (c, o) => [262, 330, 392].forEach((f, i) => tone(c, o, f, 1.3, { g: 0.036, up: 0.05, at: i * 0.12 })),
  win: (c, o) => [196, 262, 330, 392].forEach((f, i) => tone(c, o, f, 1.6, { g: 0.04, up: 0.06, at: i * 0.17 })),
  lose: (c, o) => [196, 175, 147].forEach((f, i) => tone(c, o, f, 1.5, { g: 0.045, up: 0.06, at: i * 0.22 })),
  page: (c, o) => hush(c, o, 0.24, { f: 600, to: 1200, g: 0.09, up: 0.1 }),
  tap: (c, o) => tone(c, o, 150, 0.07, { to: 120, g: 0.035, up: 0.012 }),
};
export const play = (k) => { if (on && SOUNDS[k] && ac) try { SOUNDS[k](ac, bus); } catch { /* silence is fine */ } };

// Rain heard through a window: smooth noise with no drops picked out, low, a little different in each ear, its ends
// blended so the loop can't be heard, rising and settling slowly.
export const RAIN = 0.035;
export function rainSource(c, out) {
  const sec = 14, n = c.sampleRate * sec, fade = c.sampleRate * 2, b = c.createBuffer(2, n, c.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const x = new Float32Array(n + fade), d = b.getChannelData(ch); let p = 0, q = 0, r = 0; for (let i = 0; i < x.length; i++) { const w = Math.random() * 2 - 1; p = 0.997 * p + 0.03 * w; q = 0.96 * q + 0.08 * w; r = 0.75 * r + 0.1 * w; x[i] = p + q + r; } for (let i = 0; i < n; i++) { const k = i / fade; d[i] = i < fade ? x[i] * Math.sqrt(k) + x[n + i] * Math.sqrt(1 - k) : x[i]; } }
  const s = c.createBufferSource(), hp = c.createBiquadFilter(), lp = c.createBiquadFilter(), sw = c.createGain(), v = c.createGain(), lfo = c.createOscillator(), depth = c.createGain();
  s.buffer = b; s.loop = true; hp.type = "highpass"; hp.frequency.value = 140; hp.Q.value = 0.4; lp.type = "lowpass"; lp.frequency.value = 1100; lp.Q.value = 0.3; lfo.frequency.value = 0.07; depth.gain.value = 0.15; lfo.connect(depth).connect(sw.gain); v.gain.value = 0;
  s.connect(hp).connect(lp).connect(sw).connect(v).connect(out); s.start(); lfo.start(); return { v, stop: (t) => { s.stop(t); lfo.stop(t); } };
}
export function rain(v) {
  wantRain = v; const want = v && rainOn;
  if (!want) { if (rainNode) { const r = rainNode, t = ac.currentTime; rainNode = null; r.v.gain.cancelScheduledValues(t); r.v.gain.setTargetAtTime(0, t, 0.4); r.stop(t + 2.5); } return; }
  if (rainNode || !ac) return; rainNode = rainSource(ac, bus); rainNode.v.gain.setTargetAtTime(RAIN, ac.currentTime, 1.4);
}
addEventListener("pointerdown", () => { ctx(); if (wantRain) rain(true); }, { passive: true });
