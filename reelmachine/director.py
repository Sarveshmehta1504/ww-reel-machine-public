"""Phase F - Channel onboarding (add-client), orchestrated make, scheduler queue, and insta-p8 keyword CTA sync."""
from __future__ import annotations

import datetime
import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

from . import approve, daily, decide as decide_mod, quality
from .config import load_client, load_settings
from .util import ROOT, read_json, write_json

DB_PATH = ROOT / "research" / "research.db"


def _ensure_schedule_table(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS schedule_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client TEXT NOT NULL,
            concept TEXT NOT NULL,
            lang TEXT DEFAULT 'hi-en',
            route_id TEXT,
            publish_at TEXT,
            status TEXT DEFAULT 'queued',
            bundle_dir TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()


def add_client(slug: str, name: str | None = None, lang: str = "hi-en", instagram: str = "") -> dict[str, Any]:
    """Scaffold clients/<slug>/client.json, growth.json, and ONBOARDING.md."""
    slug_clean = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-")
    cdir = ROOT / "clients" / slug_clean
    cdir.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(ROOT))
    import voices as v_mod
    v_cfg = v_mod.select_voice(lang=lang, route_id="R1")

    client_json = {
        "slug": slug_clean,
        "name": name or slug_clean.replace("-", " ").title(),
        "language": lang,
        "instagram": instagram or f"@{slug_clean.replace('-', '_')}",
        "renderer": "ww_v3",
        "reels_per_day": 1,
        "daily_enabled": True,
        "min_duration_sec": 20,
        "max_duration_sec": 60,
        "max_words": 150,
        "no_repeat_days": 14,
        "tts": {
            "backend": "elevenlabs_web",
            "web_voice": v_cfg.get("web_voice"),
            "voice_id": v_cfg.get("voice_id"),
            "model_id": v_cfg.get("model_id"),
            "edge_voice": v_cfg.get("edge_voice"),
            "voice_settings": v_cfg.get("voice_settings"),
        },
    }
    growth_json = {
        "pillars": {"education": 0.4, "problem": 0.35, "offer": 0.25},
        "topics": [
            {"topic": f"{client_json['name']} core problem and fast fix", "pillar": "problem"},
            {"topic": f"3 workflows {client_json['name']} automates", "pillar": "education"},
            {"topic": f"How to start with {client_json['name']}", "pillar": "offer"},
        ],
    }
    onboarding_md = (
        f"# Onboarding Checklist: {client_json['name']} (`{slug_clean}`)\n\n"
        f"- [ ] Review `clients/{slug_clean}/client.json` and `growth.json`\n"
        f"- [ ] Connect Instagram Business/Creator account to Meta Business Login (`insta-p8/` via `./scripts/dm_system.sh`)\n"
        f"- [ ] Verify Telegram approval chat (`TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID` in `.env`)\n"
        f"- [ ] Dry-run: `python3 reel.py daily --client {slug_clean} --tts edge --no-send`\n"
    )
    write_json(cdir / "client.json", client_json)
    write_json(cdir / "growth.json", growth_json)
    (cdir / "ONBOARDING.md").write_text(onboarding_md, encoding="utf-8")
    return {"ok": True, "slug": slug_clean, "dir": str(cdir)}


