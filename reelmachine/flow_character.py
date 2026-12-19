"""Google Flow native Character Builder & Custom Voice System.

Automates Flow's Characters workflow (Portrait -> Full Body -> Base Voice ->
Voice Customization + 1-line sample dialogue -> Name & Save), records the
Character Info Card in `clients/<slug>/cast/<name>/bible.json`, enforces lock
protection (`--unlock` to modify), cleans downloaded stills via
`reelmachine.watermark.clean_image`, and sends cards to the dev Telegram bot.
"""
import argparse
import json
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

from . import approve, watermark
from .util import ROOT, read_json, redact, write_json

DEFAULT_CDP_URL = os.environ.get("FLOW_CDP_URL", "http://127.0.0.1:9333")

SUPPORTED_LANGUAGES = ("hi", "hi-en", "gu", "en")

DEFAULT_SAMPLE_DIALOGUE = {
    "hi": "नमस्ते, आज मैं आपको एक ऐसी चीज़ दिखाऊंगा जो आपका काम आसान कर देगी।",
    "hi-en": "Namaste! Aaj main aapko ek aisi cheez dikhaunga jo aapka kaam aasaan kar degi.",
    "gu": "નમસ્તે, આજે હું તમને એવી વસ્તુ બતાવીશ જે તમારું કામ સરળ બનાવશે.",
    "en": "Hey, today I am going to show you something that makes your workflow effortless.",
}


def cast_dir(client_slug: str, char_name: str) -> Path:
    slug = re.sub(r"[^a-z0-9_-]+", "_", char_name.strip().lower()).strip("_") or "character"
    return ROOT / "clients" / client_slug / "cast" / slug


def bible_path(client_slug: str, char_name: str) -> Path:
    return cast_dir(client_slug, char_name) / "bible.json"


def load_bible(client_slug: str, char_name: str) -> dict[str, Any]:
    """Load `bible.json` (falling back to legacy `character.json` if present)."""
    cdir = cast_dir(client_slug, char_name)
    bpath = cdir / "bible.json"
    if bpath.exists():
        return read_json(bpath, {}) or {}
    legacy = cdir / "character.json"
    if legacy.exists():
        return read_json(legacy, {}) or {}
    return {}


def save_bible(
    client_slug: str,
    char_name: str,
    data: dict[str, Any],
    *,
    unlock: bool = False,
) -> Path:
    """Persist Character Info Card to `bible.json`, enforcing lock unless `unlock=True`."""
    bpath = bible_path(client_slug, char_name)
    existing = load_bible(client_slug, char_name)
    if existing.get("locked") and not unlock:
        raise RuntimeError(
            f"Character '{char_name}' is locked in {bpath}. Pass --unlock to modify."
        )
    merged = {**existing, **data}
    merged.setdefault("name", char_name)
    merged.setdefault("handle", "@" + re.sub(r"[^A-Za-z0-9]+", "", char_name.title()))
    write_json(bpath, merged)

    anchor = merged.get("prompt_anchor") or merged.get("portrait_prompt")
    if anchor:
        (bpath.parent / "prompt_anchor.txt").write_text(str(anchor).strip() + "\n", encoding="utf-8")
    return bpath


def build_character_card(bible: dict[str, Any]) -> str:
    """Format a human-readable Character Info Card for Telegram/CLI."""
    voice = bible.get("voice") or {}
    lines = [
        f"Character Info Card: {bible.get('name', 'Unknown')} ({bible.get('handle', '')})",
        f"Role: {bible.get('role', 'n/a')} | Age: {bible.get('age', 'n/a')} | Language: {bible.get('language', 'n/a')}",
        f"Visuals: {bible.get('face_structure', '')} | Hair: {bible.get('hair', '')}",
        f"Wardrobe: {bible.get('wardrobe', 'n/a')}",
        f"Personality/Motion: {bible.get('personality', bible.get('voice_tone', 'n/a'))}",
        f"Flow Voice: {voice.get('saved_name', bible.get('name', ''))} (base={voice.get('base_voice', 'n/a')}, tone={voice.get('tone', 'n/a')}, pitch={voice.get('pitch', 'n/a')}, pacing={voice.get('pacing', 'n/a')})",
        f"Sample Line: {voice.get('sample_dialogue', 'n/a')}",
        f"Flow Asset ID: {bible.get('flow_character_id', 'pending')}",
        f"Locked: {bool(bible.get('locked'))}",
    ]
    return "\n".join(lines)


