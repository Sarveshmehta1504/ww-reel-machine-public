#!/usr/bin/env python3
"""Generate Hindi/Hinglish dialogue & narration via ElevenLabs Web Account 3 (9,041 credits)."""
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = HERE / "dialogue"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO))

import eleven_web  # noqa: E402

# Crisp Devanagari Hindi + natural English tech terms for authentic ElevenLabs pronunciation.
# Short English captions match the DhmzwdPOrpg viral style (no em dashes).
LINES = [
    {
        "id": 0,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "खाली ग्लास काउंटर। ज़ीरो बिलिंग। फिर सिर्फ़ छह सौ रुपये की एक वेलवेट ट्रे ने इसकी कमाई तीन गुना कर दी!",
        "cap": "Empty counter.|*₹600 tray.*|*3x income!*",
    },
    {
        "id": 1,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "एक ही मार्केट गली। दो मोबाइल दुकान। सेम फ़ोन। सेम एम आर पी।",
        "cap": "Same street.|Same phones.|*Same price.*",
    },
    {
        "id": 2,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "करण ने आठ लाख रुपये लगाए निऑन लाइट्स, लॉक्ड ग्लास और दो हज़ार ऑफ़ के बोर्ड पर।",
        "cap": "*₹8 lakh* showroom|FLAT *₹2,000 OFF*",
    },
    {
        "id": 3,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "सुरेश जी ने सिर्फ़ छह सौ रुपये में तीन वेलवेट ट्रे और एक छोटा स्टैंड बनवाया: ट्राई इट सिक्सटी सेकंड्स।",
        "cap": "Suresh spent *₹600*|3 velvet trays|*TRY IT 60 SEC.*",
    },
    {
        "id": 4,
        "speaker": "KARAN",
        "voice": "Adii",
        "text": "अरे सुरेश! पहले कस्टमर तो बुला! ये खुली ट्रे से चोर फ़ोन ले जाएगा!",
        "cap": "First get customers!|Thieves will take it!",
    },
    {
        "id": 5,
        "speaker": "SURESH",
        "voice": "Vikram S",
        "text": "तू अपना डिस्काउंट बेच करण। कल देखते हैं।",
        "cap": "You sell discounts.|*Watch tomorrow.*",
    },
    {
        "id": 6,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "अगली शाम, एक कपल करण के शोरूम पर रुका। शीशे के पीछे फ़ोन लॉक था। सेल्समैन सर पे खड़ा था।",
        "cap": "Locked glass.|Pushy salesman.",
    },
    {
        "id": 7,
        "speaker": "PRIYA",
        "voice": "Sarah",
        "text": "चलो यार, ऑनलाइन देख लेंगे।",
        "cap": "Let's buy *online.*",
    },
    {
        "id": 8,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "फिर वो सुरेश की दुकान रुके। फ़ोन खुला था। किसी ने टोका नहीं।",
        "cap": "Open tray.|*Zero pressure.*",
    },
    {
        "id": 9,
        "speaker": "RAHUL",
        "voice": "Adii",
        "text": "यार, इसका कैमरा कितना मस्त है! भैया पैक कर दो! कवर, ग्लास और चार्जर भी दे दो!",
        "cap": "Pack it, bhaiya!|+ *₹1,000 Safe-Kit*",
    },
    {
        "id": 10,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "एक ग्राहक से पाँच हुए। और बाहर लाइन लग गई।",
        "cap": "One buyer became five.|*Line outside!*",
    },
    {
        "id": 11,
        "speaker": "KARAN",
        "voice": "Adii",
        "text": "तूने ऑनलाइन से सस्ता बेचा क्या? ये बिल बुक दिखा!",
        "cap": "Did you cut prices?|Show the bills!",
    },
    {
        "id": 12,
        "speaker": "SURESH",
        "voice": "Vikram S",
        "text": "एक रुपया भी डिस्काउंट नहीं दिया भाई।",
        "cap": "*₹0 discount.*",
    },
    {
        "id": 13,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "इसे कहते हैं एंडोवमेंट इफ़ेक्ट। जब तक फ़ोन शीशे के पीछे है, वो दुकान का है। साठ सेकंड हाथ में आते ही दिमाग़ उसे अपना मान लेता है!",
        "cap": "*Endowment Effect*|Hold it 60 sec.|*Brain owns it!*",
    },
    {
        "id": 14,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "अब मैथ्स देखो। पहले तीन कस्टमर, अब नौ कस्टमर रोज़। एवरेज बिल बीस हज़ार, यानी एक लाख अस्सी हज़ार रोज़ की सेल!",
        "cap": "*3 -> 9* buyers/day|*₹1,80,000/day* sales",
    },
    {
        "id": 15,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "फ़ोन और एक्सेसरीज़ मिलाके एक हज़ार प्रॉफ़िट हर बायर पे। रोज़ नौ हज़ार! महीने का दो लाख सत्तर हज़ार ग्रॉस प्रॉफ़िट!",
        "cap": "*₹1,000* profit/buyer|*₹9,000 a day*|*₹2,70,000 a month!*",
    },
    {
        "id": 16,
        "speaker": "NARRATOR",
        "voice": "Ayush M",
        "text": "एक महीने बाद। करण ने दो हज़ार ऑफ़ का बोर्ड उतार दिया। सुरेश मुस्कुराया और उसको एक वेलवेट ट्रे दे दी। क्या आप भी ये ट्रिक ट्राई करेंगे? कमेंट में लिखो ट्रे!",
        "cap": "One month later.|No discount board.|Comment *TRAY!*",
    },
]


