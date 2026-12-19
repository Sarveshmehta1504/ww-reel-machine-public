"""Phase 1 unit tests: Telegram 409 handling, duplicate-instance refusal, allowlist, callback dedupe, dev/prod token."""
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from reelmachine import approve


class TestTelegramPhase1(unittest.TestCase):
    def test_duplicate_instance_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            lp = Path(tmp) / "listen.lock"
            fh = approve.acquire_listen_lock(lp)
            try:
                with self.assertRaises(RuntimeError) as ctx:
                    approve.acquire_listen_lock(lp)
                self.assertIn("Another telegram listener is already running", str(ctx.exception))
                self.assertIn(str(os.getpid()), str(ctx.exception))
            finally:
                fh.close()

    def test_409_backoff_and_stop(self):
        err409 = urllib.error.HTTPError("https://api.telegram.org", 409, "Conflict", {}, None)
        sleeps = []

        def fake_api(method, payload=None):
            if method == "deleteWebhook":
                return {"ok": True}
            raise err409

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(approve, "ROOT", Path(tmp)), \
                 mock.patch.object(approve, "_api", side_effect=fake_api), \
                 mock.patch.object(approve.time, "sleep", side_effect=lambda s: sleeps.append(s)):
                with self.assertRaises(RuntimeError) as ctx:
                    approve.listen()
                self.assertIn("5 consecutive Telegram 409 Conflicts", str(ctx.exception))
                self.assertEqual(sleeps, [2, 4, 8, 16])

    def test_allowlist_and_callback_dedupe(self):
        old = os.environ.get("TELEGRAM_CHAT_ID")
        os.environ["TELEGRAM_CHAT_ID"] = "777"
        try:
            store = {}
            called = []
            u_foreign = {"callback_query": {"id": "cb1", "message": {"chat": {"id": 999}}, "data": "approve|a|b|0"}}
            self.assertEqual(approve.handle_update(u_foreign, lambda k: called.append(k), lambda k, f: None, lambda k: None, store), "ignored: foreign chat")
            self.assertEqual(called, [])

            u_ok = {"callback_query": {"id": "cb2", "message": {"chat": {"id": 777}}, "data": "approve|a|b|0"}}
            self.assertEqual(approve.handle_update(u_ok, lambda k: called.append(k), lambda k, f: None, lambda k: None, store), "approved a|b|0")
            self.assertEqual(approve.handle_update(u_ok, lambda k: called.append(k), lambda k, f: None, lambda k: None, store), "ignored: duplicate callback")
            self.assertEqual(called, ["a|b|0"])
        finally:
            if old is None:
                os.environ.pop("TELEGRAM_CHAT_ID", None)
            else:
                os.environ["TELEGRAM_CHAT_ID"] = old

    def test_bot_token_dev_vs_prod(self):
        with mock.patch.dict(os.environ, {"REEL_ENV": "dev", "TELEGRAM_BOT_TOKEN": "prod_tok", "TELEGRAM_DEV_BOT_TOKEN": "dev_tok"}):
            self.assertEqual(approve.bot_token(), "dev_tok")
        with mock.patch.dict(os.environ, {"REEL_ENV": "prod", "TELEGRAM_BOT_TOKEN": "prod_tok", "TELEGRAM_DEV_BOT_TOKEN": "dev_tok"}):
            self.assertEqual(approve.bot_token(), "prod_tok")


if __name__ == "__main__":
    unittest.main()
