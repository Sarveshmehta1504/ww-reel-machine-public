import { chromium } from 'playwright-core'
import { build } from 'esbuild'
import fs from 'node:fs'
import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { fileURLToPath } from 'node:url'

const dir = fileURLToPath(new URL('.', import.meta.url))
process.chdir(dir)
const test = process.argv.length > 2
const W = Number(process.env.WIDTH || (test ? 540 : 720))
const FPS = 30
const FRAMES = 930 // 31.00s @ 30fps

const code = (
  await build({
    entryPoints: [dir + 'film.js'],
    absWorkingDir: dir,
    bundle: true,
    write: false,
    format: 'iife',
    loader: { '.woff2': 'dataurl' },
  })
).outputFiles[0].text
const envelope = JSON.parse(fs.readFileSync('dialogue/envelope.json', 'utf8'))

const browser = await chromium.launch({ channel: 'chrome', headless: true })
fs.mkdirSync('proof', { recursive: true })

try {
  const p = await browser.newPage()
  p.on('pageerror', (e) => console.error(e))
  p.on('console', (m) => {
    if (m.type() !== 'warning' || !m.text().includes('ReadPixels')) {
      console.log(m.text().slice(0, 500))
    }
  })

  await p.route('http://studio.local/**', (r) => {
    const url = new URL(r.request().url()).pathname
    if (url === '/') return r.fulfill({ contentType: 'text/html', body: '<!doctype html><title>Web Wizard 2027 R12</title>' })
    if (/^\/maps\/[\w.-]+$/.test(url)) return r.fulfill({ path: '.' + url })
    return r.abort()
  })

  await p.goto('http://studio.local/')
  await p.addScriptTag({ content: code })
  await p.evaluate(async ([w, env]) => window.init(w, env), [W, envelope])

  async function shot(t) {
    return Buffer.from(await p.evaluate((time) => window.paint(time), t), 'base64')
  }

  if (test) {
    for (const t of process.argv.slice(2).map(Number)) {
      fs.writeFileSync(`proof/${t}.jpg`, await shot(t))
    }
  } else {
    const ff = spawn(
      'ffmpeg',
      [
        '-loglevel', 'error', '-y',
        '-f', 'image2pipe', '-framerate', String(FPS), '-vcodec', 'mjpeg', '-i', '-',
        '-i', 'mix.wav',
        '-vf', 'scale=1080:1920:flags=lanczos:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
        '-c:v', 'libx264', '-threads', '5', '-preset', 'veryfast', '-crf', '17',
        '-maxrate', '15M', '-bufsize', '22M', '-profile:v', 'high',
        '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709',
        '-c:a', 'aac', '-ar', '48000', '-b:a', '192k',
        '-movflags', '+faststart',
        'proof/encode.mp4',
      ],
      { stdio: ['pipe', 'ignore', 'inherit'] }
    )
    const done = once(ff, 'close')
    const start = Date.now()
    for (let i = 0; i < FRAMES; i++) {
      const jpg = await shot(i / FPS)
      if (i % 90 === 0) {
        console.log(i, '/', FRAMES, Math.round((Date.now() - start) * 0.001), 's')
        fs.writeFileSync(`proof/${(i / FPS).toFixed(0)}.jpg`, jpg)
      }
      if (!ff.stdin.write(jpg)) await once(ff.stdin, 'drain')
    }
    ff.stdin.end()
    if ((await done)[0]) throw Error('FFmpeg failed')
    fs.renameSync('proof/encode.mp4', 'web-wizard-new-year-2027-ad.mp4')
  }
} finally {
  await browser.close()
}