def sync_insta_p8_rule(keyword: str, reply_text: str, dm_text: str, client_slug: str = "web-wizard") -> dict[str, Any]:
    """Write keyword CTA rule for insta-p8 Meta Business Login webhook handling."""
    kw = re.sub(r"[^A-Za-z0-9_-]+", "", (keyword or "DEMO").upper()) or "DEMO"
    rules_dir = ROOT / "data" / client_slug / "insta_p8_rules"
    rules_dir.mkdir(parents=True, exist_ok=True)
    rule = {
        "client": client_slug,
        "keyword": kw,
        "comment_reply": reply_text,
        "dm_message": dm_text,
        "mode": "meta_business_api_webhook",
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    out = rules_dir / f"{kw.lower()}.json"
    write_json(out, rule)
    return {"ok": True, "rule_path": str(out), "keyword": kw}


def schedule_enqueue(client: str, concept: str, publish_at: str, lang: str = "hi-en", route_id: str | None = None) -> dict[str, Any]:
    """Add a reel slot to the scheduler queue in research.db."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    _ensure_schedule_table(conn)
    cur = conn.execute(
        "INSERT INTO schedule_queue (client, concept, lang, route_id, publish_at, status) VALUES (?, ?, ?, ?, ?, 'queued')",
        (client, concept, lang, route_id, publish_at),
    )
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid, "client": client, "concept": concept, "publish_at": publish_at, "status": "queued"}


def schedule_list(limit: int = 20) -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return []
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    _ensure_schedule_table(conn)
    rows = conn.execute("SELECT * FROM schedule_queue ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def _next_slot(client: str, day_str: str) -> int:
    base = ROOT / "runs" / client / day_str
    if not base.exists():
        return 0
    existing = [int(p.name.replace("slot", "")) for p in base.glob("slot*") if p.name.replace("slot", "").isdigit()]
    return (max(existing) + 1) if existing else 0


def make_reel(
    concept: str,
    client: str = "web-wizard",
    lang: str = "hi",
    goal: str = "leads",
    ref_dna: list[str] | None = None,
    tts_backend: str = "elevenlabs_web",
    send: bool = False,
    script_path: str | None = None,
    slot: int | None = None,
) -> dict[str, Any]:
    """Orchestrated Director pipeline: decide -> render -> contact sheet + QC -> post.md + insta-p8 rule."""
    slug = re.sub(r"[^a-z0-9]+", "-", concept.lower()).strip("-")[:36] or "reel"
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    work = ROOT / "runs" / "make" / f"{stamp}_{slug}"
    work.mkdir(parents=True, exist_ok=True)

    decision = decide_mod.decide(concept, lang=lang, goal=goal, ref_dna=ref_dna, out_dir=work, client=client)
    primary_rid = decision["primary_route"]["route_id"]
    primary_rname = decision["primary_route"]["route_name"]
    if primary_rid in {"R15", "R16"}:
        # These episodes have bespoke sets and an offline score. Never silently
        # route a request to the unrelated generic daily renderer or post it.
        return local_episode_bundle(work, decision)
    renderer_map = {"R1": "ww_v3", "R2": "toon", "R7": "flow"}
    renderer = renderer_map.get(primary_rid, "ww_v3")
    use_slot = slot if slot is not None else _next_slot(client, datetime.date.today().isoformat())

    res = daily.run_one(
        client,
        slot=use_slot,
        tts_backend=tts_backend,
        script_path=script_path,
        topic=concept,
        redo=True,
        send=False,
        renderer=renderer,
    )
    mp4 = Path(res["video"])
    sheet = quality.build_contact_sheet(mp4, work / "contact_sheet.png")
    quality.record_qc_score(mp4, res["gate"], client=client, route_id=primary_rid)

    sc = read_json(mp4.parent / "script.json", {}) or {}
    kw = "DEMO"
    for b in reversed(sc.get("beats", [])):
        if isinstance(b.get("data"), dict) and b["data"].get("keyword"):
            kw = str(b["data"]["keyword"])
            break
    p8 = sync_insta_p8_rule(kw, f"Check your DM for {kw}!", f"Here is the link/details for {concept}.", client_slug=client)

    post_md = (
        f"# Ready-to-Post Bundle: {concept}\n\n"
        f"- **Route**: `{primary_rid} {primary_rname}` (renderer `{renderer}`)\n"
        f"- **Video**: `{mp4}`\n"
        f"- **Contact Sheet**: `{sheet}`\n"
        f"- **QC Pass**: `{res['gate']['pass']}`\n"
        f"- **Keyword CTA (`insta-p8`)**: `{kw}` -> `{p8['rule_path']}`\n\n"
        f"## Caption\n{sc.get('caption', '')}\n\n"
        f"## Hashtags\n{' '.join(sc.get('hashtags', []))}\n\n"
        f"## First Comment\n{sc.get('first_comment', '')}\n"
    )
    (work / "post.md").write_text(post_md, encoding="utf-8")

    if send and approve.configured():
        cfg = load_client(client)
        key = f"{client}|{datetime.date.today().isoformat()}|{use_slot}"
        approve.send_for_approval(mp4, {**sc, "route_id": primary_rid, "route_name": primary_rname}, res["gate"], key, cfg.get("name", client))

    out = {
        "ok": True,
        "work_dir": str(work),
        "decision_json": str(work / "decision.json"),
        "video": str(mp4),
        "contact_sheet": sheet,
        "post_md": str(work / "post.md"),
        "insta_p8_rule": p8["rule_path"],
        "gate_pass": res["gate"]["pass"],
        "route_id": primary_rid,
    }
    return out


def local_episode_bundle(work, decision):
    """Resolve an exact authored episode only after the finished file passes its gate."""
    base = ROOT / 'animations' / 'cake-case'
    rid = decision['primary_route']['route_id']
    for ep, name in enumerate(('Missing-Cake', 'Seven-Letters', 'Just-One-Post'), 1):
        spec = read_json(base / 'decisions' / str(ep) / 'reference.json', {}) or {}
        if spec.get('adaptation') != decision['concept'] or rid != ('R16' if ep == 3 else 'R15'):
            continue
        video = base / f'{name}.mp4'
        sheet = base / f'{name}-Shots.jpg'
        report = read_json(base / f'{name}-QC.json', {}) or {}
        if not (video.exists() and sheet.exists() and report.get('pass') and report.get('narration')):
            raise ValueError(f'Rebuild and check episode {ep} per animations/cake-case/README.md')
        return {'ok': True, 'work_dir': str(work), 'decision_json': str(work / 'decision.json'),
                'video': str(video), 'contact_sheet': str(sheet), 'post_md': str(base / 'Posts.txt'),
                'insta_p8_rule': None, 'gate_pass': True, 'route_id': rid, 'published': False}
    raise ValueError('The selected episode tag requires its original concept. Author a new scene for a different story.')
