import json
import os
import pathlib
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
        "speaker": "VIKRAM",
        "voice_id": "iP95p4xoKVk53GoZ742B",
        "voice_name": "Chris - Charming, Down-to-Earth",
        "text": "साल खत्म होने वाला है, और मैं अभी भी पर्ची और मिस हुए व्हाट्सऐप में फंसा हूँ!",
        "caption": "Saal khatam hone wala hai, aur main abhi bhi parchi aur missed WhatsApp mein phansa hoon!",
    },
    {
        "id": 1,
        "speaker": "MEERA",
        "voice_id": "cgSgspJ2msm6clMCkdW9",
        "voice_name": "Jessica - Playful, Bright, Warm",
        "text": "अरे दो हज़ार सत्ताईस में चार अलग वेंडर नहीं, एक स्मार्ट सिस्टम चाहिए!",
        "caption": "Arre 2027 mein 4 alag vendor nahi, ek smart system chahiye!",
    },
    {
        "id": 2,
        "speaker": "MEERA",
        "voice_id": "cgSgspJ2msm6clMCkdW9",
        "voice_name": "Jessica - Playful, Bright, Warm",
        "text": "वेबसाइट, एआई चैटबॉट, सीआरएम और ऐड्स... सब एक ही जगह, वेब विज़र्ड पर!",
        "caption": "Website, AI chatbot, CRM aur Ads... sab ek hi jagah, Web Wizard par!",
    },
    {
        "id": 3,
        "speaker": "VIKRAM",
        "voice_id": "iP95p4xoKVk53GoZ742B",
        "voice_name": "Chris - Charming, Down-to-Earth",
        "text": "वाह! अब ऑर्डर भी ऑटो-बुक, और बिज़नेस भी लाइव!",
        "caption": "Wah! Ab orders bhi auto-book, aur business bhi LIVE!",
    },
    {
        "id": 4,
        "speaker": "WEB WIZARD",
        "voice_id": "TX3LPaxmHKxFdv7VOQHJ",
        "voice_name": "Liam - Energetic, Social Media Creator",
        "text": "इस नए साल, सिर्फ़ मेहनत नहीं, सिस्टम से ग्रो करो! वेब विज़र्ड की तरफ़ से, हैप्पी न्यू इयर दो हज़ार सत्ताईस!",
        "caption": "Iss naye saal, sirf mehnat nahi, system se grow karo! Web Wizard ki taraf se, Happy New Year 2027!",
    },
]


def probe_duration(path: pathlib.Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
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
        synth_elevenlabs_v3(item["text"], item["voice_id"], mp3, api_key)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(mp3),
                "-af", "silenceremove=start_periods=1:start_threshold=-55dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-60dB:detection=peak,areverse",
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
        print(f"[{i}] {item['speaker']} ({dur:.2f}s): {item['caption']}")
        time.sleep(0.3)

    (OUT_DIR / "lines.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
