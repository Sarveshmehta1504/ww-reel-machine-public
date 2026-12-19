"""Script validation (Station 4): structure, length, forbidden claims, text hygiene, hook. Pure functions."""
import re


def words(text):
    return re.findall(r"[\w\u0900-\u097F\u0A80-\u0AFF'’%₹]+", text or "")


def voice_word_count(script):
    return sum(len(words(b.get("vo", ""))) for b in script.get("beats", []))


def onscreen_text(script):
    """Collect every string shown on screen (renderer-agnostic: lines, headline, sub, tags, bars)."""
    out = []
    def walk(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, (list, tuple)):
            for i in x: walk(i)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k in ("vo", "vis", "start", "dur", "style"):
                    continue
                walk(v)
    for b in script.get("beats", []):
        for k in ("lines", "headline", "sub", "left_tag", "right_tag", "right_big", "bars", "data", "clock_text", "title", "text"):
            if k in b: walk(b[k])
    return [t for t in out if t and not re.fullmatch(r"(sm|ser|md|big|hi|him|cream|gold|white)", t)]


def text_hygiene(texts):
    """Heuristic spelling/format check (no dictionary offline): doubled words, 4+ repeated chars, stray brackets, double spaces."""
    issues = []
    for t in texts:
        if re.search(r"\b(\w{2,})\s+\1\b", t, re.I):
            issues.append(f"doubled word: {t!r}")
        if re.search(r"(.)\1{3,}", t) and not re.search(r"[.!?\-=_*]{4,}", t):
            issues.append(f"repeated characters: {t!r}")
        if t.count("(") != t.count(")") or t.count("[") != t.count("]"):
            issues.append(f"unbalanced brackets: {t!r}")
        if "  " in t.strip():
            issues.append(f"double space: {t!r}")
    return issues


def find_forbidden(text, patterns):
    return [p for p in patterns if re.search(p, text or "", re.I)]


def validate_script(script, allowed_vis, settings, last_first_vis=None):
    """Return (errors, warnings). Errors block the script; warnings are logged."""
    errs, warn = [], []
    beats = script.get("beats") or []
    if not (5 <= len(beats) <= 16):
        errs.append(f"needs 5-16 beats, has {len(beats)}")
    for i, b in enumerate(beats):
        if b.get("vis") not in allowed_vis and b.get("vis") != "end":
            errs.append(f"beat {i}: vis {b.get('vis')!r} not supported by renderer")
        if not (b.get("vo") or "").strip() and b.get("vis") != "end":
            errs.append(f"beat {i}: empty voiceover")
    if beats and beats[-1].get("vis") not in ("cta", "cta_v2", "brand_cta", "collage_cta", "split_vote", "end"):
        errs.append("last beat must be a CTA visual")
    n = voice_word_count(script)
    if n > settings["max_words"]:
        errs.append(f"{n} voiceover words, max {settings['max_words']}")
    if n < 35:
        errs.append(f"only {n} voiceover words, too thin for {settings['min_duration_sec']:.0f}s+")
    alltext = " ".join([b.get("vo", "") for b in beats] + onscreen_text(script) + [script.get("caption", "")])
    for p in find_forbidden(alltext, settings["forbidden_claims"]):
        errs.append(f"forbidden/unverifiable claim matches /{p}/")
    for i in text_hygiene(onscreen_text(script)):
        warn.append(i)
    if not script.get("caption"):
        errs.append("missing caption")
    tags = re.findall(r"#\w+", script.get("caption", "") + " " + " ".join(script.get("hashtags", [])))
    if script.get("hashtags") is not None and not (5 <= len(set(tags)) <= 8):
        warn.append(f"{len(set(tags))} hashtags (target 5-8)")
    if last_first_vis and beats and beats[0].get("vis") == last_first_vis:
        warn.append(f"opens with the same visual as the previous reel ({last_first_vis})")
    return errs, warn


_STOPWORDS = {
    "the", "and", "for", "with", "about", "from", "into", "your", "this", "that",
    "how", "what", "why", "aur", "hai", "hain", "mein", "par", "se", "ko", "ki", "ka", "ke",
    "ek", "jo", "aap", "bhi", "nahi", "kya", "true", "story", "saves",
}


def check_topic_integrity(topic, script):
    """Verify script hook + caption actually reflect the requested topic (prevents stale template leaks)."""
    t_str = topic.get("topic", "") if isinstance(topic, dict) else str(topic or "")
    kws = [w for w in re.findall(r"[a-z0-9]{3,}", t_str.lower()) if w not in _STOPWORDS]
    if not kws:
        return {"ok": True, "matched": [], "ratio": 1.0, "reason": "no keywords in topic"}
    beats = script.get("beats") or []
    hook = " ".join((beats[0].get("vo") or "", beats[0].get("cap") or "", beats[0].get("h1") or "")) if beats else ""
    body = " ".join((b.get("vo") or "") + " " + (b.get("cap") or "") for b in beats)
    hay = f"{hook} {script.get('caption', '')} {body}".lower()
    matched = [k for k in kws if k in hay]
    ratio = round(len(matched) / len(kws), 2)
    ok = len(matched) >= 1 and (len(kws) == 1 or ratio >= 0.2)
    reason = "ok" if ok else f"topic mismatch: none/few keywords from {kws!r} found in script hook/caption"
    return {"ok": ok, "matched": matched, "ratio": ratio, "reason": reason}
