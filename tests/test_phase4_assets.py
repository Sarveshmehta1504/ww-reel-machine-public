"""Phase 4 unit tests: Bespoke Asset Factory, cast lock, workorder --check, and 3D route quarantine."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from reelmachine import assets, routes


def _write_test_img(path: Path, size: tuple[int, int], seed: int, transparent: bool = False) -> None:
    rng = np.random.default_rng(seed)
    w, h = size
    # Draw distinct non-blank geometric pattern per seed so dHash is unique
    arr = np.zeros((h, w, 4 if transparent else 3), dtype=np.uint8)
    arr[:, :, :3] = rng.integers(20, 235, size=(h, w, 3), dtype=np.uint8)
    # Add large distinct block gradient so 8x8 dHash differs sharply across seeds
    x_cut = int(w * (0.2 + 0.15 * (seed % 5)))
    y_cut = int(h * (0.2 + 0.15 * ((seed * 3) % 5)))
    arr[:y_cut, :x_cut, :3] = (seed * 53) % 255
    if transparent:
        arr[:, :, 3] = 255
        arr[: max(1, h // 4), : max(1, w // 4), 3] = 0
        Image.fromarray(arr, mode="RGBA").save(path, format="PNG")
    else:
        Image.fromarray(arr, mode="RGB").save(path, format="PNG")


class TestPhase4Assets(unittest.TestCase):
    def test_krishna_legacy_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                assets.build_asset_workorder(Path(tmp), client="krishna-jewellers")

    def test_cast_bible_lock_and_unlock(self):
        with tempfile.TemporaryDirectory() as tmp:
            orig_root = assets.ROOT
            assets.ROOT = Path(tmp)
            try:
                p = assets.init_cast_bible("web-wizard", "Rohan", {"age": "30"})
                self.assertTrue(p.exists())
                lock = assets.lock_cast("web-wizard", "Rohan")
                self.assertTrue(lock["locked"])
                with self.assertRaises(RuntimeError):
                    assets.init_cast_bible("web-wizard", "Rohan", {"age": "31"})
                ok, _ = assets.verify_cast_lock("web-wizard", "Rohan")
                self.assertTrue(ok)
                assets.unlock_cast("web-wizard", "Rohan")
                p2 = assets.init_cast_bible("web-wizard", "Rohan", {"age": "31"})
                self.assertEqual(json.loads(p2.read_text())["age"], "31")
            finally:
                assets.ROOT = orig_root

    def test_workorder_check_passes_and_blocks_opaque_or_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            rdir = Path(tmp) / "run1"
            brief = {
                "concept": "Smart bakery billing automation",
                "references_used": ["ref_2"],
                "chosen": {
                    "setting": "bright Indian bakery counter",
                    "characters": ["Baker", "Customer"],
                    "key_props": ["digital POS tablet", "paper receipt roll", "croissant tray"],
                },
            }
            wo = assets.build_asset_workorder(rdir, client="web-wizard", brief=brief, route_id="R4")
            self.assertGreaterEqual(wo["variety_check"]["new_props_count"], 3)

            for i, it in enumerate(wo["items"], 1):
                fp = Path(it["output_path"])
                fp.parent.mkdir(parents=True, exist_ok=True)
                if it["kind"] == "sculta_3d":
                    fp.write_bytes(b"glTF" + b"\x00" * 64)
                else:
                    _write_test_img(fp, tuple(it["size"]), seed=i * 7 + 3, transparent=bool(it["transparent"]))

            res = assets.check_asset_workorder(rdir, check_uniqueness=True)
            self.assertTrue(res["ok"], f"Expected pass, got {res}")

            # Make prop_1 opaque -> check must fail
            prop1 = Path(next(x["output_path"] for x in wo["items"] if x["id"] == "prop_1"))
            _write_test_img(prop1, (512, 512), seed=99, transparent=False)
            res_bad = assets.check_asset_workorder(rdir, check_uniqueness=False)
            self.assertFalse(res_bad["ok"])
            self.assertTrue(any(f["id"] == "prop_1" for f in res_bad["failed"]))

    def test_routes_quarantine_and_no_krishna_in_r2(self):
        items = {r["id"]: r for r in routes.load_routes()}
        self.assertNotIn("krishna_2d_animated_reel/export_mp4.py", items["R2"]["check"]["required_files"])
        for rid in ("R3", "R4", "R5"):
            self.assertEqual(items[rid].get("asset_quality_bar"), "quarantined_until_sheet_approved")


if __name__ == "__main__":
    unittest.main()
