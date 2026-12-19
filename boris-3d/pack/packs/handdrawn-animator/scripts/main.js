// Parallel render: splits the timeline across worker processes, concatenates, muxes audio.
//   node main.js <project> [--workers 6] [--scale 2] [--out name.mp4]
// Never overwrites: if the output exists, a numeric suffix is added.
const { spawn, execFileSync } = require('child_process'); const fs = require('fs'); const path = require('path');
const args = process.argv.slice(2); const PROJ = path.resolve(args[0]);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const CFG = JSON.parse(fs.readFileSync(path.join(PROJ, 'anim.json'), 'utf8'));
const FPS = CFG.fps || 30, N = +opt('workers', 6), SC = opt('scale', 2);
process.env.ANIM_LIB = path.join(__dirname, 'lib.js'); process.env.WORDS_JSON = path.join(PROJ, 'words.json');
const scn = require(path.join(PROJ, 'scenes.js'));
const DUR = CFG.duration || scn.DURATION || Math.ceil(scn.WORDS[scn.WORDS.length - 1].t1 + 1);
const TOTAL = Math.round(DUR * FPS), per = Math.ceil(TOTAL / N);
let out = path.join(PROJ, opt('out', `${CFG.name || 'animation'}_${CFG.style || 'illustrated'}_${SC * 1080}p.mp4`));
for (let k = 2; fs.existsSync(out); k++) out = out.replace(/(_v\d+)?\.mp4$/, `_v${k}.mp4`);
const SEG = path.join(PROJ, 'segs'); fs.mkdirSync(SEG, { recursive: true });
const jobs = [];
for (let i = 0; i < N; i++) {
  const f0 = i * per, f1 = Math.min(TOTAL, f0 + per); if (f0 >= f1) break;
  const o = path.join(SEG, `s${i}.mp4`);
  jobs.push(new Promise((res, rej) => spawn(process.execPath, [path.join(__dirname, 'render.js'), 'seg', PROJ, f0, f1, o, SC], { stdio: 'inherit' }).on('close', c => c ? rej(new Error('worker ' + i + ' exit ' + c)) : res(o))));
}
Promise.all(jobs).then(outs => {
  const list = path.join(SEG, 'list.txt');
  fs.writeFileSync(list, outs.map(o => `file '${o.replace(/\\/g, '/')}'`).join('\n'));
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-i', path.join(PROJ, 'audio.m4a'), '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', '-t', String(DUR), out], { stdio: 'inherit' });
  console.log('DONE ->', out);
}).catch(e => { console.error(e.message); process.exit(1); });
