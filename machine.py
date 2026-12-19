#!/usr/bin/env python3
"""Web Wizard daily reel machine.
Stages: 01-04 learn (references -> transcript -> analysis -> breakdown) | 05 script | 06 voice | 07/08 scenes+captions | 09 check | 10 approve
Usage:
  python machine.py learn                       # study ./references/*.mp4 -> playbook.json
  python machine.py run [--topic "..."]         # full daily run (needs ANTHROPIC_API_KEY + TTS)
  python machine.py run --script s.json --tts edge   # zero API keys: agent writes script, Edge TTS voices it
"""
import os, sys, re, io, json, wave, argparse, datetime, subprocess, pathlib, urllib.request
import numpy as np, soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent
if (ROOT / '.env').exists():
    for _ln in (ROOT / '.env').read_text().splitlines():
        _ln = _ln.split('#', 1)[0].strip()
        if '=' in _ln:
            _k, _v = _ln.split('=', 1)
            os.environ.setdefault(_k.strip(), _v.strip())
VIS = 'tag under bars search profile chat comp puzzle calc stack shock grid cta stat list'.split()
STY = {'sm', 'ser', 'md', 'big', 'hi', 'him'}
END_VO = ''
BRAND = ("Web Wizard (web-wizard.in, @web_wizard.in): India-based agency. Sells custom software (restaurant CRM, retail/shop CRM+ERP+POS, "
         "jewellery CRM), websites and e-commerce, AI automation (chatbots, WhatsApp, workflows), social media marketing, influencer marketing, "
         "Meta ads and lead generation, and design. Buyers: owners of small offline businesses in India (restaurants, shops, jewellers), "
         "plus hospitals, schools, event companies, and small US/UK stores. Owners care about more customers and less chaos, not technology.")


def sh(*a): return subprocess.check_output(a).decode().strip()
def dur(p): return float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)))


def post(url, data, headers):
    req = urllib.request.Request(url, json.dumps(data).encode(), headers)
    with urllib.request.urlopen(req, timeout=180) as r: return r.read()


def claude(prompt, system, max_tokens=4000):
    r = json.loads(post('https://api.anthropic.com/v1/messages',
                        {'model': os.environ.get('ANTHROPIC_MODEL', 'claude-sonnet-5-5'), 'max_tokens': max_tokens, 'system': system,
                         'messages': [{'role': 'user', 'content': prompt}]},
                        {'x-api-key': os.environ['ANTHROPIC_API_KEY'], 'anthropic-version': '2023-06-01', 'content-type': 'application/json'}))
    txt = ''.join(b.get('text', '') for b in r['content'])
    return json.loads(re.search(r'\{.*\}', txt, re.S).group(0))


# ---- 01-04: learn from reference reels (delegates to research.py; works with or without ANTHROPIC_API_KEY)
def learn():
    import research
    research.analyze_references()


# ---- 00: read the website (turns web-wizard.in into brief.json; works with or without ANTHROPIC_API_KEY)
def site_text(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    html = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'ignore')
    html = re.sub(r'(?is)<(script|style|noscript).*?</\1>', ' ', html)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()[:12000]


def brief():
    import research
    research.build_brief()


# ---- 05: script
def make_script(topic):
    br = (ROOT / 'brief.json').read_text() if (ROOT / 'brief.json').exists() else ''
    pb = json.loads((ROOT / 'playbook.json').read_text()).get('playbook', {}) if (ROOT / 'playbook.json').exists() else {}
    sysmsg = (f'You write 45-60s Instagram reel scripts in Hindi for this brand. {BRAND} Website brief: {br}\nStructure: cold-open hook (first 3s), problem, twist, proof, CTA. '
              'No dead air, fast, one idea per beat, concrete numbers, no hype adjectives. Playbook from studied viral reels: ' + json.dumps(pb, ensure_ascii=False))
    ask = (f'Topic: {topic}\nReturn JSON only: {{"title":str,"caption":str,"beats":[{{"vo":"Hindi Devanagari line, max 14 words","lines":[[["caption text in Roman Hinglish","style"]]],'
           f'"vis":one of {VIS},"data":{{}}}}]}}.\n'
           'styles: sm ser md big hi him (hi/him = highlighted keyword; max 4 caption lines per beat, short). 10-13 beats. '
           'vis "stat" needs data {label,value,sub}; "list" needs data {items:[<=5 short strings]}; "cta" needs data {keyword}; last beat must be vis "cta". '
           'Do not include the closing brand card; it is added automatically.')
    sc = claude(ask, sysmsg)
    for b in sc['beats']:
        assert b['vis'] in VIS and b['vo'] and all(s in STY for ln in b['lines'] for _, s in ln), f'bad beat {b}'
    return sc


