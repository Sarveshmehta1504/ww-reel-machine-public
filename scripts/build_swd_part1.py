#!/usr/bin/env python3
"""Build "Software Wala Din" - Part 1 episode JSON and -14 LUFS Hindi audio mix."""
from __future__ import annotations

import json
import math
import pathlib
import struct
import subprocess
import sys
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "runs" / "swd-part1"
OUT_DIR.mkdir(parents=True, exist_ok=True)

STOPS = {
    "stop1": {"id": "textiles", "wallColor": 0xf2c94c, "accentColor": 0xd97706, "signText": "SHAH TEXTILES"},
    "stop2": {"id": "clinic", "wallColor": 0x4fd1b5, "accentColor": 0x0f766e, "signText": "CARE CLINIC"},
    "stop3": {"id": "garage", "wallColor": 0x3b3f8f, "accentColor": 0x1e293b, "signText": "SALIM AUTO GARAGE"},
    "stop4": {"id": "coaching", "wallColor": 0xf2994a, "accentColor": 0xc2410c, "signText": "BRIGHT COACHING"},
}

SHOTS_SPEC = [
    {
        "scene": "bike_chase",
        "min_dur": 3.8,
        "hindi": "अपना बनाया कस्टम सॉफ्टवेयर लेकर निकला।",
        "hinglish": "Apna banaya custom software lekar nikla.",
        "hook": "APNA BANAYA **CUSTOM SOFTWARE** lekar nikla",
        "chip": "AHMEDABAD - PEHLA DIN",
        "dots": [0, 0, 0, 0],
        "sfx": "engine",
        "rate": "+22%",
    },
    {
        "scene": "karan_wave",
        "min_dur": 3.8,
        "hindi": "चार दुकानें। एक दिन। देखते हैं कितनी डील होती है।",
        "hinglish": "Chaar dukaanein. Ek din. Dekhte hain kitni deal hoti hai.",
        "hook": "**4 DUKAAN.** Ek din.",
        "chip": "AHMEDABAD - PEHLA DIN",
        "dots": [0, 0, 0, 0],
        "sfx": "whoosh",
        "rate": "+22%",
    },
    {
        "scene": "stop1_intro",
        "min_dur": 4.2,
        "hindi": "रमेश भाई बोले, हमारा काम रजिस्टर से बढ़िया चल रहा है।",
        "hinglish": "Ramesh bhai bole, Hamara kaam register se badhiya chal raha hai.",
        "hook": "\"Hamara kaam **REGISTER** se badhiya\"",
        "chip": "DUKAAN 1/4",
        "dots": [1, 0, 0, 0],
        "overlay": {"type": "bubble", "text": "\"Register se badhiya chal raha hai\""},
        "sfx": "pen",
        "rate": "+20%",
    },
    {
        "scene": "stop1_stamp",
        "min_dur": 3.2,
        "hindi": "पहली दुकान, सीधा ना।",
        "hinglish": "Pehli dukaan, seedha na.",
        "hook": "**PEHLI DUKAAN.** Seedha na.",
        "chip": "DUKAAN 1/4",
        "dots": [2, 0, 0, 0],
        "overlay": {"type": "stamp", "text": "ZAROORAT NAHI X", "color": "red"},
        "sfx": "stamp",
        "rate": "+10%",
    },
    {
        "scene": "bike_street_2",
        "min_dur": 3.3,
        "hindi": "मायूस नहीं हुआ। दूसरी दुकान चला गया।",
        "hinglish": "Mayoos nahi hua. Doosri dukaan chala gaya.",
        "hook": "Mayoos nahi hua",
        "chip": "DUKAAN 2/4",
        "dots": [2, 0, 0, 0],
        "sfx": "blip",
        "rate": "+22%",
    },
    {
        "scene": "stop2_intro",
        "min_dur": 3.8,
        "hindi": "नेहा बोलीं, हमारी सारी एंट्री एक्सेल में हैं।",
        "hinglish": "Neha bolin, Hamari saari entry Excel mein hain.",
        "hook": "\"Sab **EXCEL** mein hai\"",
        "chip": "DUKAAN 2/4",
        "dots": [2, 1, 0, 0],
        "overlay": {"type": "bubble", "text": "\"Saari entry Excel mein hain\""},
        "sfx": "keys",
        "rate": "+20%",
    },
    {
        "scene": "stop2_phone",
        "min_dur": 4.2,
        "hindi": "मैंने दिखाया, मरीज़ों को रिमाइंडर अपने आप जाएगा।",
        "hinglish": "Maine dikhaya, mareezon ko reminder apne aap jayega.",
        "hook": "Patient ko **REMINDER** apne aap",
        "chip": "DUKAAN 2/4",
        "dots": [2, 1, 0, 0],
        "overlay": {
            "type": "phone_card",
            "title": "Care Clinic - WhatsApp Bot",
            "line1": "Kal 10:30 AM appointment reminder",
            "badge": "AUTO SENT",
        },
        "sfx": "ui",
        "rate": "+22%",
    },
    {
        "scene": "stop2_stamp",
        "min_dur": 3.4,
        "hindi": "उन्होंने कहा, बाद में बात करते हैं।",
        "hinglish": "Unhone kaha, Baad mein baat karte hain.",
        "hook": "**BAAD MEIN**",
        "chip": "DUKAAN 2/4",
        "dots": [2, 3, 0, 0],
        "overlay": {"type": "stamp", "text": "BAAD MEIN", "color": "amber"},
        "sfx": "tick",
        "rate": "+10%",
    },
    {
        "scene": "stop3_intro",
        "min_dur": 3.5,
        "hindi": "सलीम भाई ने तो सुना ही नहीं।",
        "hinglish": "Salim bhai ne to suna hi nahi.",
        "hook": "Salim bhai ne **suna hi nahi**",
        "chip": "DUKAAN 3/4",
        "dots": [2, 3, 1, 0],
        "sfx": "rev",
        "rate": "+22%",
    },
    {
        "scene": "stop3_alert",
        "min_dur": 3.8,
        "hindi": "फिर स्क्रीन पर दिखा, टायर सिर्फ़ तीन बचे हैं।",
        "hinglish": "Phir screen par dikha, Tyre sirf teen bache hain.",
        "hook": "\"Tyre sirf **3 BACHE**\"",
        "chip": "DUKAAN 3/4",
        "dots": [2, 3, 1, 0],
        "overlay": {"type": "alert_card", "text": "TYRE: 3 BACHE"},
        "sfx": "alert",
        "rate": "+20%",
    },
    {
        "scene": "stop3_win",
        "min_dur": 4.2,
        "hindi": "वो बोले, ये तो मुझे पता ही नहीं था! कल डेमो दो।",
        "hinglish": "Wo bole, Ye to mujhe pata hi nahi tha! Kal demo do.",
        "hook": "**\"KAL DEMO DO\"**",
        "chip": "DUKAAN 3/4",
        "dots": [2, 3, 4, 0],
        "overlay": {"type": "green_card", "text": "KAL DEMO OK"},
        "sfx": "win",
        "rate": "+22%",
    },
    {
        "scene": "bike_dusk",
        "min_dur": 3.4,
        "hindi": "शाम हो गई। आख़िरी दुकान बाकी थी।",
        "hinglish": "Shaam ho gayi. Aakhiri dukaan baaki thi.",
        "hook": "**AAKHRI DUKAAN**",
        "chip": "SHAAM",
        "dots": [2, 3, 4, 0],
        "sfx": "piano",
        "rate": "+18%",
    },
    {
        "scene": "stop4_intro",
        "min_dur": 4.2,
        "hindi": "मिसेज़ पटेल बोलीं, फ़ीस का हिसाब रात तक चलता है।",
        "hinglish": "Mrs. Patel bolin, Fees ka hisaab raat tak chalta hai.",
        "hook": "\"Fees ka hisaab **RAAT TAK**\"",
        "chip": "DUKAAN 4/4",
        "dots": [2, 3, 4, 1],
        "overlay": {"type": "bubble", "text": "\"Fees ka hisaab raat tak chalta hai\""},
        "sfx": "keys",
        "rate": "+20%",
    },
    {
        "scene": "stop4_phone",
        "min_dur": 4.2,
        "hindi": "मैंने दिखाया, रसीद और रिमाइंडर अपने आप।",
        "hinglish": "Maine dikhaya, raseed aur reminder apne aap.",
        "hook": "**RECEIPT + REMINDER** auto",
        "chip": "DUKAAN 4/4",
        "dots": [2, 3, 4, 1],
        "overlay": {
            "type": "phone_card",
            "title": "Bright Coaching - Auto Fee",
            "line1": "Fee Receipt #402 + Parent Reminder",
            "badge": "AUTO SENT",
        },
        "sfx": "ui",
        "rate": "+22%",
    },
    {
        "scene": "stop4_quote",
        "min_dur": 4.5,
        "hindi": "मैंने कहा, पहले डेमो, फिर आपके काम के हिसाब से कोट।",
        "hinglish": "Maine kaha, pehle demo, phir aapke kaam ke hisaab se quote.",
        "hook": "Pehle **DEMO**, phir quote",
        "chip": "DUKAAN 4/4",
        "dots": [2, 3, 4, 1],
        "overlay": {"type": "bubble", "text": "\"Pehle demo, phir aapke kaam ka quote\""},
        "sfx": "bell",
        "rate": "+20%",
    },
    {
        "scene": "stop4_win",
        "min_dur": 3.4,
        "hindi": "उन्होंने कहा, ठीक है, बनाओ।",
        "hinglish": "Unhone kaha, Theek hai, banao.",
        "hook": "**\"HAAN, BANAO\"**",
        "chip": "DUKAAN 4/4",
        "dots": [2, 3, 4, 4],
        "overlay": {"type": "green_card", "text": "HAAN ✓"},
        "sfx": "win",
        "rate": "+18%",
    },
    {
        "scene": "scoreboard",
        "min_dur": 4.8,
        "hindi": "आज का हिसाब: एक ना, एक बाद में, एक डेमो, एक डील।",
        "hinglish": "Aaj ka hisaab: ek na, ek baad mein, ek demo, ek deal.",
        "hook": "**AAJ KA HISAAB**",
        "chip": "AAJ KA HISAAB",
        "dots": [2, 3, 4, 4],
        "overlay": {"type": "scoreboard"},
        "sfx": "tick",
        "rate": "+18%",
    },
    {
        "scene": "golden_hour",
        "min_dur": 4.8,
        "hindi": "कस्टम सॉफ्टवेयर बेचना आसान नहीं। पर जहाँ काम समझ आया, वहाँ बात बनी।",
        "hinglish": "Custom software bechna aasaan nahi. Par jahan kaam samjha, wahan baat bani.",
        "hook": "Jahan kaam samjha, wahan **BAAT BANI**",
        "chip": "SHAAM",
        "dots": [2, 3, 4, 4],
        "sfx": "pad",
        "rate": "+8%",
    },
    {
        "scene": "end_card",
        "min_dur": 4.2,
        "hindi": "आपके बिज़नेस का कस्टम सॉफ्टवेयर? कमेंट में लिखिए, सॉफ्टवेयर।",
        "hinglish": "Aapke business ka custom software? Comment mein likhiye, software.",
        "hook": "**COMMENT KARO: SOFTWARE**",
        "chip": "WEB WIZARD",
        "dots": [2, 3, 4, 4],
        "overlay": {"type": "end_card"},
        "sfx": "logo",
        "rate": "+18%",
    },
]


