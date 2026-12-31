#!/usr/bin/env python3
"""ElevenLabs Web UI human-like real-browser voice system.

Uses a genuine Chrome/Brave/Edge window via CDP (--remote-debugging-port) with a
dedicated profile (.eleven_chrome_profile) and human-paced mouse movement, typing,
and cooldowns. Removes automated credential-filling and Playwright-launched browser
contexts that trigger ElevenLabs bot/unusual-activity blocks.

  python3 eleven_web.py login            sign in ONCE by hand in a real Chrome/Brave window
  python3 eleven_web.py check            verify the saved login + show the selected voice
  python3 eleven_web.py speak "text" out.mp3 [--voice Vikram] [--account 3]
  Use --account 1, 2 or 3 on login/check/speak to select a dedicated profile.

Credentials (.eleven_session.json, .eleven_chrome_profile/) are logins: never zip, share or commit them.
"""
import argparse, atexit, hashlib, json, os, pathlib, platform, random, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent


def _load_env():
    p = ROOT / '.env'
    if not p.exists():
        return
    for ln in p.read_text(encoding='utf-8').splitlines():
        ln = ln.strip()
        if not ln or ln.startswith('#') or '=' not in ln:
            continue
        k, v = ln.split('=', 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in '\"\'':
            v = v[1:-1]
        os.environ.setdefault(k.strip(), v)


_load_env()
SESSION_FILE = ROOT / '.eleven_session.json'
PROFILE_DIR = ROOT / '.eleven_chrome_profile'
DEBUG_DIR = ROOT / 'runs' / 'eleven_debug'
TTS_URL = 'https://elevenlabs.io/app/speech-synthesis/text-to-speech'
SIGNIN_URL = 'https://elevenlabs.io/app/sign-in?redirect=%2Fapp%2Fspeech-synthesis%2Ftext-to-speech'
EDITOR = 'textarea:visible, [contenteditable="true"]:visible, [role="textbox"]:visible'
VOICE_BTN = [
    'button[data-testid="tts-voice-selector"]:visible',
    '[role="textbox"] button[aria-haspopup="dialog"]:visible',
    'button[aria-label="Select voice" i]:visible',
    'button:has-text("Select a voice"):visible',
]
CHALLENGE_WORDS = (
    'captcha', 'verify you are human', 'verifying you are human',
    'verification code', 'one-time', 'two-factor', '2-step',
    'check your email', 'confirm your email',
)
BLOCK_WORDS = (
    'unusual activity detected',
    'free tier usage disabled',
    'temporarily disabled free access',
)


# ---------- browser discovery ----------
def find_browser():
    """Real Chrome / Brave / Edge / Chromium. Set ELEVEN_CHROME_PATH to force one."""
    env = os.environ.get('ELEVEN_CHROME_PATH')
    cands = [env] if env else []
    if platform.system() == 'Darwin':
        cands += [
            '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
            '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
            '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
            '/Applications/Chromium.app/Contents/MacOS/Chromium',
        ]
    elif platform.system() == 'Windows':
        for base in (os.environ.get('PROGRAMFILES', ''), os.environ.get('PROGRAMFILES(X86)', ''), os.environ.get('LOCALAPPDATA', '')):
            cands += [
                base + r'\Google\Chrome\Application\chrome.exe',
                base + r'\BraveSoftware\Brave-Browser\Application\brave.exe',
            ]
    for n in ('google-chrome', 'google-chrome-stable', 'brave-browser', 'microsoft-edge', 'chromium', 'chromium-browser', 'chrome'):
        p = shutil.which(n)
        if p:
            cands.append(p)
    return next((c for c in cands if c and os.path.exists(c)), None)


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def credentials():
    return os.environ.get('ELEVEN_EMAIL', '').strip(), os.environ.get('ELEVEN_PASSWORD', '')


def is_challenge(text):
    t = (text or '').lower()
    return any(w in t for w in CHALLENGE_WORDS)


def is_blocked(text):
    t = (text or '').lower()
    return any(w in t for w in BLOCK_WORDS)


# ---------- login-state logic (pure, unit-tested) ----------
def url_is_signed_out(url):
    return any(k in url for k in ('/sign-in', '/sign-up', '/login', 'accounts.google.com'))


def url_looks_signed_in(url):
    return 'elevenlabs.io/app' in url and not url_is_signed_out(url)


def signed_in_state(page):
    """-> (bool, reason). Signed in = on an /app page (not sign-in) AND the text editor is visible."""
    url = page.url
    if url_is_signed_out(url):
        return False, 'on a sign-in page'
    if 'elevenlabs.io/app' not in url:
        return False, 'not on the ElevenLabs app'
    try:
        page.locator(EDITOR).first.wait_for(state='visible', timeout=15000)
        vis = True
    except Exception:
        vis = False
    return (
        (True, 'text editor visible')
        if vis
        else (False, 'the text editor is not visible (page still loading, or a popup/paywall is covering it)')
    )


def debug_snapshot(page, tag, html=True):
    try:
        DEBUG_DIR.mkdir(parents=True, exist_ok=True)
        base = DEBUG_DIR / f'{int(time.time())}_{tag}'
        page.screenshot(path=str(base) + '.png', full_page=True)
        if html:
            pathlib.Path(str(base) + '.html').write_text(page.content()[:400000], encoding='utf-8')
        return str(base) + '.png'
    except Exception:
        return None


# ---------- human-like interaction helpers ----------
def _human_pause(a=0.7, b=1.6):
    time.sleep(random.uniform(a, b))


def _human_move_and_click(page, loc, timeout=15000):
    try:
        loc.scroll_into_view_if_needed(timeout=timeout)
    except Exception:
        pass
    _human_pause(0.15, 0.35)
    box = loc.bounding_box(timeout=timeout)
    if box:
        tx = box['x'] + box['width'] * random.uniform(0.3, 0.7)
        ty = box['y'] + box['height'] * random.uniform(0.3, 0.7)
        page.mouse.move(tx, ty, steps=random.randint(10, 20))
        _human_pause(0.12, 0.32)
        page.mouse.click(tx, ty)
    else:
        loc.click(timeout=timeout)


def _human_type(page, loc, text):
    _human_move_and_click(page, loc)
    _human_pause(0.35, 0.75)
    if any(ord(c) > 127 for c in text):
        words = text.split(' ')
        for idx, w in enumerate(words):
            page.keyboard.insert_text(w + (' ' if idx < len(words) - 1 else ''))
            _human_pause(0.14, 0.32)
        return
    for ch in text:
        loc.press_sequentially(ch, delay=random.randint(55, 130))
        if ch in '.!?,;:' and random.random() < 0.7:
            _human_pause(0.18, 0.48)
        elif ch == ' ' and random.random() < 0.15:
            _human_pause(0.12, 0.30)


ACCOUNTS = (1, 2, 3)


def _account_paths(account: int = 1):
    if type(account) is not int or account not in ACCOUNTS:
        raise ValueError("ElevenLabs Web account must be 1, 2 or 3")
    suffix = '' if account == 1 else f'_{account}'
    return (
        ROOT / f'.eleven_session{suffix}.json',
        ROOT / f'.eleven_chrome_profile{suffix}',
        ROOT / f'.eleven_profile_hash{suffix}',
        os.environ.get('ELEVEN_EMAIL' + suffix, '').strip(),
        os.environ.get('ELEVEN_PASSWORD' + suffix, ''),
    )


def saved_accounts():
    """List saved session files locally. Use check to verify live access."""
    return [n for n in ACCOUNTS if _account_paths(n)[0].is_file()]


def account_slots():
    """List configured accounts in numerical order for diagnostics."""
    saved = saved_accounts()
    return [n for n in ACCOUNTS if n == 1 or n in saved or _account_paths(n)[3]]


def synthesis_order():
    """Prefer slot 3 only after manual sign-in. Keep the other profiles as fallback."""
    slots = account_slots()
    if 3 in saved_accounts():
        return [3] + [n for n in slots if n != 3]
    return slots


def _sync_profile_account(account: int = 1):
    """Never reuse or delete a profile when the configured account changes."""
    sess_file, prof_dir, hp, email, _ = _account_paths(account)
    if not email:
        return
    h = hashlib.sha256(email.lower().encode('utf-8')).hexdigest()[:16]
    old = hp.read_text().strip() if hp.exists() else ''
    if old != h:
        if sess_file.exists() or prof_dir.exists():
            raise RuntimeError(f'Account {account} has a different or unknown profile. '
                               'Keep its original email setting or use a separate account slot.')
        with tempfile.NamedTemporaryFile(dir=hp.parent, mode='w', delete=False) as f:
            tmp = pathlib.Path(f.name)
            f.write(h)
        try:
            tmp.replace(hp)
        finally:
            tmp.unlink(missing_ok=True)


def _save_session(ctx, target):
    """Replace the session only after a successful private write."""
    with tempfile.NamedTemporaryFile(dir=target.parent, prefix=target.name + '.', delete=False) as f:
        tmp = pathlib.Path(f.name)
    try:
        ctx.storage_state(path=str(tmp))
        os.chmod(tmp, 0o600)
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)