def _check_flow_gate(page) -> None:
    """Stop immediately if login, 2FA, or CAPTCHA is visible on the Flow page."""
    url = (page.url or "").lower()
    if "accounts.google.com" in url or "signin" in url:
        raise RuntimeError(
            "Google login/2FA required in Flow browser. Please sign in manually in Chrome and retry."
        )
    captcha_selectors = [
        "iframe[src*='recaptcha']",
        "iframe[title*='reCAPTCHA']",
        "[class*='captcha']",
    ]
    for sel in captcha_selectors:
        loc = page.locator(sel).first
        if loc.is_visible(timeout=400).catch(lambda _: False) if hasattr(loc, "catch") else False:
            raise RuntimeError(
                "CAPTCHA/security checkpoint detected on Google Flow. Please complete it manually in Chrome."
            )
    try:
        if page.locator("iframe[src*='recaptcha']:visible").count() > 0:
            raise RuntimeError(
                "CAPTCHA/security checkpoint detected on Google Flow. Please complete it manually in Chrome."
            )
    except RuntimeError:
        raise
    except Exception:
        pass


def _connect_flow_page(cdp_url: str = DEFAULT_CDP_URL):
    """Connect to an existing Flow Chrome instance over CDP (bypassing HTTP proxy)."""
    from playwright.sync_api import sync_playwright

    os.environ.setdefault("NO_PROXY", "127.0.0.1,localhost")
    os.environ.setdefault("no_proxy", "127.0.0.1,localhost")
    pw = sync_playwright().start()
    browser = pw.chromium.connect_over_cdp(cdp_url)
    ctx = browser.contexts[0]
    pages = [p for p in ctx.pages if "flow.google.com" in p.url]
    if not pages:
        raise RuntimeError(f"No open flow.google.com tab found on CDP {cdp_url}.")
    page = next((p for p in pages if "/project/" in p.url), pages[0])
    _check_flow_gate(page)
    return pw, browser, page


def _dismiss_overlays(page) -> None:
    """Close any open Angular CDK overlay backdrop before clicking navigation."""
    for _ in range(3):
        try:
            if page.locator(".cdk-overlay-backdrop").count() == 0:
                return
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)
            if page.locator(".cdk-overlay-backdrop").count() > 0:
                page.mouse.click(10, 10)
                page.wait_for_timeout(300)
        except Exception:
            return


def list_flow_characters(cdp_url: str = DEFAULT_CDP_URL) -> list[str]:
    """Return saved character names visible in the active Flow project."""
    pw, browser, page = _connect_flow_page(cdp_url)
    try:
        _dismiss_overlays(page)
        if "/character" in page.url:
            back = page.locator("button:has-text('arrow_back')").first
            if back.is_visible():
                back.click()
                page.wait_for_timeout(1000)
        page.get_by_role("button", name="Characters").click()
        page.wait_for_timeout(1500)
        if "/character" in page.url and not page.locator("flow-character-tile").count():
            return []
        tiles = page.locator("flow-character-tile").all_inner_texts()
        cleaned = []
        for raw in tiles:
            name = re.sub(r"\b(accessibility_new|person|movie|image|videocam|mic)\b", "", raw)
            name = re.sub(r"\s+", " ", name).strip()
            if name and name != "Me":
                cleaned.append(name)
        return list(dict.fromkeys(cleaned))
    finally:
        try:
            browser.close()
        except Exception:
            pass
        pw.stop()


