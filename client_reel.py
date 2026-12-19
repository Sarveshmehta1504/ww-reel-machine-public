#!/usr/bin/env python3
"""Generalised Client Reel Machine.
Usage:
  python3 client_reel.py --client krishna-jewellers --script clients/krishna-jewellers/scripts/wedding_story_v1.json
  python3 client_reel.py --client krishna-jewellers --script ... --tts edge
"""
import argparse, datetime, json, os, pathlib, re, subprocess, urllib.request
import numpy as np, soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent
if (ROOT / '.env').exists():
    for _ln in (ROOT / '.env').read_text().splitlines():
        _ln = _ln.split('#', 1)[0].strip()
        if '=' in _ln:
            _k, _v = _ln.split('=', 1)
            os.environ.setdefault(_k.strip(), _v.strip())


def sh(*a):
    return subprocess.check_output(a).decode().strip()


def dur(p):
    return float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)))


def tts_elevenlabs(text, path, client_cfg):
    import voices
    tts_cfg = client_cfg.get('tts', {})
    lang = client_cfg.get('lang', 'gu')
    voices.tts(
        text,
        path,
        voice=tts_cfg.get('voice_id') or os.environ.get('ELEVEN_VOICE_ID'),
        lang=lang,
        backend='elevenlabs',
        model=tts_cfg.get('model_id'),
        voice_settings=tts_cfg.get('voice_settings'),
        web_voice=tts_cfg.get('web_voice', 'Muskaan'),
        edge_voice=tts_cfg.get('edge_voice', 'gu-IN-DhwaniNeural'),
    )


def tts_elevenlabs_web(text, path, client_cfg):
    import voices
    tts_cfg = client_cfg.get('tts', {})
    lang = client_cfg.get('lang', 'gu')
    voices.tts(
        text,
        path,
        voice=tts_cfg.get('voice_id') or os.environ.get('ELEVEN_VOICE_ID'),
        lang=lang,
        backend='elevenlabs_web',
        model=tts_cfg.get('model_id'),
        voice_settings=tts_cfg.get('voice_settings'),
        web_voice=tts_cfg.get('web_voice', 'Muskaan'),
        edge_voice=tts_cfg.get('edge_voice', 'gu-IN-DhwaniNeural'),
    )


def tts_edge(text, path, client_cfg):
    import asyncio, edge_tts
    voice = client_cfg.get('tts', {}).get('edge_voice', 'gu-IN-DhwaniNeural')
    rate = client_cfg.get('tts', {}).get('edge_rate', '+10%')
    pitch = client_cfg.get('tts', {}).get('edge_pitch', '+0Hz')
    async def _gen():
        await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(path))
    asyncio.run(_gen())


BACKENDS = {
    'elevenlabs': ('mp3', tts_elevenlabs),
    'elevenlabs_web': ('mp3', tts_elevenlabs_web),
    'edge': ('mp3', tts_edge),
}


def build_voiceover(client_cfg, script_cfg, work, backend, vo_dir=None):
    ext, fn = BACKENDS[backend]
    parts, t = [], 0.0
    for i, b in enumerate(script_cfg['beats']):
        raw = work / f'b{i:02d}_raw.{ext}'
        wav = work / f'b{i:02d}.wav'
        if vo_dir:
            cand = next((pathlib.Path(vo_dir) / f'{i+1}{e}' for e in ('.mp3', '.wav', '.m4a') if (pathlib.Path(vo_dir) / f'{i+1}{e}').exists()), None)
            if not cand:
                raise FileNotFoundError(f'Missing voice clip {i+1}.mp3/.wav in {vo_dir}')
            raw = cand
        else:
            fn(b['vo'], raw, client_cfg)
        af = 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,highpass=f=85,equalizer=f=3200:t=q:w=1.5:g=3,acompressor=threshold=-18dB:ratio=3:attack=10:release=80'
        sh('ffmpeg', '-y', '-v', 'error', '-i', str(raw), '-af', af, '-ar', '44100', '-ac', '1', str(wav))
        a, sr = sf.read(wav)
        a = a.astype(np.float32)
        v = len(a) / sr
        d = max(4.2, v + 0.7) if b['vis'] == 'brand_cta' else max(1.8, v + 0.18)
        b['start'], b['dur'] = round(t, 3), round(d, 3)
        pad_pre = int(0.04 * sr)
        parts.append(np.pad(a, (pad_pre, max(0, int(d * sr) - len(a) - pad_pre))))
        t += d
    track = np.concatenate(parts)
    track *= 0.92 / max(1e-6, np.abs(track).max())
    vo_path = work / 'vo.wav'
    sf.write(vo_path, track, 44100)
    return vo_path, t


