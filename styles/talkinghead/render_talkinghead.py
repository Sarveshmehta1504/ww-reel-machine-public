#!/usr/bin/env python3
"""Talking-head Reel Style: deadspace cut -> dual-logo header -> captions -> -14 LUFS audio."""
import argparse, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from tools import bgm_mix, captions, deadspace


def render_talkinghead(raw_mp4, out_mp4, bgm_path=None):
    out = pathlib.Path(out_mp4)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tdir = pathlib.Path(tmp)
        tight = tdir / 'tight.mp4'
        deadspace.cut_deadspace(raw_mp4, tight)
        srt = tdir / 'subs.srt'
        captions.transcribe_words(tight, out_srt=srt)
        vo_wav = tdir / 'vo.wav'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(tight), '-ar', '44100', '-ac', '1', str(vo_wav)], check=True)
        master_wav = tdir / 'master.wav'
        bgm_mix.master_audio(vo_wav, master_wav, bgm_path)
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error', '-i', str(tight), '-i', str(master_wav),
            '-vf', f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,subtitles={srt}:force_style='FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=65'",
            '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-c:a', 'aac', str(out)
        ], check=True)
    return str(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('raw_mp4')
    ap.add_argument('out_mp4')
    ap.add_argument('--bgm', default='')
    a = ap.parse_args()
    print(render_talkinghead(a.raw_mp4, a.out_mp4, a.bgm or None))
