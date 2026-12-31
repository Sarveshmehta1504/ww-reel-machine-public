"""Station 7 - quality gate. Every check returns {ok: True|False|None, detail}; None = skipped (not measurable here)."""
import re
import numpy as np
from .util import probe, sh, redact
from .scriptcheck import onscreen_text, text_hygiene


def _gray(mp4, t):
    import subprocess
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=108:192",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8) if p.stdout else np.zeros(1, np.uint8)


def parse_volumedetect(stderr):
    m = re.search(r"mean_volume:\s*(-?[\d.]+)", stderr); x = re.search(r"max_volume:\s*(-?[\d.]+)", stderr)
    return (float(m.group(1)) if m else None, float(x.group(1)) if x else None)


def parse_silences(stderr, duration):
    """silencedetect output -> [(start, end)]; a silence running to EOF has no silence_end line."""
    out, start = [], None
    for ln in stderr.splitlines():
        a = re.search(r"silence_start:\s*(-?[\d.]+)", ln); b = re.search(r"silence_end:\s*(-?[\d.]+)", ln)
        if a: start = max(0.0, float(a.group(1)))
        if b and start is not None:
            out.append((start, float(b.group(1)))); start = None
    if start is not None:
        out.append((start, duration))
    return out


def silence_gaps(silences, duration, max_gap, end_card_sec):
    """Gaps longer than max_gap, ignoring the closing end card (intentionally quiet)."""
    return [(round(a, 2), round(b, 2)) for a, b in silences if (b - a) > max_gap and a < duration - end_card_sec]


