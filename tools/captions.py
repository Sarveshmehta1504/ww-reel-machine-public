#!/usr/bin/env python3
"""Word-level transcription & SRT caption generator using faster-whisper."""
import argparse, json, pathlib
from faster_whisper import WhisperModel

_MODEL = None


def _get_model(size='base'):
    global _MODEL
    if _MODEL is None:
        _MODEL = WhisperModel(size, device='cpu', compute_type='int8')
    return _MODEL


def _fmt_ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def transcribe_words(media_path, out_json=None, out_srt=None, model_size='base'):
    import subprocess, tempfile
    import numpy as np, soundfile as sf
    model = _get_model(model_size)
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=True) as tf:
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error', '-i', str(media_path),
            '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', tf.name
        ], check=True)
        audio_np, _ = sf.read(tf.name, dtype='float32')
    segments, info = model.transcribe(audio_np, word_timestamps=True)
    words = []
    full_text = []
    for seg in segments:
        full_text.append(seg.text.strip())
        for w in (seg.words or []):
            words.append({'word': w.word.strip(), 'start': round(w.start, 3), 'end': round(w.end, 3)})

    res = {'language': info.language, 'text': ' '.join(full_text).strip(), 'words': words}
    if out_json:
        pathlib.Path(out_json).write_text(json.dumps(res, ensure_ascii=False, indent=2))
    if out_srt:
        # Group into 2-3 word chunks for punchy Reel captions
        lines = []
        idx = 1
        for i in range(0, len(words), 3):
            chunk = words[i:i + 3]
            if not chunk:
                continue
            txt = ' '.join(c['word'] for c in chunk)
            lines.append(f"{idx}\n{_fmt_ts(chunk[0]['start'])} --> {_fmt_ts(chunk[-1]['end'])}\n{txt}\n")
            idx += 1
        pathlib.Path(out_srt).write_text('\n'.join(lines))
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('media')
    ap.add_argument('--json', dest='out_json')
    ap.add_argument('--srt', dest='out_srt')
    ap.add_argument('--model', default='base')
    a = ap.parse_args()
    out = transcribe_words(a.media, a.out_json, a.out_srt, a.model)
    print(json.dumps({'word_count': len(out['words']), 'text': out['text']}, ensure_ascii=False, indent=2))
