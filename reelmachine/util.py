"""Paths, .env loading, redacted structured logging, subprocess + WAV helpers (stdlib + numpy only)."""
import datetime, json, os, pathlib, re, subprocess, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SECRET_NAMES = ("KEY", "TOKEN", "SECRET", "PASSWORD", "COOKIE")


def load_env(path=None):
    """Load .env into os.environ without overriding real environment variables."""
    p = pathlib.Path(path) if path else ROOT / ".env"
    if not p.exists():
        return
    for ln in p.read_text().splitlines():
        ln = ln.split("#", 1)[0].strip()
        if "=" in ln:
            k, v = ln.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def secret_values():
    return [v for k, v in os.environ.items() if v and len(v) >= 8 and any(s in k.upper() for s in SECRET_NAMES)]


def redact(text):
    text = str(text)
    for s in secret_values():
        text = text.replace(s, "***")
    return text


def today():
    return datetime.date.today().isoformat()


def log(client, event, **kw):
    """Append one structured JSON line to logs/<client>.jsonl (secrets redacted)."""
    (ROOT / "logs").mkdir(exist_ok=True)
    rec = {"ts": datetime.datetime.now().isoformat(timespec="seconds"), "event": event, **kw}
    line = redact(json.dumps(rec, ensure_ascii=False, default=str))
    with open(ROOT / "logs" / f"{client}.jsonl", "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(f"[{client}] {event}" + (" " + redact(json.dumps(kw, ensure_ascii=False, default=str)) if kw else ""))


def sh(*args, check=True):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"command failed ({r.returncode}): {' '.join(map(str, args[:4]))} ... {redact(r.stderr[-400:])}")
    return r


def probe(path):
    """ffprobe -> dict(width,height,fps,duration,has_audio)."""
    r = sh("ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path)
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    num, den = (v.get("r_frame_rate", "0/1") + "/1").split("/")[:2]
    return {"width": int(v.get("width", 0)), "height": int(v.get("height", 0)),
            "fps": round(float(num) / float(den or 1), 2) if float(den or 1) else 0.0,
            "duration": float(d["format"].get("duration", 0)), "has_audio": a is not None}


def read_wav(path):
    """Read 16-bit PCM WAV -> (float32 mono array, sample_rate)."""
    with wave.open(str(path), "rb") as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if sw != 2:
        raise ValueError("expected 16-bit PCM wav (convert with ffmpeg -c:a pcm_s16le)")
    a = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def write_wav(path, arr, sr=44100):
    a = np.clip(np.asarray(arr, dtype=np.float32), -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype("<i2").tobytes())


def read_json(path, default=None):
    p = pathlib.Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(path, obj):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    tmp.replace(p)  # atomic
