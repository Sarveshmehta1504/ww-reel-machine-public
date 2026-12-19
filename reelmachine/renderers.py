"""Renderer adapters. Legacy renderers (render_v2.py, render_client.py) stay untouched in the project root."""
import sys
from .util import ROOT

WW_VIS = "hook_split puzzle shock hub grid pillar_ig profile pillar_web comp under pillar_seo search pillar_crm stack chat calc tag proof stat bars checklist list cta_v2 cta".split()
CLIENT_VIS = ("story_hook story_conflict story_twist story_charge_card phone_mockup proof_comparison trust_stats transparency_card "
              "jewellery_showcase brand_cta collage_clock collage_pain collage_chart collage_product collage_cta").split()
V3_VIS = "hook_question stat_counter checklist before_after chat dashboard timeline compare phone zoom_text cta".split()
PUPPET_VIS = V3_VIS + ["dialogue", "reveal"]
FLOW_VIS = "flow_video flow_image cta".split()
FLOW_HINT = """Every beat: {"vis":"flow_video"|"flow_image"|"cta", "vo":"voiceover line", "cap":"Roman Hinglish/English caption", "flow_prompt":"Detailed English 9:16 vertical visual prompt for Google Flow: subject, action, camera move, lighting, style. No text/subtitles in frame.", "technique":"optional flow_techniques id e.g. dolly-zoom|orbit-360|handheld|crash-zoom", "chain_previous":false}.
Use 3-5 beats total (3-6s each) + final cta beat. Use flow_image (0 credits) for keyframe/product stills and flow_video for high-impact hook & motion shots."""
V3_HINT = """Every beat: {"vis":..., "vo":"voiceover line (Devanagari Hindi ok)", "cap":"the same line in Roman Hinglish (used for word-by-word captions)", "tag":"<=28 chars", "h1":"<=30 chars", "h2":"<=30 chars", "data":{...}}.
data per vis (text in Roman Hinglish, short):
 hook_question {"chips":[2-3 pain points <=34 chars]}
 stat_counter  {"value":"₹50,000 or 70% or 2 hrs","label":"...","sub":"..."}   (use only numbers the brief supports; otherwise prefer other scenes)
 checklist     {"items":[3-5 items <=34 chars]}
 before_after  {"before":{"title":"Pehle","items":[2-4]},"after":{"title":"Ab","items":[2-4]}}
 chat          {"chat_title":"...","messages":[2-4 of {"from":"customer"|"bot","text":"<=60 chars"}]}
 dashboard     {"dash_title":"...","kpis":[exactly 3 of {"label":"..","value":".."}],"bars":[4-8 numbers]}
 timeline      {"steps":[3-4 of {"t":"title","s":"sub"}]}
 compare       {"left_title":"Old way","right_title":"Web Wizard","rows":[2-4 of [label, old, new]]}
 phone         {"screen_title":"...","items":[3-4 short lines]}
 zoom_text     {"text":"one punchy statement","highlight":["word"]}   (h1/h2 not needed)
 cta           {"keyword":"CRM","line":"short line"}"""
STYLES = {"sm", "ser", "md", "big", "hi", "him"}

TOON_VIS = "call_hook vote_bars famous_celebration app_map_28 plate_math receipt strike split_vote".split()
REGISTRY = {
    "ww_v3": {"allowed_vis": V3_VIS, "append_end": True, "end_vis": "end", "beat_min": 1.4, "pad": 0.08, "end_min": 4.2, "bgm": False,
              "cta_vis": ("cta",), "hint": V3_HINT},
    "toon": {"allowed_vis": TOON_VIS, "append_end": False, "end_vis": "split_vote", "beat_min": 1.0, "pad": 0.08, "end_min": 3.5, "bgm": False,
             "cta_vis": ("split_vote",)},
    "puppet": {"allowed_vis": PUPPET_VIS, "append_end": False, "end_vis": "cta", "beat_min": 1.4, "pad": 0.08, "end_min": 3.5, "bgm": True,
               "cta_vis": ("cta",)},
    "zach": {"allowed_vis": TOON_VIS, "append_end": False, "end_vis": "split_vote", "beat_min": 1.0, "pad": 0.08, "end_min": 3.5, "bgm": False,
             "cta_vis": ("split_vote",)},
    "ww_v2": {"allowed_vis": WW_VIS, "append_end": True, "end_vis": "end", "beat_min": 1.4, "pad": 0.08, "end_min": 4.2, "bgm": False,
              "cta_vis": ("cta", "cta_v2")},
    "client": {"allowed_vis": CLIENT_VIS, "append_end": False, "end_vis": "brand_cta", "beat_min": 1.8, "pad": 0.18, "end_min": 4.2, "bgm": True,
               "cta_vis": ("brand_cta", "collage_cta")},
    "flow": {"allowed_vis": FLOW_VIS, "append_end": True, "end_vis": "end", "beat_min": 3.0, "pad": 0.08, "end_min": 4.2, "bgm": False,
             "cta_vis": ("cta",), "hint": FLOW_HINT},
}


