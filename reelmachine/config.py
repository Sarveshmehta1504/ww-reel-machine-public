"""Client + settings loading. Existing clients/<slug>/client.json files keep working unchanged;
optional clients/<slug>/growth.json adds topics, pillars and posting plan."""
import json, pathlib
from .util import ROOT, read_json

DEFAULT_SETTINGS = {
    "no_repeat_days": 14,
    "min_duration_sec": 25.0, "max_duration_sec": 45.0, "max_words": 110,
    "loudness_mean_min_db": -30.0, "loudness_mean_max_db": -12.0, "peak_max_db": -0.3,
    "max_silence_gap_sec": 0.7, "end_card_sec": 4.7,
    "max_render_attempts": 3, "research_stale_days": 7, "brief_stale_days": 7,
    "learn_after_hours": 48, "reels_per_day": 1,
    "forbidden_claims": [r"\bguarantee[sd]?\b", r"\b100\s*%\s*(result|success|viral)", r"\bviral\s+hoga\b",
                         r"\bdouble\s+(your\s+)?(sales|revenue)\b", r"\bno\.?\s*1\b", r"\bbest\s+in\s+india\b",
                         r"\bgaranti\b", r"\bpakka\b.*\b(sales|lead)"],
}
RENDERERS = ("ww_v3", "ww_v2", "client", "toon", "zach", "flow")


def load_settings():
    s = dict(DEFAULT_SETTINGS)
    s.update(read_json(ROOT / "config" / "settings.json", {}) or {})
    return s


def list_clients():
    d = ROOT / "clients"
    return sorted(p.name for p in d.iterdir() if p.is_dir() and (p / "client.json").exists()) if d.exists() else []


def load_client(slug):
    cdir = ROOT / "clients" / slug
    cfg = read_json(cdir / "client.json")
    if cfg is None:
        raise FileNotFoundError(f"clients/{slug}/client.json not found. Existing clients: {', '.join(list_clients()) or 'none'}")
    growth = read_json(cdir / "growth.json", {}) or {}
    cfg = {**cfg, **growth}
    cfg.setdefault("slug", slug)
    cfg.setdefault("renderer", "ww_v3" if slug == "web-wizard" else "client")
    cfg.setdefault("language", "gu" if cfg["renderer"] == "client" else "hi-en")
    cfg.setdefault("pillars", {"education": 0.4, "proof": 0.2, "offer": 0.2, "trend": 0.2})
    cfg.setdefault("topics", [])
    s = load_settings()
    for k in ("min_duration_sec", "max_duration_sec", "max_words", "end_card_sec", "reels_per_day", "no_repeat_days"):
        cfg.setdefault(k, s[k])
    if cfg["renderer"] not in RENDERERS:
        raise ValueError(f"client {slug}: renderer must be one of {RENDERERS}")
    cfg["_dir"] = str(cdir)
    return cfg


def abs_path(rel):
    p = pathlib.Path(rel)
    return p if p.is_absolute() else ROOT / p