# ---- 06: voice (per beat, so every scene is timed to its own line)
def tts_elevenlabs(text, path):
    import voices
    voices.tts(text, path, lang=os.environ.get('REEL_LANG', 'hi'), backend='elevenlabs')


_piper = None
def tts_piper(text, path):  # offline dry-run voice only; use ElevenLabs for real output
    global _piper
    from piper import PiperVoice, SynthesisConfig
    _piper = _piper or PiperVoice.load(os.environ['PIPER_MODEL'])
    with wave.open(str(path), 'wb') as w: _piper.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=0.80))


def tts_edge(text, path):
    """Free Hindi TTS via Microsoft Edge — no API key needed."""
    import asyncio
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    voice = os.environ.get('EDGE_VOICE', 'hi-IN-MadhurNeural')
    rate = os.environ.get('EDGE_RATE', '+22%')
    pitch = os.environ.get('EDGE_PITCH', '+3Hz')
    async def _gen():
        import edge_tts
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await comm.save(str(path))
    if loop and loop.is_running():
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            pool.submit(lambda: asyncio.run(_gen())).result()
    else:
        asyncio.run(_gen())


def tts_elevenlabs_web(text, path):
    import voices
    voices.tts(text, path, lang=os.environ.get('REEL_LANG', 'hi'), backend='elevenlabs_web')


def tts_fish(text, path):
    import voice_engine
    voice_engine.tts_fish_audio(text, path, lang=os.environ.get('REEL_LANG', 'hi'))


TTS_BACKENDS = {
    'elevenlabs':     ('mp3', tts_elevenlabs),
    'elevenlabs_web': ('mp3', tts_elevenlabs_web),
    'fish':           ('mp3', tts_fish),
    'piper':          ('wav', tts_piper),
    'edge':           ('mp3', tts_edge),
}


def make_voice(script, work, backend):
    ext, fn = TTS_BACKENDS[backend]
    script['beats'] = [b for b in script['beats'] if b['vis'] != 'end'] + [{'vo': END_VO, 'lines': [], 'vis': 'end'}]
    parts, t = [], 0.0
    for i, b in enumerate(script['beats']):
        if not (b.get('vo') or '').strip():
            d = 2.6 if b['vis'] == 'end' else 1.4
            b['start'], b['dur'] = round(t, 3), round(d, 3)
            parts.append(np.zeros(int(d * 44100), dtype=np.float32)); t += d
            continue
        raw, wav = work / f'b{i:02d}_raw.{ext}', work / f'b{i:02d}.wav'
        fn(b['vo'], raw)
        # Trim leading/trailing silence so beats snap tightly to the voiceover
        af = 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
        sh('ffmpeg', '-y', '-v', 'error', '-i', str(raw), '-af', af, '-ar', '44100', '-ac', '1', str(wav))
        a, sr = sf.read(wav); a = a.astype(np.float32); v = len(a) / sr
        d = max(4.2, v + 0.8) if b['vis'] == 'end' else max(1.4, v + 0.08)
        b['start'], b['dur'] = round(t, 3), round(d, 3)
        pad_pre = int(0.02 * sr)
        parts.append(np.pad(a, (pad_pre, max(0, int(d * sr) - len(a) - pad_pre)))); t += d
    track = np.concatenate(parts); track *= 0.92 / max(1e-6, np.abs(track).max())
    sf.write(work / 'vo.wav', track, 44100); return work / 'vo.wav'


