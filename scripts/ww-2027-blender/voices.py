#!/usr/bin/env python3
"""Generate pro Hindi dialogue takes for Web Wizard 2027 Blender reel via ElevenLabs Web (Account 3)."""
import json
import os
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent / "dialogue"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))

import eleven_web  # noqa: E402

# Grouped so voice switches happen cleanly once per voice.
# Captions use | for 2-line breaks and *word* for yellow keyword highlights.
LINES = [
    {
        "id": 0,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "क्या सिर्फ़ पाँच मिनट में पचास हज़ार बर्बाद हो सकते हैं? देखिए साल के आख़िरी दिन पुलिस स्टेशन में क्या हुआ!",
        "cap": "Kya sirf *5 minute* mein|*₹50,000 barbaad* ho sakte hain?",
    },
    {
        "id": 1,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "चार हज़ार कस्टमर्स गायब होने पर शर्मा जी पुलिस स्टेशन पहुँचे।",
        "cap": "*4,000 customers gayab* hone par|Sharma ji police station pahunche.",
    },
    {
        "id": 2,
        "speaker": "SHARMA",
        "voice": "Adii",
        "text": "इंस्पेक्टर साहब, बारह बजने वाले हैं! मेरा पचास हज़ार का ऑर्डर चोरी हो गया!",
        "cap": "Inspector sahab, *12 bajne wale* hain!|Mera *₹50,000 ka order* chori ho gaya!",
    },
    {
        "id": 3,
        "speaker": "INSPECTOR",
        "voice": "Vikram S",
        "text": "आख़िरी बार कहाँ देखा था?",
        "cap": "Aakhri baar *kahaan* dekha tha?",
    },
    {
        "id": 4,
        "speaker": "SHARMA",
        "voice": "Adii",
        "text": "फ़ोन पे दिखाता हूँ... लोड हो रहा है! सर आपके थाने का वाई-फ़ाई वीक है क्या? पासवर्ड देना!",
        "cap": "*Loading...* Sir aapke thaane ka|*Wi-Fi weak* hai kya? Password dena!",
    },
    {
        "id": 5,
        "speaker": "INSPECTOR",
        "voice": "Vikram S",
        "text": "हर कस्टमर को थाने का वाई-फ़ाई मैं दूँगा?",
        "cap": "Har customer ko thaane ka|*Wi-Fi main doonga?*",
    },
    {
        "id": 6,
        "speaker": "ROHAN",
        "voice": "Ayush M",
        "text": "पापा! पच्चीस एमबी की वीडियो और बिना चैटबॉट की वेबसाइट! मोबाइल पे खुलने में बारह सेकंड लग रहे हैं!",
        "cap": "Papa! *25 MB ki video* aur bina chatbot!|Mobile pe *12 second* lag rahe hain!",
    },
    {
        "id": 7,
        "speaker": "SHARMA",
        "voice": "Adii",
        "text": "अरे मैंने तो बीस हज़ार दिए थे वीडियो लगवाने के!",
        "cap": "Maine toh *₹20,000* diye the|video lagwane ke!",
    },
    {
        "id": 8,
        "speaker": "ROHAN",
        "voice": "Ayush M",
        "text": "दो हज़ार सत्ताईस में चार अलग वेंडर नहीं, वेब विज़र्ड का एक स्मार्ट सिस्टम लगाइए! फ़ास्ट वेबसाइट, एआई चैटबॉट और लाइव ट्रैकिंग, सब एक जगह!",
        "cap": "*2027* mein 4 vendor nahi,|*Web Wizard* ka smart system! Sab ek jagah!",
    },
    {
        "id": 9,
        "speaker": "SHARMA",
        "voice": "Adii",
        "text": "अरे वाह! ऑर्डर कन्फ़र्म!",
        "cap": "Arre waah! *Order confirm!*",
    },
    {
        "id": 10,
        "speaker": "INSPECTOR",
        "voice": "Vikram S",
        "text": "केस बंद!",
        "cap": "*Case closed!*",
    },
    {
        "id": 11,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "इस नए साल, सिर्फ़ मेहनत नहीं, सिस्टम से ग्रो करो! वेब विज़र्ड की तरफ़ से, हैप्पी न्यू ईयर दो हज़ार सत्ताईस!",
        "cap": "Iss naye saal, *system se grow karo!*|Web Wizard ki taraf se, *Happy New Year 2027!*",
    },
]


