"""Station 5 - voice. One clip per beat so every scene is timed to its own line.
Raw and converted files NEVER share a path (raw/ vs wav/)."""
import json, os, re, time, zlib, urllib.request, urllib.error
import numpy as np
from .util import sh, read_wav, write_wav, redact, read_json
from .timing import beat_duration
from .renderers import REGISTRY

SR = 44100
TRIM = "silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=-1:stop_duration=0.35:stop_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse"


def _http(url, data, headers, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, json.dumps(data).encode(), headers)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = RuntimeError(f"HTTP {e.code}: {redact(e.read().decode('utf-8', 'ignore')[:300])}")
            if e.code not in (429, 500, 502, 503, 504):
                raise last
        except Exception as e:
            last = e
        time.sleep(2 ** i)
    raise last


def tts_elevenlabs(text, path, cfg):
    import sys
    from .util import ROOT
    sys.path.insert(0, str(ROOT))
    import voices
    t = cfg.get("tts", {})
    lang = cfg.get("lang") or os.environ.get("REEL_LANG", "hi")
    voices.tts(
        text,
        path,
        voice=t.get("voice_id") or os.environ.get("ELEVEN_VOICE_ID"),
        lang=lang,
        backend="elevenlabs",
        model=t.get("model_id"),
        voice_settings=t.get("voice_settings"),
        web_voice=t.get("web_voice") or os.environ.get("ELEVEN_WEB_VOICE"),
        edge_voice=t.get("edge_voice"),
    )


def tts_edge(text, path, cfg):
    import asyncio, edge_tts
    t = cfg.get("tts", {})
    voice = t.get("edge_voice") or os.environ.get("EDGE_VOICE", "hi-IN-MadhurNeural")
    rate = t.get("edge_rate") or os.environ.get("EDGE_RATE", "+6%")
    clean = re.sub(r"[—–\-:!?\"'()]+", " ", text).strip() or text
    alt = "hi-IN-SwaraNeural" if "Madhur" in voice else "hi-IN-MadhurNeural"
    async def _run():
        for i in range(4):
            try:
                v = voice if i < 2 else alt
                tx = text if i == 0 else clean
                await edge_tts.Communicate(tx, v, rate=rate).save(str(path))
                return
            except Exception:
                if i == 3:
                    raise
                await asyncio.sleep(1.5 + i)
    asyncio.run(_run())


