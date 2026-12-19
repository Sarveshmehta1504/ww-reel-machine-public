#!/usr/bin/env node
// Deterministic PS1-era music bed + SFX synthesiser (no samples, no randomness outside a seeded RNG).
//   node tools/synth.mjs music <out.wav> --dur 90 --preset dusk|lab|drive|glitch|wonder --seed 3
//   node tools/synth.mjs sfx <outdir>          -> whoosh, blip, thump, static, click, riser, boot
// The look is SC-55 / PS1 SPU: detuned saw pads through a lowpass, FM bells, sine sub, big reverb.
import fs from 'node:fs';
import path from 'node:path';

const SR = 48000;

function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const mtof = (m) => 440 * Math.pow(2, (m - 69) / 12);

export function writeWav(file, L, R = L) {
  const n = L.length, buf = Buffer.alloc(44 + n * 4);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 4, 4); buf.write('WAVE', 8); buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34);
  buf.write('data', 36); buf.writeUInt32LE(n * 4, 40);
  for (let i = 0; i < n; i++) { buf.writeInt16LE(Math.max(-1, Math.min(1, L[i])) * 32767 | 0, 44 + i * 4); buf.writeInt16LE(Math.max(-1, Math.min(1, R[i])) * 32767 | 0, 46 + i * 4); }
  fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, buf);
}

// ---------- reverb (Freeverb-lite, stereo) ----------
function reverb(inL, inR, { room = 0.86, damp = 0.35, wet = 0.45, dry = 0.8, pre = 0.02 } = {}) {
  const combs = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617].map((d) => Math.round(d * SR / 44100));
  const aps = [556, 441, 341, 225].map((d) => Math.round(d * SR / 44100));
  const n = inL.length, outL = new Float32Array(n), outR = new Float32Array(n), pd = Math.round(pre * SR);
  for (const [inp, out, spread] of [[inL, outL, 0], [inR, outR, 23]]) {
    const cb = combs.map((d) => ({ b: new Float32Array(d + spread), i: 0, f: 0 }));
    const ab = aps.map((d) => ({ b: new Float32Array(d + spread), i: 0 }));
    for (let s = 0; s < n; s++) {
      const x = (s >= pd ? (inL[s - pd] + inR[s - pd]) * 0.5 : 0) * 0.015;
      let acc = 0;
      for (const c of cb) { const y = c.b[c.i]; c.f = y * (1 - damp) + c.f * damp; c.b[c.i] = x + c.f * room; c.i = (c.i + 1) % c.b.length; acc += y; }
      for (const a of ab) { const y = a.b[a.i]; const v = -acc + y; a.b[a.i] = acc + y * 0.5; a.i = (a.i + 1) % a.b.length; acc = v; }
      out[s] = inp[s] * dry + acc * wet;
    }
  }
  return [outL, outR];
}

function lp1(x, cutoffFn) { let y = 0; const o = new Float32Array(x.length); for (let i = 0; i < x.length; i++) { const a = 1 - Math.exp(-2 * Math.PI * cutoffFn(i) / SR); y += a * (x[i] - y); o[i] = y; } return o; }

// ---------- music ----------
const PRESETS = {
  // chords as MIDI note arrays; bar length in seconds
  dusk: { chords: [[45, 52, 57, 60, 64], [41, 48, 53, 57, 64], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]], bar: 6, cutoff: [500, 1400], bell: 0.16, bellOct: 24, bass: 0.22, hiss: 0.004, bellRate: 0.5 },
  lab: { chords: [[38, 45, 50, 53, 57], [34, 41, 46, 50, 57], [36, 43, 48, 52, 55], [33, 40, 45, 48, 52]], bar: 5, cutoff: [380, 1100], bell: 0.2, bellOct: 24, bass: 0.25, hiss: 0.005, bellRate: 0.7 },
  drive: { chords: [[40, 47, 52, 55, 59], [36, 43, 48, 52, 55], [38, 45, 50, 54, 57], [35, 42, 47, 50, 54]], bar: 4, cutoff: [600, 2000], bell: 0.2, bellOct: 24, bass: 0.3, hiss: 0.004, bellRate: 1.1, pulse: 0.1 },
  glitch: { chords: [[37, 44, 49, 52], [36, 43, 48, 51], [34, 41, 46, 49], [32, 39, 44, 48]], bar: 5, cutoff: [300, 900], bell: 0.14, bellOct: 36, bass: 0.28, hiss: 0.01, bellRate: 0.9 },
  wonder: { chords: [[48, 55, 60, 64, 67], [45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62]], bar: 5, cutoff: [700, 2200], bell: 0.22, bellOct: 24, bass: 0.2, hiss: 0.003, bellRate: 0.8 },
};