def synth_warm_pad(out_wav, duration_sec=12.0):
    sr = 44100
    n = int(sr * duration_sec)
    t = np.linspace(0, duration_sec, n, endpoint=False, dtype=np.float32)
    # Soft tanpura/pad drone in D (D3, A3, D4) with gentle fade-loop
    pad = (0.45 * np.sin(2 * np.pi * 146.83 * t) +
           0.30 * np.sin(2 * np.pi * 220.00 * t) +
           0.20 * np.sin(2 * np.pi * 293.66 * t) +
           0.08 * np.sin(2 * np.pi * 369.99 * t))
    env = 0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t)
    sig = (pad * env * 0.18).astype(np.float32)
    sf.write(out_wav, sig, sr)
    return out_wav


def check_output(mp4, expected_dur, max_dur):
    actual = dur(mp4)
    vd = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(mp4), '-af', 'volumedetect', '-vn', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr
    m = re.search(r'mean_volume: (-?[\d.]+)', vd)
    mean_db = float(m.group(1)) if m else None
    rep = {
        'duration_sec': round(actual, 2),
        'expected_sec': round(expected_dur, 2),
        'under_max_duration': actual <= max_dur,
        'duration_ok': abs(actual - expected_dur) < 0.35,
        'audio_mean_db': mean_db,
        'audio_ok': mean_db is not None and mean_db > -38,
    }
    rep['pass'] = all([rep['under_max_duration'], rep['duration_ok'], rep['audio_ok']])
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--client', required=True, help='Client slug under clients/<slug>')
    ap.add_argument('--script', required=True, help='Path to script JSON')
    ap.add_argument('--tts', choices=list(BACKENDS.keys()), default=None)
    ap.add_argument('--vo-dir', default=None, help='Optional folder of pre-recorded 1.mp3..N.mp3 clips')
    ap.add_argument('--reuse-vo', action='store_true', help='Reuse existing vo.wav + timed_script.json in today output dir')
    args = ap.parse_args()

    client_dir = ROOT / 'clients' / args.client
    client_cfg = json.loads((client_dir / 'client.json').read_text())
    script_cfg = json.loads(pathlib.Path(args.script).read_text())
    backend = args.tts or client_cfg.get('tts', {}).get('backend', 'elevenlabs')

    today = datetime.date.today().isoformat()
    out_dir = ROOT / 'output' / args.client / today
    work = out_dir / 'work'
    work.mkdir(parents=True, exist_ok=True)

    if args.reuse_vo and (work / 'vo.wav').exists() and (out_dir / 'timed_script.json').exists():
        print(f'[{args.client}] Reusing existing voiceover & timings...')
        script_cfg = json.loads((out_dir / 'timed_script.json').read_text())
        vo_path = work / 'vo.wav'
        total_dur = sum(b['dur'] for b in script_cfg['beats'])
    else:
        print(f'[{args.client}] Generating voiceover via {args.vo_dir or backend}...')
        vo_path, total_dur = build_voiceover(client_cfg, script_cfg, work, backend, vo_dir=args.vo_dir)
        print(f'[{args.client}] Voiceover ready: {total_dur:.2f}s')

    bgm_path = synth_warm_pad(work / 'bgm.wav', duration_sec=12.0)
    out_mp4 = out_dir / f'{args.client}_{pathlib.Path(args.script).stem}_9x16.mp4'

    print(f'[{args.client}] Rendering {total_dur:.2f}s video...')
    import render_client
    render_client.render_client_video(client_cfg, script_cfg, vo_path, out_mp4, bgm_wav_path=bgm_path)

    (out_dir / 'timed_script.json').write_text(json.dumps(script_cfg, ensure_ascii=False, indent=2))
    rep = check_output(out_mp4, total_dur, client_cfg.get('max_duration_sec', 30.0))
    (out_dir / 'check.json').write_text(json.dumps(rep, indent=2))
    print('CHECK:', json.dumps(rep, indent=2))
    print('OUTPUT:', out_mp4)


if __name__ == '__main__':
    main()
