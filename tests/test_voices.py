import io
import pathlib
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

import voices


class FakeResp:
    def __init__(self, status_code=200, content=b"", text="", json_data=None):
        self.status_code = status_code
        self.content = content
        self.text = text
        self._json = json_data

    def json(self):
        return self._json


class VoicesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.orig_cache = voices.CACHE_DIR
        voices.CACHE_DIR = self.root / "cache"
        self.orig_key = voices.os.environ.get("ELEVEN_API_KEY")
        voices.os.environ["ELEVEN_API_KEY"] = "test_key_123456"

    def tearDown(self):
        voices.CACHE_DIR = self.orig_cache
        if self.orig_key is None:
            voices.os.environ.pop("ELEVEN_API_KEY", None)
        else:
            voices.os.environ["ELEVEN_API_KEY"] = self.orig_key
        self.tmp.cleanup()

    def test_gujarati_forces_eleven_v3(self):
        self.assertEqual(voices.eleven_model("gu", "eleven_multilingual_v2"), "eleven_v3")
        self.assertEqual(voices.eleven_model("gu-IN", "eleven_turbo_v2"), "eleven_v3")
        self.assertEqual(voices.eleven_model("hi", "eleven_multilingual_v2"), "eleven_multilingual_v2")

    def test_cache_hit_avoids_second_api_call(self):
        audio_bytes = b"ID3" + b"\x00" * 1200
        with mock.patch("voices.requests.post", return_value=FakeResp(200, content=audio_bytes)) as m_post:
            p1 = self.root / "out1.mp3"
            p2 = self.root / "out2.mp3"
            b1 = voices.tts("Namaste", p1, voice="v1", lang="hi", backend="elevenlabs")
            b2 = voices.tts("Namaste", p2, voice="v1", lang="hi", backend="elevenlabs")
            self.assertEqual(b1, "elevenlabs")
            self.assertEqual(b2, "elevenlabs")
            self.assertEqual(m_post.call_count, 1)
            self.assertEqual(p2.read_bytes(), audio_bytes)

    def test_429_retries_with_backoff(self):
        audio_bytes = b"ID3" + b"\x00" * 1200
        side_effects = [
            FakeResp(429, text="rate limit"),
            FakeResp(200, content=audio_bytes),
        ]
        with mock.patch("voices.requests.post", side_effect=side_effects) as m_post, mock.patch("voices.time.sleep"):
            out = self.root / "retry.mp3"
            used = voices.tts("Retry test", out, voice="v1", lang="hi", backend="elevenlabs")
            self.assertEqual(used, "elevenlabs")
            self.assertEqual(m_post.call_count, 2)

    def test_401_falls_through_to_next_backend(self):
        with (
            mock.patch("voices.requests.post", return_value=FakeResp(401, text="invalid key")),
            mock.patch("voices._tts_elevenlabs_web", side_effect=RuntimeError("no web")),
            mock.patch("voices._tts_sarvam", side_effect=RuntimeError("no sarvam")),
            mock.patch("voices._tts_edge", return_value=self.root / "fallback.mp3") as m_edge,
        ):
            out = self.root / "fallback.mp3"
            used = voices.tts("Fallback test", out, voice="v1", lang="hi", backend="elevenlabs")
            self.assertEqual(used, "edge")
            self.assertEqual(m_edge.call_count, 1)

    def test_quota_abort_when_remaining_insufficient(self):
        sub_resp = FakeResp(200, json_data={"character_limit": 10000, "character_count": 9950})
        with mock.patch("voices.requests.get", return_value=sub_resp):
            with self.assertRaises(voices.QuotaError):
                voices.check_eleven_quota(needed_chars=200)

    @mock.patch("eleven_web.saved_accounts", return_value=[1, 2])
    def test_elevenlabs_web_prints_deprecation_warning(self, saved):
        audio_bytes = b"ID3" + b"\x00" * 1200
        buf = io.StringIO()
        with mock.patch("voices.requests.post", return_value=FakeResp(200, content=audio_bytes)), redirect_stdout(buf):
            out = self.root / "dep.mp3"
            used = voices.tts("Dep test", out, voice="v1", lang="hi", backend="elevenlabs_web")
            self.assertEqual(used, "elevenlabs")
        self.assertIn("DEPRECATION WARNING", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
