#!/usr/bin/env python3
"""35-Point Reel Machine Self-Check & End-to-End Pipeline Verification."""
import asyncio, datetime, json, os, pathlib, platform, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

RESULTS = []


def rec(cat, name, ok, info=''):
    RESULTS.append((cat, name, 'PASS' if ok else 'FAIL', info))
    return ok


def main():
    os.chdir(ROOT)
    (ROOT / 'workspace').mkdir(parents=True, exist_ok=True)
    report_path = ROOT / 'workspace' / 'check-report.txt'

    # 1. SYSTEM
    rec('SYSTEM', 'Python 3 runs', sys.version_info >= (3, 10), platform.python_version())
    free_gb = shutil.disk_usage(ROOT).free / (1024 ** 3)
    rec('SYSTEM', 'Free disk space (>= 10 GB)', free_gb >= 10.0, f'{free_gb:.1f} GB')

    # 2. TOOLS
    node_v = subprocess.check_output(['node', '-v'], text=True).strip()
    rec('TOOLS', 'Node.js 22 or newer', int(node_v.lstrip('v').split('.')[0]) >= 22, node_v)
    rec('TOOLS', 'npx available', shutil.which('npx') is not None)
    rec('TOOLS', 'FFmpeg and ffprobe', shutil.which('ffmpeg') is not None and shutil.which('ffprobe') is not None)
    encs = subprocess.check_output(['ffmpeg', '-hide_banner', '-encoders'], text=True)
    rec('TOOLS', 'FFmpeg H.264 + AAC encoders', ('libx264' in encs and 'aac' in encs))
    rec('TOOLS', 'Git available', shutil.which('git') is not None)

    # 3. PYTHON ENVIRONMENT
    for mod in ['faster_whisper', 'av', 'numpy', 'PIL', 'cv2', 'onnxruntime', 'yt_dlp', 'playwright', 'edge_tts']:
        try:
            __import__(mod)
            rec('PYTHON', f'Package {mod}', True)
        except Exception as e:
            rec('PYTHON', f'Package {mod}', False, str(e))

    # 4. SKILLS & WORKSPACE
    rec('SKILLS', 'Main reel machine SKILL.md', (ROOT / 'skills' / 'web-wizard-reel-machine' / 'SKILL.md').exists())
    rec('SKILLS', 'Cloned vendor_skills (7 repos)', len(list((ROOT / 'vendor_skills').iterdir())) >= 7)
    rec('SKILLS', 'ig_system module ready', (ROOT / 'ig_system' / 'cli.py').exists())
    rec('WORKSPACE', 'Workspace writable', os.access(ROOT / 'workspace', os.W_OK))

    # 5. STYLES & OUTLIERS
    rec('STYLES', 'Paper/3D Diorama style (huid_3d_reel)', (ROOT / 'huid_3d_reel' / 'export_mp4.py').exists())
    rec('STYLES', 'Half-screen style', (ROOT / 'styles' / 'halfscreen' / 'render_halfscreen.py').exists())
    rec('STYLES', 'Talking-head style', (ROOT / 'styles' / 'talkinghead' / 'render_talkinghead.py').exists())
    rec('OUTLIERS', 'Outlier finder tool', (ROOT / 'tools' / 'outliers.py').exists())

    # 6. TEST RENDERS & SELF-TEST PIPELINE
    from tools import bgm_mix, breakdown, captions, deadspace, make_cover, probe, safezone_check, scriptcheck
    with tempfile.TemporaryDirectory() as tmp:
        tdir = pathlib.Path(tmp)
        # Generate spoken test clip via edge-tts + ffmpeg
        vo_mp3 = tdir / 'test_vo.mp3'
        import edge_tts
        asyncio.run(edge_tts.Communicate('Welcome to Krishna Jewellers Sanand. Check your 22 karat HUID hallmark today.', 'en-US-AndrewNeural').save(str(vo_mp3)))
        clip_mp4 = tdir / 'test_clip.mp4'
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=0x54161E:s=1080x1920:r=30',
            '-i', str(vo_mp3), '-shortest', '-c:v', 'libx264', '-preset', 'ultrafast', '-c:a', 'aac', str(clip_mp4)
        ], check=True)
        rec('TEST RENDER', 'FFmpeg 9:16 vertical test video', clip_mp4.exists() and clip_mp4.stat().st_size > 10000)

        # probe.py
        pr = probe.probe_media(clip_mp4)
        rec('SELF-TEST', 'probe.py', pr['width'] == 1080 and pr['height'] == 1920 and pr['has_audio'], f"{pr['duration']}s")

        # captions.py
        cap = captions.transcribe_words(clip_mp4, out_json=tdir / 'words.json', out_srt=tdir / 'subs.srt')
        rec('SELF-TEST', 'captions.py (faster-whisper)', len(cap['words']) >= 5, f"{len(cap['words'])} words")

        # scriptcheck.py
        sc = scriptcheck.check_script('Welcome to Krishna Jewellers Sanand Check your 22 karat HUID hallmark today', cap['text'])
        rec('SELF-TEST', 'scriptcheck.py', sc['pass'], f"sim={sc['similarity']}")

        # deadspace.py
        tight_mp4 = tdir / 'tight.mp4'
        ds = deadspace.cut_deadspace(clip_mp4, tight_mp4)
        rec('SELF-TEST', 'deadspace.py', tight_mp4.exists() and ds['out_dur'] > 0.5, f"{ds['out_dur']}s")

        # safezone_check.py
        sz = safezone_check.check_safezone(clip_mp4, tdir / 'safezone.jpg', at_sec=0.5)
        rec('SELF-TEST', 'safezone_check.py', pathlib.Path(sz).exists())

        # make_cover.py
        cov = make_cover.build_cover('22K HUID Check', tdir / 'cover.jpg', client_slug='krishna-jewellers')
        rec('SELF-TEST', 'make_cover.py', pathlib.Path(cov).exists())

        # breakdown.py
        bd = breakdown.analyze_style(clip_mp4, tdir / 'breakdown.json')
        rec('SELF-TEST', 'breakdown.py', bd['duration'] > 0.5)

        # bgm_mix.py (-14 LUFS)
        master_wav = tdir / 'master.wav'
        mx = bgm_mix.master_audio(vo_mp3, master_wav)
        rec('SELF-TEST', 'bgm_mix.py (-14 LUFS)', abs(mx['measured_lufs'] - (-14.0)) <= 1.5, f"{mx['measured_lufs']} LUFS")

        # Half-screen test
        hs_mp4 = tdir / 'halfscreen.mp4'
        from styles.halfscreen.render_halfscreen import render_halfscreen
        render_halfscreen(
            str(ROOT / 'assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg'),
            str(clip_mp4),
            '22K HUID Hallmarked',
            str(hs_mp4),
            duration=2.0
        )
        rec('SELF-TEST', 'Half-screen style render', hs_mp4.exists() and hs_mp4.stat().st_size > 10000)

    # 7. KEYS (presence only, never print values!)
    env_keys = set()
    if (ROOT / '.env').exists():
        for ln in (ROOT / '.env').read_text().splitlines():
            ln = ln.split('#', 1)[0].strip()
            if '=' in ln:
                env_keys.add(ln.split('=', 1)[0].strip())
    key_lines = [f"  [INFO] {k}: {'SET' if k in env_keys else 'NOT SET'}" for k in
                 ['ANTHROPIC_API_KEY', 'ELEVEN_API_KEY', 'IG_ACCESS_TOKEN', 'IG_USER_ID', 'IG_PUBLIC_MEDIA_BASE_URL', 'TELEGRAM_BOT_TOKEN']]

    passed = sum(1 for r in RESULTS if r[2] == 'PASS')
    failed = sum(1 for r in RESULTS if r[2] == 'FAIL')
    lines = [
        '=' * 74,
        'Reel Machine: 35-Point Check Report',
        '=' * 74,
        f"RESULT: {'READY' if failed == 0 else 'FAIL'}  ({passed}/{len(RESULTS)} passed, {failed} failed)",
        f"Report date: {datetime.datetime.now().isoformat(timespec='seconds')}",
        f"OS: {platform.system()} {platform.release()} ({platform.machine()})",
        '-' * 74,
    ]
    for cat, name, st, info in RESULTS:
        extra = f' ({info})' if info else ''
        lines.append(f'[{st}] {cat:11s} | {name}{extra}')
    lines.append('-' * 74)
    lines.append('KEYS (presence only):')
    lines.extend(key_lines)
    lines.append('=' * 74)

    txt = '\n'.join(lines) + '\n'
    report_path.write_text(txt)
    print(txt)
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
