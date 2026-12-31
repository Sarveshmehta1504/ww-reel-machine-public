"""Phase 3 & 4 tests: Flow preflight 1x enforcement, pool cooldown fallback, watermark chain, decide & Telegram R7."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmachine import approve, decide, flow_pool, flow_render, quality, routes


class TestFlowPhase3And4(unittest.TestCase):
    def test_preflight_enforces_exact_agent_settings(self):
        ok = flow_render.preflight_agent_settings()
        self.assertEqual(ok["aspect_ratio"], "9:16")
        self.assertEqual(ok["resolution"], "720p")
        self.assertEqual(ok["variations"], 1)
        self.assertTrue(ok["with_audio"])

        with self.assertRaises(ValueError):
            flow_render.preflight_agent_settings({"variations": 2})
        with self.assertRaises(ValueError):
            flow_render.preflight_agent_settings({"aspect_ratio": "16:9"})
        with self.assertRaises(ValueError):
            flow_render.preflight_agent_settings({"with_audio": False})
        with self.assertRaises(ValueError):
            flow_render.preflight_agent_settings({"resolution": "1080p"})
        with self.assertRaises(ValueError):
            flow_render.preflight_agent_settings({"duration_sec": 20})

    def test_pool_cooldown_triggers_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "pool.json"
            flow_pool.mark_cooldown("acc1", "rate_limit", seconds=600, path=sp)
            flow_pool.mark_cooldown("acc2", "out_of_credits", seconds=600, path=sp)
            accounts = [{"id": "acc1"}, {"id": "acc2"}]
            with mock.patch.object(flow_pool, "load_accounts", return_value=accounts), \
                    mock.patch.object(flow_pool, "_probe_http") as probe:
                with self.assertRaises(flow_pool.FlowFallbackRequired):
                    flow_pool.pick_available_account(state_path=sp)
                probe.assert_not_called()

    def test_render_flow_reel_fallback_when_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(
                flow_pool, "pick_available_account", side_effect=flow_pool.FlowFallbackRequired("cooldown")
            ):
                res = flow_render.render_flow_reel(
                    "web-wizard",
                    {"beats": [{"vo": "Namaste!", "flow_prompt": "Founder in studio"}]},
                    tmp,
                )
            self.assertFalse(res["ok"])
            self.assertTrue(res["fallback_required"])
            self.assertEqual(res["fallback_routes"], ["R2", "R4", "R3"])

    def test_render_flow_reel_chains_watermark_before_final_encode(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            raw_clip = tmp_dir / "raw.mp4"
            raw_clip.write_bytes(b"raw")
            cleaned_clip = tmp_dir / "raw_clean.mp4"
            cleaned_clip.write_bytes(b"clean")
            calls = []

            def fake_clean(src, mode="auto", dest_dir=None):
                calls.append("watermark")
                return {"ok": True, "output": str(cleaned_clip), "backend": "wmr"}

            def fake_conform(src, dst, dub_audio=None, duck_flow_audio=0.18):
                calls.append("conform")
                Path(dst).write_bytes(b"final")
                return {"ok": True, "output": str(dst), "probe": {"width": 1080, "height": 1920, "fps": 30.0, "duration": 8.0, "has_audio": True}}

            with (
                mock.patch.object(flow_render, "chain_watermark_clean", side_effect=fake_clean),
                mock.patch.object(flow_render, "conform_final_reel", side_effect=fake_conform),
            ):
                res = flow_render.render_flow_reel(
                    "web-wizard",
                    {"beats": [{"vo": "Hello", "flow_prompt": "Studio shot"}]},
                    tmp_dir / "out",
                    raw_clips=[raw_clip],
                )
            self.assertTrue(res["ok"])
            self.assertEqual(calls, ["watermark", "conform"])
            manifest = json.loads((tmp_dir / "out" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["route_id"], "R7")
            self.assertTrue(manifest["watermark_cleaned"])

    def test_route_keyboard_only_shows_healthy_wired_routes(self):
        sample = [
            {"id": "R1", "name": "code_motion", "status": "available"},
            {"id": "R7", "name": "flow_agent", "status": "unavailable"},
            {"id": "R8", "name": "manual_import", "status": "available"},
        ]
        kb = approve.route_keyboard("web-wizard|2026-12-14|0|", routes_list=sample)
        texts = [btn["text"] for row in kb["inline_keyboard"] for btn in row]
        self.assertIn("R1 code_motion", texts)
        self.assertNotIn("R7 flow_agent", texts)
        self.assertNotIn("R8 manual_import", texts)

    def test_decide_and_manifest_route_check(self):
        all_routes = routes.load_routes()
        r_list = [{**r, "status": "available"} for r in all_routes]
        dec = decide.decide("3d brand product launch", lang="hi", routes_list=r_list)
        ids = [dec["primary_route"]["route_id"]] + [c["route_id"] for c in dec["runners_up"]]
        self.assertIn("R7", ids)

        with tempfile.TemporaryDirectory() as tmp:
            mp4 = Path(tmp) / "final.mp4"
            mp4.write_bytes(b"mp4")
            (Path(tmp) / "manifest.json").write_text(json.dumps({"route_id": "R7", "route_name": "flow_agent", "watermark_cleaned": False}))
            chk = quality.manifest_route_check(mp4)
            self.assertFalse(chk["ok"])
            (Path(tmp) / "manifest.json").write_text(json.dumps({"route_id": "R7", "route_name": "flow_agent", "watermark_cleaned": True}))
            chk2 = quality.manifest_route_check(mp4)
            self.assertTrue(chk2["ok"])


if __name__ == "__main__":
    unittest.main()
