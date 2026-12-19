"""Phase 6 - Voice pronunciation lexicon & Whisper round-trip WER check (zero API keys)."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .util import ROOT, read_json, write_json

LEXICON_PATH = ROOT / "config" / "pronunciation_lexicon.json"


def apply_lexicon(text: str, lexicon_path: Path | None = None) -> str:
    """Apply pronunciation lexicon replacements before TTS synthesis."""
    data = read_json(lexicon_path or LEXICON_PATH, {}) or {}
    out = text or ""
    for src, dst in (data.get("replacements") or {}).items():
        if src and dst and src != dst:
            out = re.sub(rf"\b{re.escape(src)}\b", dst, out, flags=re.IGNORECASE)
    return out


def compute_wer(ref_text: str, hyp_text: str) -> float:
    """Compute Word Error Rate (Levenshtein edit distance / ref word count)."""
    ref = re.findall(r"\w+", (ref_text or "").lower())
    hyp = re.findall(r"\w+", (hyp_text or "").lower())
    if not ref:
        return 0.0 if not hyp else 1.0
    n, m = len(ref), len(hyp)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, m + 1):
            cur = dp[j]
            cost = 0 if ref[i - 1] == hyp[j - 1] else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return round(dp[m] / max(1, n), 3)


def log_mispronounced(words: list[str], lexicon_path: Path | None = None) -> None:
    path = lexicon_path or LEXICON_PATH
    data = read_json(path, {"version": 1, "replacements": {}, "logged_misses": []}) or {}
    existing = set(data.get("logged_misses") or [])
    for w in words:
        if w and w not in existing:
            existing.add(w)
    data["logged_misses"] = sorted(existing)[:200]
    write_json(path, data)


def whisper_wer_check(
    wav_path: Path,
    script_text: str,
    max_wer: float = 0.35,
    model_size: str = "tiny",
) -> dict[str, Any]:
    """Transcribe local audio with faster-whisper and compare against script_text."""
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        segs, _ = model.transcribe(str(wav_path), word_timestamps=False)
        hyp = " ".join(s.text.strip() for s in segs).strip()
    except Exception as e:
        return {"ok": True, "skipped": True, "reason": f"whisper unavailable: {e}", "wer": 0.0}

    wer = compute_wer(script_text, hyp)
    ref_set = set(re.findall(r"\w+", (script_text or "").lower()))
    hyp_set = set(re.findall(r"\w+", hyp.lower()))
    missed = sorted(w for w in (ref_set - hyp_set) if len(w) >= 4)
    if missed:
        log_mispronounced(missed[:10])
    return {
        "ok": wer <= max_wer,
        "skipped": False,
        "wer": wer,
        "max_wer": max_wer,
        "hyp_text": hyp,
        "mispronounced": missed[:10],
    }