def validate_schema(renderer, script):
    """Renderer-specific structural checks. -> list of errors."""
    errs = []
    if renderer == "ww_v2":
        for i, b in enumerate(script.get("beats", [])):
            for ln in b.get("lines", []):
                for pair in ln:
                    if not (isinstance(pair, (list, tuple)) and len(pair) == 2 and pair[1] in STYLES):
                        errs.append(f"beat {i}: caption chunk {pair!r} must be [text, style] with style in {sorted(STYLES)}")
    if renderer == "ww_v3":
        errs += _v3_errors(script)
    if renderer == "flow":
        errs += _flow_errors(script)
    return errs


def _flow_errors(script):
    errs = []
    for i, b in enumerate(script.get("beats", [])):
        if b.get("vis") == "end":
            continue
        if not (b.get("cap") or "").strip():
            errs.append(f"beat {i}: missing 'cap' caption line")
        if not (b.get("flow_prompt") or "").strip():
            errs.append(f"beat {i}: missing 'flow_prompt' (English visual prompt for Google Flow)")
    return errs


def _strs(x, lo, hi, maxlen, name, i, errs):
    if not (isinstance(x, list) and lo <= len(x) <= hi and all(isinstance(t, str) and 0 < len(t) <= maxlen for t in x)):
        errs.append(f"beat {i}: {name} must be {lo}-{hi} strings of <= {maxlen} chars")


def _v3_errors(script):
    errs = []
    for i, b in enumerate(script.get("beats", [])):
        v, d = b.get("vis"), b.get("data") or {}
        if v == "end": continue
        if not (b.get("cap") or "").strip(): errs.append(f"beat {i}: missing 'cap' (Roman Hinglish caption line)")
        for k, n in (("tag", 28), ("h1", 30), ("h2", 30)):
            if len(str(b.get(k) or d.get(k) or "")) > n: errs.append(f"beat {i}: {k} longer than {n} chars")
        if v not in ("zoom_text", "cta") and not (b.get("h1") or d.get("h1")): errs.append(f"beat {i}: {v} needs h1")
        if v == "hook_question": _strs(d.get("chips"), 2, 3, 34, "data.chips", i, errs)
        elif v == "checklist": _strs(d.get("items"), 3, 5, 34, "data.items", i, errs)
        elif v == "stat_counter":
            if not (d.get("value") and d.get("label") and __import__("re").search(r"\d", str(d.get("value")))): errs.append(f"beat {i}: stat_counter needs data.value (with a number) and data.label")
        elif v == "before_after":
            for k in ("before", "after"): _strs((d.get(k) or {}).get("items"), 2, 4, 34, f"data.{k}.items", i, errs)
        elif v == "chat":
            m = d.get("messages")
            if not (isinstance(m, list) and 2 <= len(m) <= 4 and all(isinstance(x, dict) and x.get("from") in ("customer", "bot") and 0 < len(str(x.get("text", ""))) <= 60 for x in m)):
                errs.append(f"beat {i}: chat needs 2-4 messages, from in customer|bot, text <= 60 chars")
        elif v == "dashboard":
            k, bars = d.get("kpis"), d.get("bars")
            if not (isinstance(k, list) and len(k) == 3 and all(x.get("label") and x.get("value") for x in k)): errs.append(f"beat {i}: dashboard needs exactly 3 kpis with label and value")
            if not (isinstance(bars, list) and 4 <= len(bars) <= 8 and all(isinstance(x, (int, float)) for x in bars)): errs.append(f"beat {i}: dashboard needs 4-8 numeric bars")
        elif v == "timeline":
            st = d.get("steps")
            if not (isinstance(st, list) and 3 <= len(st) <= 4): errs.append(f"beat {i}: timeline needs 3-4 steps")
        elif v == "compare":
            r = d.get("rows")
            if not (isinstance(r, list) and 2 <= len(r) <= 4 and all(isinstance(x, list) and len(x) == 3 for x in r)): errs.append(f"beat {i}: compare needs 2-4 rows of [label, old, new]")
        elif v == "phone": _strs(d.get("items"), 3, 4, 30, "data.items", i, errs)
        elif v == "zoom_text":
            if not (d.get("text") and len(d["text"]) <= 60): errs.append(f"beat {i}: zoom_text needs data.text <= 60 chars")
        elif v == "cta":
            if not d.get("keyword"): errs.append(f"beat {i}: cta needs data.keyword")
    return errs


