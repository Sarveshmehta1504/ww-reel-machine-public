#!/usr/bin/env python3
"""Generate all 15 Web Wizard business-awareness reels matching the 15 styles in assets/web wizard /referance/.

Uses:
- Gender-matched voices (PRIYA = hi-IN-SwaraNeural female, AARAV/ZAPPIFY = hi-IN-MadhurNeural male, VOTE = narrator)
- `toon` 2D studio/cafe engine (audio RMS lip-sync), `zach` 3D Three.js engine, and all 8 HyperFrames skills
"""
import argparse, asyncio, json, pathlib, subprocess, sys, time
import edge_tts

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from reelmachine import config, quality, tts
import render_toon, render_zach

SKILLS = ROOT / "vendor_skills" / "claude-animation-skills" / "skills"
OUT_ROOT = ROOT / "runs" / "ww_15_styles"


def _make_toon_script(title, hook, beats):
    return {
        "title": title,
        "hook_formula": hook,
        "caption": f"{title} — Web Wizard (Website + CRM + AI Bot + Ads) 🚀",
        "hashtags": ["#webwizard", "#businessautomation", "#crm", "#aibot", "#indianbusiness"],
        "first_comment": "Comment A ya B!",
        "beats": beats,
    }


def _dialogue_beats(hook_top, hook_main, hook_vo, hook_cap,
                    p_optA, p_optB, p_pctA, p_pctB, p_vo, p_cap,
                    z_pill, z_stamp, z_vo, z_cap,
                    s_head, s_vo, s_cap,
                    m_price, m_fee, m_net, m_vo, m_cap,
                    r_head, r_form, r_net, r_vo, r_cap,
                    v_l, v_ls, v_r, v_rs, v_vo, v_cap, part="2"):
    return [
        {"speaker": "AARAV", "theme": "studio", "vo": hook_vo, "cap": hook_cap, "vis": "call_hook", "cam": "wide",
         "data": {"studio": True, "badgeTop": hook_top, "badgeMain": hook_main}},
        {"speaker": "PRIYA", "theme": "studio", "vo": p_vo, "cap": p_cap, "vis": "vote_bars", "cam": "close",
         "data": {"studio": True, "optA": p_optA, "optB": p_optB, "pctA": p_pctA, "pctB": p_pctB}},
        {"speaker": "ZAPPIFY", "theme": "studio", "vo": z_vo, "cap": z_cap, "vis": "app_map_28", "cam": "mid",
         "data": {"studio": True, "pill": z_pill, "stamp": z_stamp}},
        {"speaker": "AARAV", "theme": "studio", "vo": s_vo, "cap": s_cap, "vis": "famous_celebration", "cam": "two",
         "data": {"studio": True, "headline": s_head}},
        {"speaker": "PRIYA", "theme": "studio", "vo": m_vo, "cap": m_cap, "vis": "plate_math", "cam": "close",
         "data": {"studio": True, "price": m_price, "fee": m_fee, "net": m_net}},
        {"speaker": "AARAV", "theme": "studio", "vo": r_vo, "cap": r_cap, "vis": "receipt", "cam": "mid",
         "data": {"studio": True, "header": r_head, "formula": r_form, "net": r_net}},
        {"speaker": "VOTE", "theme": "studio", "vo": v_vo, "cap": v_cap, "vis": "split_vote", "cam": "wide",
         "data": {"studio": True, "leftTitle": v_l, "leftSub": v_ls, "rightTitle": v_r, "rightSub": v_rs, "nextPart": part}},
    ]