export function music({ dur = 90, preset = 'dusk', seed = 3, gain = 0.5 } = {}) {
  const P = PRESETS[preset]; const r = rng(seed); const n = Math.ceil((dur + 4) * SR);
  const L = new Float32Array(n), R = new Float32Array(n);
  const barS = Math.round(P.bar * SR), xf = Math.round(1.8 * SR);
  // pads: per chord, detuned saws (3 per note), crossfaded
  const nb = Math.ceil(n / barS) + 1;
  const pad = new Float32Array(n), padR = new Float32Array(n);
  for (let b = 0; b < nb; b++) {
    const ch = P.chords[b % P.chords.length]; const s0 = b * barS - xf, s1 = (b + 1) * barS + xf;
    ch.forEach((m, k) => {
      const f = mtof(m + 12); const det = [-0.11, 0.0, 0.12].map((c) => f * Math.pow(2, c / 12));
      const ph = det.map(() => r()); const pan = (k / (ch.length - 1)) * 0.8 - 0.4;
      for (let s = Math.max(0, s0); s < Math.min(n, s1); s++) {
        const lin = Math.min(1, (s - s0) / (xf * 2), (s1 - s) / (xf * 2)); if (lin <= 0) continue;
        const env = Math.sin(lin * Math.PI / 2); // equal-power crossfade (linear dips -3 dB at every chord change)
        let v = 0; det.forEach((fd, j) => { ph[j] = (ph[j] + fd / SR) % 1; v += ph[j] * 2 - 1; });
        v *= env * 0.05; pad[s] += v * (0.5 - pan * 0.5 + 0.5) * 0.7; padR[s] += v * (0.5 + pan * 0.5 + 0.5) * 0.7;
      }
    });
  }
  const cutoff = (i) => { const t = i / SR; return P.cutoff[0] + (P.cutoff[1] - P.cutoff[0]) * (0.5 + 0.5 * Math.sin(t * 0.13 + seed)); };
  const pl = lp1(lp1(pad, cutoff), cutoff), pr = lp1(lp1(padR, cutoff), cutoff);
  for (let i = 0; i < n; i++) { L[i] += pl[i]; R[i] += pr[i]; }
  // sub bass: ONE continuous phase-accumulated sine that glides between chord roots (no per-bar
  // envelopes: those caused dropouts at every bar line - see docs/FAILURES.md F-030)
  { let ph = 0, f = mtof(P.chords[0][0] - 12);
    for (let s = 0; s < n; s++) { const b = Math.floor(s / barS); const target = mtof(P.chords[b % P.chords.length][0] - 12); f += (target - f) * 0.0004; ph += f / SR;
      const v = (Math.sin(2 * Math.PI * ph) + 0.25 * Math.sin(4 * Math.PI * ph)) * P.bass * 0.28; L[s] += v; R[s] += v; } }
  // FM bells: sparse arpeggio of chord tones
  const bl = new Float32Array(n), br = new Float32Array(n);
  let t = 0.5 + r() * 0.5;
  while (t < dur + 2) {
    const s0 = Math.round(t * SR), b = Math.floor(s0 / barS); const ch = P.chords[b % P.chords.length];
    const m = ch[Math.floor(r() * ch.length)] + P.bellOct; const f = mtof(m); const pan = r() * 1.2 - 0.6; const amp = P.bell * (0.6 + r() * 0.4);
    const len = Math.round(2.4 * SR);
    for (let s = s0; s < Math.min(n, s0 + len); s++) {
      const lt = (s - s0) / SR; const env = Math.exp(-lt * 2.2) * Math.min(1, lt / 0.004); const mi = 2.2 * Math.exp(-lt * 5);
      const v = Math.sin(2 * Math.PI * f * lt + mi * Math.sin(2 * Math.PI * f * 3.5 * lt)) * env * amp * 0.9;
      bl[s] += v * (1 - pan) * 0.5; br[s] += v * (1 + pan) * 0.5;
    }
    const step = P.bar / 8 / P.bellRate; t += step * (r() < 0.3 ? 2 : 1) * (r() < 0.15 ? 3 : 1);
  }
  for (let i = 0; i < n; i++) { L[i] += bl[i]; R[i] += br[i]; }
  // optional pulse (muted 8th notes) for 'drive'
  if (P.pulse) {
    const eighth = P.bar / 8;
    for (let k = 0; k * eighth < dur + 2; k++) { const s0 = Math.round(k * eighth * SR), b = Math.floor(s0 / barS), f = mtof(P.chords[b % P.chords.length][0] + 12);
      for (let s = s0; s < Math.min(n, s0 + 0.18 * SR); s++) { const lt = (s - s0) / SR; const v = (((lt * f) % 1) < 0.5 ? 1 : -1) * Math.exp(-lt * 18) * P.pulse * 0.2; L[s] += v; R[s] += v; } }
  }
  // hiss
  for (let i = 0; i < n; i++) { const h = (r() * 2 - 1) * P.hiss; L[i] += h; R[i] += h * 0.9; }
  let [oL, oR] = reverb(L, R, { room: 0.88, damp: 0.4, wet: 0.55, dry: 0.75 });
  // fade in/out, soft clip, normalise peak
  const fi = 2.5 * SR, fo = 3.5 * SR, end = Math.round(dur * SR);
  let pk = 1e-6; for (let i = 0; i < n; i++) { let e = Math.min(1, i / fi); if (i > end - fo) e *= Math.max(0, (end - i) / fo); oL[i] = Math.tanh(oL[i] * e * 1.2); oR[i] = Math.tanh(oR[i] * e * 1.2); pk = Math.max(pk, Math.abs(oL[i]), Math.abs(oR[i])); }
  for (let i = 0; i < n; i++) { oL[i] *= gain / pk; oR[i] *= gain / pk; }
  return [oL.subarray(0, end), oR.subarray(0, end)];
}

