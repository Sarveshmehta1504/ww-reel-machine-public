"""Phase 2 unit tests: truthful approval, topic integrity, manifest route, zero-duration QC block, wired routes."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmachine import approve, generate, quality, scriptcheck
from reelmachine.config import load_client, load_settings


class TestPhase2Truth(unittest.TestCase):
    def test_template_blocked_by_default_and_allowed_only_for_tests(self):
        cfg = load_client("web-wizard")
        settings = load_settings()
        with self.assertRaises(RuntimeError) as ctx:
            generate.generate_script(cfg, {"topic": "Retail shop CRM ROI saves 2 hours"}, settings)
        self.assertIn("needs creative brief", str(ctx.exception))

        s1, _ = generate.generate_script(cfg, {"topic": "Retail shop CRM ROI saves 2 hours"}, settings, allow_template=True)
        s2, _ = generate.generate_script(cfg, {"topic": "Claude dialogue comedy skit about API billing"}, settings, allow_template=True)
        s3, _ = generate.generate_script(cfg, {"topic": "True story thriller of a 750M bank vault mystery"}, settings, allow_template=True)

        hooks = {s1["beats"][0]["vo"], s2["beats"][0]["vo"], s3["beats"][0]["vo"]}
        caps = {s1["caption"], s2["caption"], s3["caption"]}
        self.assertEqual(len(hooks), 3)
        self.assertEqual(len(caps), 3)
        self.assertNotIn("parchi", s2["caption"].lower())
        self.assertNotIn("parchi", s3["caption"].lower())

    def test_topic_integrity_blocks_mismatch(self):
        bad_script = {
            "caption": "Abhi bhi parchi par order? Restaurant CRM demo.",
            "beats": [{"vis": "hook_question", "vo": "Abhi bhi parchi par order le rahe ho?", "cap": "Parchi par order?"}],
        }
        res = scriptcheck.check_topic_integrity("750M bank vault thriller", bad_script)
        self.assertFalse(res["ok"])
        self.assertIn("topic mismatch", res["reason"])

    def test_zero_duration_blocked_from_sending(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_mp4 = Path(tmp) / "zero.mp4"
            fake_mp4.write_bytes(b"")
            with mock.patch("reelmachine.util.probe", return_value={"width": 0, "height": 0, "fps": 0.0, "duration": 0.0, "has_audio": False}):
                with self.assertRaises(RuntimeError) as ctx:
                    approve.send_for_approval(fake_mp4, {"title": "t"}, {"pass": True}, "ww|2026-12-13|0|1", "Web Wizard")
                self.assertIn("unplayable/zero-duration", str(ctx.exception))

    def test_route_keyboard_hides_unwired_and_unavailable(self):
        routes = [
            {"id": "R1", "name": "code_motion", "status": "available"},
            {"id": "R4", "name": "boris_3d", "status": "available"},
            {"id": "R7", "name": "ai_video_hero", "status": "unavailable"},
            {"id": "R8", "name": "manual_import", "status": "available"},
            {"id": "R9", "name": "screen_talk", "status": "available"},
        ]
        kb = approve.route_keyboard("ww|2026-12-13|0|1", routes_list=routes)
        cbs = [b["callback_data"] for row in kb["inline_keyboard"] for b in row]
        self.assertTrue(any(c.endswith("|R1") for c in cbs))
        self.assertTrue(any(c.endswith("|R4") for c in cbs))
        self.assertFalse(any(c.endswith("|R7") for c in cbs))
        self.assertFalse(any(c.endswith("|R8") for c in cbs))
        self.assertFalse(any(c.endswith("|R9") for c in cbs))


if __name__ == "__main__":
    unittest.main()