# ---- 09: automatic check (duration, audio level, blank/black frames, logo end card)
def check(mp4, expected):
    from PIL import Image
    rep = {'duration_ok': abs(dur(mp4) - expected) < 0.3}
    vd = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(mp4), '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.search(r'mean_volume: (-?[\d.]+)', vd); rep['audio_mean_db'] = float(m.group(1)) if m else None
    rep['audio_ok'] = rep['audio_mean_db'] is not None and rep['audio_mean_db'] > -38
    bad = 0; n = int(expected // 2)
    for k in range(n):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(k * 2 + 0.8), '-i', str(mp4), '-frames:v', '1', '-vf', 'scale=108:192', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        if np.frombuffer(raw, np.uint8).std() < 6: bad += 1
    rep['blank_frames'] = bad; rep['frames_ok'] = bad == 0
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(expected - 1.5), '-i', str(mp4), '-frames:v', '1', '-vf', 'scale=108:192', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    rep['logo_endcard_ok'] = bool(np.frombuffer(raw, np.uint8).max() > 200)
    rep['pass'] = all(rep[k] for k in ('duration_ok', 'audio_ok', 'frames_ok', 'logo_endcard_ok')); return rep


# ---- 10: approval ping to phone (Telegram); posting stays manual until you approve
def approve(mp4, title, rep):
    tok, chat = os.environ.get('TELEGRAM_BOT_TOKEN'), os.environ.get('TELEGRAM_CHAT_ID')
    if not (tok and chat): print('Telegram not configured; reel ready at', mp4); return
    cap = f"Aaj ki reel approve karun?\n{title}\ncheck: {'PASS' if rep['pass'] else 'FAIL'}"
    subprocess.run(['curl', '-s', '-F', f'chat_id={chat}', '-F', f'video=@{mp4}', '-F', f'caption={cap}', f'https://api.telegram.org/bot{tok}/sendVideo'], check=False)


def run(a):
    st = getattr(a, 'style', 'editorial')
    render = __import__({'editorial': 'render_editorial', '3d': 'render_3d', 'story': 'render_story', 'v2': 'render_v2', 'v1': 'render'}[st])
    today = datetime.date.today().isoformat(); work = ROOT / 'output' / today; work.mkdir(parents=True, exist_ok=True)
    if a.script: script = json.loads(pathlib.Path(a.script).read_text())
    else:
        topics = json.loads((ROOT / 'topics.json').read_text()); topic = a.topic or topics[datetime.date.today().toordinal() % len(topics)]
        script = make_script(topic); print('topic:', topic)
    audio = make_voice(script, work, a.tts)
    (work / 'script.json').write_text(json.dumps(script, ensure_ascii=False, indent=1))
    out = work / 'reel.mp4'; render.render_video(script, audio, out)
    total = script['beats'][-1]['start'] + script['beats'][-1]['dur']
    rep = check(out, total); (work / 'check.json').write_text(json.dumps(rep, indent=1)); print(json.dumps(rep))
    approve(out, script.get('title', ''), rep); return 0 if rep['pass'] else 1


def run_animate3d():
    """Run the Three.js 2D-Stickman + Painterly 3D Diorama reel pipeline and verify it."""
    hdir = ROOT / 'huid_3d_reel'
    subprocess.run([sys.executable, str(hdir / 'generate_huid_voice.py')], check=True)
    subprocess.run([sys.executable, str(hdir / 'export_mp4.py')], check=True)
    timing = json.loads((hdir / 'src' / 'narrationTiming.json').read_text())
    today = datetime.date.today().isoformat()
    out_mp4 = ROOT / 'output' / 'krishna-jewellers' / today / 'krishna-jewellers_huid_3d_educational_9x16.mp4'
    rep = check(out_mp4, float(timing['duration']))
    (out_mp4.parent / 'check_huid3d.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))
    return 0 if rep['pass'] else 1


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'ig':
        from ig_system.cli import main as ig_main
        sys.exit(ig_main(sys.argv[2:]))
    p = argparse.ArgumentParser()
    p.add_argument('cmd', choices=['research', 'brief', 'learn', 'run', 'client', 'animate3d', 'ig'])
    p.add_argument('--topic'); p.add_argument('--script'); p.add_argument('--client', default='krishna-jewellers')
    p.add_argument('--tts', choices=list(TTS_BACKENDS.keys()), default='elevenlabs')
    p.add_argument('--style', choices=['editorial', '3d', 'story', 'v2', 'v1'], default='editorial')
    a = p.parse_args()
    if a.cmd == 'research':
        import research; research.full_research()
    elif a.cmd == 'brief':
        brief()
    elif a.cmd == 'learn':
        learn()
    elif a.cmd == 'client':
        cmd = [sys.executable, str(ROOT / 'client_reel.py'), '--client', a.client]
        if a.script:
            cmd += ['--script', a.script]
        sys.exit(subprocess.call(cmd))
    elif a.cmd == 'animate3d':
        sys.exit(run_animate3d())
    else:
        sys.exit(run(a))
