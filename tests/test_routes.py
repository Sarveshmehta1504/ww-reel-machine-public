"""Unit tests for Phase B route catalog (config/routes.json & reelmachine/routes.py)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmachine import routes


class TestRoutesCatalog(unittest.TestCase):
    def test_catalog_has_active_routes_with_flow_agent(self):
        items = routes.load_routes()
        ids = [r["id"] for r in items]
        names = [r["name"] for r in items]
        self.assertEqual(ids, ["R1", "R2", "R3", "R4", "R5", "R7", "R8", "R9", "R10", "R15", "R16", "R12", "R17"])
        self.assertEqual(names[0], "code_motion")
        self.assertEqual(names[ids.index("R9")], "screen_talk")

    def test_missing_file_marks_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = {
                "id": "R1",
                "name": "code_motion",
                "check": {
                    "type": "files_and_bins",
                    "required_files": ["does_not_exist.py"],
                    "required_bins": [],
                    "required_modules": [],
                },
            }
            out = routes.check_route(r, root=Path(tmp))
            self.assertEqual(out["status"], "unavailable")
            self.assertIn("missing file", out["reason"])

    def test_valid_files_and_bins_marks_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ok.py"
            p.write_text("x = 1\n", encoding="utf-8")
            r = {
                "id": "R1",
                "name": "code_motion",
                "check": {
                    "type": "files_and_bins",
                    "required_files": ["ok.py"],
                    "required_bins": ["python3"],
                    "required_modules": ["json"],
                },
            }
            out = routes.check_route(r, root=Path(tmp))
            self.assertEqual(out["status"], "available")

    def test_failing_cli_doctor_marks_unavailable(self):
        r = {
            "id": "R2",
            "name": "3d_montage",
            "check": {"type": "cli_doctor", "cmd": ["python3", "-c", "import sys; sys.exit(2)"]},
        }
        out = routes.check_route(r)
        self.assertEqual(out["status"], "unavailable")
        self.assertIn("exited 2", out["reason"])

    def test_unknown_check_type_marks_unavailable(self):
        r = {"id": "R6", "name": "removed_route", "check": {"type": "unknown_type"}}
        out = routes.check_route(r)
        self.assertEqual(out["status"], "unavailable")
        self.assertIn("unknown check type", out["reason"])

    def test_check_all_routes_aggregates(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "routes.json"
            (Path(tmp) / "ok.py").write_text("x=1", encoding="utf-8")
            cfg.write_text(json.dumps({
                "routes": [
                    {"id": "R1", "name": "code_motion", "check": {"type": "files_and_bins", "required_files": ["ok.py"]}},
                    {"id": "R2", "name": "3d_montage", "check": {"type": "files_and_bins", "required_files": ["missing.py"]}},
                ]
            }), encoding="utf-8")
            res = routes.check_all_routes(path=cfg, root=Path(tmp))
            self.assertEqual(res["available"], ["R1"])
            self.assertEqual(res["unavailable"], ["R2"])
            self.assertEqual(res["total"], 2)


if __name__ == "__main__":
    unittest.main()