// ---------- SFX ----------
function buf(sec) { return new Float32Array(Math.round(sec * SR)); }
export const SFX = {
  whoosh(r) { const b = buf(0.9); let y1 = 0, y2 = 0; for (let i = 0; i < b.length; i++) { const t = i / b.length; const env = Math.sin(Math.PI * Math.pow(t, 0.7)) ** 2; const fc = 300 + 3500 * Math.sin(Math.PI * t); const a = 1 - Math.exp(-2 * Math.PI * fc / SR); const x = r() * 2 - 1; y1 += a * (x - y1); y2 += a * (y1 - y2); b[i] = (y1 - y2 * 0.6) * env * 0.9; } return b; },
  blip() { const b = buf(0.12); for (let i = 0; i < b.length; i++) { const t = i / SR; const f = 1320 - 400 * (t / 0.12); b[i] = ((t * f) % 1 < 0.5 ? 0.3 : -0.3) * Math.exp(-t * 30); } return b; },
  thump() { const b = buf(0.6); let ph = 0; for (let i = 0; i < b.length; i++) { const t = i / SR; const f = 45 + 110 * Math.exp(-t * 25); ph += f / SR; b[i] = Math.sin(2 * Math.PI * ph) * Math.exp(-t * 6) * 0.9; } return b; },
  static(r) { const b = buf(0.35); for (let i = 0; i < b.length; i++) { const t = i / b.length; b[i] = (r() * 2 - 1) * 0.35 * (1 - t) * (r() < 0.2 ? 1.6 : 1); } return b; },
  click(r) { const b = buf(0.03); for (let i = 0; i < b.length; i++) b[i] = (r() * 2 - 1) * Math.exp(-i / SR * 400) * 0.8; return b; },
  riser(r) { const b = buf(2.0); let y = 0; for (let i = 0; i < b.length; i++) { const t = i / b.length; const fc = 200 + 5000 * t * t; const a = 1 - Math.exp(-2 * Math.PI * fc / SR); y += a * ((r() * 2 - 1) - y); b[i] = (y * 0.6 + Math.sin(2 * Math.PI * (110 + 330 * t * t) * i / SR) * 0.15) * t * t; } return b; },
  boot() { const b = buf(2.4); const notes = [[0, 76], [0.12, 83], [0.24, 88]]; for (const [t0, m] of notes) { const f = mtof(m), s0 = Math.round(t0 * SR); for (let s = s0; s < b.length; s++) { const t = (s - s0) / SR; b[s] += Math.sin(2 * Math.PI * f * t + 1.5 * Math.exp(-t * 3) * Math.sin(2 * Math.PI * f * 2 * t)) * Math.exp(-t * 1.4) * 0.22; } } return b; },
  key(r) { const b = buf(0.05); for (let i = 0; i < b.length; i++) { const t = i / SR; b[i] = ((r() * 2 - 1) * 0.5 + Math.sin(2 * Math.PI * 2400 * t) * 0.3) * Math.exp(-t * 180); } return b; },
  hum() { const b = buf(3.0); for (let i = 0; i < b.length; i++) { const t = i / SR; b[i] = (Math.sin(2 * Math.PI * 60 * t) * 0.2 + Math.sin(2 * Math.PI * 120 * t) * 0.1 + Math.sin(2 * Math.PI * 180 * t) * 0.05) * Math.min(1, t * 4, (3 - t) * 4); } return b; },
};

if (import.meta.url === `file://${process.argv[1].replace(/\\/g, '/')}` || process.argv[1].endsWith('synth.mjs')) {
  const [cmd, out] = process.argv.slice(2); const opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
  if (cmd === 'music') { const [l, r] = music({ dur: +opt('dur', 90), preset: opt('preset', 'dusk'), seed: +opt('seed', 3) }); writeWav(out, l, r); console.log('music ->', out); }
  else if (cmd === 'sfx') { for (const [k, fn] of Object.entries(SFX)) { const b = fn(rng(k.length * 7 + 1)); const [l, r] = reverb(b, b, { room: 0.7, wet: 0.2, dry: 1 }); writeWav(path.join(out, k + '.wav'), l, r); } console.log('sfx ->', out); }
  else console.log('usage: synth.mjs music <out.wav> [--dur --preset --seed] | sfx <dir>');
}
