"""Phase G unit test: verify docs/SYSTEM_MAP.md is in sync with routes.json, reel.py, and skills/."""
import unittest
from reelmachine import docs_sync
from reelmachine.util import ROOT


class TestDocsSync(unittest.TestCase):
    def test_system_map_in_sync(self):
        map_path = ROOT / "docs" / "SYSTEM_MAP.md"
        self.assertTrue(map_path.exists(), "docs/SYSTEM_MAP.md missing; run python3 reel.py docs-sync")
        current = map_path.read_text(encoding="utf-8")
        expected = docs_sync.build_system_map()
        self.assertEqual(current, expected, "docs/SYSTEM_MAP.md is out of sync; run python3 reel.py docs-sync")
        self.assertTrue((ROOT / "docs" / "DECISIONS.md").exists())


if __name__ == "__main__":
    unittest.main()