def tts_silent(text, path, cfg):
    """PLACEHOLDER voice for dry runs only: speech-rhythm tone bursts, one burst per word. Not real speech."""
    rng = np.random.default_rng(zlib.crc32(text.encode()))
    out = []
    for w in re.findall(r"\S+", text):
        d = 0.10 + 0.045 * len(w); n = int(d * SR); t = np.arange(n) / SR
        f0 = 120 + rng.integers(0, 60)
        env = np.sin(np.pi * np.arange(n) / n) ** 0.6
        out.append((0.20 * env * (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * 2 * f0 * t))).astype(np.float32))
        out.append(np.zeros(int(0.05 * SR), np.float32))
    write_wav(path, np.concatenate(out) if out else np.zeros(SR // 4, np.float32), SR)


def tts_elevenlabs_web(text, path, cfg):
    """Explicit web_account pins one profile. Otherwise use the legacy fallback chain."""
    import sys
    from .util import ROOT
    sys.path.insert(0, str(ROOT))
    import voices
    t = cfg.get("tts", {})
    lang = cfg.get("lang") or os.environ.get("REEL_LANG", "hi")
    if t.get("web_account") is not None:
        import eleven_web
        return eleven_web.tts_elevenlabs_web(
            text, path, voice_name=t.get("web_voice"), account=t["web_account"]
        )
    voices.tts(
        text,
        path,
        voice=t.get("voice_id") or os.environ.get("ELEVEN_VOICE_ID"),
        lang=lang,
        backend="elevenlabs_web",
        model=t.get("model_id"),
        voice_settings=t.get("voice_settings"),
        web_voice=t.get("web_voice") or os.environ.get("ELEVEN_WEB_VOICE", "Vikram"),
        edge_voice=t.get("edge_voice"),
    )


BACKENDS = {"elevenlabs_web": ("mp3", tts_elevenlabs_web), "elevenlabs": ("mp3", tts_elevenlabs), "edge": ("mp3", tts_edge), "silent": ("wav", tts_silent)}


def build_voice(script, work, backend, cfg):
    """Synthesize each beat, trim, time, concatenate, loudness-normalise.
    Mutates script['beats'] adding start/dur. Returns (vo_path, total_seconds, placeholder_flag)."""
    ext, fn = BACKENDS[backend]
    reg = REGISTRY[cfg["renderer"]]
    raw_dir, wav_dir = work / "raw", work / "wav"
    raw_dir.mkdir(parents=True, exist_ok=True); wav_dir.mkdir(parents=True, exist_ok=True)
    if reg["append_end"]:
        script["beats"] = [b for b in script["beats"] if b.get("vis") != reg["end_vis"]] + [{"vo": "", "lines": [], "vis": reg["end_vis"]}]
    if backend == "elevenlabs" and os.environ.get("ELEVEN_API_KEY"):
        import sys
        from .util import ROOT
        sys.path.insert(0, str(ROOT))
        import voices
        total_chars = sum(len((b.get("vo") or "").strip()) for b in script["beats"])
        if total_chars > 0:
            try:
                voices.check_eleven_quota(total_chars)
            except Exception as e:
                print(f"[tts] ElevenLabs API quota/auth check failed ({e}); falling back to eleven_web -> edge -> say")
    from . import voice_qc
    from .util import ROOT
    voices_cfg = read_json(ROOT / "config" / "voices.json", {}) or {}
    char_table = voices_cfg.get("characters") or {}

    parts, t = [], 0.0
    for i, b in enumerate(script["beats"]):
        is_end = b.get("vis") == reg["end_vis"]
        text = voice_qc.apply_lexicon((b.get("vo") or "").strip())
        pause_ms = max(0, int(b.get("pause_after_ms") or 0))
        if not text:
            d = reg["end_min"] if is_end else 1.4
            a = np.zeros(int(d * SR), np.float32); voice = 0.0
        else:
            raw, wav = raw_dir / f"b{i:02d}.{ext}", wav_dir / f"b{i:02d}.wav"
            spk = str(b.get("speaker") or "").upper()
            char_ov = char_table.get(spk) or cfg.get("characters", {}).get(spk, {}) if spk else {}
            pace = str(b.get("pace") or "").lower()
            tts_ov = {k: v for k, v in char_ov.items() if k in ("voice_id", "web_voice", "edge_voice", "model_id")}
            if pace == "fast":
                tts_ov["edge_rate"] = "+12%"
            elif pace == "slow":
                tts_ov["edge_rate"] = "-6%"
            bcfg = {**cfg, "tts": {**cfg.get("tts", {}), **tts_ov}}
            fn(text, raw, bcfg)
            sh("ffmpeg", "-y", "-v", "error", "-i", raw, "-af", TRIM, "-ar", SR, "-ac", 1, "-c:a", "pcm_s16le", wav)
            a, sr = read_wav(wav); voice = len(a) / sr
            d = beat_duration(voice, is_end, reg["end_min"], reg["beat_min"], reg["pad"]) + (pause_ms / 1000.0)
        pre = int(0.03 * SR)
        parts.append(np.pad(a, (pre, max(0, int(d * SR) - len(a) - pre)))[: int(d * SR)])
        b["start"], b["dur"] = round(t, 3), round(d, 3); b["voice_sec"] = round(voice, 3)
        t += d
    track = np.concatenate(parts)
    if backend in ("elevenlabs_web", "elevenlabs"):
        import eleven_web
        eleven_web.close_session()
    cat = work / "vo_concat.wav"; vo = work / "vo.wav"
    write_wav(cat, track, SR)
    sh("ffmpeg", "-y", "-v", "error", "-i", cat, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", SR, "-ac", 1, "-c:a", "pcm_s16le", vo)
    return vo, t, backend == "silent"


def list_voices():
    """Print voices + models available on the account (needs ELEVEN_API_KEY; not run in development)."""
    key = os.environ.get("ELEVEN_API_KEY")
    if not key:
        raise RuntimeError("ELEVEN_API_KEY missing")
    out = {}
    for ep in ("voices", "models"):
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/{ep}", headers={"xi-api-key": key})
        out[ep] = json.loads(urllib.request.urlopen(req, timeout=60).read())
    return out
