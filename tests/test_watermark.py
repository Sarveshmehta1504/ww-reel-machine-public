"""Unit tests for reelmachine.watermark (video + image caching and ffprobe checks)."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmachine import watermark


class TestWatermark(unittest.TestCase):
    def test_verify_video_streams_ok(self):
        pre = {"width": 720, "height": 1280, "fps": 24.0, "duration": 8.04, "has_audio": True}
        post = {"width": 720, "height": 1280, "fps": 24.0, "duration": 8.05, "has_audio": True}
        watermark.verify_video_streams(pre, post)

    def test_verify_video_streams_rejects_audio_loss(self):
        pre = {"width": 720, "height": 1280, "fps": 24.0, "duration": 8.0, "has_audio": True}
        post = {"width": 720, "height": 1280, "fps": 24.0, "duration": 8.0, "has_audio": False}
        with self.assertRaises(RuntimeError):
            watermark.verify_video_streams(pre, post)

    def test_verify_video_streams_rejects_duration_drift(self):
        pre = {"width": 720, "height": 1280, "fps": 24.0, "duration": 8.0, "has_audio": False}
        post = {"width": 720, "height": 1280, "fps": 24.0, "duration": 7.5, "has_audio": False}
        with self.assertRaises(RuntimeError):
            watermark.verify_video_streams(pre, post)

    def test_verify_video_streams_rejects_resolution_mismatch(self):
        pre = {"width": 720, "height": 1280, "fps": 24.0, "duration": 8.0, "has_audio": False}
        post = {"width": 1080, "height": 1920, "fps": 24.0, "duration": 8.0, "has_audio": False}
        with self.assertRaises(RuntimeError):
            watermark.verify_video_streams(pre, post)

    def test_clean_video_caches_and_reuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "clip.mp4"
            out1 = tmp_dir / "out1.mp4"
            out2 = tmp_dir / "out2.mp4"
            src.write_bytes(b"fake-mp4-content")
            fake_probe = {"width": 720, "height": 1280, "fps": 24.0, "duration": 8.0, "has_audio": True}

            def fake_run(cmd, timeout=300):
                out_arg = Path(cmd[cmd.index("-o") + 1])
                out_arg.write_bytes(b"cleaned-mp4-content")
                return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

            with (
                mock.patch.object(watermark, "CACHE_DIR", tmp_dir / "cache"),
                mock.patch.object(watermark, "WMR_BIN", tmp_dir / "wmr"),
                mock.patch.object(watermark, "probe", return_value=fake_probe),
                mock.patch.object(watermark, "_run_tool", side_effect=fake_run) as run_mock,
            ):
                watermark.WMR_BIN.write_text("#!/bin/sh\n")
                r1 = watermark.clean_video(src, out1, backend="wmr")
                self.assertFalse(r1["cached"])
                self.assertTrue(out1.exists())
                self.assertEqual(run_mock.call_count, 1)

                r2 = watermark.clean_video(src, out2, backend="wmr")
                self.assertTrue(r2["cached"])
                self.assertTrue(out2.exists())
                self.assertEqual(run_mock.call_count, 1)

    def test_clean_image_skip_no_watermark_passthrough(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "char.png"
            out = tmp_dir / "char_clean.png"
            src.write_bytes(b"fake-png-content")
            fake_probe = {"width": 720, "height": 1280, "fps": 25.0, "duration": 0.0, "has_audio": False}

            def fake_run(cmd, timeout=60):
                return subprocess.CompletedProcess(cmd, 1, stdout="[SKIP] No watermark detected", stderr="")

            with (
                mock.patch.object(watermark, "CACHE_DIR", tmp_dir / "cache"),
                mock.patch.object(watermark, "GWT_BIN", tmp_dir / "gwt"),
                mock.patch.object(watermark, "probe", return_value=fake_probe),
                mock.patch.object(watermark, "_run_tool", side_effect=fake_run),
            ):
                watermark.GWT_BIN.write_text("#!/bin/sh\n")
                r = watermark.clean_image(src, out, backend="gwt")
                self.assertTrue(r["ok"])
                self.assertTrue(r["skipped_no_watermark"])
                self.assertEqual(out.read_bytes(), b"fake-png-content")


if __name__ == "__main__":
    unittest.main()
