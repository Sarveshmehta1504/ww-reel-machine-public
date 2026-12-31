#!/usr/bin/env python3
"""Unified TTS voice layer for ww-reel-machine.

Chain:
  1. ElevenLabs official REST API (ELEVEN_API_KEY, POST /v1/text-to-speech/{voice_id})
  2. ElevenLabs Web UI (explicit web requests prefer a saved slot 3 before the API)
  3. Sarvam Bulbul (SARVAM_API_KEY)
  4. Microsoft Edge Neural TTS (edge-tts)
  5. macOS `say` (offline last resort)

Features:
  - SHA1 disk cache (cache/tts/) by sha1(text + voice + model + lang)
  - Exponential backoff retries on HTTP 429 / 5xx
  - Pre-batch quota check via GET /v1/user/subscription
  - Mandatory eleven_v3 model for Gujarati (lang='gu')
  - Never logs or prints API keys or passwords
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import time
from typing import Optional

import requests

ROOT = pathlib.Path(__file__).resolve().parent
CACHE_DIR = ROOT / "cache" / "tts"

DEFAULT_ELEVEN_VOICES = {
    "hi": "nPczCjzI2devNBz1zQrb",
    "gu": "WpKsBgE0IsxYU0Nt3HiW",
    "en": "nPczCjzI2devNBz1zQrb",
}

DEFAULT_SARVAM_SPEAKERS = {
    "hi": "anushka",
    "gu": "bhavik_gu_conversation",
    "en": "anushka",
}

DEFAULT_EDGE_VOICES = {
    "hi": "hi-IN-MadhurNeural",
    "gu": "gu-IN-DhwaniNeural",
    "en": "en-US-AndrewNeural",
}


class QuotaError(RuntimeError):
    """Raised when ElevenLabs character quota is insufficient or exhausted."""


class AuthError(RuntimeError):
    """Raised on ElevenLabs 401/403 authentication or permission errors."""


def load_dotenv() -> None:
    p = ROOT / ".env"
    if not p.exists():
        return
    for ln in p.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or "=" not in ln:
            continue
        k, v = ln.split("=", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        os.environ.setdefault(k.strip(), v)


load_dotenv()


def _redact(s: str) -> str:
    for k in ("ELEVEN_API_KEY", "ELEVENLABS_API_KEY", "SARVAM_API_KEY", "ELEVEN_PASSWORD", "ELEVEN_PASSWORD_2"):
        val = os.environ.get(k, "")
        if val and len(val) > 4:
            s = s.replace(val, "***")
    return s


def eleven_model(lang: str = "hi", model: Optional[str] = None) -> str:
    """Enforce eleven_v3 for Gujarati; otherwise use requested/env model."""
    if (lang or "").lower().startswith("gu"):
        return "eleven_v3"
    return model or os.environ.get("ELEVEN_MODEL", "eleven_multilingual_v2")


def _cache_path(text: str, voice: str, model: str, lang: str, ext: str = "mp3") -> pathlib.Path:
    key = hashlib.sha1(f"{text}|{voice}|{model}|{lang}".encode("utf-8")).hexdigest()
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR / f"{key}.{ext}"


def check_eleven_quota(needed_chars: int = 0) -> dict:
    """Query GET /v1/user/subscription and abort with QuotaError if remaining < needed_chars."""
    key = (os.environ.get("ELEVEN_API_KEY") or os.environ.get("ELEVENLABS_API_KEY") or "").strip()
    if not key:
        raise AuthError("ELEVEN_API_KEY not set")
    r = requests.get(
        "https://api.elevenlabs.io/v1/user/subscription",
        headers={"xi-api-key": key},
        timeout=20,
    )
    if r.status_code in (401, 403):
        raise AuthError(f"ElevenLabs auth error HTTP {r.status_code}: {_redact(r.text[:200])}")
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs subscription check failed HTTP {r.status_code}: {_redact(r.text[:200])}")
    data = r.json()
    limit = int(data.get("character_limit", 0))
    used = int(data.get("character_count", 0))
    remaining = max(0, limit - used)
    if needed_chars > 0 and remaining < needed_chars:
        raise QuotaError(
            f"ElevenLabs quota insufficient: batch needs {needed_chars} chars, only {remaining} remaining (limit {limit}, used {used})."
        )
    return {"character_limit": limit, "character_count": used, "remaining": remaining}


def _tts_elevenlabs_api(
    text: str,
    out_path: pathlib.Path,
    voice: Optional[str] = None,
    lang: str = "hi",
    model: Optional[str] = None,
    voice_settings: Optional[dict] = None,
    needed_chars: int = 0,
) -> pathlib.Path:
    key = (os.environ.get("ELEVEN_API_KEY") or os.environ.get("ELEVENLABS_API_KEY") or "").strip()
    if not key:
        raise AuthError("ELEVEN_API_KEY not set")
    if needed_chars > 0:
        check_eleven_quota(needed_chars)

    vid = voice or os.environ.get("ELEVEN_VOICE_ID") or DEFAULT_ELEVEN_VOICES.get(lang, DEFAULT_ELEVEN_VOICES["hi"])
    mdl = eleven_model(lang=lang, model=model)
    cp = _cache_path(text, vid, mdl, lang, "mp3")
    if cp.exists() and cp.stat().st_size > 1000:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cp, out_path)
        return out_path

    payload = {
        "text": text,
        "model_id": mdl,
        "voice_settings": voice_settings or {"stability": 0.45, "similarity_boost": 0.78, "style": 0.35, "use_speaker_boost": True},
    }
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128"
    headers = {"xi-api-key": key, "content-type": "application/json", "accept": "audio/mpeg"}

    last_err: Optional[Exception] = None
    for attempt in range(3):
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=120)
            if resp.status_code == 200 and len(resp.content) > 500:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(resp.content)
                cp.write_bytes(resp.content)
                return out_path
            body_snip = _redact(resp.text[:300])
            if resp.status_code in (401, 403):
                raise AuthError(f"ElevenLabs API HTTP {resp.status_code}: {body_snip}")
            if resp.status_code == 402 or "quota_exceeded" in body_snip.lower():
                raise QuotaError(f"ElevenLabs API quota exceeded HTTP {resp.status_code}: {body_snip}")
            if resp.status_code in (429, 500, 502, 503, 504):
                last_err = RuntimeError(f"ElevenLabs API HTTP {resp.status_code}: {body_snip}")
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"ElevenLabs API HTTP {resp.status_code}: {body_snip}")
        except (AuthError, QuotaError):
            raise
        except Exception as e:
            last_err = e
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise last_err or RuntimeError("ElevenLabs API failed")


def _tts_elevenlabs_web(text: str, out_path: pathlib.Path, voice: Optional[str] = None) -> pathlib.Path:
    import eleven_web
    v = voice or os.environ.get("ELEVEN_WEB_VOICE", "Vikram")
    eleven_web.tts_elevenlabs_web(text, str(out_path), voice_name=v)
    return out_path


def _tts_sarvam(text: str, out_path: pathlib.Path, voice: Optional[str] = None, lang: str = "hi") -> pathlib.Path:
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        raise AuthError("SARVAM_API_KEY not set")
    lang_code = "gu-IN" if lang.startswith("gu") else ("en-IN" if lang.startswith("en") else "hi-IN")
    speaker = voice or DEFAULT_SARVAM_SPEAKERS.get(lang[:2], "anushka")
    cp = _cache_path(text, speaker, "bulbul:v2", lang, "wav")
    if cp.exists() and cp.stat().st_size > 1000:
        shutil.copy2(cp, out_path)
        return out_path
    resp = requests.post(
        "https://api.sarvam.ai/text-to-speech",
        headers={"api-subscription-key": key, "Content-Type": "application/json"},
        json={
            "inputs": [text],
            "target_language_code": lang_code,
            "speaker": speaker,
            "model": "bulbul:v2",
            "pace": 1.05,
            "speech_sample_rate": 24000,
        },
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Sarvam HTTP {resp.status_code}: {_redact(resp.text[:200])}")
    audios = resp.json().get("audios") or []
    if not audios:
        raise RuntimeError("Sarvam returned no audio")
    raw_bytes = base64.b64decode(audios[0])
    wav_tmp = out_path.with_suffix(".sarvam.wav")
    wav_tmp.write_bytes(raw_bytes)
    cp.write_bytes(raw_bytes)
    if out_path.suffix.lower() == ".mp3":
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav_tmp), "-c:a", "libmp3lame", "-b:a", "192k", str(out_path)], check=True)
        wav_tmp.unlink(missing_ok=True)
    else:
        shutil.move(str(wav_tmp), str(out_path))
    return out_path


def _tts_edge(text: str, out_path: pathlib.Path, voice: Optional[str] = None, lang: str = "hi", rate: str = "+6%") -> pathlib.Path:
    import edge_tts
    ev = voice or DEFAULT_EDGE_VOICES.get(lang[:2], DEFAULT_EDGE_VOICES["hi"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cands = [ev, "en-US-AndrewNeural" if lang.startswith("en") else ("gu-IN-NiranjanNeural" if lang.startswith("gu") else "hi-IN-SwaraNeural")]
    last_err: Optional[Exception] = None
    for cand in cands:
        try:
            asyncio.run(edge_tts.Communicate(text, cand, rate=rate).save(str(out_path)))
            if out_path.exists() and out_path.stat().st_size > 500:
                return out_path
        except Exception as e:
            last_err = e
    raise last_err or RuntimeError("edge-tts failed")


def _tts_say(text: str, out_path: pathlib.Path, voice: Optional[str] = None) -> pathlib.Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    aiff = out_path.with_suffix(".aiff")
    cmd = ["say", "-o", str(aiff)]
    if voice:
        cmd += ["-v", voice]
    subprocess.run(cmd + [text], check=True)
    if out_path.suffix.lower() == ".mp3":
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(aiff), "-ar", "44100", "-b:a", "160k", str(out_path)], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(aiff), "-ar", "44100", "-ac", "1", str(out_path)], check=True)
    aiff.unlink(missing_ok=True)
    return out_path


def tts(
    text: str,
    path: str | pathlib.Path,
    voice: Optional[str] = None,
    lang: str = "hi",
    backend: str = "auto",
    model: Optional[str] = None,
    voice_settings: Optional[dict] = None,
    web_voice: Optional[str] = None,
    edge_voice: Optional[str] = None,
    edge_rate: str = "+6%",
    needed_chars: int = 0,
) -> str:
    """Synthesize speech to `path` using the unified fallback chain. Returns the backend name used."""
    load_dotenv()
    out_path = pathlib.Path(path)
    if backend == "elevenlabs_web":
        import eleven_web
        if 3 in eleven_web.saved_accounts():
            order = ["elevenlabs_web", "elevenlabs", "sarvam", "edge", "say"]
        else:
            print("DEPRECATION WARNING: 'elevenlabs_web' without a saved third profile uses official API first with web fallback.")
            order = ["elevenlabs", "elevenlabs_web", "sarvam", "edge", "say"]
    elif backend in ("auto", "elevenlabs"):
        order = ["elevenlabs", "elevenlabs_web", "sarvam", "edge", "say"]
    elif backend in ("sarvam", "edge", "say"):
        order = [backend]
    else:
        raise ValueError(f"Unknown TTS backend: {backend}")

    last_err: Optional[Exception] = None
    for cand in order:
        try:
            if cand == "elevenlabs":
                _tts_elevenlabs_api(text, out_path, voice=voice, lang=lang, model=model, voice_settings=voice_settings, needed_chars=needed_chars)
                return "elevenlabs"
            if cand == "elevenlabs_web":
                import eleven_web
                if not eleven_web.saved_accounts() and backend == "auto":
                    continue
                _tts_elevenlabs_web(text, out_path, voice=web_voice or voice)
                return "elevenlabs_web"
            if cand == "sarvam":
                _tts_sarvam(text, out_path, voice=voice, lang=lang)
                return "sarvam"
            if cand == "edge":
                _tts_edge(text, out_path, voice=edge_voice or voice, lang=lang, rate=edge_rate)
                return "edge"
            if cand == "say":
                _tts_say(text, out_path, voice=voice)
                return "say"
        except Exception as e:
            print(f"[voices] {cand} failed: {_redact(str(e))}")
            last_err = e
            continue
    raise RuntimeError(f"All TTS backends failed: {_redact(str(last_err))}")


def load_voice_catalog(path: Optional[pathlib.Path] = None) -> dict:
    """Load config/voices.json catalog."""
    p = path or (ROOT / "config" / "voices.json")
    if not p.exists():
        return {"defaults": {}, "route_overrides": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def select_voice(lang: str = "hi-en", route_id: Optional[str] = None, client_tts: Optional[dict] = None) -> dict:
    """Select best ElevenLabs + Edge voice config for a language, route (R1..R9), and client override."""
    cat = load_voice_catalog()
    defaults = cat.get("defaults") or {}
    norm = (lang or "hi-en").lower()
    if norm not in defaults:
        norm = "hi" if norm.startswith("hi") else ("gu" if norm.startswith("gu") else ("en" if norm.startswith("en") else "hi-en"))
    base = dict(defaults.get(norm) or defaults.get("hi-en") or {})
    if route_id and route_id in (cat.get("route_overrides") or {}):
        ov = cat["route_overrides"][route_id]
        for k, v in ov.items():
            if k == "voice_settings" and isinstance(v, dict):
                base["voice_settings"] = {**(base.get("voice_settings") or {}), **v}
            elif v:
                base[k] = v
    if client_tts:
        for k in ("voice_id", "web_voice", "edge_voice", "edge_rate", "model_id"):
            if client_tts.get(k):
                base[k] = client_tts[k]
        if isinstance(client_tts.get("voice_settings"), dict):
            base["voice_settings"] = {**(base.get("voice_settings") or {}), **client_tts["voice_settings"]}
    base["model_id"] = eleven_model(lang, base.get("model_id"))
    return base
