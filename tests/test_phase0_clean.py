"""Phase 0 tests: Flow removal, template lockout, and asset quarantine."""
import unittest
from pathlib import Path

from reelmachine import asset_index, generate, routes
from reelmachine.config import load_client, load_settings


class TestPhase0Clean(unittest.TestCase):
    def test_template_lockout_default(self):
        cfg = load_client("web-wizard")
        settings = load_settings()
        with self.assertRaises(RuntimeError) as ctx:
            generate.generate_script(cfg, {"topic": "New concept"}, settings)
        self.assertIn("needs creative brief", str(ctx.exception))

    def test_asset_index_quarantine_enforcement(self):
        self.assertTrue(asset_index.INDEX_PATH.exists())
        usable = asset_index.select_usable_assets()
        self.assertTrue(len(usable) > 0)
        for item in usable:
            self.assertFalse(item["quarantined"])
            self.assertGreater(item["quality_score"], 2)

    def test_flow_agent_route_wired(self):
        ids = [r["id"] for r in routes.load_routes()]
        self.assertIn("R7", ids)


if __name__ == "__main__":
    unittest.main()
