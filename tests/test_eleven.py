import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import eleven_web as E


class FakeLoc:
    def __init__(self, vis): self.vis = vis; self.first = self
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


if __name__ == "__main__":
    unittest.main()