def _launch_real_chrome(start_url, profile_dir=None):
    exe = find_browser()
    if not exe:
        raise RuntimeError('No Chrome/Brave/Edge found. Install Google Chrome, or set ELEVEN_CHROME_PATH.')
    prof = profile_dir or PROFILE_DIR
    prof.mkdir(mode=0o700, exist_ok=True)
    port = free_port()
    proc = subprocess.Popen(
        [
            exe,
            f'--remote-debugging-port={port}',
            f'--user-data-dir={prof}',
            '--remote-allow-origins=*',
            '--no-first-run',
            '--no-default-browser-check',
            '--window-size=1280,900',
            start_url,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(40):
        try:
            data = json.loads(opener.open(f'http://127.0.0.1:{port}/json/version', timeout=1).read().decode())
            ws_url = data.get('webSocketDebuggerUrl') or f'http://127.0.0.1:{port}'
            return exe, port, proc, ws_url
        except Exception:
            time.sleep(0.5)
    try:
        proc.terminate()
    except Exception:
        pass
    raise RuntimeError('The browser opened but its debug port never came up. Quit ALL browser windows that use this profile and retry.')


# ---------- manual human login ----------
def eleven_login(timeout=900, account: int = 1):
    from playwright.sync_api import sync_playwright
    _sync_profile_account(account)
    sess_file, prof_dir, _, _, _ = _account_paths(account)
    exe, port, proc, ws_url = _launch_real_chrome(SIGNIN_URL, profile_dir=prof_dir)
    try:
        print(f'\n[Account {account}] A real browser window ({pathlib.Path(exe).name}) opened on the ElevenLabs sign-in page.')
        print('1) Sign in normally like a human (Google, Apple or email all work in this window).')
        print('2) Wait until you SEE the Text to Speech editor. This script will detect it automatically.')
        print('   If nothing happens within ~10s after you can see the editor, come back here and press ENTER.\n')
        pressed = threading.Event()

        def _wait():
            try:
                input()
                pressed.set()
            except EOFError:
                pass

        threading.Thread(target=_wait, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(ws_url)
            ctx = browser.contexts[0]
            deadline, last_verify = time.time() + timeout, 0
            while time.time() < deadline:
                urls = [pg.url for pg in ctx.pages if pg.url]
                if (pressed.is_set() or any(url_looks_signed_in(u) for u in urls)) and time.time() - last_verify > 6:
                    last_verify = time.time()
                    pg = ctx.new_page()
                    pg.goto(TTS_URL, wait_until='domcontentloaded', timeout=45000)
                    pg.wait_for_timeout(3500)
                    ok, why = signed_in_state(pg)
                    if ok:
                        _save_session(ctx, sess_file)
                        pg.close()
                        browser.close()
                        print(f'\n[Account {account}] SIGNED IN. Session saved: {sess_file.name} + profile {prof_dir.name}/')
                        return True
                    print(f'  not signed in yet: {why}')
                    pg.close()
                    if pressed.is_set():
                        print('  Finish signing in, then press ENTER again.')
                        pressed.clear()
                        threading.Thread(target=_wait, daemon=True).start()
                # Playwright only dispatches navigation events during API calls.
                # Sleeping here leaves the cached sign-in URL stale after login.
                if not browser.is_connected() or not ctx.pages:
                    raise RuntimeError('Login window closed before the editor was verified.')
                try:
                    ctx.pages[0].wait_for_timeout(2000)
                except Exception:
                    if not browser.is_connected() or not ctx.pages:
                        raise
        raise RuntimeError('Timed out waiting for ElevenLabs login. Re-run login and press ENTER once the Text to Speech editor is visible.')
    finally:
        try:
            proc.terminate()
            proc.wait(timeout=10)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


# ---------- speaking ----------
class ElevenSession:
    """Human-like real-browser session: opens genuine Chrome/Brave via CDP and reuses it across lines."""

    def __init__(self, headless=None, account: int = 1):
        from playwright.sync_api import sync_playwright
        self.account = account
        self.sess_file, self.prof_dir, _, _, _ = _account_paths(account)
        if not self.sess_file.is_file():
            raise RuntimeError(f'Account {account} not logged in yet. Run:  python3 eleven_web.py login --account {account}')
        _sync_profile_account(account)
        if headless:
            print('Note: ignoring headless mode; ElevenLabs requires a real visible browser to avoid blocks.')
        self.headless = False
        self.exe, self.port, self.proc, self.ws_url = _launch_real_chrome(TTS_URL, profile_dir=self.prof_dir)
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.connect_over_cdp(self.ws_url)
        self.ctx = self.browser.contexts[0]
        if self.sess_file.exists():
            try:
                self.ctx.add_cookies(json.loads(self.sess_file.read_text())['cookies'])
            except Exception:
                pass
        self.page = self.ctx.pages[0] if self.ctx.pages else self.ctx.new_page()
        self.audio = []
        self.page.on('response', self._on_resp)
        self.voice_label = None
        self.ready_voice = None
        self.editor_verified = False

    def _on_resp(self, resp):
        try:
            ct = (resp.headers or {}).get('content-type', '')
            if ct.startswith('audio/') and resp.status == 200:
                b = resp.body()
                if b and len(b) > 2000:
                    self.audio.append(b)
        except Exception:
            pass

    def _check_blocked_or_popups(self):
        pg = self.page
        try:
            body = pg.inner_text('body')
        except Exception:
            body = ''
        if is_blocked(body):
            snap = debug_snapshot(pg, 'blocked')
            raise RuntimeError(
                'ElevenLabs showed "Unusual activity detected / Free tier usage disabled" for this IP/account. '
                'Switch network/IP or sign in with a paid/fresh account via `python3 eleven_web.py login`.'
                + (f' Screenshot: {snap}' if snap else '')
            )
        for sel in (
            'button:has-text("Accept all")',
            'button:has-text("Accept")',
            'button[aria-label="Close" i]',
        ):
            try:
                b = pg.locator(sel).first
                if b.is_visible(timeout=500):
                    _human_move_and_click(pg, b, timeout=1500)
                    _human_pause(0.3, 0.7)
            except Exception:
                pass

    def open_editor(self):
        pg = self.page
        if not pg.url.startswith(TTS_URL):
            pg.goto(TTS_URL, wait_until='domcontentloaded', timeout=45000)
            pg.wait_for_timeout(random.randint(3200, 4800))
        self._check_blocked_or_popups()
        ok, why = signed_in_state(pg)
        self.editor_verified = ok
        if not ok:
            raise RuntimeError(
                f'ElevenLabs is NOT signed in for this profile ({why}). '
                f'Run: python3 eleven_web.py login --account {self.account}'
            )

    def current_voice_label(self):
        for sel in VOICE_BTN:
            try:
                b = self.page.locator(sel).first
                if b.is_visible(timeout=1500):
                    return (b.inner_text() or '').strip(), b
            except Exception:
                continue
        return None, None

    def select_voice(self, name):
        if not name or os.environ.get('ELEVEN_WEB_VOICE_MANUAL') == '1' or self.ready_voice == name:
            return
        label, btn = self.current_voice_label()
        if label and name.lower() in label.lower():
            self.ready_voice = name
            return
        pg = self.page
        try:
            if btn is None:
                raise RuntimeError('voice selector button not found')
            _human_move_and_click(pg, btn)
            _human_pause(1.0, 1.8)
            dlg = pg.locator('[role="dialog"], [data-radix-popper-content-wrapper]').last
            short_name = name.split(' - ')[0].strip()
            s = dlg.locator('input[placeholder*="Search" i]').first
            if s.is_visible(timeout=2500):
                _human_move_and_click(pg, s)
                s.evaluate("el => { const st = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set; st.call(el, ''); el.dispatchEvent(new Event('input', { bubbles: true })); }")
                _human_pause(0.2, 0.4)
                _human_type(pg, s, short_name)
                _human_pause(1.2, 2.0)
            # If My Voices shows no results, switch to Explore tab and search there
            try:
                if dlg.get_by_text('No voices found', exact=False).first.is_visible(timeout=800):
                    exp = dlg.locator('button:has-text("Explore new voices")').first
                    if not exp.is_visible(timeout=500):
                        exp = dlg.get_by_text('Explore', exact=True).first
                    if exp.is_visible(timeout=1500):
                        _human_move_and_click(pg, exp)
                        _human_pause(1.4, 2.2)
                        s2 = dlg.locator('input[placeholder*="Search" i]').first
                        if s2.is_visible(timeout=1500):
                            _human_move_and_click(pg, s2)
                            s2.fill('')
                            _human_pause(0.2, 0.4)
                            _human_type(pg, s2, short_name)
                            _human_pause(1.2, 2.0)
            except Exception:
                pass
            use_btn = dlg.locator(f'button[aria-label*="Select "][aria-label*="{short_name}" i]').first
            if not use_btn.count():
                use_btn = dlg.locator('button:has-text("Use")').first
            if use_btn.count():
                use_btn.evaluate("el => el.click()")
            else:
                row = dlg.locator('p, span').filter(has_text=short_name).first
                if row.is_visible(timeout=3000):
                    _human_move_and_click(pg, row, timeout=5000)
                else:
                    _human_move_and_click(pg, dlg.get_by_text(short_name, exact=False).last, timeout=5000)
            _human_pause(1.2, 2.0)
        except Exception as e:
            snap = debug_snapshot(pg, 'voice_select')
            raise RuntimeError(
                f'Could not select voice "{name}" ({e}). Make sure the voice is available in Explore or "My voices", '
                f'or pick it manually once in the editor and set ELEVEN_WEB_VOICE_MANUAL=1.'
                + (f' Screenshot: {snap}' if snap else '')
            )
        label, _ = self.current_voice_label()
        if label and name.lower() not in label.lower():
            raise RuntimeError(f'Voice mismatch: wanted "{name}" but the editor shows "{label}". Refusing to generate with the wrong voice.')
        if not label:
            print(f'WARNING: could not read the selected voice label; assuming "{name}".')
        self.ready_voice = name

    def speak(self, text, out_path, voice=None):
        out = pathlib.Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self.open_editor()
        self.select_voice(voice)
        pg = self.page
        self.audio.clear()
        box = pg.locator(EDITOR).first
        _human_move_and_click(pg, box)
        _human_pause(0.4, 0.8)
        pg.keyboard.press('Meta+a' if platform.system() == 'Darwin' else 'Control+a')
        _human_pause(0.2, 0.45)
        pg.keyboard.press('Backspace')
        _human_pause(0.4, 0.9)
        if len(text) >= 300:
            pg.keyboard.insert_text(text)
        else:
            _human_type(pg, box, text)
        _human_pause(1.1, 2.2)
        gen_btn = pg.locator('button:has-text("Generate speech"), button:has-text("Generate")').first
        # Discard callbacks triggered by selecting a voice or playing the previous take.
        self.audio.clear()
        _human_move_and_click(pg, gen_btn)
        deadline = time.time() + 60
        while time.time() < deadline and not self.audio:
            time.sleep(0.5)
            self._check_blocked_or_popups()
        if self.audio:
            out.write_bytes(self.audio[-1])
        else:
            try:
                dl_btn = pg.locator('button[aria-label*="Download" i], button:has-text("Download")').first
                with pg.expect_download(timeout=20000) as dl:
                    _human_move_and_click(pg, dl_btn)
                dl.value.save_as(str(out))
            except Exception as e:
                self._check_blocked_or_popups()
                snap = debug_snapshot(pg, 'no_audio')
                raise RuntimeError(f'No audio captured for "{text[:40]}" ({e}). Out of credits, popup, or page changed.' + (f' Screenshot: {snap}' if snap else ''))
        if not out.exists() or out.stat().st_size < 1000:
            raise RuntimeError(f'Captured audio too small for: {text[:40]}')
        # Human-like cooldown between generations to avoid rate/abuse detection
        _human_pause(5.0, 9.0)
        return out

    def close(self):
        try:
            if self.editor_verified:
                _save_session(self.ctx, self.sess_file)
        except Exception:
            pass
        try:
            self.browser.close()
        except Exception:
            pass
        try:
            self.pw.stop()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=8)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


_SESSION = None
_SESSION_ACCOUNT = 1


def get_session(headless=None, account: int = 1):
    global _SESSION, _SESSION_ACCOUNT
    if _SESSION is not None and _SESSION_ACCOUNT != account:
        close_session()
    if _SESSION is None:
        _SESSION = ElevenSession(headless, account=account)
        _SESSION_ACCOUNT = account
        atexit.register(close_session)
    return _SESSION


def close_session():
    global _SESSION
    if _SESSION is not None:
        _SESSION.close()
        _SESSION = None


def tts_elevenlabs_web(text, out_path, voice_name=None, *, account=None):
    """Pin a single account when requested, otherwise try configured slots in order."""
    v = voice_name or os.environ.get('ELEVEN_WEB_VOICE', 'Vikram')
    last_err = None
    for acc in (synthesis_order() if account is None else (account,)):
        try:
            return get_session(account=acc).speak(text, out_path, v)
        except Exception as e:
            print(f'[eleven_web] Account {acc} failed ({type(e).__name__})')
            close_session()
            last_err = e
    raise last_err or RuntimeError('ElevenLabs web TTS failed for all configured accounts')


def check(headed=True, account: int = 1):
    s = None
    try:
        s = ElevenSession(headless=False, account=account)
        s.open_editor()
        label, _ = s.current_voice_label()
        print(f'[Account {account}] SIGNED IN. Selected voice label: {label or "(could not read)"}')
        return 0
    except Exception as e:
        print(f'[Account {account}] NOT READY:', e)
        return 1
    finally:
        if s is not None:
            s.close()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='ElevenLabs human-like real-browser voice system')
    ap.add_argument('cmd', choices=['login', 'check', 'speak'])
    ap.add_argument('text', nargs='?')
    ap.add_argument('out', nargs='?', default='test_eleven.mp3')
    ap.add_argument('--voice')
    ap.add_argument('--account', type=int, choices=ACCOUNTS, help='Login/check default to account 1. Speak prefers signed-in slot 3, then falls back unless pinned.')
    ap.add_argument('--headed', action='store_true')
    ap.add_argument('--manual', action='store_true', help='ignored (always manual real-browser login)')
    a = ap.parse_args()
    if a.cmd == 'login':
        eleven_login(account=a.account or 1)
    elif a.cmd == 'check':
        sys.exit(check(True, account=a.account or 1))
    else:
        if not a.text:
            sys.exit('Usage: python3 eleven_web.py speak "text" out.mp3 [--voice Vikram]')
        tts_elevenlabs_web(a.text, a.out, a.voice, account=a.account)
        print('Saved:', a.out)
