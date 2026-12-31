import pathlib, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import eleven_web as E


class FakeLoc:
    def __init__(self, vis): self.vis = vis; self.first = self
    def wait_for(self, state, timeout):
        if not self.is_visible(timeout): raise TimeoutError(state)
    def is_visible(self, timeout=0):
        if isinstance(self.vis, Exception): raise self.vis
        return self.vis


class FakePage:
    def __init__(self, url, editor=True): self.url, self._e = url, editor
    def locator(self, sel): return FakeLoc(self._e)


class LoginState(unittest.TestCase):
    def test_signin_url_is_signed_out(self):
        ok, why = E.signed_in_state(FakePage("https://elevenlabs.io/app/sign-in?redirect=%2Fapp"))
        self.assertFalse(ok); self.assertIn("sign-in", why)

    def test_google_account_page_is_signed_out(self):
        self.assertFalse(E.signed_in_state(FakePage("https://accounts.google.com/v3/signin"))[0])

    def test_signed_in_needs_editor_visible(self):
        self.assertTrue(E.signed_in_state(FakePage("https://elevenlabs.io/app/speech-synthesis/text-to-speech", True))[0])
        ok, why = E.signed_in_state(FakePage("https://elevenlabs.io/app/home", False))
        self.assertFalse(ok); self.assertIn("editor", why)

    def test_locator_error_counts_as_not_visible(self):
        self.assertFalse(E.signed_in_state(FakePage("https://elevenlabs.io/app/home", RuntimeError("boom")))[0])

    def test_url_helpers(self):
        self.assertTrue(E.url_looks_signed_in("https://elevenlabs.io/app/home"))
        self.assertFalse(E.url_looks_signed_in("https://elevenlabs.io/app/sign-in?x=1"))
        self.assertFalse(E.url_looks_signed_in("https://example.com/app"))

    def test_free_port_and_browser_discovery_do_not_crash(self):
        self.assertGreater(E.free_port(), 1023); E.find_browser()


class Accounts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for patch in (mock.patch.object(E, "ROOT", pathlib.Path(tmp.name)),
                      mock.patch.dict(E.os.environ, {}, clear=True)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_independent_paths_and_config(self):
        E.os.environ.update(ELEVEN_EMAIL_3="third@example.test", ELEVEN_PASSWORD_3="example")
        self.assertEqual(E.account_slots(), [1, 3])
        session, profile, stamp, email, password = E._account_paths(3)
        self.assertEqual((email, password), ("third@example.test", "example"))
        self.assertEqual(session.name, ".eleven_session_3.json")
        self.assertEqual(profile.name, ".eleven_chrome_profile_3")
        self.assertEqual(stamp.name, ".eleven_profile_hash_3")
        for invalid in (0, 4, True):
            with self.assertRaises(ValueError):
                E._account_paths(invalid)
        profile.mkdir()
        self.assertEqual(E.saved_accounts(), [])
        session.touch()
        self.assertEqual(E.saved_accounts(), [3])

    def test_profile_change_keeps_saved_state(self):
        E.os.environ["ELEVEN_EMAIL_3"] = "old@example.test"
        E._sync_profile_account(3)
        session, profile, *_ = E._account_paths(3)
        self.assertEqual(E._account_paths(3)[2].stat().st_mode & 0o777, 0o600)
        session.touch()
        profile.mkdir()
        E.os.environ["ELEVEN_EMAIL_3"] = "new@example.test"
        with self.assertRaises(RuntimeError):
            E._sync_profile_account(3)
        self.assertTrue(session.exists() and profile.exists())

    def test_explicit_slot_never_falls_back(self):
        with mock.patch.object(E, 'get_session', side_effect=RuntimeError("offline")) as get, mock.patch('builtins.print'):
            with self.assertRaises(RuntimeError):
                E.tts_elevenlabs_web("line", "out.mp3", account=3)
            get.assert_called_once_with(account=3)

    def test_prefer_third_after_login(self):
        E._account_paths(2)[0].touch()
        self.assertEqual(E.synthesis_order(), [1, 2])
        E._account_paths(3)[0].touch()
        self.assertEqual(E.synthesis_order(), [3, 1, 2])
        second = mock.Mock()
        with mock.patch.object(E, 'get_session', side_effect=[RuntimeError(), second]) as get, mock.patch('builtins.print'):
            E.tts_elevenlabs_web('line', 'out.mp3', 'Voice')
        self.assertEqual(get.call_args_list, [mock.call(account=3), mock.call(account=1)])

    def test_voice_picker_uses_editor_not_navigation(self):
        session = object.__new__(E.ElevenSession)
        session.page = mock.Mock()
        button = session.page.locator.return_value.first
        button.inner_text.return_value = 'Ayush M - Interactive, Engaging Creator'
        self.assertEqual(session.current_voice_label()[0], button.inner_text.return_value)
        session.page.locator.assert_called_once_with('button[data-testid="tts-voice-selector"]:visible')
        self.assertNotIn('button:has-text("Voice")', E.VOICE_BTN)

    def test_automatic_order(self):
        E.os.environ.update(ELEVEN_EMAIL_2="second@example.test", ELEVEN_EMAIL_3="third@example.test")
        session = mock.Mock()
        with mock.patch.object(E, 'get_session', side_effect=[RuntimeError(), RuntimeError(), session]) as get, mock.patch('builtins.print'):
            E.tts_elevenlabs_web("line", "out.mp3", "Voice")
        self.assertEqual(get.call_args_list, [mock.call(account=i) for i in (1, 2, 3)])
        session.speak.assert_called_once_with("line", "out.mp3", "Voice")

    def test_session_is_private_and_write_failure_preserves_old_file(self):
        target = E._account_paths(3)[0]
        ctx = mock.Mock()
        ctx.storage_state.side_effect = lambda path: pathlib.Path(path).write_text("saved")
        E._save_session(ctx, target)
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        ctx.storage_state.side_effect = OSError("storage failure")
        with self.assertRaises(OSError):
            E._save_session(ctx, target)
        self.assertEqual(target.read_text(), "saved")
        self.assertEqual(list(E.ROOT.iterdir()), [target])

    def test_client_explicit_web_profile(self):
        from reelmachine.tts import tts_elevenlabs_web
        with mock.patch.object(E, "tts_elevenlabs_web") as speak:
            tts_elevenlabs_web("line", "out.mp3", {"tts": {"web_account": 3, "web_voice": "Voice"}})
        speak.assert_called_once_with("line", "out.mp3", voice_name="Voice", account=3)

    def test_unpinned_web_client_prefers_saved_third_before_api(self):
        from reelmachine.tts import BACKENDS
        E._account_paths(3)[0].touch()
        with mock.patch.object(E, "get_session") as session, mock.patch("voices._tts_elevenlabs_api") as api:
            BACKENDS["elevenlabs_web"][1]("line", "out.mp3", {"tts": {"web_voice": "Voice"}})
        api.assert_not_called()
        session.assert_called_once_with(account=3)
        session.return_value.speak.assert_called_once_with("line", "out.mp3", "Voice")

    def test_check_missing_login(self):
        with mock.patch.object(E, "ElevenSession", side_effect=RuntimeError("no login")) as session, mock.patch("builtins.print"):
            self.assertEqual(E.check(account=3), 1)
            session.assert_called_once_with(headless=False, account=3)


if __name__ == "__main__":
    unittest.main()