def probe_duration(path: pathlib.Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            text=True,
        ).strip()
    )


def pick_voice_v4(s, short_name: str, fallback: str = "Ayush M") -> str:
    pg = s.page
    for candidate in (short_name, fallback):
        for sel in [
            'button[data-testid="tts-voice-selector"]:visible',
            'button:has-text(" - "):visible',
        ]:
            btn = pg.locator(sel).first
            if btn.count() and btn.is_visible():
                cur = (btn.inner_text() or "").strip()
                if candidate.lower() in cur.lower():
                    s.ready_voice = candidate
                    return candidate
                btn.click()
                pg.wait_for_timeout(1200)
                break
        else:
            raise RuntimeError("Could not locate voice selector button")

        dlg = pg.locator('[role="dialog"], [data-radix-popper-content-wrapper]').last
        try:
            row = dlg.get_by_text(candidate, exact=False).first
            if not row.is_visible(timeout=2000):
                inp = dlg.locator('input[placeholder*="Search" i]').first
                if inp.count() and inp.is_visible():
                    inp.fill(candidate)
                    pg.wait_for_timeout(1600)
                row = dlg.get_by_text(candidate, exact=False).first
            if row.count() and row.is_visible(timeout=3500):
                row.click()
                pg.wait_for_timeout(1300)
                if dlg.is_visible():
                    pg.keyboard.press("Escape")
                    pg.wait_for_timeout(400)
                s.ready_voice = candidate
                return candidate
        except Exception:
            pass
        if dlg.is_visible():
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(400)
    raise RuntimeError(f"Could not select voice {short_name} or fallback {fallback}")


def postprocess_wav(raw_mp3: pathlib.Path, out_wav: pathlib.Path, speaker: str):
    trim = (
        "silenceremove=start_periods=1:start_threshold=-52dB:detection=peak,"
        "areverse,silenceremove=start_periods=1:start_threshold=-55dB:detection=peak,areverse,"
    )
    if speaker == "SURESH":
        # Warm slightly deeper elder shopkeeper feel
        eq = "asetrate=44100*0.955,aresample=48000,atempo=1.047,equalizer=f=220:t=q:w=1.2:g=2.5,"
    elif speaker == "RAHUL":
        # Lighter youthful buyer voice (distinct from Karan/Adii)
        eq = "asetrate=44100*1.06,aresample=48000,atempo=0.943,equalizer=f=2600:t=q:w=1.2:g=1.8,"
    elif speaker == "PRIYA":
        eq = "equalizer=f=3200:t=q:w=1.4:g=1.5,"
    else:
        eq = ""
    af = f"{trim}{eq}highpass=f=75,acompressor=threshold=0.14:ratio=2.4:attack=8:release=85"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw_mp3), "-af", af, "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
    )


def main():
    pending = [ln for ln in LINES if not (OUT / f"{ln['id']}.mp3").exists()]
    print(f"Pending takes: {len(pending)} / {len(LINES)}", flush=True)
    if pending:
        # Group by voice to minimize switches
        pending_sorted = sorted(pending, key=lambda x: (x["voice"], x["id"]))
        s = eleven_web.get_session(account=3)
        try:
            s.open_editor()
            s.page.set_viewport_size({"width": 1450, "height": 950})
            s.page.wait_for_timeout(1800)
            rem = re.findall(r"([0-9,]+\s+credits?\s+remaining)", s.page.locator("body").inner_text(), re.I)
            print("Account 3 credits:", rem, flush=True)

            # Fast reliable Devanagari text insertion
            eleven_web._human_type = lambda page, loc, txt: (loc.focus(), page.keyboard.insert_text(txt))

            for ln in pending_sorted:
                mp3 = OUT / f"{ln['id']}.mp3"
                chosen = pick_voice_v4(s, ln["voice"], fallback="George")
                s.ready_voice = chosen
                print(f"Generating [{ln['id']:2d}] {ln['speaker']:8s} ({chosen})...", flush=True)
                s.speak(ln["text"], str(mp3), voice=chosen)
                print(f"  Saved {mp3.name} ({mp3.stat().st_size} bytes)", flush=True)
        finally:
            eleven_web.close_session()

    manifest = []
    total = 0.0
    for ln in LINES:
        mp3 = OUT / f"{ln['id']}.mp3"
        wav = OUT / f"{ln['id']}.wav"
        if not mp3.exists():
            print(f"MISSING {mp3.name}")
            continue
        postprocess_wav(mp3, wav, ln["speaker"])
        dur = probe_duration(wav)
        total += dur
        manifest.append({**ln, "mp3": mp3.name, "wav": wav.name, "duration": round(dur, 3)})
        print(f"[{ln['id']:2d}] {ln['speaker']:8s} ({ln['voice']:8s}) {dur:5.2f}s | {ln['cap']}", flush=True)

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print(f"Total dialogue speech: {total:.2f}s -> {OUT / 'manifest.json'}")


if __name__ == "__main__":
    main()
