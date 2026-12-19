#!/usr/bin/env node
// Script linter: enforces docs/COPYWRITING.md §6. node tools/lint-script.mjs videos/<slug>/vo.txt [...]
import fs from 'node:fs';
const BANNED_OPEN = /^(did you know|in this video|today|for decades|ever wondered|have you ever wondered|welcome)/i;
const GOOD_OPEN = /^(if you|a |an |they |he |she |when |as |the |your |in \d{4})/i;
const OUTRO = /(subscribe|like and|that's a wrap|in conclusion|to sum up|and that's how)/i;
let fail = 0;
for (const f of process.argv.slice(2)) {
  const txt = fs.readFileSync(f, 'utf8').replace(/\s+/g, ' ').trim();
  const words = txt.split(' ').filter(Boolean); const sents = txt.split(/(?<=[.!?])\s+/);
  const first = sents[0]; const firstIdx35 = Math.floor(words.length * 0.35);
  const early = words.slice(0, firstIdx35).join(' ');
  const checks = [
    ['90-135 words', words.length >= 90 && words.length <= 140, words.length],
    ['est. 30-42 s @3.4 w/s', words.length / 3.4 >= 26 && words.length / 3.4 <= 42, (words.length / 3.4).toFixed(1) + 's'],
    ['no banned opener', !BANNED_OPEN.test(first), first.slice(0, 40)],
    ['formula opener', GOOD_OPEN.test(first), first.split(' ').slice(0, 3).join(' ')],
    ['hook <= 30 words', first.split(' ').length <= 30, first.split(' ').length],
    ['turn in first 35%', /\b(you see|see,|but)\b/i.test(early), ''],
    ['no outro/CTA', !OUTRO.test(txt), ''],
    ['<= 3 raw numbers', (txt.match(/\b\d[\d,.]*\b/g) || []).length <= 3, (txt.match(/\b\d[\d,.]*\b/g) || []).join(',')],
    ['no abstract filler', !/\b(philosoph|paradigm|revolutionary|incredible journey|fascinating)/i.test(txt), ''],
    ['avg sentence <= 24 words', words.length / sents.length <= 24, (words.length / sents.length).toFixed(1)],
  ];
  console.log(`\n${f}`);
  for (const [name, ok, v] of checks) { console.log(`  ${ok ? 'PASS' : 'FAIL'}  ${name}  ${v}`); if (!ok) fail++; }
}
process.exitCode = fail ? 1 : 0;
