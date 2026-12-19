#!/usr/bin/env python3
"""Phase A: ReelDNA reference intake & originality guard.

Supports:
  python3 -m research.dna <file.mp4 | folder | url | reference_urls.txt> [--max-per-profile 2]
  python3 reel.py learn <target>

Produces:
  - research.db `reel_dna` row
  - research/dna/<id>.json
  - research/dna/<id>.md
"""
from __future__ import annotations

import argparse
import json
import random
import re
import statistics
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

RESEARCH_DIR = Path(__file__).resolve().parent
ROOT = RESEARCH_DIR.parent
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

import db
import ig_saved
import teardown


def _classify_hook_type(hook_text: str) -> str:
    t = (hook_text or "").lower()
    if not t.strip():
        return "visual-hook"
    if any(w in t for w in ("?", "kyon", "why", "how", "kaise", "kem", "what", "kya")):
        return "curiosity-gap"
    if any(w in t for w in ("stop", "mat", "warning", "mistake", "galti", "fail", "dub", "lost", "cost")):
        return "stakes-warning"
    if re.search(r"\b\d+\b", t):
        return "number-proof"
    if any(w in t for w in ("never", "nobody", "secret", "truth", "sach", "hack")):
        return "contrarian"
    return "story-open"


def _analyze_audio_features(mp4: Path, transcript_text: str, dur: float) -> dict[str, Any]:
    """Compute local music presence & SFX density heuristics from audio RMS."""
    words = transcript_text.split()
    wpm = round((len(words) / dur) * 60.0, 2) if dur > 0 else 0.0
    music_present = False
    sfx_density = "low"
    try:
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "a.wav"
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)],
                check=True,
            )
            raw = np.frombuffer(wav.read_bytes()[44:], dtype=np.int16).astype(np.float32) / 32768.0
            if raw.size > 1600:
                rms_sec = [float(np.sqrt(np.mean(raw[i:i + 16000] ** 2))) for i in range(0, len(raw) - 16000, 16000)]
                if rms_sec:
                    quiet_floor = float(np.percentile(rms_sec, 20))
                    peaks = sum(1 for r in rms_sec if r > np.median(rms_sec) * 1.8)
                    music_present = quiet_floor > 0.015
                    sfx_density = "high" if peaks >= max(3, dur / 8) else ("medium" if peaks >= 2 else "low")
    except Exception:
        pass

    vo_style = "fast-narration" if wpm >= 150 else ("conversational" if wpm >= 85 else ("sparse" if wpm > 0 else "music-only"))
    lang_guess = "hi/gu" if re.search(r"[\u0900-\u097F\u0A80-\u0AFF]", transcript_text) else ("en" if wpm > 0 else "unknown")
    return {
        "language": lang_guess,
        "voiceover_style": vo_style,
        "words_per_min": wpm,
        "music_presence": music_present,
        "sfx_density": sfx_density,
        "audio_source_guess": "original-voiceover + bed (heuristic guess)" if wpm > 20 else "trending-or-music-bed (heuristic guess)",
    }


