"""Station 4 - script generation with validation + self-critique loop. Runs keyless by default (built-in templates / --script) or with an injected LLM."""
import importlib.util
import json
import sys
from .scriptcheck import check_topic_integrity, validate_script
from .renderers import REGISTRY, validate_schema
from .util import ROOT, read_json


def _load_dna_module():
    research_dir = str(ROOT / "research")
    if research_dir not in sys.path:
        sys.path.insert(0, research_dir)
    spec = importlib.util.spec_from_file_location("research_dna", ROOT / "research" / "dna.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_dna_guidance(max_creators=6):
    """Summarize top creator benchmarks & hook patterns from research/creator_playbook_summary.json."""
    summary_path = ROOT / "research" / "creator_playbook_summary.json"
    data = read_json(summary_path)
    if not isinstance(data, dict):
        return {}
    creators = {}
    for handle, info in data.items():
        if handle.startswith("saved") or info.get("count", 0) < 3:
            continue
        samples = info.get("samples") or []
        creators[handle] = {
            "wpm_range": info.get("wpm_range"),
            "cuts_range": info.get("cuts_range"),
            "hook_types": sorted({s.get("hook_type") for s in samples if s.get("hook_type")}),
            "sample_hooks": [s.get("hook", "")[:100] for s in samples[:2] if s.get("hook")],
        }
        if len(creators) >= max_creators:
            break
    return {"target_wpm": "150-185", "creators": creators}


def script_spoken_text(script):
    """Collect spoken/caption text from a script for originality and hygiene checks."""
    parts = [script.get("title", ""), script.get("caption", "")]
    for b in script.get("beats", []):
        parts.append(b.get("vo") or "")
        parts.append(b.get("cap") or "")
    return " ".join(p.strip() for p in parts if p and p.strip())


def check_originality(script):
    """Verify generated script does not copy any reference reel (>35% ngram overlap)."""
    text = script_spoken_text(script)
    dna_dir = ROOT / "research" / "dna"
    if not text or not dna_dir.exists():
        return {"ok": True, "max_overlap": 0.0, "closest_shortcode": None}
    dna_mod = _load_dna_module()
    best_ov, closest = 0.0, None
    for p in sorted(dna_dir.glob("*.json"))[:60]:
        try:
            card = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        res = dna_mod.originality_check(text, card)
        ov = float(res.get("overlap_score", 0.0))
        if ov > best_ov:
            best_ov, closest = ov, card.get("shortcode") or p.stem
        if res.get("blocked"):
            return {"ok": False, "max_overlap": best_ov, "closest_shortcode": closest}
    return {"ok": True, "max_overlap": best_ov, "closest_shortcode": closest}


def parse_json(text):
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("no JSON object in model reply")
    return json.loads(text[a:b + 1])


def example_script(cfg):
    d = ROOT / "clients" / cfg["slug"] / "scripts"
    fs = sorted(d.glob("*.json"), key=lambda p: p.stat().st_mtime) if d.exists() else []
    if cfg["renderer"] == "ww_v3":
        fs = [ROOT / "samples" / "ww_v3_example.json"]
    elif cfg["renderer"] in ("toon", "zach") and not fs:
        fs = [ROOT / "samples" / "toon_episode_example.json"]
    elif not fs and cfg["renderer"] == "ww_v2":
        fs = [ROOT / "scripts" / "viral_v2_reel.json"]
    return read_json(fs[-1]) if fs and fs[-1].exists() else None


def build_prompt(cfg, brief, playbook, topic, settings, history_tail=(), feedback=None, errors=(), example=None, route=None, dna_guidance=None, creative_brief=None):
    reg = REGISTRY[cfg["renderer"]]
    lang = {"gu": "Gujarati (Gujarati script) voiceover", "hi-en": "natural Hinglish/Hindi voiceover (Devanagari for vo, Roman Hinglish on-screen)"}.get(cfg["language"], cfg["language"])
    dna_ctx = dna_guidance if dna_guidance is not None else load_dna_guidance()
    route_line = f"PRODUCTION ROUTE: {route['route_id']} ({route['route_name']})\n" if route and route.get("route_id") else ""
    system = (
        f"You write Instagram reel scripts for {cfg.get('name', cfg['slug'])}. Language: {lang}.\n"
        + route_line +
        "GOAL: leads and DMs, not vanity views. One clear call to action.\n"
        f"STRUCTURE: 0-3s hook using a proven formula (pain point, shocking number, or question); 3-25s three short value beats, one idea each; "
        f"25-40s proof or mini demo; last 5s single CTA. Total {cfg['min_duration_sec']:.0f}-{cfg['max_duration_sec']:.0f} seconds, max {cfg['max_words']} spoken words.\n"
        "RULES: never promise results you cannot guarantee; no invented statistics or client names; no copying another creator's script, footage, voice or music - use the "
        "playbook for patterns only; concrete, specific, no hype adjectives; do not repeat recent topics; never use em dashes (\u2014) anywhere.\n"
        f"ALLOWED vis types (exactly these): {', '.join(reg['allowed_vis'])}. The last beat must use one of: {', '.join(reg['cta_vis'])}.\n"
        + (reg["hint"] + "\nVary scene types: use at least 4 DIFFERENT vis types in a reel, do not repeat the same type twice in a row.\n" if reg.get("hint") and cfg["renderer"] == "ww_v3" else (reg["hint"] + "\n" if reg.get("hint") else ""))
        + ("Caption chunks are [text, style] with style in sm ser md big hi him (hi/him = highlighted keyword). Do not add the closing brand card; it is appended automatically.\n" if cfg["renderer"] == "ww_v2" else
           "" if cfg["renderer"] == "ww_v3" else "Follow the example script's field names per vis type exactly (headline, sub, left_tag, bars, etc.).\n")
        + f"BRAND BRIEF: {json.dumps(brief, ensure_ascii=False)[:5000]}\nPLAYBOOK (patterns learned from top reels): {json.dumps(playbook, ensure_ascii=False)[:3500]}\n"
        + (f"CREATIVE DIRECTOR BRIEF (follow selected_hook, visual_direction, references_used, and beat_outline): {json.dumps(creative_brief, ensure_ascii=False)[:4000]}\n" if creative_brief else "")
        + (f"CREATOR DNA BENCHMARKS (pacing & hook patterns only, never copy text): {json.dumps(dna_ctx, ensure_ascii=False)[:2500]}\n" if dna_ctx else "")
        + (f"EXAMPLE OF A VALID SCRIPT (structure only, write a NEW script): {json.dumps(example, ensure_ascii=False)[:3500]}\n" if example else "")
    )
    user = (f"Topic: {topic['topic']}" + (f" (content pillar: {topic.get('pillar')})" if topic.get("pillar") else "") +
            f"\nRecent reels (do not echo their hooks): {json.dumps(list(history_tail), ensure_ascii=False)}\n"
            'Return ONE JSON object only: {"title":str,"hook_formula":str,"caption":str,"hashtags":["#..." x5-8],"first_comment":str,"beats":[...]}')
    if feedback:
        user += f"\nOWNER FEEDBACK on the previous version (apply it): {feedback}"
    if errors:
        user += "\nYour previous attempt was REJECTED for these reasons. Fix every one:\n- " + "\n- ".join(errors)
    return system, user


def critique_prompt(script):
    return ("You are a strict editor. Judge this reel script. Reject it if it is generic, makes unverifiable claims, promises results nobody can guarantee, "
            "has a weak hook in the first 3 seconds, has more than one CTA, or is padded. Reply JSON only: "
            '{"pass":true|false,"issues":["..."]}\n\n' + json.dumps(script, ensure_ascii=False))


_V3_BLUEPRINTS = [
    ("curiosity-gap", ["hook_question", "stat_counter", "chat", "compare", "cta"]),
    ("stakes-warning", ["zoom_text", "before_after", "dashboard", "timeline", "cta"]),
    ("number-proof", ["stat_counter", "phone", "checklist", "zoom_text", "cta"]),
    ("story-open", ["chat", "before_after", "phone", "dashboard", "cta"]),
    ("contrarian", ["zoom_text", "compare", "checklist", "stat_counter", "cta"]),
    ("live-demo", ["phone", "dashboard", "timeline", "zoom_text", "cta"]),
]

_TEMPLATE_COMMENT = "unit-tests / --allow-template ONLY, never production default"


def _topic_profile(t_str):
    """Extract domain-specific angles, metrics, chat lines, and visual scenes from a topic string."""
    tl = t_str.lower()
    words = ["".join(c for c in w if c.isalnum()) for w in t_str.split()]
    kw_candidates = [w.upper() for w in words if len(w) >= 3 and w.lower() not in {"aur", "hai", "mein", "kaise", "liye", "wala", "from", "with", "that", "this", "your"}]
    kw = (kw_candidates[0] if kw_candidates else "SCALE")[:10]
    tags = [f"#{w.lower()}" for w in kw_candidates[:3]]
    if any(k in tl for k in ("whatsapp", "chat", "bot")):
        return {
            "kw": kw, "tags": tags + ["#whatsappautomation", "#aichatbot", "#webwizard"],
            "pain_chips": ["2 hrs late reply", "Night leads lost", "Same FAQ repeat"],
            "stat": ("3 sec", "First reply time", "24x7 auto response"),
            "chat": ("WhatsApp Bot", [{"from": "customer", "text": "Price aur demo bhejo"}, {"from": "bot", "text": "Instant catalog + slot link sent!"}]),
            "kpis": [{"label": "Reply", "value": "3 sec"}, {"label": "Leads", "value": "24x7"}, {"label": "Saved", "value": "2 hrs/d"}],
            "bars": [35, 52, 68, 84, 96],
            "flow_scene": "a busy Indian business owner looking stressed at 50 unread WhatsApp notifications on a smartphone, warm evening office light",
            "flow_action": "phone screen glowing with instant automated green checkmarks and organized lead cards popping into a clean dashboard",
        }
    if any(k in tl for k in ("retail", "billing", "stock", "shop", "kirana", "jewel")):
        return {
            "kw": kw, "tags": tags + ["#retailtech", "#billingapp", "#webwizard"],
            "pain_chips": ["Stock mismatch", "Slow GST bill", "Credit ledger lost"],
            "stat": ("15 sec", "GST bill + stock sync", "Zero manual entry"),
            "chat": ("Store Alerts", [{"from": "customer", "text": "Item M-42 stock mein hai?"}, {"from": "bot", "text": "14 units ready, invoice #804 billed!"}]),
            "kpis": [{"label": "Billing", "value": "15 sec"}, {"label": "Stock", "value": "Live"}, {"label": "Errors", "value": "0%"}],
            "bars": [40, 58, 72, 88, 95],
            "flow_scene": "a bustling modern Indian retail store counter with paper bills piled up next to a sleek tablet POS",
            "flow_action": "a crisp barcode scan updating inventory numbers and printing a clean receipt in seconds",
        }
    if any(k in tl for k in ("restaurant", "kitchen", "parchi", "cafe", "hotel")):
        return {
            "kw": kw, "tags": tags + ["#restaurantcrm", "#possystem", "#webwizard"],
            "pain_chips": ["Order parchi lost", "Kitchen delay", "Table mix-up"],
            "stat": ("40%", "Faster table turn", "Live KOT screen"),
            "chat": ("Table #4", [{"from": "customer", "text": "2 Paneer Tikka, no onion"}, {"from": "bot", "text": "KOT #19 sent to kitchen screen!"}]),
            "kpis": [{"label": "KOT", "value": "Instant"}, {"label": "Mistakes", "value": "-80%"}, {"label": "Repeat", "value": "2.4x"}],
            "bars": [30, 48, 65, 82, 94],
            "flow_scene": "a high-energy restaurant kitchen pass with handwritten paper tickets fluttering near a glowing kitchen display monitor",
            "flow_action": "clean digital order cards snapping from green to ready on a mounted kitchen screen",
        }
    if any(k in tl for k in ("seo", "maps", "ads", "instagram", "reel", "marketing", "lead")):
        return {
            "kw": kw, "tags": tags + ["#digitalgrowth", "#leadgen", "#webwizard"],
            "pain_chips": ["Zero local calls", "Ad budget waste", "No lead follow-up"],
            "stat": ("3.2x", "Local profile calls", "Tracked per rupee"),
            "chat": ("Lead Inbox", [{"from": "customer", "text": "Near me best service?"}, {"from": "bot", "text": "Top Map rank + instant callback booked!"}]),
            "kpis": [{"label": "Calls", "value": "3.2x"}, {"label": "CPL", "value": "-45%"}, {"label": "Booked", "value": "Daily"}],
            "bars": [25, 44, 62, 79, 97],
            "flow_scene": "an Indian entrepreneur in a modern studio pointing at a rising analytics curve and local map pins on a vertical screen",
            "flow_action": "map pins lighting up across a city grid with incoming call and DM notifications",
        }
    return {
        "kw": kw, "tags": tags + ["#businessautomation", "#reelsindia", "#webwizard"],
        "pain_chips": ["Manual follow-up", "Scattered Excel", "Slow response"],
        "stat": ("2 hrs", "Saved every day", "One connected flow"),
        "chat": ("Smart Desk", [{"from": "customer", "text": f"{t_str[:24]} kaise milega?"}, {"from": "bot", "text": "Instant quote + onboarding link sent!"}]),
        "kpis": [{"label": "Speed", "value": "5x"}, {"label": "Sync", "value": "Live"}, {"label": "Saved", "value": "2 hrs/d"}],
        "bars": [32, 50, 67, 85, 96],
        "flow_scene": f"a sharp Indian founder at a clean minimalist desk transforming messy notebooks into a glowing workflow for {t_str[:40]}",
        "flow_action": "sleek dark-mode UI cards snapping into place with instant automated confirmations",
    }


def _pick_blueprint(t_str, history_tail=(), last_first_vis=None, last_layout=None):
    import hashlib
    recent_hooks = {h.get("hook") for h in (history_tail or [])[-2:] if isinstance(h, dict)}
    seed = int(hashlib.sha1(t_str.encode("utf-8")).hexdigest()[:8], 16)
    ordered = _V3_BLUEPRINTS[seed % len(_V3_BLUEPRINTS):] + _V3_BLUEPRINTS[:seed % len(_V3_BLUEPRINTS)]
    for hook_f, vis_seq in ordered:
        if hook_f not in recent_hooks and vis_seq[0] != last_first_vis and list(vis_seq) != list(last_layout or []):
            return hook_f, vis_seq
    for hook_f, vis_seq in ordered:
        if vis_seq[0] != last_first_vis and list(vis_seq) != list(last_layout or []):
            return hook_f, vis_seq
    return ordered[0]


def build_topic_script(cfg, topic, history_tail=(), last_first_vis=None, last_layout=None):
    """Synthesize a varied, Instagram-DNA-grounded ww_v3 script for any topic (never repeats the same layout/hook)."""
    t_str = (topic.get("topic") if isinstance(topic, dict) else str(topic or "")).strip() or "Business Automation"
    short_t = t_str[:28]
    prof = _topic_profile(t_str)
    kw = prof["kw"]
    hashtags = list(dict.fromkeys(prof["tags"] + ["#automation", "#smallbusiness"]))[:6]
    hook_formula, vis_seq = _pick_blueprint(t_str, history_tail, last_first_vis, last_layout)

    hook_lines = {
        "curiosity-gap": (f"{t_str}: kya ek smart system yeh sab khud sambhal sakta hai?", f"{short_t} khud chalega?"),
        "stakes-warning": (f"Agar {t_str} abhi bhi manual hai, toh roz leads miss ho rahi hain.", f"{short_t} manual = loss"),
        "number-proof": (f"{t_str} se roz ke do ghante aur har lead bach sakti hai.", f"2 hrs daily bachao"),
        "story-open": (f"Kal ek client ne poocha: {t_str} bina extra staff kaise hoga?", f"Bina extra staff?"),
        "contrarian": (f"{t_str} ke liye naya staff rakhna band karo, pehle system dekho.", f"Staff nahi, system"),
        "live-demo": (f"Dekho {t_str} sirf teen step mein live kaise kaam karta hai.", f"Live system dekho"),
    }
    h_vo, h_cap = hook_lines[hook_formula]

    beat_bank = {
        "hook_question": {
            "vis": "hook_question", "vo": h_vo, "cap": h_cap,
            "tag": hook_formula.upper().replace("-", " "), "h1": short_t, "h2": "Purana tarika slow hai",
            "data": {"chips": prof["pain_chips"]},
        },
        "zoom_text": {
            "vis": "zoom_text", "vo": h_vo, "cap": h_cap,
            "data": {"text": f"{short_t} ab zero manual", "highlight": ["zero", "manual"]},
        },
        "stat_counter": {
            "vis": "stat_counter",
            "vo": f"Smart setup ke baad {prof['stat'][1].lower()} sirf {prof['stat'][0]} mein hota hai.",
            "cap": f"{prof['stat'][0]} mein {prof['stat'][1]}",
            "tag": "BENCHMARK", "h1": short_t, "h2": prof["stat"][2],
            "data": {"value": prof["stat"][0], "label": prof["stat"][1], "sub": prof["stat"][2]},
        },
        "chat": {
            "vis": "chat",
            "vo": "Customer message aate hi system turant reply aur entry kar deta hai.",
            "cap": "Message aate hi auto reply",
            "tag": "LIVE FLOW", "h1": prof["chat"][0], "h2": "Zero missed inquiry",
            "data": {"chat_title": prof["chat"][0], "messages": prof["chat"][1]},
        },
        "phone": {
            "vis": "phone",
            "vo": f"Ek hi mobile screen par {short_t} ke saare updates live milte hain.",
            "cap": "Ek screen par full control",
            "tag": "MOBILE VIEW", "h1": short_t, "h2": "Owner dashboard",
            "data": {"screen_title": kw, "items": [prof["pain_chips"][0].replace("lost", "solved"), prof["stat"][2], "Daily summary"]},
        },
        "dashboard": {
            "vis": "dashboard",
            "vo": "Har inquiry, status aur result ek clean dashboard par dikhta hai.",
            "cap": "Sab kuch ek dashboard par",
            "tag": "COMMAND CENTER", "h1": "Live Metrics", "h2": short_t,
            "data": {"dash_title": short_t, "kpis": prof["kpis"], "bars": prof["bars"]},
        },
        "before_after": {
            "vis": "before_after",
            "vo": "Pehle copy-paste aur confusion tha, ab sab automatic track hota hai.",
            "cap": "Pehle chaos, ab clean flow",
            "tag": "BEFORE VS AFTER", "h1": "Real Upgrade", "h2": short_t,
            "data": {"before": {"title": "Pehle", "items": prof["pain_chips"][:2]}, "after": {"title": "Ab", "items": ["Instant sync", "Zero follow-up miss"]}},
        },
        "compare": {
            "vis": "compare",
            "vo": "Purane manual kaam aur Web Wizard system ka farq seedha dikhta hai.",
            "cap": "Manual vs Smart System",
            "tag": "COMPARISON", "h1": "Purana vs Naya", "h2": short_t,
            "data": {"left_title": "Manual", "right_title": "Web Wizard", "rows": [["Speed", "Ghanton", prof["stat"][0]], ["Tracking", "Excel", "Live"]]},
        },
        "checklist": {
            "vis": "checklist",
            "vo": f"{short_t} mein teen cheezein sabse zyada time bachati hain.",
            "cap": "3 cheezein jo game badalti hain",
            "tag": "SYSTEM", "h1": short_t, "h2": "Built for scale",
            "data": {"items": [f"{short_t} auto-capture", "Instant customer alert", "Daily owner report"]},
        },
        "timeline": {
            "vis": "timeline",
            "vo": f"Teen din ke andar {short_t} aapke business ke hisaab se live ho jata hai.",
            "cap": "3 din mein system live",
            "tag": "LAUNCH", "h1": "Fast Rollout", "h2": "Bina extra staff",
            "data": {"steps": [{"t": "Day 1", "s": "Setup"}, {"t": "Day 2", "s": "Testing"}, {"t": "Day 3", "s": "Live"}]},
        },
        "cta": {
            "vis": "cta",
            "vo": f"Apne business ke liye {short_t} ka live demo dekhna hai toh DM karein {kw}.",
            "cap": f"Demo ke liye DM karein {kw}",
            "tag": "NEXT STEP", "h1": f"DM {kw}", "h2": "Custom walkthrough",
            "data": {"keyword": kw, "line": f"Comment {kw}"},
        },
    }

    beats = []
    for idx_v, vis in enumerate(vis_seq):
        b = json.loads(json.dumps(beat_bank[vis]))
        if idx_v == 0:
            b["vo"] = h_vo
            b["cap"] = h_cap
        beats.append(b)

    captions_by_hook = {
        "curiosity-gap": f"{t_str} - kya aapka system khud kaam karta hai? Comment {kw} aur live setup dekho.",
        "stakes-warning": f"Har din manual kaam se leads aur time dono ja rahe hain. {t_str} ke liye comment {kw}.",
        "number-proof": f"{prof['stat'][0]} mein {prof['stat'][1]}! {t_str} ka exact workflow chahiye toh DM {kw}.",
        "story-open": f"Bina extra staff ke {t_str} kaise chalaye? Poora system dekhne ke liye comment {kw}.",
        "contrarian": f"Zyada staff nahi, sahi automation chahiye. {t_str} demo ke liye {kw} likho.",
        "live-demo": f"3-step {t_str} system live walkthrough. Comment {kw} aur link DM mein pao.",
    }
    return {
        "title": t_str,
        "hook_formula": hook_formula,
        "caption": f"{captions_by_hook[hook_formula]} {' '.join(hashtags[:3])}",
        "hashtags": hashtags,
        "first_comment": f"Comment '{kw}' - hum {t_str} ka exact demo aur pricing bhejenge.",
        "beats": beats,
    }


def generate_script(cfg, topic, settings, llm=None, brief=None, playbook=None, history_tail=(), feedback=None, last_first_vis=None, last_layout=None, max_tries=4, route=None, originality_fn=None, allow_template=False, creative_brief=None):
    """-> (script, notes). Raises RuntimeError with all collected reasons if no version passes."""
    reg = REGISTRY[cfg["renderer"]]; example = example_script(cfg)
    if llm is None:
        if not allow_template:
            t_str = (topic.get("topic") if isinstance(topic, dict) else str(topic or "")).strip() or "this concept"
            raise RuntimeError(f"needs creative brief: no brief/script supplied for '{t_str}' (template generation disabled in production)")
        if cfg["renderer"] == "ww_v3":
            script = build_topic_script(cfg, topic, history_tail=history_tail, last_first_vis=last_first_vis, last_layout=last_layout)
            if route and route.get("route_id"):
                script["route_id"] = route["route_id"]
                script["route_name"] = route.get("route_name")
            return script, ["template mode (--allow-template): synthesized ww_v3 script"]
        if example:
            ti = check_topic_integrity(topic, example)
            if ti["ok"]:
                script = json.loads(json.dumps(example))
                script["title"] = topic.get("topic") or script.get("title", "Episode")
                if route and route.get("route_id"):
                    script["route_id"] = route["route_id"]
                    script["route_name"] = route.get("route_name")
                return script, ["template mode (--allow-template): matched template"]
            t_str = (topic.get("topic") if isinstance(topic, dict) else str(topic or "")).strip()
            script = json.loads(json.dumps(example))
            script["title"] = t_str or script.get("title", "Episode")
            script["caption"] = f"{t_str} - full breakdown and setup. DM DEMO for details."
            script["first_comment"] = f"Comment DEMO for {t_str}."
            if script.get("beats"):
                script["beats"][0]["vo"] = f"{t_str}: dekhte hain iska asli breakdown aur solution."
                script["beats"][0]["cap"] = f"{t_str[:34]}"
            if route and route.get("route_id"):
                script["route_id"] = route["route_id"]
                script["route_name"] = route.get("route_name")
            return script, ["template mode (--allow-template): topic-adapted template"]
        raise RuntimeError("No LLM configured and no example script found; pass --script <file> to supply a ready script")
    errors, notes = [], []
    orig_check = originality_fn or check_originality
    for attempt in range(1, max_tries + 1):
        system, user = build_prompt(cfg, brief or {}, playbook or {}, topic, settings, history_tail, feedback, errors, example, route=route, creative_brief=creative_brief)
        try:
            script = parse_json(llm(system, user))
        except Exception as e:
            errors = [f"reply was not valid JSON: {e}"]; notes.append(f"attempt {attempt}: invalid JSON"); continue
        errs, warn = validate_script(script, reg["allowed_vis"] + [reg["end_vis"]], {**settings, "max_words": cfg["max_words"]}, last_first_vis)
        errs += validate_schema(cfg["renderer"], script)
        if "\u2014" in json.dumps(script, ensure_ascii=False):
            errs.append("script contains em dash (\u2014); use hyphen (-) instead")
        orig = orig_check(script)
        if not orig.get("ok", True):
            errs.append(f"too similar to reference reel {orig.get('closest_shortcode')} (overlap {orig.get('max_overlap')})")
        from .planner import layout_fingerprint
        if last_layout and list(layout_fingerprint(script)) == list(last_layout):
            errs.append(f"same visual sequence as the previous reel {list(last_layout)} - choose different scene types/order")
        if len({b.get("vis") for b in script.get("beats", [])}) < 4 and cfg["renderer"] == "ww_v3":
            errs.append("use at least 4 different vis types")
        if errs:
            errors = errs; notes.append(f"attempt {attempt}: rejected by validator ({len(errs)} issue(s))"); continue
        try:
            crit = parse_json(llm("You are a strict short-form video editor.", critique_prompt(script)))
        except Exception:
            crit = {"pass": True, "issues": []}; notes.append("critique reply unreadable; validator result kept")
        if not crit.get("pass", True):
            errors = [f"editor: {i}" for i in crit.get("issues", ["rejected"])]; notes.append(f"attempt {attempt}: rejected by editor"); continue
        if route and route.get("route_id"):
            script["route_id"] = route["route_id"]
            script["route_name"] = route.get("route_name")
        notes.append(f"attempt {attempt}: accepted" + (f" with warnings {warn}" if warn else ""))
        return script, notes
    raise RuntimeError("no script passed validation after %d tries. Last reasons: %s" % (max_tries, "; ".join(errors)))