REEL_SPECS = [
    # 01: Adventure/Journey format -> Web Wizard Website + SEO Traffic
    {"id": 1, "kind": "toon", "title": "01 - Website Bina Google Pe Dikhoge Nahi",
     "script": _make_toon_script("01: Google Pe Pehle Kaun Dikhta Hai?", "SEO visibility hook", _dialogue_beats(
         "GOOGLE SEARCH • NO WEBSITE", "0 ORGANIC CLICKS!",
         "कस्टमर ने गूगल किया, और आपका बिजनेस कहीं दिखा ही नहीं!", "Customer ne Google kiya — aap dikhe hi nahi!",
         "SEO WEBSITE", "SIRF INSTAGRAM", 89, 11,
         "प्रिया बोली, सिर्फ इंस्टा से काम नहीं चलेगा, वेबसाइट चाहिए!", "Priya boli: sirf Insta se kaam nahi chalega!",
         "COMPETITOR RANK #1", "LOST TRAFFIC",
         "जब आप सोच रहे थे, कॉम्पिटिटर ने सारे लोकल कस्टमर्स उठा लिए!", "Competitor saare local customers le gaya!",
         "RANK #1 ON GOOGLE!",
         "वेब विज़ार्ड ने बनाई फास्ट एसईओ वेबसाइट, अब हर सर्च पर नंबर वन!", "Web Wizard SEO website se ab Rank #1!",
         "₹0 AD SPEND", "ORGANIC SEO", "5X LEADS DAILY!",
         "अब बिना रोज़ एड्स चलाए, रोज़ नई लीड्स खुद आती हैं!", "Bina roz ads ke daily organic leads!",
         "WEB WIZARD SEO", "120 CALLS × ₹0 AD COST", "+120 LEADS / MO",
         "महीने की एक सौ बीस फ्री गूगल लीड्स सीधे व्हाट्सएप पर!", "Mahine ki 120 free Google leads!",
         "A: SEO WEBSITE", "Google Pe Rank #1", "B: SIRF REELS", "Algorithm Ke Bharose",
         "आप क्या चुनोगे, ए वेबसाइट, या बी सिर्फ रील्स? कमेंट करो!", "Comment A (Website) ya B (Sirf Reels)!", "2"))},

    # 02: SaaS Story + A/B Poll -> 2:14 AM Missed Leads
    {"id": 2, "kind": "toon", "title": "02 - Raat 2 Baje WhatsApp Lead Miss",
     "script": json.loads((ROOT / "samples" / "web_wizard_pro_episode.json").read_text())},

    # 03: Night Desk Drama -> Client Fired Manual Agency
    {"id": 3, "kind": "toon", "title": "03 - Manual Reply Se Client Gussa",
     "script": _make_toon_script("03: Late Reply = Client Gayab", "Client fired manual follow-up", _dialogue_beats(
         "CLIENT CHAT • 4 HR DELAY", "SEEN & IGNORED!",
         "क्लाइंट ने चार घंटे पहले मैसेज किया, और अभी तक रिप्लाई नहीं गया!", "Client ne 4 ghante pehle msg kiya — no reply!",
         "10 SEC AI BOT", "4 HR MANUAL", 92, 8,
         "चार घंटे बाद रिप्लाई करोगे तो क्लाइंट किसी और को बुक कर लेगा!", "4 ghante baad reply karoge toh client gayab!",
         "CLIENT BOOKED ELSEWHERE", "DEAL LOST",
         "इंस्टेंट रिप्लाई ना मिलने पर अस्सी परसेंट कस्टमर दूसरे ब्रांड पर जाते हैं!", "80% customers competitor pe chale jaate hain!",
         "INSTANT WHATSAPP BOT!",
         "वेब विज़ार्ड का एआई बॉट रात दिन दस सेकंड में प्राइस और डेमो भेजता है!", "Web Wizard AI Bot 10 sec mein price bhejta hai!",
         "10 SEC BOT", "AUTO DEMO LINK", "3X CONVERSION!",
         "प्रिया ने देखा कन्वर्जन तीन गुना बढ़ गया, वो भी बिना स्टाफ बढ़ाए!", "Conversion 3X badh gaya bina extra staff ke!",
         "WEB WIZARD BOT", "AUTO FOLLOW-UP + CRM", "+65% CLOSING",
         "अब कोई भी लीड कभी ठंडी नहीं पड़ती!", "Ab koi lead kabhi thandi nahi padti!",
         "A: AI BOT LAGAO", "10 Sec Instant Reply", "B: 4 HR BAAD REPLY", "Client Competition Ko Do",
         "कमेंट ए एआई बॉट, या बी चार घंटे इंतज़ार!", "Comment A (AI Bot) ya B (4 Hr Wait)!", "4"))},

    # 04: 3D Zach Style -> Founder vs Traditional Agency
    {"id": 4, "kind": "zach", "title": "04 - 3D Zach Style Web Wizard Funnel",
     "script": json.loads((ROOT / "samples" / "web_wizard_pro_episode.json").read_text())},

    # 05: 2:00 AM Agency Comedy -> Dedicated Team vs Freelancer
    {"id": 5, "kind": "toon", "title": "05 - Freelancer Raat 2 Baje Gayab",
     "script": _make_toon_script("05: Freelancer Gayab, Web Wizard Live", "Agency vs Freelancer comedy", _dialogue_beats(
         "SITE DOWN • 11:45 PM", "FREELANCER OFFLINE!",
         "सेल के दिन वेबसाइट क्रैश हो गई, और फ्रीलांसर का फोन स्विच ऑफ!", "Sale ke din site crash — freelancer switch off!",
         "WEB WIZARD TEAM", "RANDOM FREELANCER", 91, 9,
         "सस्ते फ्रीलांसर के चक्कर में पूरी सेल का नुकसान हो गया!", "Saste freelancer ke chakkar mein sale gayab!",
         "CHECKOUT CRASHED", "₹2.4L LOSS",
         "सिर्फ दो घंटे साइट बंद रहने से लाखों के ऑर्डर अटक गए!", "2 ghante site down = lakhon ke order gaye!",
         "99.9% LIVE SYSTEM!",
         "वेब विज़ार्ड की डेडिकेटेड टीम वेबसाइट, सीआरएम और एड्स सब संभालती है!", "Web Wizard team site, CRM aur Ads sab sambhalti hai!",
         "24/7 SUPPORT", "DEDICATED TEAM", "ZERO DOWNTIME!",
         "अब हर कैंपेन स्मूथ चलता है और सपोर्ट हमेशा ऑन रहता है!", "Ab har campaign smooth aur support always ON!",
         "WEB WIZARD SHIELD", "SITE + CRM + ADS SUPPORT", "₹0 DOWNTIME",
         "जीरो टेंशन और हर महीने लगातार ग्रोथ!", "Zero tension aur har mahine consistent growth!",
         "A: WEB WIZARD", "Full Team + CRM", "B: SASTA FREELANCER", "Phone Switch Off 😅",
         "कमेंट ए वेब विज़ार्ड, या बी सस्ता फ्रीलांसर!", "Comment A (Web Wizard) ya B (Freelancer)!", "6"))},

    # 06: HyperFrames Graph -> Compounding Follow-ups
    {"id": 6, "kind": "hf", "skill": "graph", "vo": "एक लीड से सौ गुना ग्रोथ तब होती है, जब वेब विज़ार्ड का सीआरएम हर फॉलो-अप ऑटोमैटिक भेजता है!",
     "spec": {"label": "Automated CRM Follow-ups / Month", "values": [10, 40, 120, 260, 480, 740, 1024],
              "labels": ["M1", "M2", "M3", "M4", "M5", "M6", "M7"], "final": 1024, "dark": True}},

    # 07: HyperFrames 3D Map-Route -> Local Business Direct Leads
    {"id": 7, "kind": "hf", "skill": "map-route", "vo": "आपके शहर के हर कस्टमर को सीधा आपकी दुकान और वेबसाइट तक लाने का सबसे तेज़ रास्ता, वेब विज़ार्ड लोकल एसईओ और एड्स!",
     "spec": {"destination": "Web Wizard Client Hub", "minutes": 6, "distance": 2.1, "unit": "km",
              "places": ["Ad Click", "WhatsApp Bot", "CRM Pipeline", "Demo Booked", "Closed Deal"], "accent": "#7C3AED", "seed": 21}},

    # 08: Commission Math -> Stop Paying Middlemen
    {"id": 8, "kind": "toon", "title": "08 - App Commission Band, Direct Orders Chalu",
     "script": json.loads((ROOT / "samples" / "toon_episode_example.json").read_text())},

    # 09: HyperFrames Minimalistic Graphics -> Copy-Paste vs Real Growth
    {"id": 9, "kind": "hf", "skill": "minimalistic-graphics", "vo": "हर छोटा ऑटोमेशन जुड़कर एक बड़ा सिस्टम बनता है। आज वेब विज़ार्ड से शुरुआत करो!",
     "spec": {"lines": ["one smart system.", "beats 100 manual hours."], "steps": 5, "light": False}},

    # 10: HyperFrames Minecraft -> Build Business Block by Block
    {"id": 10, "kind": "hf", "skill": "minecraft", "vo": "वेबसाइट, सीआरएम, एआई बॉट और एड्स — ब्लॉक बाय ब्लॉक अपना डिजिटल एम्पायर बनाओ!",
     "spec": {"lines": ["build your brand", "block by block."]}},

    # 11: HyperFrames Kurzgesagt -> Scale Beyond Limits
    {"id": 11, "kind": "hf", "skill": "kurzgesagt", "vo": "जब बिजनेस सिस्टम ऑटोमेटेड होता है, तो आपका ब्रांड हर शहर तक बिना रुके पहुंचता है!",
     "spec": {"lines": ["Manual work limits growth.", "CRM + AI Bot scales 10x.", "Automate with Web Wizard."], "tag": "10x Scale Ready"}},

    # 12: HyperFrames Dan Koe -> Decision Tree
    {"id": 12, "kind": "hf", "skill": "dan-koe", "vo": "एक सही फैसला पूरे बिजनेस की दिशा बदल देता है। मैनुअल छोड़ो, ऑटोमेशन चुनो!",
     "spec": {"lines": ["one automation.", "changes everything."], "depth": 8, "seed": 9, "light": False}},

    # 13: HyperFrames 3D Breakdown -> Inside Web Wizard Stack
    {"id": 13, "kind": "hf", "skill": "breakdown", "vo": "वेब विज़ार्ड के सिस्टम के अंदर क्या है? हाई-कन्वर्टिंग वेबसाइट, एआई चैटबॉट, सीआरएम पाइपलाइन और टारगेटेड एड्स!",
     "spec": {"title": "Web Wizard", "subtitle": "Full Growth Stack",
              "labels": [["Fast Website", "Next.js · 99 SEO"], ["WhatsApp AI", "10s auto-reply"], ["Smart CRM", "Zero missed leads"],
                         ["Meta + Google Ads", "High ROAS"], ["Auto Follow-up", "3x bookings"], ["Analytics", "Live ROI"]],
              "time": "2:14", "date": "24/7 Auto-Pilot", "accent": "#A855F7"}},

    # 14: HyperFrames Low-Poly -> Stop Waiting Manually
    {"id": 14, "kind": "hf", "skill": "low-poly", "vo": "लीड्स का इंतज़ार करते-करते साल निकल जाते हैं। वेब विज़ार्ड के साथ आज ही सिस्टम सेट करो!",
     "spec": {"lines": ["waiting for leads...", "until you automate."], "sign": "WEBWIZARD", "prev": "MANUAL", "next": "GROWTH", "snow": True}},

    # 15: 2D Cartoon Finale -> Full Business Transformation
    {"id": 15, "kind": "toon", "title": "15 - Web Wizard Full Business Automation",
     "script": _make_toon_script("15: Zero Se Automated Brand", "Full stack transformation", _dialogue_beats(
         "MANUAL EXCEL SHEETS", "CHAOS & LOST LEADS!",
         "एक्सेल शीट में लीड्स ढूंढते-ढूंढते पूरा दिन निकल जाता था!", "Excel sheet mein leads dhundhte poora din gaya!",
         "CRM + AI + ADS", "EXCEL SHEET", 94, 6,
         "प्रिया बोली, अब एक्सेल बंद करो और पूरा सिस्टम ऑटोमेट करो!", "Priya boli: Excel band karo, system automate karo!",
         "50% FOLLOW-UPS MISSED", "CHAOS!",
         "एक्सेल की वजह से आधे क्लाइंट्स को कॉल ही नहीं जा पाता था!", "Excel ke chakkar mein aadhe clients ko call nahi!",
         "100% AUTOMATED!",
         "वेब विज़ार्ड ने जोड़ा वेबसाइट, सीआरएम, बॉट और एड्स — एक डैशबोर्ड में सब कुछ!", "Web Wizard: Website + CRM + Bot + Ads ek jagah!",
         "1 CLICK CRM", "AUTO WHATSAPP", "3X FASTER GROWTH!",
         "अब हर सुबह डैशबोर्ड पर कन्फर्म मीटिंग्स तैयार मिलती हैं!", "Har subah dashboard pe confirmed meetings ready!",
         "WEB WIZARD STACK", "WEBSITE + CRM + AI + ADS", "+₹3.5L / MO",
         "रिजल्ट? हर महीने साढ़े तीन लाख एक्स्ट्रा रेवेन्यू!", "Result: +₹3.5L extra revenue har mahine!",
         "A: AUTOMATE NOW", "Web Wizard DM Karo", "B: EXCEL CHALAO", "Manual Tension 😅",
         "कमेंट ए ऑटोमेट, या बी एक्सेल! अभी डीएम करो!", "Comment A (Automate) ya B (Excel)!", "1"))},
]


