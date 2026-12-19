// Compact whisper.cpp -ojf output into [{t,s,e}] and print a timing table.
// Usage: node words.js words.json words.min.json
const fs = require("fs");
const [, , inp, out] = process.argv;
const j = JSON.parse(fs.readFileSync(inp, "utf8"));
const w = j.transcription
  .map(t => ({ t: t.text.trim(), s: t.offsets.from / 1000, e: t.offsets.to / 1000 }))
  .filter(x => x.t && !/^\[.*\]$/.test(x.t));
fs.writeFileSync(out, JSON.stringify(w));
console.log(w.map(x => x.s.toFixed(2).padStart(6) + "  " + x.t).join("\n"));
