import json
import os
import pathlib
import shutil
import subprocess
import time
import requests

OUT_DIR = pathlib.Path(__file__).resolve().parent
ROOT = OUT_DIR.parents[2]


def load_env():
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


LINES = [
    {
        "id": 0,
        "speaker": "Rohan",
        "voice_id": "iP95p4xoKVk53GoZ742B",
        "voice_name": "Chris - Charming, Down-to-Earth",
        "text": "ग्यारह बजकर अट्ठावन मिनट हो गए। शायद ये आइडिया अगले साल ही लॉन्च करें?",
        "caption": "11:58 PM ho gaye... shayad agle saal launch karein?",
    },
    {
        "id": 1,
        "speaker": "Ananya",
        "voice_id": "cgSgspJ2msm6clMCkdW9",
        "voice_name": "Jessica - Playful, Bright, Warm",
        "text": "पागल है क्या? पूरा साल इसी दिन का इंतज़ार किया था! आज नहीं, तो फिर कभी नहीं!",
        "caption": "Pagal hai kya? Poora saal isi din ka wait kiya tha! Aaj nahi, toh phir kabhi nahi!",
    },
    {
        "id": 2,
        "speaker": "Rohan",
        "voice_id": "iP95p4xoKVk53GoZ742B",
        "voice_name": "Chris - Charming, Down-to-Earth",
        "text": "बात तो सही है। चलो... तीन, दो, एक!",
        "caption": "Baat toh sahi hai. Chalo... 3, 2, 1!",
        "reuse_file": "el_test_2.mp3",
    },
    {
        "id": 3,
        "speaker": "Ananya",
        "voice_id": "cgSgspJ2msm6clMCkdW9",
        "voice_name": "Jessica - Playful, Bright, Warm",
        "text": "हो गया लाइव! इस साल आपका हर सपना दुनिया के सामने आए।",
        "caption": "Ho gaya LIVE! Iss saal aapka har sapna duniya ke saamne aaye.",
    },
    {
        "id": 4,
        "speaker": "Rohan",
        "voice_id": "iP95p4xoKVk53GoZ742B",
        "voice_name": "Chris - Charming, Down-to-Earth",
        "text": "वेब विज़र्ड की तरफ़ से, हैप्पी न्यू इयर दो हज़ार सत्ताईस!",
        "caption": "Web Wizard ki taraf se, Happy New Year 2027!",
    },
]


def probe_duration(path: pathlib.Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "csv=p=0", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def synth_elevenlabs_v3(text: str, voice_id: str, out_mp3: pathlib.Path, api_key: str):
    payload = {
        "text": text,
        "model_id": "eleven_v3",
        "language_code": "hi",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.78,
            "style": 0.45,
            "use_speaker_boost": True,
        },
    }
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128"
    headers = {"xi-api-key": api_key, "content-type": "application/json", "accept": "audio/mpeg"}
    for attempt in range(3):
        r = requests.post(url, json=payload, headers=headers, timeout=60)
        if r.status_code == 200 and len(r.content) > 1000:
            out_mp3.write_bytes(r.content)
            return
        if r.status_code in (429, 500, 502, 503, 504) and attempt < 2:
            time.sleep(2 ** attempt)
            continue
        raise RuntimeError(f"ElevenLabs API error {r.status_code}: {r.text[:300]}")


def main():
    load_env()
    api_key = os.environ.get("ELEVEN_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ELEVEN_API_KEY not set in .env")

    manifest = []
    for item in LINES:
        i = item["id"]
        mp3 = OUT_DIR / f"{i}.mp3"
        wav = OUT_DIR / f"{i}.wav"

        reuse = item.get("reuse_file")
        if reuse and (OUT_DIR / reuse).exists():
            shutil.copy2(OUT_DIR / reuse, mp3)
            (OUT_DIR / reuse).unlink(missing_ok=True)
        else:
            synth_elevenlabs_v3(item["text"], item["voice_id"], mp3, api_key)

        # Convert to 48kHz mono wav, gently trimming leading/trailing silence & overly long gaps > 0.30s
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(mp3),
                "-af", "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.30:stop_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                "-ar", "48000", "-ac", "1", str(wav),
            ],
            check=True,
        )
        dur = probe_duration(wav)
        manifest.append({
            "id": i,
            "speaker": item["speaker"],
            "voice_id": item["voice_id"],
            "voice_name": item["voice_name"],
            "model_id": "eleven_v3",
            "text": item["text"],
            "caption": item["caption"],
            "wav": wav.name,
            "mp3": mp3.name,
            "duration": round(dur, 3),
        })
        print(f"[{i}] {item['speaker']} ({item['voice_name']}, {dur:.2f}s): {item['caption']}")
        time.sleep(0.3)

    (OUT_DIR / "lines.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
