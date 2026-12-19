#!/usr/bin/env node
// Convert a Whisper transcript with word timings into words_clean.json:
//   [{ "w": "Hello,", "s": 0.12, "e": 0.45 }, ...]   (seconds)
// Accepts:
//  - whisper.cpp  `-ojf` output (best with `-ml 1 -sow` so each segment is one word; token-level also works)
//  - openai-whisper / faster-whisper / WhisperX JSON with segments[].words[] (word_timestamps=True)
//  - an already-clean array
// usage: node whisper_to_words.mjs <in.json> <out words_clean.json>
import fs from 'node:fs';
const [inp, out] = process.argv.slice(2);
if (!inp || !out) { console.log('usage: node whisper_to_words.mjs <in.json> <out.json>'); process.exit(1); }
const j = JSON.parse(fs.readFileSync(inp, 'utf8'));
let words = [];
if (Array.isArray(j) && j[0] && 'w' in j[0]) words = j;
else if (Array.isArray(j.segments) && j.segments.some(s => Array.isArray(s.words))) {
  for (const s of j.segments) for (const w of s.words || []) { const t = (w.word ?? w.text ?? '').trim(); if (t) words.push({ w: t, s: w.start, e: w.end }); }
} else if (Array.isArray(j.transcription)) {
  const segs = j.transcription;
  const oneWordSegs = segs.filter(s => s.text.trim()).every(s => s.text.trim().split(/\s+/).length <= 1);
  if (oneWordSegs) {
    for (const s of segs) { const t = s.text.trim(); if (t) words.push({ w: t, s: s.offsets.from / 1000, e: s.offsets.to / 1000 }); }
  } else {
    // token-level merge: a token starting with a space begins a new word
    for (const s of segs) for (const tk of s.tokens || []) {
      const txt = tk.text; if (!txt || /^\[_|^\[/.test(txt.trim())) continue;
      const from = (tk.offsets?.from ?? s.offsets.from) / 1000, to = (tk.offsets?.to ?? s.offsets.to) / 1000;
      if (/^\s/.test(txt) || !words.length) words.push({ w: txt.trim(), s: from, e: to });
      else { const last = words[words.length - 1]; last.w += txt.trim(); last.e = to; }
    }
    words = words.filter(w => w.w);
  }
} else { console.error('unrecognised transcript format'); process.exit(1); }
// sanity: monotonic, end >= start
for (let i = 0; i < words.length; i++) { const w = words[i]; if (w.e < w.s) w.e = w.s + 0.1; if (i && w.s < words[i - 1].s) w.s = words[i - 1].s; }
fs.writeFileSync(out, JSON.stringify(words));
console.log(`${words.length} words -> ${out}`);
// print sentences with start times - paste this into your shot-planning notes
let line = '';
for (const w of words) { line += `${w.w}@${w.s.toFixed(1)} `; if (/[.!?]$/.test(w.w)) { console.log(line.trim()); line = ''; } }
if (line) console.log(line.trim());
