import { execFileSync as run } from 'node:child_process';
import fs from 'node:fs';

const rate = 44100,
  tau = Math.PI * 2;
const index = (t) => Math.round(rate * t);
function speak(text, filename, voice, duration) {
  const mac = process.platform === 'darwin';
  const wpm = Math.round(Math.max(158, Math.min(215, (60 * text.split(/\s+/).length) / duration)));
  if (mac) run('say', ['-v', voice || 'Samantha', '-r', String(wpm), '-o', filename, '--', text]);
  else run('espeak-ng', ['-v', voice || 'en-us', '-s', String(wpm), '-w', filename, '--', text]);
  const decode = (filter) => {
    const bytes = run(
      'ffmpeg',
      ['-loglevel', 'error', '-i', filename, '-af', filter, '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'],
      { maxBuffer: 48 * 1024 * 1024 },
    );
    return new Float32Array(bytes.buffer, bytes.byteOffset, bytes.length / 4);
  };
  const trim =
    'silenceremove=start_periods=1:start_threshold=-52dB:start_silence=0.014,areverse,silenceremove=start_periods=1:start_threshold=-52dB:start_silence=0.045,areverse';
  let pcm = decode(trim);
  if (!pcm.length) throw Error('No speech for ' + text);
  const tempo = pcm.length / index(duration);
  if (tempo > 1 || tempo < 0.85) pcm = decode(trim + ',atempo=' + Math.max(0.8, tempo));
  return pcm;
}
export function score(plan, dir, voice, end) {
  const track = new Float32Array(index(end));
  function note(time, len, hz, amp, slide = 0) {
    let a = index(time),
      n = index(len);
    for (let j = 0; j < n && a + j < track.length; j++) {
      const x = j / n,
        phase = ((tau * j) / rate) * (hz + slide * x * 0.5);
      track[a + j] +=
        amp * Math.min(1, j / 125) * Math.pow(1 - x, 2.4) * (Math.sin(phase) + 0.19 * Math.sin(phase * 2));
    }
  }
  // Plucked marimba, bass and kick. The same seed and timeline always produce the same mix.
  if (plan.music !== false)
    for (let i = 0; i < end * 4; i++) {
      const root = [293.665, 220, 246.942, 196][Math.floor(i / 8) % 4],
        n = [0, 7, 12, 16, 12, 7, 16, 19][i % 8];
      note(i / 4, 0.36, root * 2 ** (n / 12), 0.047);
      if (i % 2 === 0) {
        note(i / 4, 0.42, root / 2, 0.075);
        note(i / 4, 0.154, 109, 0.105, -96);
      }
      if (i % 4 === 3) note(i / 4 + 0.13, 0.109, root * 4, 0.019);
    }
  for (const { scene, at, coins } of plan.shots) {
    if (scene === 'flight') note(at, 0.468, 504, 0.092, 1230);
    if (['coins', 'reward', 'pet'].includes(scene) || coins) {
      for (let i = 0; i < 5; i++) note(at + 0.074 * i, 0.351, [880, 1109, 1318, 1760, 2217][i], 0.092);
    }
  }
  plan.words = [];
  for (const [i, [at, line]] of plan.lines.entries()) {
    if (at >= end) break;
    const duration = (plan.lines[i + 1]?.[0] ?? plan.duration) - at - 0.035;
    if (duration <= 0) throw Error('Use increasing narration times inside the video.');
    const pcm = speak(line, dir + (process.platform === 'darwin' ? '/line.aiff' : '/line.wav'), voice, duration);
    let peak = 0.01;
    for (const v of pcm) peak = Math.max(peak, Math.abs(v));
    const n = Math.min(index(duration), pcm.length, track.length - index(at));
    for (let j = 0; j < n; j++) track[index(at) + j] += ((pcm[j] * 0.87) / peak) * Math.min(1, (n - j) / 300);
    const words = line.trim().split(/\s+/),
      weights = words.map((w) => Math.sqrt(w.length + 1) + (/[.,!?]$/.test(w) ? 0.8 : 0));
    const step = n / rate / weights.reduce((a, b) => a + b, 0);
    let cursor = at;
    for (const [j, w] of words.entries()) {
      const next = cursor + weights[j] * step;
      plan.words.push([cursor, next, w.replace(/[.,!?]/g, '').toLowerCase()]);
      cursor = next;
    }
  }
  for (let j = 0; j < track.length; j++)
    track[j] = Math.tanh(track[j] * 1.42) * Math.min(1, (track.length - j) / 1400);
  const file = dir + '/mix.raw';
  fs.writeFileSync(file, Buffer.from(track.buffer));
  return file;
}
