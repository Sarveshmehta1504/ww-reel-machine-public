"""End-to-end and unit tests for yt_system (YouTube Long-Form & YouTube Shorts)."""
import json
import pathlib
import subprocess

from yt_system import longform, planner, shorts, tools
from reelmachine.util import probe


SAMPLE_SRT = """1
00:00:00,000 --> 00:00:04,500
You are losing 30% of your restaurant orders because nobody replies after 9 PM.

2
00:00:04,600 --> 00:00:11,000
Last month we audited 14 local businesses and 11 had zero automated follow-up.

3
00:00:11,200 --> 00:00:19,500
When a customer messages on WhatsApp and waits 2 hours, they book with your competitor instead.

4
00:00:19,700 --> 00:00:25,000
Here is the 3-step auto-reply flow that fixed it in 48 hours without hiring staff.

5
00:00:26,500 --> 00:00:34,000
Step one connects your website lead form directly to your WhatsApp Business inbox.

6
00:00:34,200 --> 00:00:42,000
Step two sends an instant menu or catalog card so the buyer never waits for a human.

7
00:00:42,200 --> 00:00:50,000
Step three logs every inquiry into your CRM automatically so zero leads slip away.
"""


def test_tools_wrappers(tmp_path):
    h = tools.score_hook("You lost 12 leads this week because your site took 8 seconds to load")
    assert "verdict" in h and isinstance(h["verdict"], (int, float))

    ranked = tools.score_hooks([
        "Hello guys welcome back to my channel",
        "I replaced 4 tools with 1 script and saved 6 hours every week",
    ])
    assert len(ranked) == 2

    pkg = tools.lint_package("3 CRM Mistakes Costing You 10 Leads Daily", "FIX LEADS")
    assert pkg["score"] > 0

    srt = tmp_path / "sample.srt"
    srt.write_text(SAMPLE_SRT, encoding="utf-8")
    edl = tools.analyze_deadair(str(srt))
    assert isinstance(edl, dict)
    chap = tools.generate_chapters(str(srt), target=3)
    assert isinstance(chap, dict)


def test_youtube_weekly_plan():
    plan = planner.build_youtube_week("web-wizard", days=7)
    formats = [p["format"] for p in plan]
    assert formats.count("longform_anchor") == 1
    assert formats.count("longform_cheap") == 1
    assert formats.count("short") == 3
    topics = [p["topic"] for p in plan]
    assert len(topics) == len(set(topics))


def test_longform_bundle(tmp_path):
    srt = tmp_path / "sample.srt"
    srt.write_text(SAMPLE_SRT, encoding="utf-8")
    b = longform.prepare_longform_bundle(
        client_slug="web-wizard",
        topic="WhatsApp Auto Follow-up",
        title="How 14 Businesses Fixed Late Night Lead Loss",
        thumb_text="AUTO REPLY",
        hooks=[
            "Welcome back guys today we talk about WhatsApp",
            "11 out of 14 businesses lose leads after 9 PM for this one reason",
        ],
        srt_path=str(srt),
        out_dir=tmp_path / "bundle",
    )
    assert (tmp_path / "bundle" / "bundle.json").exists()
    assert len(b["top_hooks"]) == 2
    assert b["gate_question"] == "ship it, or change it?"


def test_shorts_candidates_and_clip(tmp_path):
    srt = tmp_path / "sample.srt"
    srt.write_text(SAMPLE_SRT, encoding="utf-8")
    cands = shorts.find_short_candidates(str(srt), min_sec=20.0, max_sec=50.0, top=3)
    assert len(cands) >= 1
    assert 20.0 <= cands[0]["duration_sec"] <= 50.0

    # Create a synthetic 26s 1280x720 video with moving bars + speech-like tone audio
    src_mp4 = tmp_path / "long.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=26",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=26",
            "-af", "volume=-18dB",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            str(src_mp4),
        ],
        check=True,
    )

    res = shorts.clip_short_from_video(
        video_path=str(src_mp4),
        srt_path=str(srt),
        start=0.0,
        end=25.0,
        framing="blur",
        new_hook="11 out of 14 local shops lose leads after 9 PM for this one reason",
        onscreen_hook="STOP LOSING LEADS",
        title="Why Shops Lose 30% of Leads After 9 PM #Shorts",
        thumb_text="FIX THIS",
        client_slug="web-wizard",
        out_dir=tmp_path / "short_clip",
    )
    info = probe(res["video"])
    assert (info["width"], info["height"]) == (1080, 1920)
    assert 24.0 <= info["duration"] <= 26.0
    assert res["gate"]["pass"] is True
    assert (tmp_path / "short_clip" / "metadata.json").exists()


def test_shorts_create_dry_run():
    res = shorts.create_short(
        client_slug="web-wizard",
        tts_backend="silent",
        script_path="samples/ww_v3_example.json",
        title="One Connected System for Local Shops #Shorts",
        thumb_text="1 SYSTEM",
        onscreen_hook="4 TOOLS -> 1 SYSTEM",
        send=False,
        date="2026-12-10",
    )
    info = probe(res["video"])
    assert (info["width"], info["height"]) == (1080, 1920)
    assert info["duration"] <= 58.0
    assert res["gate"]["pass"] is True
    assert "#Shorts" in res["description"]


import unittest


class TestYTSystem(unittest.TestCase):
    def test_all(self):
        import tempfile
        d = pathlib.Path(tempfile.mkdtemp())
        test_tools_wrappers(d)
        test_youtube_weekly_plan()
        test_longform_bundle(d)
        test_shorts_candidates_and_clip(d)
        test_shorts_create_dry_run()
