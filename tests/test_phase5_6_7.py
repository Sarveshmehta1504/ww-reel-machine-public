"""Phase 5, 6, 7 unit tests: render_puppet, voice_qc WER + lexicon, novelty gate, and reference gate."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import render_puppet
from reelmachine import assets, novelty, quality, tts, voice_qc
from reelmachine.config import load_client, load_settings


def _img(path: Path, size: tuple[int, int], seed: int, transparent: bool = False) -> None:
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 4 if transparent else 3), dtype=np.uint8)
    arr[:, :, :3] = rng.integers(30, 220, size=(h, w, 3), dtype=np.uint8)
    arr[: max(1, h // 3), : max(1, w // 3), :3] = (seed * 67) % 255
    if transparent:
        arr[:, :, 3] = 255
        arr[: max(1, h // 4), : max(1, w // 4), 3] = 0
        Image.fromarray(arr, mode="RGBA").save(path, format="PNG")
    else:
        Image.fromarray(arr, mode="RGB").save(path, format="PNG")


class TestPhase567(unittest.TestCase):
    def test_voice_qc_wer_and_lexicon(self):
        with tempfile.TemporaryDirectory() as tmp:
            lex = Path(tmp) / "lex.json"
            lex.write_text(json.dumps({"replacements": {"Sanand": "Saanand"}, "logged_misses": []}), encoding="utf-8")
            self.assertEqual(voice_qc.apply_lexicon("Visit Sanand today", lex), "Visit Saanand today")
        self.assertEqual(voice_qc.compute_wer("hello world", "hello world"), 0.0)
        self.assertGreater(voice_qc.compute_wer("hello world today", "goodbye moon"), 0.5)

    def test_novelty_gate_blocks_repeated_assets_and_hooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            r1 = Path(tmp) / "run1"
            r2 = Path(tmp) / "run2"
            (r1 / "assets").mkdir(parents=True)
            (r2 / "assets").mkdir(parents=True)

            (r1 / "script.json").write_text(json.dumps({"references_used": ["ref_2"], "beats": [{"vo": "Why 70 percent restaurants lose money on paper parchi"}]}))
            (r2 / "script.json").write_text(json.dumps({"references_used": ["ref_2"], "beats": [{"vo": "Why 70 percent restaurants lose money on paper parchi"}]}))
            _img(r1 / "assets" / "bg_mid.png", (256, 256), seed=11)
            _img(r2 / "assets" / "bg_mid.png", (256, 256), seed=11)  # identical

            res = novelty.check_novelty(r2, history_runs=[r1])
            self.assertFalse(res["ok"])
            self.assertGreater(res["asset_overlap_pct"], 25.0)
            self.assertTrue(len(res["repeated_hooks"]) >= 1)

            # Fresh hook + unique assets passes
            (r2 / "script.json").write_text(json.dumps({"references_used": ["ref_2"], "beats": [{"vo": "Three automation workflows saving twelve hours weekly"}]}))
            _img(r2 / "assets" / "bg_mid.png", (256, 256), seed=99)
            res_ok = novelty.check_novelty(r2, history_runs=[r1])
            self.assertTrue(res_ok["ok"], f"Expected novelty pass, got {res_ok}")

    def test_reference_gate_requires_refs(self):
        with tempfile.TemporaryDirectory() as tmp:
            rdir = Path(tmp) / "run"
            rdir.mkdir()
            (rdir / "script.json").write_text(json.dumps({"beats": [{"vo": "Fresh story"}]}))
            res = novelty.check_reference_gate(rdir)
            self.assertFalse(res["ok"])

            (rdir / "script.json").write_text(json.dumps({"references_used": ["ref_2"], "beats": [{"vo": "Fresh story about shop billing automation"}]}))
            res2 = novelty.check_reference_gate(rdir)
            self.assertTrue(res2["ok"])

    def test_render_puppet_end_to_end_with_silent_tts(self):
        with tempfile.TemporaryDirectory() as tmp:
            w = Path(tmp)
            cfg = {**load_client("web-wizard"), "renderer": "puppet"}
            script = {
                "title": "Puppet test",
                "references_used": ["ref_2"],
                "beats": [
                    {"vis": "hook_question", "speaker": "AARAV", "vo": "Kya aapka bill abhi bhi paper parchi par hai?", "cap": "Bill abhi bhi parchi par?", "emotion": "shock", "pace": "fast", "pause_after_ms": 100, "tag": "HOOK", "h1": "Paper Parchi?", "data": {"chips": ["Slow"]}},
                    {"vis": "stat_counter", "speaker": "PRIYA", "vo": "Ek smart system se roz do ghante bachte hain.", "cap": "2 ghante roz bachte hain", "emotion": "happy", "tag": "PROOF", "h1": "2 Hours", "data": {"value": "2 hrs", "label": "Saved daily"}},
                    {"vis": "cta", "speaker": "FOUNDER", "vo": "Live demo ke liye comment karein POS.", "cap": "Comment POS for demo", "tag": "DEMO", "h1": "Comment POS", "data": {"keyword": "POS"}},
                ],
            }
            vo, total, _ = tts.build_voice(script, w, "silent", cfg)
            out_mp4 = w / "final.mp4"
            render_puppet.render_video(script, vo, out_mp4, work_dir=w, cfg=cfg)
            self.assertTrue(out_mp4.exists())
            manifest = json.loads((w / "manifest.json").read_text())
            self.assertEqual(manifest["renderer"], "puppet")
            self.assertEqual(manifest["route_id"], "R2")


if __name__ == "__main__":
    unittest.main()
