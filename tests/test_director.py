"""Acceptance tests for Director decide, cooldown/unavailable downgrade, schedule, and insta-p8."""
import tempfile
import unittest
from pathlib import Path

from reelmachine import decide, director, routes as rt_mod


class TestDirector(unittest.TestCase):
    def test_decide_three_formats_and_downgrade(self):
        all_routes = rt_mod.load_routes()
        for r in all_routes:
            r["status"] = "available"

        d_stat = decide.decide("Retail CRM ROI saves 2 hours", lang="hi", routes_list=all_routes)
        d_com = decide.decide("Claude dialogue comedy skit", lang="en", routes_list=all_routes)
        d_story = decide.decide("True story thriller bank vault mystery", lang="en", routes_list=all_routes)

        self.assertEqual(d_stat["primary_route"]["route_id"], "R1")
        self.assertEqual(d_com["primary_route"]["route_id"], "R4")
        self.assertIn(d_story["primary_route"]["route_id"], ("R1", "R2", "R4", "R5"))
        self.assertEqual(len(d_stat["runners_up"]), 2)
        self.assertTrue(any("verified sources" in rk for rk in d_story["risks"]))

        # Mark primary route unavailable -> must downgrade cleanly
        prim = d_story["primary_route"]["route_id"]
        down_routes = [dict(r, status=("unavailable" if r["id"] == prim else "available"), reason="unavailable") for r in all_routes]
        d_down = decide.decide("True story thriller bank vault mystery", lang="en", routes_list=down_routes)
        self.assertNotEqual(d_down["primary_route"]["route_id"], prim)

    def test_decide_writes_files(self):
        all_routes = [dict(r, status="available") for r in rt_mod.load_routes()]
        with tempfile.TemporaryDirectory() as tmp:
            decide.decide("CRM ROI stats", lang="gu", out_dir=Path(tmp), routes_list=all_routes)
            self.assertTrue((Path(tmp) / "decision.json").exists())
            self.assertTrue((Path(tmp) / "decision.md").exists())

    def test_insta_p8_sync_and_schedule(self):
        p8 = director.sync_insta_p8_rule("CRM", "Sent DM!", "Here is your CRM demo.", client_slug="web-wizard")
        self.assertTrue(Path(p8["rule_path"]).exists())
        sch = director.schedule_enqueue("web-wizard", "Test scheduled concept", "2026-12-14T10:00:00")
        self.assertTrue(sch["ok"])
        items = director.schedule_list(limit=5)
        self.assertTrue(any(i["id"] == sch["id"] for i in items))


if __name__ == "__main__":
    unittest.main()