def create_flow_character(
    client_slug: str,
    char_name: str,
    *,
    portrait_prompt: str,
    full_body_prompt: str,
    base_voice: str = "",
    voice_tone: str = "warm, confident",
    voice_pitch: str = "medium",
    voice_pacing: str = "conversational",
    language: str = "hi-en",
    sample_dialogue: str | None = None,
    personality: str = "",
    portrait_image: str | None = None,
    full_body_image: str | None = None,
    unlock: bool = False,
    lock_after: bool = False,
    cdp_url: str = DEFAULT_CDP_URL,
) -> dict[str, Any]:
    """Automate Flow's native Character creation + custom voice and save `bible.json`.

    Steps:
    1. Open Characters -> New character (`/character`).
    2. Portrait prompt (or upload `portrait_image`) -> generate/set portrait -> clean via watermark.clean_image.
    3. Full Body prompt (or generate/attach `full_body_image`) -> clean via watermark.clean_image.
    4. Select base voice from Flow's voice list.
    5. Customize performance (tone, pitch, pacing + 1-line sample dialogue in target language).
    6. Name voice the exact same name as `char_name`, save voice & character, verify reusable Character Asset.
    """
    existing = load_bible(client_slug, char_name)
    if existing.get("locked") and not unlock:
        raise RuntimeError(
            f"Character '{char_name}' is locked in {bible_path(client_slug, char_name)}. Pass --unlock to modify."
        )

    line = (sample_dialogue or DEFAULT_SAMPLE_DIALOGUE.get(language) or DEFAULT_SAMPLE_DIALOGUE["en"]).strip()
    cdir = cast_dir(client_slug, char_name)
    cdir.mkdir(parents=True, exist_ok=True)

    pw, browser, page = _connect_flow_page(cdp_url)
    flow_url = ""
    char_id = ""
    portrait_saved = portrait_image
    full_body_saved = full_body_image
    try:
        _check_flow_gate(page)
        _dismiss_overlays(page)
        if "/character" not in page.url:
            page.get_by_role("button", name="Characters").click()
            page.wait_for_timeout(1500)
            new_btn = page.get_by_role("button", name="New character").first
            if new_btn.is_visible():
                new_btn.click()
            page.wait_for_url(re.compile(r"/character"), timeout=15_000)

        # 1. Portrait generation or upload
        if portrait_image and Path(portrait_image).exists():
            cleaned = watermark.clean_image(portrait_image, cdir / "portrait.png")
            portrait_saved = cleaned["output"]
            with page.expect_file_chooser(timeout=10_000) as fc:
                page.get_by_role("button", name="Upload", exact=True).click()
            fc.value.set_files(portrait_saved)
        else:
            box = page.locator(".ProseMirror:visible, [contenteditable='true']:visible, textarea:visible:not(.g-recaptcha-response)").last
            box.click()
            page.keyboard.press("ControlOrMeta+a")
            page.keyboard.press("Backspace")
            page.keyboard.type(portrait_prompt, delay=6)
            page.wait_for_timeout(400)
            page.locator("button:has-text('arrow_forward')").or_(
                page.get_by_role("button", name="Start generation")
            ).first.click()

        page.wait_for_url(re.compile(r"/character/[0-9a-f-]{36}"), timeout=90_000)
        flow_url = page.url
        m = re.search(r"/character/([0-9a-f-]{36})", flow_url)
        char_id = m.group(1) if m else ""

        # Wait for generated portrait and download/clean if not supplied locally
        if not portrait_saved:
            try:
                pic = page.get_by_role("img", name="Generated character image").first
                pic.wait_for(state="visible", timeout=90_000)
                pic.hover()
                dl_btn = page.get_by_role("button", name="Download image", exact=True)
                if dl_btn.is_visible(timeout=4000):
                    with page.expect_download(timeout=60_000) as dl_info:
                        dl_btn.click()
                    raw_p = cdir / "portrait_raw.png"
                    dl_info.value.save_as(str(raw_p))
                    portrait_saved = watermark.clean_image(raw_p, cdir / "portrait.png")["output"]
            except Exception:
                pass

        # 2. Full-body generation via "Create body" button in character editor
        if full_body_image and Path(full_body_image).exists():
            cleaned_fb = watermark.clean_image(full_body_image, cdir / "full_body.png")
            full_body_saved = cleaned_fb["output"]
        elif full_body_prompt:
            try:
                body_btn = page.locator("button:has-text('Create body')").first
                if body_btn.is_visible(timeout=5000):
                    body_btn.click()
                    page.wait_for_timeout(600)
                    box = page.locator(".ProseMirror:visible, [contenteditable='true']:visible").last
                    box.click()
                    page.keyboard.type(full_body_prompt, delay=5)
                    page.wait_for_timeout(300)
                    page.locator("button:has-text('arrow_forward')").first.click()
                    page.wait_for_timeout(20_000)
                    pic = page.get_by_role("img", name="Generated character image").first
                    pic.hover()
                    dl_btn = page.get_by_role("button", name="Download image", exact=True)
                    if dl_btn.is_visible(timeout=4000):
                        with page.expect_download(timeout=60_000) as dl_info:
                            dl_btn.click()
                        raw_fb = cdir / "full_body_raw.png"
                        dl_info.value.save_as(str(raw_fb))
                        full_body_saved = watermark.clean_image(raw_fb, cdir / "full_body.png")["output"]
            except Exception:
                pass

        # 3. Name & personality
        name_box = page.get_by_role("textbox", name="Character name")
        name_box.wait_for(state="visible", timeout=15_000)
        name_box.fill(char_name)
        name_box.press("Enter")
        if personality:
            pers_box = page.get_by_role("textbox", name="Character personality")
            if pers_box.is_visible():
                pers_box.fill(personality)

        # 4. Base Voice selection + 5. Customize performance + Save new voice == char_name
        voice_btn = page.locator("button:has-text('voice_selection'), button:has-text('Select a voice')").first
        if voice_btn.is_visible():
            voice_btn.click()
            page.wait_for_timeout(600)
            pane = page.locator(".cdk-overlay-pane").last
            if base_voice:
                opt = pane.locator(f"button:has-text('{base_voice}')").first
            else:
                opt = pane.locator("button[role='option']").first
            if opt.is_visible():
                opt.click()
                page.wait_for_timeout(400)

            cust_lbl = pane.get_by_text("Customize performance").first
            if cust_lbl.is_visible():
                cust_lbl.click()
                page.wait_for_timeout(500)
                tas = pane.locator("textarea:visible")
                if tas.count() >= 1:
                    tas.nth(0).fill(line)
                if tas.count() >= 2:
                    tas.nth(1).fill(f"{voice_tone}, {voice_pitch} pitch, {voice_pacing} pacing")
                prev_btn = pane.get_by_role("button", name="Preview").first
                if prev_btn.is_visible():
                    prev_btn.click()
                    page.wait_for_timeout(12_000)
                vname = pane.locator("input[placeholder='Enter voice name']")
                if vname.is_visible():
                    vname.fill(char_name)
                save_voice = pane.locator("button:has-text('Save new voice')").first
                if save_voice.is_visible():
                    for _ in range(30):
                        if save_voice.is_enabled():
                            break
                        page.wait_for_timeout(1000)
                    save_voice.click()
                    page.wait_for_timeout(1500)

            add_btn = page.get_by_role("button", name="Add to character", exact=True)
            if add_btn.is_visible():
                add_btn.click()
                page.wait_for_timeout(1000)

        done_btn = page.get_by_role("button", name=re.compile(r"^Done( editing)?$")).first
        if done_btn.is_visible():
            done_btn.click()
            page.wait_for_url(lambda u: "/character" not in u, timeout=15_000)
    finally:
        try:
            browser.close()
        except Exception:
            pass
        pw.stop()

    bible = {
        "name": char_name,
        "handle": "@" + re.sub(r"[^A-Za-z0-9]+", "", char_name.title()),
        "language": language,
        "personality": personality,
        "portrait_prompt": portrait_prompt,
        "full_body_prompt": full_body_prompt,
        "prompt_anchor": portrait_prompt,
        "portrait_image": str(portrait_saved or ""),
        "full_body_image": str(full_body_saved or ""),
        "flow_character_id": char_id,
        "flow_character_url": flow_url,
        "voice": {
            "saved_name": char_name,
            "base_voice": base_voice or "auto",
            "tone": voice_tone,
            "pitch": voice_pitch,
            "pacing": voice_pacing,
            "language": language,
            "sample_dialogue": line,
        },
        "locked": lock_after,
    }
    bpath = save_bible(client_slug, char_name, bible, unlock=unlock)
    return {"ok": True, "bible_path": str(bpath), "bible": bible}