def brand_block(cfg):
    """Contact/end-card data for render_v3 from client config."""
    site = (cfg.get("site_url") or "").replace("https://", "").replace("http://", "")
    return {"handle": cfg.get("instagram", "@web_wizard.in"), "tagline": cfg.get("tagline", "Website + CRM + AI Bot + Ads"),
            "services": cfg.get("services_short", ["Website", "CRM", "AI Bot", "Reels"]), "end_tagline": cfg.get("name", "Web Wizard"),
            "end_cta": cfg.get("end_cta", "DM / WHATSAPP  ↓"),
            "rows": [["CALL", cfg.get("phone", "")], ["WEB", site], ["IG", cfg.get("instagram", "")]]}


def synth_bgm(path, seconds=12.0):
    import numpy as np
    from .util import write_wav
    sr = 44100; t = np.linspace(0, seconds, int(sr * seconds), endpoint=False, dtype=np.float32)
    pad = 0.45 * np.sin(2 * np.pi * 146.83 * t) + 0.30 * np.sin(2 * np.pi * 220 * t) + 0.20 * np.sin(2 * np.pi * 293.66 * t)
    write_wav(path, (pad * (0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t)) * 0.18).astype(np.float32), sr)
    return path


def render(cfg, script, vo_wav, out, work):
    """Render timed script + voice track to mp4 with the client's renderer."""
    sys.path.insert(0, str(ROOT))
    if cfg["renderer"] == "ww_v3":
        import render_v3
        script = {**script, "_brand": brand_block(cfg)}
        render_v3.render_video(script, str(vo_wav), str(out))
    elif cfg["renderer"] == "toon":
        import render_toon
        render_toon.render_video(script, str(vo_wav), str(out))
    elif cfg["renderer"] == "puppet":
        import render_puppet
        render_puppet.render_video(script, str(vo_wav), str(out), work_dir=work, cfg=cfg)
    elif cfg["renderer"] == "zach":
        import render_zach
        render_zach.render_video(script, str(vo_wav), str(out))
    elif cfg["renderer"] == "ww_v2":
        import render_v2
        render_v2.render_video(script, str(vo_wav), str(out))
    else:
        import render_client
        legacy_cfg = {k: v for k, v in cfg.items() if not k.startswith("_")}
        music = sorted((ROOT / "music").glob("*.wav")) + sorted((ROOT / "music").glob("*.mp3"))
        bgm = str(music[0]) if music else str(synth_bgm(work / "bgm.wav"))
        render_client.render_client_video(legacy_cfg, script, str(vo_wav), str(out), bgm_wav_path=bgm)
    return out


def mix_music(mp4, music_file, out, volume=0.07):
    """Mix royalty-free music from /music under the voice (low volume). Video stream is copied."""
    from .util import sh
    sh("ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-stream_loop", "-1", "-i", str(music_file), "-filter_complex",
       f"[1:a]volume={volume}[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]", "-map", "0:v", "-map", "[a]",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out))
    return out