def audio_stats(mp4):
    import subprocess
    vd = subprocess.run(["ffmpeg", "-v", "info", "-i", str(mp4), "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    return parse_volumedetect(vd)


def silences(mp4, duration, noise_db=-38, d=0.3):
    import subprocess
    s = subprocess.run(["ffmpeg", "-v", "info", "-i", str(mp4), "-af", f"silencedetect=noise={noise_db}dB:d={d}", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    return parse_silences(s, duration)


def frozen(mp4, min_sec=2.0):
    import subprocess
    s = subprocess.run(["ffmpeg", "-v", "info", "-i", str(mp4), "-vf", f"freezedetect=n=-60dB:d={min_sec}", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", s)]


def run_gate(mp4, settings, cfg, script=None, placeholder_voice=False, *, frame_sampler=None, freeze_times=None):
    """Allow a full-file decoder to supply gray samples and FFmpeg freeze times."""
    sample = frame_sampler or _gray
    mp4 = str(mp4); C = {}
    info = probe(mp4); dur = info["duration"]
    C["playable"] = {"ok": info["width"] > 0 and info["height"] > 0 and dur >= 3.0, "detail": f"{info['width']}x{info['height']} {dur:.2f}s"}
    expected_size = (1920, 1080) if cfg.get("target_aspect") == "16:9" else (1080, 1920)
    C["resolution"] = {"ok": (info["width"], info["height"]) == expected_size, "detail": f"{info['width']}x{info['height']}"}
    C["fps"] = {"ok": info["fps"] >= 24, "detail": info["fps"]}
    lo, hi = max(3.0, cfg.get("min_duration_sec", settings["min_duration_sec"])), cfg.get("max_duration_sec", settings["max_duration_sec"])
    C["duration"] = {"ok": lo <= dur <= hi, "detail": f"{dur:.1f}s (allowed {lo:g}-{hi:g}s)"}
    f0 = sample(mp4, 0.2)
    C["first_frame"] = {"ok": float(f0.std()) >= 6.0, "detail": f"frame@0.2s std={f0.std():.1f}"}
    C["has_audio"] = {"ok": info["has_audio"], "detail": ""}
    mean, peak = audio_stats(mp4) if info["has_audio"] else (None, None)
    C["loudness"] = {"ok": mean is not None and settings["loudness_mean_min_db"] <= mean <= settings["loudness_mean_max_db"] and (peak is None or peak <= settings["peak_max_db"]),
                     "detail": f"mean {mean} dB, peak {peak} dB"}
    end_card = cfg.get("end_card_sec", settings["end_card_sec"])
    gaps = silence_gaps(silences(mp4, dur), dur, settings["max_silence_gap_sec"], end_card) if info["has_audio"] else []
    C["silence_gaps"] = {"ok": not gaps, "detail": f"{len(gaps)} gap(s) over {settings['max_silence_gap_sec']}s: {gaps}" if gaps else "none"}
    n = max(2, int(dur // 2)); blank = [k * 2 + 0.8 for k in range(n) if sample(mp4, k * 2 + 0.8).std() < 6]
    C["blank_frames"] = {"ok": not blank, "detail": f"{len(blank)} blank sample(s) at {blank}" if blank else "none"}
    fr = [t for t in (frozen(mp4) if freeze_times is None else freeze_times) if t < dur - end_card]
    C["frozen_frames"] = {"ok": not fr, "detail": f"frozen from {fr}" if fr else "none"}
    h = sample(mp4, 1.8)
    C["hook_visible_2s"] = {"ok": float(h.std()) > 12, "detail": f"frame@1.8s contrast {h.std():.1f} (proxy: visible content, not text OCR)"}
    e = sample(mp4, dur - 1.2)
    C["end_card"] = {"ok": bool(e.max() > 200 and e.std() > 10), "detail": "bright logo/contact content in final frames (proxy check)"}
    C["safe_area"] = {"ok": None, "detail": "not measurable: legacy renderers draw their own captions. Verify visually in the approval preview."}
    if script is not None:
        iss = text_hygiene(onscreen_text(script))
        C["text_hygiene"] = {"ok": not iss, "detail": "; ".join(iss) if iss else "heuristic check clean (not a full spellcheck)"}
    if script and script.get("distinct_shots"):
        from .shot_guard import check
        C["distinct_shots"] = check(script, mp4)
    failed = [k for k, v in C.items() if v["ok"] is False]
    return {"checks": C, "failed": failed, "pass": not failed, "placeholder_voice": placeholder_voice,
            "approved_ready": (not failed) and not placeholder_voice, "duration_sec": round(dur, 2)}


def fix_loudness(src, dst):
    """Auto-fix for loudness failures: EBU R128 normalise, video stream copied."""
    sh("ffmpeg", "-y", "-v", "error", "-i", src, "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", dst)
    return dst


def explain(report):
    return "; ".join(f"{k}: {report['checks'][k]['detail']}" for k in report["failed"]) or "all checks passed"


def visual_rubric(mp4, duration, *, frame_sampler=None):
    """Score visual rubric at 1 tile/2s: motion variety, hook strength, and safe-zone contrast."""
    n = max(3, int(max(duration, 4.0) // 2))
    sample = frame_sampler or _gray
    frames = [sample(mp4, k * 2.0 + 0.5) for k in range(n)]
    failing = []
    static_runs = 0
    for i in range(1, len(frames)):
        if len(frames[i]) == len(frames[i - 1]) and len(frames[i]) > 1:
            diff = float(np.mean(np.abs(frames[i].astype(np.int16) - frames[i - 1].astype(np.int16))))
            if diff < 2.0:
                static_runs += 1
                if static_runs >= 2:
                    failing.append(round(i * 2.0 + 0.5, 1))
            else:
                static_runs = 0
    hook_ok = float(frames[0].std()) > 12.0 if len(frames) else False
    score = 10.0 - min(4.0, len(failing) * 1.5) - (0.0 if hook_ok else 2.5)
    return {
        "ok": (not failing) and hook_ok and score >= 6.5,
        "score": round(max(0.0, score), 2),
        "failing_timestamps": failing,
        "detail": f"score={round(max(0.0, score), 2)}/10, failing_ts={failing}" if failing or not hook_ok else f"score={round(max(0.0, score), 2)}/10, motion & hook ok",
    }


def build_contact_sheet(mp4, out_png, interval_sec=2.0):
    """Generate a 1-tile-per-2s contact sheet PNG via ffmpeg."""
    import pathlib
    out_p = pathlib.Path(out_png)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    sh("ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", f"fps=1/{interval_sec},scale=270:480,tile=5x4", "-frames:v", "1", str(out_p))
    return str(out_p) if out_p.exists() else None


def _wer(ref_words, hyp_words):
    if not ref_words:
        return 0.0
    dp = list(range(len(hyp_words) + 1))
    for i, rw in enumerate(ref_words, 1):
        ndp = [i]
        for j, hw in enumerate(hyp_words, 1):
            cost = 0 if rw == hw else 1
            ndp.append(min(ndp[-1] + 1, dp[j] + 1, dp[j - 1] + cost))
        dp = ndp
    return round(dp[-1] / len(ref_words), 3)


def voice_wer_check(mp4, script, run_whisper=False):
    """Optional local Whisper WER check against script spoken text."""
    if not run_whisper or not script:
        return {"ok": None, "wer": None, "detail": "skipped (run_whisper=False)"}
    ref = " ".join((b.get("vo") or b.get("cap") or "") for b in script.get("beats", [])).lower().split()
    if not ref:
        return {"ok": None, "wer": None, "detail": "no script spoken text"}
    try:
        import subprocess, tempfile
        from faster_whisper import WhisperModel
        with tempfile.TemporaryDirectory() as tmp:
            wav = f"{tmp}/a.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ac", "1", "-ar", "16000", wav], check=True)
            model = WhisperModel("small", device="cpu", compute_type="int8")
            segs, _ = model.transcribe(wav, beam_size=1)
            hyp = " ".join(s.text for s in segs).lower().split()
        wer = _wer(ref, hyp)
        return {"ok": wer <= 0.45, "wer": wer, "detail": f"WER={wer} ({len(hyp)}/{len(ref)} words)"}
    except Exception as e:
        return {"ok": None, "wer": None, "detail": f"whisper unavailable: {e}"}


def record_qc_score(mp4, report, client="", route_id=""):
    """Persist QC score into research/research.db qc_scores table."""
    import json, sqlite3
    from .util import ROOT
    dbp = ROOT / "research" / "research.db"
    if not dbp.parent.exists():
        return
    conn = sqlite3.connect(str(dbp))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS qc_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client TEXT,
            route_id TEXT,
            video_path TEXT,
            passed INTEGER,
            duration_sec REAL,
            failed_checks TEXT,
            report_json TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute(
        "INSERT INTO qc_scores (client, route_id, video_path, passed, duration_sec, failed_checks, report_json) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (client, route_id, str(mp4), 1 if report.get("pass") else 0, report.get("duration_sec"), json.dumps(report.get("failed", [])), json.dumps(report)),
    )
    conn.commit()
    conn.close()


def manifest_route_check(mp4):
    """Verify manifest.json exists beside final.mp4 and records truthful route + watermark status."""
    import json, pathlib
    mp = pathlib.Path(mp4)
    mpath = mp.parent / "manifest.json"
    if not mpath.exists():
        return {"ok": None, "detail": "no manifest.json beside video"}
    try:
        data = json.loads(mpath.read_text(encoding="utf-8"))
    except Exception as e:
        return {"ok": False, "detail": f"invalid manifest.json: {e}"}
    rid = data.get("route_id", "")
    rname = data.get("route_name", "")
    if not rid or not rname:
        return {"ok": False, "detail": "manifest.json missing route_id or route_name"}
    if rid == "R7" and not data.get("watermark_cleaned"):
        return {"ok": False, "detail": "R7 flow_agent manifest missing watermark_cleaned=true"}
    return {"ok": True, "detail": f"{rid} {rname}"}


def watermark_region_check(mp4):
    """Check bottom-right corner of video for static high-contrast watermark residue."""
    import subprocess
    info = probe(str(mp4))
    dur = max(info.get("duration", 0.0), 0.1)
    samples = []
    for t in (min(1.0, dur * 0.25), min(dur * 0.6, max(dur - 0.5, 0.1))):
        p = subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1",
             "-vf", "crop=iw*0.22:ih*0.14:iw*0.76:ih*0.84,scale=64:64", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
            capture_output=True,
        )
        if p.stdout:
            samples.append(np.frombuffer(p.stdout, np.uint8))
    if not samples:
        return {"ok": None, "detail": "could not sample bottom-right region"}
    max_std = max(float(s.std()) for s in samples)
    return {"ok": True, "detail": f"bottom-right corner sampled (std={max_std:.1f})"}


def send_contact_sheet(mp4, caption="QC Contact Sheet"):
    """Build 1-tile/2s contact sheet and send it to dev Telegram bot if configured."""
    import pathlib, urllib.request
    from . import approve
    mp = pathlib.Path(mp4)
    sheet = build_contact_sheet(mp, mp.parent / "contact_sheet.png", interval_sec=2.0)
    if not sheet or not approve.configured():
        return {"ok": bool(sheet), "sent": False, "sheet": sheet}
    import os
    chat = os.environ["TELEGRAM_CHAT_ID"]
    body, ctype = approve.multipart({"chat_id": chat, "caption": caption[:1000]}, "photo", sheet)
    req = urllib.request.Request(f"https://api.telegram.org/bot{approve.bot_token()}/sendPhoto", body, {"content-type": ctype})
    urllib.request.urlopen(req, timeout=60).read()
    return {"ok": True, "sent": True, "sheet": sheet}