def probe_dur(p: pathlib.Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return float(out or 0.5)


def synth_eleven_batch(specs: list[dict], tts_dir: pathlib.Path, voice_name: str = "Adii") -> list[float]:
    """Synthesize all missing shot MP3s using a single ElevenLabs Web session, then trim/convert to WAV."""
    import time
    sys.path.insert(0, str(ROOT))
    import eleven_web

    missing = []
    for idx, spec in enumerate(specs):
        mp3_path = tts_dir / f"shot_{idx+1:02d}.mp3"
        wav_path = mp3_path.with_suffix(".wav")
        if not wav_path.exists():
            missing.append((idx, spec["hindi"], mp3_path, wav_path))

    if missing:
        subprocess.run(["pkill", "-f", "[e]leven_chrome_profile"], check=False)
        time.sleep(1.0)
        sess = eleven_web.ElevenSession(headless=False, account=2)
        try:
            sess.open_editor()
            pg = sess.page
            pg.wait_for_selector('[data-testid*="voice" i]', timeout=15000)
            time.sleep(1.5)
            lbl, btn = sess.current_voice_label()
            if not (lbl and voice_name.lower() in lbl.lower()):
                btn.click()
                time.sleep(1.5)
                dlg = pg.locator('[role="dialog"], [data-radix-popper-content-wrapper]').last
                inp = dlg.locator('input[placeholder*="Search" i]').first
                inp.wait_for(state="visible", timeout=8000)
                inp.fill(voice_name)
                time.sleep(2.0)
                b = dlg.locator(f'button[aria-label*="Select {voice_name}" i]').first
                if not b.count():
                    b = dlg.locator('button:has-text("Use")').first
                b.scroll_into_view_if_needed()
                b.click(force=True)
                time.sleep(1.5)
                if dlg.is_visible():
                    pg.keyboard.press("Escape")
                    time.sleep(1.0)
            lbl2, _ = sess.current_voice_label()
            if lbl2 and voice_name.lower() not in lbl2.lower():
                raise RuntimeError(f"Voice mismatch: wanted {voice_name}, got {lbl2}")
            sess.ready_voice = voice_name

            for idx, text, mp3_path, wav_path in missing:
                print(f"[ElevenLabs {voice_name}] Synthesizing shot {idx+1}/{len(specs)}: {text}")
                sess.speak(text, str(mp3_path), voice=voice_name)
                subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-y", "-i", str(mp3_path),
                        "-af", "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,areverse",
                        "-ar", "44100", "-ac", "1", str(wav_path),
                    ],
                    check=True,
                )
                d = probe_dur(wav_path)
                if d > 8.5:
                    wav_path.unlink(missing_ok=True)
                    raise RuntimeError(f"Shot {idx+1} audio too long ({d:.2f}s > 8.5s); aborted to prevent corrupted clip.")
        finally:
            sess.close()

    return [probe_dur((tts_dir / f"shot_{idx+1:02d}.wav")) / 1.05 for idx in range(len(specs))]


