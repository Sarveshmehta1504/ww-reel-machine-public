"""CLI helpers for selftest, art-check, and video review against reference."""
import json
import pathlib
import shutil
import subprocess
import tempfile
import time
import wave
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _probe_duration(path: pathlib.Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out or 0.0)


def _sample_frames(video: pathlib.Path, count: int = 12, width: int = 360) -> list[Image.Image]:
    dur = max(0.5, _probe_duration(video))
    frames = []
    with tempfile.TemporaryDirectory() as td:
        for i in range(count):
            t = max(0.05, min(dur - 0.05, dur * (i + 0.5) / count))
            fp = pathlib.Path(td) / f"f_{i:02d}.png"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video),
                 "-frames:v", "1", "-vf", f"scale={width}:-1", str(fp)],
                check=True,
            )
            frames.append(Image.open(fp).convert("RGB"))
    return frames


def _save_sheet(frames: list[Image.Image], out_path: pathlib.Path, cols: int = 4) -> None:
    if not frames:
        return
    w, h = frames[0].size
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), (15, 23, 42))
    for idx, im in enumerate(frames):
        r, c = divmod(idx, cols)
        sheet.paste(im.resize((w, h)), (c * w, r * h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def _measure_pacing(video: pathlib.Path) -> dict:
    dur = max(1.0, _probe_duration(video))
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "fps=2,scale=180:320",
             str(pathlib.Path(td) / "p_%04d.png")],
            check=True,
        )
        files = sorted(pathlib.Path(td).glob("p_*.png"))
        if len(files) < 2:
            return {"duration": dur, "events_per_10s": 0.0, "hard_cuts_per_10s": 0.0, "motion": 0.0}
        arrs = [np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) for f in files]
        deltas = [float(np.mean(np.abs(arrs[i] - arrs[i - 1]))) for i in range(1, len(arrs))]
        events = sum(1 for d in deltas if d > 4.5)
        cuts = sum(1 for d in deltas if d > 18.0)
        return {
            "duration": round(dur, 2),
            "events_per_10s": round(events * 10.0 / dur, 1),
            "hard_cuts_per_10s": round(cuts * 10.0 / dur, 1),
            "motion": round(float(np.mean(deltas)), 1),
        }


def run_selftest() -> int:
    checks = []
    for bin_name in ("ffmpeg", "ffprobe"):
        ok = shutil.which(bin_name) is not None
        checks.append((f"bin:{bin_name}", ok, shutil.which(bin_name) or "missing"))
    for mod in ("numpy", "PIL", "playwright", "edge_tts"):
        try:
            __import__(mod)
            checks.append((f"py:{mod}", True, "installed"))
        except Exception as e:
            checks.append((f"py:{mod}", False, str(e)))
    toon_ok = (ROOT / "steamed_cartoon_reel" / "index.html").exists()
    checks.append(("toon:index.html", toon_ok, "present" if toon_ok else "missing"))

    # Quick 1.5s toon render test
    render_ok, render_msg = False, "skipped"
    if all(ok for _, ok, _ in checks):
        t0 = time.time()
        try:
            import render_toon
            with tempfile.TemporaryDirectory() as td:
                wav_p = pathlib.Path(td) / "t.wav"
                mp4_p = pathlib.Path(td) / "t.mp4"
                with wave.open(str(wav_p), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(24000)
                    wf.writeframes(b"\x00\x00" * 24000 * 2)
                test_script = {
                    "topic": "selftest",
                    "beats": [
                        {"speaker": "AARAV", "vo": "Test", "cap": "Test", "vis": "call_hook", "cam": "wide", "start": 0.0, "dur": 1.5, "voice_sec": 1.0}
                    ],
                }
                render_toon.render_video(test_script, str(wav_p), str(mp4_p), port=5191)
                sz = mp4_p.stat().st_size if mp4_p.exists() else 0
                render_ok = sz > 5000
                render_msg = f"{sz} bytes in {time.time() - t0:.1f}s"
        except Exception as e:
            render_msg = str(e)
    checks.append(("toon:render_test", render_ok, render_msg))

    lines = []
    all_ok = True
    for name, ok, msg in checks:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        line = f"[{status}] {name}: {msg}"
        lines.append(line)
        print(line)
    lines.append("ALL GOOD" if all_ok else "SELFTEST FAILED")
    print(lines[-1])
    (ROOT / "selftest_report.txt").write_text("\n".join(lines) + "\n")
    return 0 if all_ok else 1


def run_art_check(chars: list[str]) -> int:
    targets = chars or ["aarav", "priya", "rep"]
    emotions = ["neutral", "happy", "worried", "angry", "shocked"]
    all_ok = True
    for ch in targets:
        cdir = ROOT / "assets" / "toon" / ch
        if not cdir.exists():
            print(f"[MISSING] {ch}: {cdir} does not exist (using built-in procedural fallback)")
            all_ok = False
            continue
        torso = cdir / "torso.png"
        n0 = cdir / "head_neutral_m0.png"
        base_size = Image.open(n0).size if n0.exists() else None
        mv_ok = torso.exists() and all((cdir / f"head_neutral_m{m}.png").exists() for m in range(4))
        total = 0
        bad_alpha = 0
        bad_size = 0
        for em in emotions:
            for m in range(4):
                fp = cdir / f"head_{em}_m{m}.png"
                if fp.exists():
                    total += 1
                    im = Image.open(fp)
                    if im.mode != "RGBA":
                        bad_alpha += 1
                    if base_size and im.size != base_size:
                        bad_size += 1
        rig_ok = (cdir / "rig.json").exists()
        status = "PASS" if (mv_ok and bad_alpha == 0 and bad_size == 0) else "WARN"
        if not mv_ok:
            all_ok = False
        print(f"[{status}] {ch}: heads={total}/20 torso={'yes' if torso.exists() else 'NO'} rig={'yes' if rig_ok else 'no'} size={base_size} bad_alpha={bad_alpha} bad_size={bad_size}")
    return 0 if all_ok else 1


def run_review(video: str, ref: str | None) -> int:
    vp = pathlib.Path(video)
    if not vp.exists():
        print(f"Video not found: {vp}")
        return 1
    rev_dir = ROOT / "review"
    rev_dir.mkdir(exist_ok=True)
    v_frames = _sample_frames(vp, 12)
    _save_sheet(v_frames, rev_dir / "video_sheet.png")
    v_stat = _measure_pacing(vp)
    print(f"VIDEO ({vp.name}): {json.dumps(v_stat)}")

    if ref and pathlib.Path(ref).exists():
        rp = pathlib.Path(ref)
        r_frames = _sample_frames(rp, 12)
        _save_sheet(r_frames, rev_dir / "ref_sheet.png")
        r_stat = _measure_pacing(rp)
        print(f"REF   ({rp.name}): {json.dumps(r_stat)}")
        for k in ("events_per_10s", "hard_cuts_per_10s", "motion"):
            rv = max(0.1, r_stat[k])
            ratio = v_stat[k] / rv
            tag = "OK" if 0.6 <= ratio <= 1.6 else ("TOO SLOW" if ratio < 0.6 else "HIGH")
            print(f"  {k}: {v_stat[k]} vs {r_stat[k]} ({ratio:.2f}x) -> {tag}")
    print(f"Sheets saved: {rev_dir / 'video_sheet.png'}")
    return 0
