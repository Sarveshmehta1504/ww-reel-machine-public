"""Unit tests for Phase D: voice catalog selection & detailed Telegram control."""
import os
import unittest

import voices
from reelmachine import approve


class TestPhaseD(unittest.TestCase):
    def test_select_voice_defaults_and_gujarati_v3(self):
        v_hi = voices.select_voice("hi-en", route_id="R1")
        self.assertEqual(v_hi["model_id"], "eleven_multilingual_v2")
        self.assertEqual(v_hi["web_voice"], "Liam - Energetic, Social Media Creator")

        v_gu = voices.select_voice("gu", client_tts={"model_id": "eleven_multilingual_v2"})
        self.assertEqual(v_gu["model_id"], "eleven_v3")
        self.assertEqual(v_gu["edge_voice"], "gu-IN-DhwaniNeural")

        v_r6 = voices.select_voice("en", route_id="R6")
        self.assertEqual(v_r6["web_voice"], "Adam")
        self.assertEqual(v_r6["target_wpm"], 160)

    def test_approve_keyboards(self):
        kb = approve.control_keyboard("web-wizard|2026-12-13|0")
        flat = [btn["callback_data"] for row in kb["inline_keyboard"] for btn in row]
        self.assertIn("approve|web-wizard|2026-12-13|0", flat)
        self.assertIn("switch_route|web-wizard|2026-12-13|0", flat)
        self.assertIn("script|web-wizard|2026-12-13|0", flat)

        rkb = approve.route_keyboard("web-wizard|2026-12-13|0", routes_list=[
            {"id": "R1", "name": "code_motion", "status": "available"},
            {"id": "R2", "name": "3d_montage", "status": "unavailable"},
        ])
        rflat = [btn["callback_data"] for row in rkb["inline_keyboard"] for btn in row]
        self.assertIn("set_route|web-wizard|2026-12-13|0|R1", rflat)
        self.assertNotIn("set_route|web-wizard|2026-12-13|0|R2", rflat)

    def test_handle_update_extended_actions_and_commands(self):
        old_chat = os.environ.get("TELEGRAM_CHAT_ID")
        os.environ["TELEGRAM_CHAT_ID"] = "12345"
        try:
            seen = []
            store = {}
            res_sw = approve.handle_update(
                {"callback_query": {"id": "1", "message": {"chat": {"id": 12345}}, "data": "switch_route|ww|2026-12-13|0"}},
                lambda k: None, lambda k, f: None, lambda k: None, store=store,
                on_switch_route=lambda k: seen.append(("switch", k)),
            )
            self.assertEqual(res_sw, "route picker ww|2026-12-13|0")
            self.assertEqual(seen[-1], ("switch", "ww|2026-12-13|0"))

            res_sr = approve.handle_update(
                {"callback_query": {"id": "2", "message": {"chat": {"id": 12345}}, "data": "set_route|ww|2026-12-13|0|R5"}},
                lambda k: None, lambda k, f: None, lambda k: None, store=store,
                on_set_route=lambda k, r: seen.append(("set_route", k, r)),
            )
            self.assertEqual(res_sr, "set_route ww|2026-12-13|0 -> R5")
            self.assertEqual(seen[-1], ("set_route", "ww|2026-12-13|0", "R5"))

            res_cmd = approve.handle_update(
                {"message": {"chat": {"id": 12345}, "text": "/routes"}},
                lambda k: None, lambda k, f: None, lambda k: None, store=store,
                on_command=lambda t: f"ran:{t}",
            )
            self.assertEqual(res_cmd, "ran:/routes")

            res_foreign = approve.handle_update(
                {"callback_query": {"id": "3", "message": {"chat": {"id": 99999}}, "data": "approve|ww|2026-12-13|0"}},
                lambda k: None, lambda k, f: None, lambda k: None, store=store,
            )
            self.assertEqual(res_foreign, "ignored: foreign chat")

            res_redo = approve.handle_update(
                {"callback_query": {"id": "4", "message": {"chat": {"id": 12345}, "message_id": 88}, "data": "redo|ww|2026-12-13|0"}},
                lambda k: None, lambda k, f: None, lambda k: None, store=store,
                on_redo_prompt=lambda k: seen.append(("redo_prompt", k)),
            )
            self.assertEqual(res_redo, "awaiting feedback for ww|2026-12-13|0")
            self.assertEqual(seen[-1], ("redo_prompt", "ww|2026-12-13|0"))
            self.assertEqual(store.get("awaiting_feedback"), "ww|2026-12-13|0")

            res_back = approve.handle_update(
                {"callback_query": {"id": "5", "message": {"chat": {"id": 12345}, "message_id": 89}, "data": "back|ww|2026-12-13|0"}},
                lambda k: None, lambda k, f: None, lambda k: None, store=store,
                on_back=lambda k, mid: seen.append(("back", k, mid)),
            )
            self.assertEqual(res_back, "back ww|2026-12-13|0")
            self.assertEqual(seen[-1], ("back", "ww|2026-12-13|0", 89))
        finally:
            if old_chat is None:
                os.environ.pop("TELEGRAM_CHAT_ID", None)
            else:
                os.environ["TELEGRAM_CHAT_ID"] = old_chat


if __name__ == "__main__":
    unittest.main()