def generate_music_and_sfx(total_dur: float, shots: list[dict], out_wav: pathlib.Path) -> None:
    sr = 44100
    n = int(total_dur * sr)
    buf = [0.0] * n

    def add_tone(t0: float, dur: float, hz: float, amp: float, slide: float = 0.0) -> None:
        i0 = int(t0 * sr)
        m = int(dur * sr)
        for j in range(m):
            idx = i0 + j
            if idx >= n:
                break
            x = j / m
            env = min(1.0, j / 120.0) * ((1.0 - x) ** 2.2)
            ph = 2.0 * math.pi * (hz + slide * x * 0.5) * (j / sr)
            buf[idx] += amp * env * (math.sin(ph) + 0.18 * math.sin(2.0 * ph))

    # Upbeat light-percussion loop for shots 1-11 (before dusk), softer warm pad from shot 12 onward
    dusk_at = shots[11]["at"]
    steps = int(total_dur * 4)
    for i in range(steps):
        t = i / 4.0
        if t < dusk_at:
            root = [293.66, 220.0, 246.94, 196.0][(i // 8) % 4]
            semi = [0, 7, 12, 16, 12, 7, 16, 19][i % 8]
            add_tone(t, 0.32, root * (2.0 ** (semi / 12.0)), 0.055)
            if i % 2 == 0:
                add_tone(t, 0.14, 105.0, 0.09, -85.0)
        else:
            if i % 8 == 0:
                root = [220.0, 196.0, 261.63, 174.61][(i // 8) % 4]
                add_tone(t, 1.9, root, 0.05)
                add_tone(t, 1.9, root * 1.5, 0.035)

    # SFX stings per shot
    for s in shots:
        at = s["at"]
        sfx = s.get("sfx")
        if sfx == "whoosh":
            add_tone(at, 0.35, 320.0, 0.11, 520.0)
        elif sfx == "stamp":
            add_tone(at + 0.05, 0.22, 110.0, 0.24, -75.0)
        elif sfx == "alert":
            add_tone(at + 0.05, 0.16, 980.0, 0.15)
            add_tone(at + 0.24, 0.16, 1180.0, 0.15)
        elif sfx in ("win", "logo"):
            for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
                add_tone(at + k * 0.07, 0.32, f, 0.12)
        elif sfx in ("ui", "bell", "tick", "blip"):
            add_tone(at + 0.04, 0.18, 880.0 if sfx == "ui" else 740.0, 0.10)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        raw = bytearray()
        for v in buf:
            clamped = max(-0.98, min(0.98, v))
            raw += struct.pack("<h", int(clamped * 32767))
        wf.writeframes(bytes(raw))


def main() -> None:
    tts_dir = OUT_DIR / "tts_eleven"
    tts_dir.mkdir(parents=True, exist_ok=True)
    durations = synth_eleven_batch(SHOTS_SPEC, tts_dir, voice_name="Adii")

    shots = []
    words = []
    cursor = 0.0

    for idx, spec in enumerate(SHOTS_SPEC):
        mp3_path = tts_dir / f"shot_{idx+1:02d}.mp3"
        clip_dur = durations[idx]
        shot_dur = max(spec["min_dur"] * 0.9, clip_dur + 0.25)

        toks = spec["hinglish"].split()
        if toks:
            step = clip_dur / len(toks)
            for j, tok in enumerate(toks):
                words.append([round(cursor + 0.15 + j * step, 3), round(cursor + 0.15 + (j + 1) * step, 3), tok])

        shot_obj = {
            "at": round(cursor, 3),
            "scene": spec["scene"],
            "chip": spec["chip"],
            "dots": spec["dots"],
            "hook": spec["hook"],
            "sfx": spec["sfx"],
            "voice_at": round(cursor + 0.15, 3),
            "voice_wav": str(mp3_path.with_suffix(".wav")),
        }
        if "overlay" in spec:
            shot_obj["overlay"] = spec["overlay"]
        shots.append(shot_obj)
        cursor += shot_dur

    total_dur = round(cursor, 3)
    print(f"Total duration: {total_dur}s across {len(shots)} shots")

    # Build combined voice track
    voice_wav = OUT_DIR / "voice_track.wav"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono:d={total_dur}"]
    filt = []
    mix_ins = ["[0:a]"]
    for i, s in enumerate(shots, start=1):
        cmd += ["-i", s["voice_wav"]]
        ms = int(round(s["voice_at"] * 1000))
        filt.append(f"[{i}:a]atempo=1.05,adelay={ms}|{ms}[v{i}]")
        mix_ins.append(f"[v{i}]")
    filt.append(f"{''.join(mix_ins)}amix=inputs={len(mix_ins)}:normalize=0[vout]")
    cmd += ["-filter_complex", ";".join(filt), "-map", "[vout]", "-t", str(total_dur), "-ar", "44100", "-ac", "1", str(voice_wav)]
    subprocess.run(cmd, check=True)

    # Generate music+SFX bed, duck 15 dB under voice, loudnorm to -14 LUFS
    bed_wav = OUT_DIR / "bed.wav"
    generate_music_and_sfx(total_dur, shots, bed_wav)

    final_wav = OUT_DIR / "audio.wav"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(voice_wav),
            "-i", str(bed_wav),
            "-filter_complex",
            "[1:a][0:a]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=250:makeup=1,volume=-6dB[ducked];"
            "[0:a][ducked]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
            "-map", "[out]", "-t", str(total_dur), "-ar", "44100", "-ac", "1", str(final_wav),
        ],
        check=True,
    )

    plan = {
        "title": "Web Wizard - Software Wala Din (Part 1)",
        "duration": total_dur,
        "logoPath": str(ROOT / "assets" / "tm_logo.png"),
        "stops": STOPS,
        "shots": [{k: v for k, v in s.items() if k not in ("voice_at", "voice_wav")} for s in shots],
        "words": words,
    }
    plan_path = OUT_DIR / "swd_part1.json"
    plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Wrote plan:", plan_path)
    print("Wrote audio:", final_wav)


if __name__ == "__main__":
    main()