def _ollama_vision_hint(frame_path: Path) -> str | None:
    """Optional local Ollama vision classification if Ollama is running locally (never required)."""
    try:
        import base64
        b64 = base64.b64encode(frame_path.read_bytes()).decode("ascii")
        req = urllib.request.Request(
            "http://127.0.0.1:11434/api/generate",
            data=json.dumps({
                "model": "llava",
                "prompt": "Classify this video frame in 2 words (e.g. talking head, 3d cartoon, 2d cartoon, screen recording, kinetic typography, ai illustration, b-roll).",
                "images": [b64],
                "stream": False,
            }).encode(),
            headers={"content-type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=4) as r:
            return (json.loads(r.read()).get("response") or "").strip()[:48] or None
    except Exception:
        return None


def _extract_palette_and_lighting(frame_files: list[Path]) -> tuple[list[str], str]:
    """Extract top 5 dominant hex colors and lighting contrast from sampled frames."""
    if not frame_files:
        return ["#18181B", "#F59E0B", "#FFFFFF"], "unknown"
    samples = []
    lums = []
    for fp in frame_files[:6]:
        try:
            im = Image.open(fp).convert("RGB").resize((32, 32), Image.Resampling.LANCZOS)
            arr = np.asarray(im, dtype=np.uint8).reshape(-1, 3)
            # Quantize to 32-step buckets to find dominant colors cleanly
            q = (arr // 32) * 32 + 16
            samples.append(q)
            lums.append(float(np.mean(arr)) / 255.0)
        except Exception:
            continue
    if not samples:
        return ["#18181B", "#F59E0B", "#FFFFFF"], "unknown"
    all_px = np.vstack(samples)
    uniq, counts = np.unique(all_px, axis=0, return_counts=True)
    top_idx = np.argsort(-counts)[:5]
    palette = [f"#{int(r):02X}{int(g):02X}{int(b):02X}" for r, g, b in uniq[top_idx]]
    avg_lum = sum(lums) / len(lums)
    lighting = "bright_clean" if avg_lum > 0.58 else ("moody_dark" if avg_lum < 0.34 else "balanced_contrast")
    return palette, lighting


def _build_shot_list(segments: list[dict[str, Any]], dur: float, hook_text: str, cta_text: str) -> list[dict[str, Any]]:
    """Convert 1fps segments into a structured shot list with framing, action, cut_type, and SFX."""
    if not segments:
        return []
    shots: list[dict[str, Any]] = []
    n = len(segments)
    for i, seg in enumerate(segments):
        t0 = float(seg.get("sec", i))
        t1 = float(segments[i + 1]["sec"]) if i + 1 < n else round(max(t0 + 1.0, dur), 2)
        m = seg.get("method", "unknown")
        role = "hook" if i == 0 else ("cta" if i == n - 1 else "escalation")
        framing = "close-up" if i == 0 else ("medium-two-shot" if "cartoon" in m else "medium")
        on_screen = hook_text[:48] if i == 0 else (cta_text[:48] if i == n - 1 else "")
        shots.append({
            "shot_index": i + 1,
            "t_start": round(t0, 2),
            "t_end": round(t1, 2),
            "role": role,
            "framing": framing,
            "subject": m.replace("_", " "),
            "action": "hook_interrupt" if i == 0 else ("payoff_cta" if i == n - 1 else "visual_progression"),
            "background": "layered_scene" if "cartoon" in m else "studio_or_ui",
            "on_screen_text": on_screen,
            "sfx": "whoosh_pop" if i in (0, n - 1) else "cut_tick",
            "cut_type": "hard_cut" if i > 0 else "open",
        })
    return shots


def _classify_visual_methods(mp4: Path, shortcode: str, dur: float, cuts_pm: float) -> dict[str, Any]:
    """Extract 1fps frames and classify visual production method per segment."""
    frames_dir = db.DNA_DIR / "frames" / shortcode
    frames_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", "fps=1,scale=360:-1", str(frames_dir / "f_%03d.jpg")],
        check=True,
    )
    frame_files = sorted(frames_dir.glob("f_*.jpg"))[:15]
    segments = []
    methods_seen = []
    prev_arr = None
    for idx, fp in enumerate(frame_files):
        arr = np.asarray(Image.open(fp).convert("RGB"), dtype=np.float32) / 255.0
        sat = float(np.mean(np.max(arr, axis=2) - np.min(arr, axis=2)))
        dx = float(np.mean(np.abs(np.diff(arr, axis=1))))
        diff_prev = float(np.mean(np.abs(arr - prev_arr))) if prev_arr is not None else 0.0
        prev_arr = arr

        if dx > 0.14 and sat < 0.15:
            m = "kinetic_typography"
        elif sat > 0.35 and dx < 0.08:
            m = "2d_or_3d_cartoon"
        elif diff_prev > 0.25 and cuts_pm >= 18:
            m = "ai_image_slideshow"
        elif diff_prev < 0.05:
            m = "screen_recording_or_static_ui"
        else:
            m = "talking_head_or_live_action"
        methods_seen.append(m)
        segments.append({"sec": idx, "method": m, "frame": str(fp)})

    ollama_hint = _ollama_vision_hint(frame_files[len(frame_files) // 2]) if frame_files else None
    counts: dict[str, int] = {}
    for m in methods_seen:
        counts[m] = counts.get(m, 0) + 1
    primary = max(counts, key=counts.get) if counts else "unknown"
    if len(counts) >= 3:
        primary = f"mixed ({primary})"
    conf = round((counts.get(max(counts, key=counts.get), 0) / max(1, len(methods_seen))), 2) if counts else 0.0
    evidence = [str(frame_files[0]), str(frame_files[len(frame_files) // 2]), str(frame_files[-1])] if len(frame_files) >= 3 else [str(f) for f in frame_files]
    palette, lighting = _extract_palette_and_lighting(frame_files)
    return {
        "method_primary": primary,
        "confidence": conf,
        "ollama_hint": ollama_hint,
        "hex_palette": palette,
        "lighting": lighting,
        "camera_moves": ["push_in", "hard_cut"] if cuts_pm >= 10 else ["slow_drift"],
        "parallax_layers": 3 if "cartoon" in primary else 1,
        "evidence_frames": evidence,
        "segments": segments,
    }


def _why_it_works(dur: float, cuts_pm: float, wpm: float, hook_type: str, hook_text: str, cta: str) -> list[dict[str, Any]]:
    hyps = [
        {
            "rank": 1,
            "hypothesis": f"0-3s {hook_type} hook stops scroll immediately",
            "evidence": f"Hook='{hook_text[:80]}' within first 3s; WPM={wpm}",
        },
        {
            "rank": 2,
            "hypothesis": "Pacing & pattern interrupts sustain watch time",
            "evidence": f"Duration={dur}s, cut_rate={cuts_pm} cuts/min (~{round(60 / max(cuts_pm, 1), 1)}s/cut)",
        },
        {
            "rank": 3,
            "hypothesis": "Clear payoff / comment-bait ending drives saves & replies",
            "evidence": f"Closing CTA='{cta[:80] or 'visual/loop ending'}'",
        },
    ]
    return hyps


def originality_check(
    candidate_text: str,
    dna_card: dict[str, Any],
    max_ngram_overlap: float = 0.25,
    candidate_shots: list[dict[str, Any]] | None = None,
    max_shot_similarity: float = 0.75,
) -> dict[str, Any]:
    """Compare candidate script/brief and optional shot list against a ReelDNA card; block if too close."""
    ref_text = " ".join([
        str(dna_card.get("structure", {}).get("hook_text") or ""),
        str(dna_card.get("structure", {}).get("transcript") or ""),
    ])
    def _ngrams(txt: str, n: int) -> set[tuple[str, ...]]:
        toks = re.findall(r"\w+", txt.lower())
        return {tuple(toks[i:i + n]) for i in range(max(0, len(toks) - n + 1))}

    c2, r2 = _ngrams(candidate_text, 2), _ngrams(ref_text, 2)
    c3, r3 = _ngrams(candidate_text, 3), _ngrams(ref_text, 3)
    ov2 = len(c2 & r2) / max(1, len(c2))
    ov3 = len(c3 & r3) / max(1, len(c3))
    text_score = round(max(ov2, ov3), 3)

    shot_score = 0.0
    ref_shots = dna_card.get("shot_list") or []
    if candidate_shots and ref_shots:
        pairs = min(len(candidate_shots), len(ref_shots))
        matches = 0
        for cs, rs in zip(candidate_shots[:pairs], ref_shots[:pairs]):
            if (cs.get("framing") == rs.get("framing")) and (cs.get("cut_type") == rs.get("cut_type")):
                matches += 1
        shot_score = round(matches / max(1, pairs), 3)

    blocked = (text_score > max_ngram_overlap) or (shot_score > max_shot_similarity)
    return {
        "original": not blocked,
        "overlap_score": text_score,
        "shot_similarity": shot_score,
        "threshold": max_ngram_overlap,
        "shot_threshold": max_shot_similarity,
        "blocked": blocked,
    }


def build_dna_card(post_id: int) -> dict[str, Any]:
    conn = db.get_conn()
    row = conn.execute(
        """
        SELECT p.*, t.duration_sec, t.cuts_count, t.cuts_per_min, t.word_count,
               t.words_per_min, t.hook_text, t.cta_text, t.visual_style, t.caption_style, t.transcript_text
        FROM posts p
        JOIN teardowns t ON t.post_id = p.id
        WHERE p.id = ?
        """,
        (post_id,),
    ).fetchone()
    if not row:
        raise ValueError(f"Post #{post_id} has no teardown yet")

    mp4 = Path(row["video_path"])
    code = row["shortcode"]
    dur = float(row["duration_sec"] or 0.0)
    cuts_pm = float(row["cuts_per_min"] or 0.0)
    transcript = str(row["transcript_text"] or "")
    hook_text = str(row["hook_text"] or "")
    cta_text = str(row["cta_text"] or "")
    hook_type = _classify_hook_type(hook_text)

    audio = _analyze_audio_features(mp4, transcript, dur)
    visual = _classify_visual_methods(mp4, code, dur, cuts_pm)
    shot_list = _build_shot_list(visual.get("segments", []), dur, hook_text, cta_text)
    hyps = _why_it_works(dur, cuts_pm, audio["words_per_min"], hook_type, hook_text, cta_text)

    card: dict[str, Any] = {
        "post_id": post_id,
        "shortcode": code,
        "url": row["url"],
        "creator_handle": row["creator_handle"],
        "metrics": {
            "view_count": row["view_count"],
            "like_count": row["like_count"],
            "account_median": row["account_median"],
            "outlier_score": row["outlier_score"],
        },
        "structure": {
            "duration_sec": dur,
            "hook_text": hook_text,
            "hook_type": hook_type,
            "cuts_per_min": cuts_pm,
            "visual_reset_sec": round(60.0 / max(cuts_pm, 1.0), 1),
            "cta": cta_text,
            "transcript": transcript,
        },
        "shot_list": shot_list,
        "caption_style": str(row["caption_style"] or "bottom-third bold kinetic"),
        "audio": audio,
        "visual": visual,
        "why_it_works": hyps,
        "reusable": ["structure", "pacing", "hook_type", "caption_style"],
        "never_reuse": ["script_lines", "footage", "voice", "characters", "music", "logos"],
    }

    db.DNA_DIR.mkdir(parents=True, exist_ok=True)
    json_path = db.DNA_DIR / f"{code}.json"
    md_path = db.DNA_DIR / f"{code}.md"
    json_path.write_text(json.dumps(card, indent=2, ensure_ascii=False), encoding="utf-8")

    metrics_line = (
        f"- **Views / Outlier**: {row['view_count']:,} views (median {row['account_median']:,}, outlier {row['outlier_score']}x)"
        if row["view_count"] and row["account_median"]
        else (f"- **Views**: {row['view_count']:,}" if row["view_count"] else "- **Views**: n/a")
    )
    md_lines = [
        f"# ReelDNA: {code} (post #{post_id})",
        f"- **URL**: {row['url'] or 'local'} | **Creator**: {row['creator_handle'] or 'unknown'}",
        metrics_line,
        f"- **Structure**: {dur}s, {cuts_pm} cuts/min (visual reset ~{round(60.0 / max(cuts_pm, 1.0), 1)}s), hook `{hook_type}`: \"{hook_text}\"",
        f"- **Audio**: {audio['language']}, {audio['voiceover_style']}, {audio['words_per_min']} WPM, music={audio['music_presence']}, sfx={audio['sfx_density']} ({audio['audio_source_guess']})",
        f"- **Visual Method**: `{visual['method_primary']}` (conf={visual['confidence']}, ollama={visual['ollama_hint']})",
        f"- **Evidence Frames**: {', '.join(visual['evidence_frames'])}",
        "",
        "## Why It Works",
        *[f"{h['rank']}. {h['hypothesis']} — *{h['evidence']}*" for h in hyps],
        "",
        "## Reusable vs Never Reuse",
        f"- **Reusable**: {', '.join(card['reusable'])}",
        f"- **Never reuse**: {', '.join(card['never_reuse'])}",
    ]
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    db.upsert_dna(
        conn,
        post_id,
        shortcode=code,
        hook_type=hook_type,
        method_primary=visual["method_primary"],
        wpm=audio["words_per_min"],
        cuts_per_min=cuts_pm,
        dna_json_path=str(json_path),
        dna_md_path=str(md_path),
        dna_json=card,
    )
    return card


def _parse_view_count(text: str) -> int | None:
    """Parse Instagram reel tile view count strings like '5.7M', '50.4K', '2,313'."""
    t = (text or "").strip().upper().replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*([KMB])?", t)
    if not m:
        return None
    val = float(m.group(1))
    mult = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(m.group(2) or "", 1)
    return int(val * mult)


def _ingest_ig_profile_or_reel(url: str, max_per_profile: int = 2) -> list[int]:
    """Calm, read-only Playwright crawl of an Instagram profile /reels/ or single reel URL.

    Prioritizes top-performing outlier reels by view_count vs account_median.
    """
    if not ig_saved.SESSION_FILE.exists():
        raise RuntimeError("Missing .ig_session.json for Instagram URL intake.")
    from playwright.sync_api import sync_playwright

    conn = db.get_conn()
    post_ids: list[int] = []
    is_single = ("/reel/" in url) or ("/p/" in url)
    target_url = url if is_single else (url.rstrip("/") + "/reels/" if not url.rstrip("/").endswith("/reels") else url)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            storage_state=str(ig_saved.SESSION_FILE),
            viewport={"width": 1280, "height": 900},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        )
        page = ctx.new_page()
        page.goto(target_url, wait_until="domcontentloaded", timeout=45_000)
        ig_saved._human_pause(2.5, 4.5)
        blocked = ig_saved._check_blocked(page)
        if blocked:
            browser.close()
            raise RuntimeError(f"Instagram blocked/prompted on {target_url}: {blocked}")

        handle_m = re.search(r"instagram\.com/([^/?#]+)", target_url)
        handle = handle_m.group(1) if handle_m else None
        account_median: int | None = None

        if is_single:
            reel_items = [{"href": target_url.split("?")[0], "view_count": None}]
        else:
            seen_map: dict[str, int | None] = {}
            scrolls = 3 if max_per_profile >= 4 else 1
            for s_idx in range(scrolls):
                tiles = page.evaluate(
                    """() => {
                        const out = [];
                        for (const a of document.querySelectorAll('a[href*="/reel/"]')) {
                            out.push({href: a.href.split('?')[0], text: (a.innerText || '').trim()});
                        }
                        return out;
                    }"""
                )
                for t in tiles:
                    h = t["href"]
                    vc = _parse_view_count(t.get("text") or "")
                    if h not in seen_map or (vc is not None and seen_map[h] is None):
                        seen_map[h] = vc
                if s_idx + 1 < scrolls:
                    page.mouse.wheel(0, 1200)
                    ig_saved._human_pause(2.0, 3.6)

            views = [v for v in seen_map.values() if v is not None and v > 0]
            account_median = int(statistics.median(views)) if views else None

            # Update view_count & outlier_score on any already-stored reels from this creator
            for h, vc in seen_map.items():
                code = ig_saved._shortcode(h)
                if not code or vc is None:
                    continue
                sc = f"ig_{code}"
                out_score = round(vc / max(account_median or 1000, 1000), 3)
                conn.execute(
                    "UPDATE posts SET view_count=?, account_median=?, outlier_score=?, creator_handle=COALESCE(creator_handle, ?) WHERE shortcode=?",
                    (vc, account_median, out_score, handle, sc),
                )
            conn.commit()

            ranked = sorted(seen_map.items(), key=lambda kv: (kv[1] if kv[1] is not None else -1), reverse=True)
            reel_items = [{"href": h, "view_count": vc} for h, vc in ranked[:max_per_profile]]

        for item in reel_items:
            rurl = str(item["href"])
            vc = item["view_count"]
            out_score = round(vc / max(account_median or 1000, 1000), 3) if (vc is not None and account_median) else None
            code = ig_saved._shortcode(rurl)
            if not code:
                continue
            sc = f"ig_{code}"
            existing = conn.execute("SELECT id, video_path FROM posts WHERE shortcode=?", (sc,)).fetchone()
            if existing and existing["video_path"] and Path(existing["video_path"]).exists():
                if vc is not None:
                    conn.execute(
                        "UPDATE posts SET view_count=?, account_median=?, outlier_score=?, creator_handle=COALESCE(creator_handle, ?) WHERE id=?",
                        (vc, account_median, out_score, handle, existing["id"]),
                    )
                    conn.commit()
                post_ids.append(existing["id"])
                continue
            try:
                page.goto(rurl, wait_until="domcontentloaded", timeout=45_000)
                ig_saved._human_pause(2.2, 4.2)
                blk = ig_saved._check_blocked(page)
                if blk:
                    browser.close()
                    raise RuntimeError(f"Instagram blocked/prompted on {rurl}: {blk}")
                meta = page.evaluate("""() => {
                    const g = (s) => document.querySelector(s)?.getAttribute('content') || '';
                    return { desc: g('meta[property="og:description"]'), title: g('meta[property="og:title"]') || document.title };
                }""")
            except RuntimeError:
                raise
            except Exception as e:
                print(f"[dna] skipping slow reel {rurl}: {e}")
                continue
            vid = ig_saved._download_reel(rurl, code)
            pid = db.upsert_post(
                conn,
                source="creator_reference",
                platform="instagram",
                url=rurl,
                shortcode=f"ig_{code}",
                creator_handle=handle,
                title=meta.get("title") or code,
                caption=meta.get("desc") or "",
                post_type="reel",
                view_count=vc,
                account_median=account_median,
                outlier_score=out_score,
                niche="creator_reference",
                video_path=str(vid) if vid else None,
                status="downloaded" if vid else "enriched",
            )
            post_ids.append(pid)
        browser.close()
    return post_ids


def learn(target: str, max_per_profile: int = 2, model_size: str = "small") -> dict[str, Any]:
    """Ingest a file, folder, URL, or URL list into teardowns + ReelDNA cards."""
    conn = db.get_conn()
    p = Path(target)
    post_ids: list[int] = []

    if p.exists() and p.is_file() and p.suffix.lower() == ".mp4":
        pid = db.upsert_post(
            conn, source="local_reference", platform="other", shortcode=p.stem,
            title=p.stem, post_type="reel", video_path=str(p.resolve()), status="downloaded",
        )
        post_ids.append(pid)
    elif p.exists() and p.is_dir():
        for mp4 in sorted(p.glob("*.mp4")):
            pid = db.upsert_post(
                conn, source="local_reference", platform="other", shortcode=mp4.stem,
                title=mp4.stem, post_type="reel", video_path=str(mp4.resolve()), status="downloaded",
            )
            post_ids.append(pid)
    elif p.exists() and p.is_file() and p.suffix.lower() == ".txt":
        urls = [ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]
        for u in urls:
            if "instagram.com" in u:
                post_ids.extend(_ingest_ig_profile_or_reel(u, max_per_profile=max_per_profile))
    elif target.startswith("http"):
        if "instagram.com" in target:
            post_ids.extend(_ingest_ig_profile_or_reel(target, max_per_profile=max_per_profile))
        else:
            db.INBOX_REELS_DIR.mkdir(parents=True, exist_ok=True)
            out_tpl = str(db.INBOX_REELS_DIR / "yt_%(id)s.%(ext)s")
            subprocess.run(["yt-dlp", "--no-check-certificates", "-f", "bv*[height<=1280]+ba/b", "--merge-output-format", "mp4", "-o", out_tpl, target], check=True)
            for mp4 in sorted(db.INBOX_REELS_DIR.glob("yt_*.mp4")):
                pid = db.upsert_post(conn, source="url_reference", platform="youtube", url=target, shortcode=mp4.stem, title=mp4.stem, post_type="short", video_path=str(mp4), status="downloaded")
                post_ids.append(pid)
    else:
        raise FileNotFoundError(f"Unsupported learn target: {target}")

    teardown.run_teardowns(limit=max(10, len(post_ids)), model_size=model_size)
    cards = []
    for pid in post_ids:
        try:
            cards.append(build_dna_card(pid))
        except Exception as e:
            print(f"[dna] skipped post #{pid}: {e}")
    return {"ok": True, "learned": len(cards), "dna_files": [str(db.DNA_DIR / f"{c['shortcode']}.json") for c in cards]}


def list_refs(dna_dir: Path | None = None, runs_dir: Path | None = None) -> dict[str, Any]:
    """List all ReelDNA cards and which briefs/scripts each card influenced."""
    ddir = dna_dir or db.DNA_DIR
    rdir = runs_dir or (ROOT / "runs")
    influenced: dict[str, list[str]] = {}
    if rdir.exists():
        for fname in ("brief.json", "script.json", "decision.json"):
            for p in rdir.rglob(fname):
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    continue
                refs = data.get("references_used") or data.get("ref_dna") or []
                for rid in refs:
                    influenced.setdefault(str(rid), []).append(str(p.parent.relative_to(ROOT)))

    cards = []
    if ddir.exists():
        for jp in sorted(ddir.glob("*.json")):
            try:
                c = json.loads(jp.read_text(encoding="utf-8"))
            except Exception:
                continue
            sc = c.get("shortcode") or jp.stem
            st = c.get("structure") or {}
            vis = c.get("visual") or {}
            aud = c.get("audio") or {}
            cards.append({
                "id": sc,
                "creator": c.get("creator_handle") or "local",
                "hook_type": st.get("hook_type"),
                "method": vis.get("method_primary"),
                "duration_sec": st.get("duration_sec"),
                "cuts_per_min": st.get("cuts_per_min"),
                "wpm": aud.get("words_per_min"),
                "influenced": sorted(set(influenced.get(sc, []))),
            })
    return {"ok": True, "count": len(cards), "refs": cards}


def main() -> None:
    ap = argparse.ArgumentParser(description="ReelDNA intake (reelmachine learn)")
    ap.add_argument("target", help="mp4 file, folder, URL, or reference_urls.txt")
    ap.add_argument("--max-per-profile", type=int, default=2)
    ap.add_argument("--model", default="small")
    args = ap.parse_args()
    print(json.dumps(learn(args.target, max_per_profile=args.max_per_profile, model_size=args.model), indent=2))


if __name__ == "__main__":
    main()