def probe_duration(path: pathlib.Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            text=True,
        ).strip()
    )


def pick_voice_v4(s, short_name: str):
    pg = s.page
    # Read currently active speaker pill or right-hand Voice button
    for sel in [
        'button[data-testid="tts-voice-selector"]:visible',
        'button:has-text(" - "):visible',
    ]:
        btn = pg.locator(sel).first
        if btn.count() and btn.is_visible():
            cur = (btn.inner_text() or "").strip()
            if short_name.lower() in cur.lower():
                s.ready_voice = short_name
                return
            btn.click()
            pg.wait_for_timeout(1200)
            break
    else:
        raise RuntimeError("Could not locate voice selector button")

    dlg = pg.locator('[role="dialog"], [data-radix-popper-content-wrapper]').last
    row = dlg.get_by_text(short_name, exact=False).first
    if not row.is_visible(timeout=2000):
        inp = dlg.locator('input[placeholder*="Search" i]').first
        if inp.is_visible():
            inp.fill(short_name)
            pg.wait_for_timeout(1500)
        row = dlg.get_by_text(short_name, exact=False).first
    row.click()
    pg.wait_for_timeout(1400)
    # Close dialog if still open
    if dlg.is_visible():
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)
    s.ready_voice = short_name


def postprocess_wav(raw_mp3: pathlib.Path, out_wav: pathlib.Path, speaker: str):
    # Subtle warm chest EQ + pitch shift (-4%) on SHARMA so Adii sounds slightly older/distinct from Rohan
    if speaker == "SHARMA":
        af = (
            "silenceremove=start_periods=1:start_threshold=-52dB:detection=peak,"
            "areverse,silenceremove=start_periods=1:start_threshold=-55dB:detection=peak,areverse,"
            "asetrate=44100*0.955,aresample=48000,atempo=1.047,"
            "highpass=f=75,acompressor=threshold=0.14:ratio=2.4:attack=8:release=85"
        )
    else:
        af = (
            "silenceremove=start_periods=1:start_threshold=-52dB:detection=peak,"
            "areverse,silenceremove=start_periods=1:start_threshold=-55dB:detection=peak,areverse,"
            "highpass=f=75,acompressor=threshold=0.14:ratio=2.4:attack=8:release=85"
        )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw_mp3), "-af", af, "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
    )


def main():
    pending = [ln for ln in LINES if not (OUT / f"{ln['id']}.mp3").exists()]
    print(f"Pending takes: {len(pending)} / {len(LINES)}", flush=True)
    if pending:
        # Group by voice so we minimize switches
        pending_sorted = sorted(pending, key=lambda x: (x["voice"], x["id"]))
        s = eleven_web.get_session(account=3)
        try:
            s.open_editor()
            s.page.set_viewport_size({"width": 1450, "height": 950})
            s.page.wait_for_timeout(2000)
            rem = re.findall(r"([0-9,]+)\s+credits remaining", s.page.locator("body").inner_text(), re.I)
            print("ElevenLabs Account 3 credits:", rem, flush=True)

            # Paste full line directly for reliable Hindi Devanagari entry
            eleven_web._human_type = lambda page, loc, txt: (loc.focus(), page.keyboard.insert_text(txt))

            for ln in pending_sorted:
                mp3 = OUT / f"{ln['id']}.mp3"
                pick_voice_v4(s, ln["voice"])
                # Bypass eleven_web.select_voice since pick_voice_v4 handled v4 UI
                s.ready_voice = ln["voice"]
                print(f"Generating [{ln['id']}] {ln['speaker']} ({ln['voice']})...", flush=True)
                s.speak(ln["text"], str(mp3), voice=ln["voice"])
                print(f"  Saved {mp3.name} ({mp3.stat().st_size} bytes)", flush=True)
        finally:
            eleven_web.close_session()

    manifest = []
    for ln in LINES:
        mp3 = OUT / f"{ln['id']}.mp3"
        wav = OUT / f"{ln['id']}.wav"
        postprocess_wav(mp3, wav, ln["speaker"])
        dur = probe_duration(wav)
        manifest.append({**ln, "mp3": mp3.name, "wav": wav.name, "duration": round(dur, 3)})
        print(f"[{ln['id']:2d}] {ln['speaker']:9s} ({ln['voice']:8s}) {dur:5.2f}s | {ln['cap']}", flush=True)

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print("Wrote", OUT / "manifest.json")


if __name__ == "__main__":
    main()
