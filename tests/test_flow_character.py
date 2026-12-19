"""Unit tests for reelmachine.flow_character (bible persistence, locking, card formatting, Telegram)."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmachine import flow_character


class TestFlowCharacter(unittest.TestCase):
    def test_save_and_lock_enforcement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with mock.patch.object(flow_character, "ROOT", root):
                p = flow_character.save_bible(
                    "demo-client",
                    "Kaka",
                    {
                        "language": "gu",
                        "portrait_prompt": "Senior Gujarati businessman portrait",
                        "voice": {
                            "saved_name": "Kaka",
                            "base_voice": "Warm Elder",
                            "sample_dialogue": flow_character.DEFAULT_SAMPLE_DIALOGUE["gu"],
                        },
                        "locked": True,
                    },
                )
                self.assertTrue(p.exists())
                self.assertTrue((p.parent / "prompt_anchor.txt").exists())

                with self.assertRaises(RuntimeError) as ctx:
                    flow_character.save_bible("demo-client", "Kaka", {"role": "updated"})
                self.assertIn("--unlock", str(ctx.exception))

                flow_character.save_bible("demo-client", "Kaka", {"role": "updated"}, unlock=True)
                loaded = flow_character.load_bible("demo-client", "Kaka")
                self.assertEqual(loaded["role"], "updated")
                self.assertEqual(loaded["handle"], "@Kaka")

    def test_build_character_card_includes_voice_and_sample(self):
        card = flow_character.build_character_card(
            {
                "name": "Aarav",
                "handle": "@Aarav",
                "role": "Founder",
                "age": 28,
                "language": "hi-en",
                "voice": {
                    "saved_name": "Aarav",
                    "base_voice": "Confident Male",
                    "tone": "warm",
                    "pitch": "medium",
                    "pacing": "conversational",
                    "sample_dialogue": "Namaste! Aaj kuch naya seekhte hain.",
                },
                "flow_character_id": "1234-uuid",
                "locked": False,
            }
        )
        self.assertIn("Aarav (@Aarav)", card)
        self.assertIn("saved_name" if False else "Flow Voice: Aarav", card)
        self.assertIn("Namaste! Aaj kuch naya seekhte hain.", card)
        self.assertIn("1234-uuid", card)

    def test_send_character_for_approval_unconfigured_returns_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with (
                mock.patch.object(flow_character, "ROOT", root),
                mock.patch.object(flow_character.approve, "configured", return_value=False),
            ):
                flow_character.save_bible("demo", "Mira", {"language": "hi"})
                res = flow_character.send_character_for_approval("demo", "Mira")
                self.assertFalse(res["sent"])
                self.assertEqual(res["reason"], "telegram_not_configured")
                self.assertIn("Mira", res["card"])


if __name__ == "__main__":
    unittest.main()