def _edge_vo(text, out_mp3, voice="hi-IN-MadhurNeural"):
    clean = text.replace("—", ",").replace("!", ".")
    voices = [voice, "hi-IN-SwaraNeural" if voice == "hi-IN-MadhurNeural" else "hi-IN-MadhurNeural"]
    async def run():
        for i in range(4):
            try:
                v = voices[0] if i < 2 else voices[1]
                await edge_tts.Communicate(clean if i else text, v, rate="+5%").save(str(out_mp3))
                return
            except Exception:
                if i == 3:
                    raise
                await asyncio.sleep(1.2)
    asyncio.run(run())


def build_one(spec):
    rid = spec["id"]
    rdir = OUT_ROOT / f"reel_{rid:02d}"
    rdir.mkdir(parents=True, exist_ok=True)
    out_mp4 = rdir / f"reel_{rid:02d}_final.mp4"
    cfg = config.load_client("ww-series")
    t0 = time.time()

    if spec["kind"] in ("toon", "zach"):
        script = json.loads(json.dumps(spec["script"]))
        vo_wav, dur, _ = tts.build_voice(script, rdir, "edge", cfg)
        if spec["kind"] == "toon":
            render_toon.render_video(script, str(vo_wav), str(out_mp4))
        else:
            render_zach.render_video(script, str(vo_wav), str(out_mp4))
    else:
        skill = spec["skill"]
        sfile = rdir / f"spec.{skill}.json"
        raw_mp4 = rdir / f"spec.{skill}.mp4"
        sfile.write_text(json.dumps({**spec["spec"], "out": str(raw_mp4)}, ensure_ascii=False, indent=2))
        subprocess.run(["python3", str(SKILLS / skill / "build.py"), str(sfile)], check=True)
        vo_mp3 = rdir / "vo.mp3"
        vo_wav = rdir / "vo.wav"
        _edge_vo(spec["vo"], vo_mp3, "hi-IN-MadhurNeural")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(vo_mp3),
            "-af", "silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=-1:stop_duration=0.25:stop_threshold=-42dB,loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", "44100", "-ac", "1", str(vo_wav),
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(raw_mp4), "-i", str(vo_wav),
            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
        ], check=True)

    print(f"[reel_{rid:02d}] ({spec['kind']}) DONE in {time.time() - t0:.1f}s -> {out_mp4}")
    return str(out_mp4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Comma-separated reel IDs, e.g. 1,6,9,11")
    args = ap.parse_args()
    ids = {int(x) for x in args.only.split(",")} if args.only else {s["id"] for s in REEL_SPECS}
    for s in REEL_SPECS:
        if s["id"] in ids:
            build_one(s)


if __name__ == "__main__":
    main()
