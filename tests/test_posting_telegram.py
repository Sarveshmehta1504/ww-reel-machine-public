import datetime as dt
import json
import pathlib
import tempfile
import unittest
from unittest import mock

from reelmachine import approve, posting


class TestPostingAndTelegram(unittest.TestCase):
    def test_resolve_run_dir_named_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "runs" / "dosti_ep01_v3").mkdir(parents=True)
            with mock.patch.object(approve, "ROOT", root):
                res = approve._resolve_run_dir("dosti-series", "dosti_ep01_v3", 0)
                self.assertEqual(res, root / "runs" / "dosti_ep01_v3")

    def test_check_due_metrics_respects_24h_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            rdir = root / "runs" / "dosti_ep01_v3"
            rdir.mkdir(parents=True)
            (root / "data").mkdir(parents=True)
            now = dt.datetime.now(dt.timezone.utc)
            records = [
                {
                    "run_key": "dosti-series|dosti_ep01_v3|0",
                    "media_id": "17890001",
                    "posted_at": (now - dt.timedelta(hours=25)).isoformat(),
                    "metrics_due_at": (now - dt.timedelta(hours=1)).isoformat(),
                    "metrics_24h_fetched": False,
                    "run_dir": str(rdir),
                },
                {
                    "run_key": "dosti-series|future_run|0",
                    "media_id": "17890002",
                    "posted_at": now.isoformat(),
                    "metrics_due_at": (now + dt.timedelta(hours=23)).isoformat(),
                    "metrics_24h_fetched": False,
                    "run_dir": str(rdir),
                },
            ]
            (root / "data" / "posted_reels.json").write_text(json.dumps(records))
            fake_insights = {"media_id": "17890001", "like_count": 42, "comments_count": 7, "insights": {"views": 1200, "reach": 950}}
            with mock.patch.object(posting, "ROOT", root), mock.patch.object(posting, "fetch_insights", return_value=fake_insights):
                due = posting.check_due_metrics(force=False)
                self.assertEqual(len(due), 1)
                self.assertEqual(due[0]["media_id"], "17890001")
                self.assertTrue((rdir / "metrics_24h.json").exists())
                saved = json.loads((root / "data" / "posted_reels.json").read_text())
                self.assertTrue(saved[0]["metrics_24h_fetched"])
                self.assertFalse(saved[1]["metrics_24h_fetched"])


if __name__ == "__main__":
    unittest.main()