def send_character_for_approval(client_slug: str, char_name: str) -> dict[str, Any]:
    """Send Character Info Card + available portrait/full-body images to dev Telegram bot."""
    bible = load_bible(client_slug, char_name)
    if not bible:
        raise FileNotFoundError(f"No character bible found for {client_slug}/{char_name}")
    card = build_character_card(bible)
    if not approve.configured():
        return {"ok": False, "sent": False, "reason": "telegram_not_configured", "card": card}

    chat = os.environ["TELEGRAM_CHAT_ID"]
    sent_media = []
    for key in ("portrait_image", "full_body_image"):
        img = bible.get(key)
        if img and Path(img).exists():
            body, ctype = approve.multipart(
                {"chat_id": chat, "caption": f"{char_name} ({key})"},
                "photo",
                str(img),
            )
            req = urllib.request.Request(
                f"https://api.telegram.org/bot{approve.bot_token()}/sendPhoto",
                body,
                {"content-type": ctype},
            )
            urllib.request.urlopen(req, timeout=60).read()
            sent_media.append(key)

    approve.notify(card)
    return {"ok": True, "sent": True, "sent_media": sent_media, "card": card}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Manage Google Flow Character Assets & Custom Voices.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List characters in active Flow project")
    p_list.add_argument("--cdp", default=DEFAULT_CDP_URL)

    p_card = sub.add_parser("card", help="Print Character Info Card from bible.json")
    p_card.add_argument("--client", required=True)
    p_card.add_argument("--name", required=True)

    p_send = sub.add_parser("approve", help="Send Character Info Card to dev Telegram bot")
    p_send.add_argument("--client", required=True)
    p_send.add_argument("--name", required=True)

    p_lock = sub.add_parser("lock", help="Lock or unlock a character bible")
    p_lock.add_argument("--client", required=True)
    p_lock.add_argument("--name", required=True)
    p_lock.add_argument("--unlock", action="store_true")

    p_create = sub.add_parser("create", help="Create a Flow character + custom voice")
    p_create.add_argument("--client", required=True)
    p_create.add_argument("--name", required=True)
    p_create.add_argument("--portrait-prompt", required=True)
    p_create.add_argument("--full-body-prompt", required=True)
    p_create.add_argument("--base-voice", default="")
    p_create.add_argument("--language", default="hi-en", choices=SUPPORTED_LANGUAGES)
    p_create.add_argument("--sample-dialogue", default=None)
    p_create.add_argument("--personality", default="")
    p_create.add_argument("--portrait-image", default=None)
    p_create.add_argument("--full-body-image", default=None)
    p_create.add_argument("--unlock", action="store_true")
    p_create.add_argument("--lock", action="store_true")
    p_create.add_argument("--cdp", default=DEFAULT_CDP_URL)

    args = ap.parse_args(argv)
    if args.cmd == "list":
        print(json.dumps({"characters": list_flow_characters(args.cdp)}, indent=2))
        return 0
    if args.cmd == "card":
        bible = load_bible(args.client, args.name)
        if not bible:
            raise SystemExit(f"No bible found for {args.client}/{args.name}")
        print(build_character_card(bible))
        return 0
    if args.cmd == "approve":
        res = send_character_for_approval(args.client, args.name)
        print(json.dumps({"ok": res["ok"], "sent": res["sent"], "sent_media": res.get("sent_media", [])}, indent=2))
        return 0
    if args.cmd == "lock":
        b = load_bible(args.client, args.name)
        if not b:
            raise SystemExit(f"No bible found for {args.client}/{args.name}")
        save_bible(args.client, args.name, {"locked": not args.unlock}, unlock=True)
        print(json.dumps({"ok": True, "locked": not args.unlock}))
        return 0
    if args.cmd == "create":
        res = create_flow_character(
            args.client,
            args.name,
            portrait_prompt=args.portrait_prompt,
            full_body_prompt=args.full_body_prompt,
            base_voice=args.base_voice,
            language=args.language,
            sample_dialogue=args.sample_dialogue,
            personality=args.personality,
            portrait_image=args.portrait_image,
            full_body_image=args.full_body_image,
            unlock=args.unlock,
            lock_after=args.lock,
            cdp_url=args.cdp,
        )
        print(json.dumps(res, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
