"""Unit tests for Phase C: route-aware planner & DNA-grounded script generator."""
import datetime
import json
import unittest

from reelmachine import generate, planner
from reelmachine.config import load_client, load_settings


class TestPhaseC(unittest.TestCase):
    def test_pick_route_skips_unavailable_and_rotates(self):
        routes = [
            {"id": "R1", "name": "code_motion", "status": "available"},
            {"id": "R2", "name": "3d_montage", "status": "unavailable"},
            {"id": "R3", "name": "3d_cartoon_boris", "status": "available"},
        ]
        r1 = planner.pick_route({"topic": "3d promo", "pillar": "showcase"}, [], available_routes=routes)
        self.assertNotEqual(r1["route_id"], "R2")

        r_next = planner.pick_route(
            {"topic": "CRM checklist", "pillar": "saas"},
            [{"route_id": "R1"}],
            available_routes=routes,
        )
        self.assertIn(r_next["route_id"], ("R1", "R3"))

    def test_build_calendar_attaches_routes(self):
        cfg = {
            "reels_per_day": 1,
            "no_repeat_days": 14,
            "pillars": {"saas": 0.5, "story": 0.5},
            "topics": [
                {"topic": "CRM dashboard ROI", "pillar": "saas"},
                {"topic": "Cartoon founder skit", "pillar": "story"},
            ],
        }
        plan = planner.build_calendar(cfg, [], datetime.date(2026, 12, 13), 2)
        self.assertEqual(len(plan), 2)
        self.assertTrue(all(e.get("route_id") and e.get("route_name") for e in plan))

    def test_dna_guidance_and_prompt_injection(self):
        cfg = load_client("web-wizard")
        settings = load_settings()
        dna_ctx = generate.load_dna_guidance()
        self.assertIn("target_wpm", dna_ctx)
        sys_p, _ = generate.build_prompt(
            cfg, {}, {}, {"topic": "CRM automation", "pillar": "saas"}, settings,
            route={"route_id": "R1", "route_name": "code_motion"},
            dna_guidance=dna_ctx,
        )
        self.assertIn("PRODUCTION ROUTE: R1 (code_motion)", sys_p)
        self.assertIn("CREATOR DNA BENCHMARKS", sys_p)

    def test_generate_script_rejects_em_dash_and_copied_script(self):
        cfg = load_client("web-wizard")
        settings = load_settings()
        base = generate.example_script(cfg)
        bad_em = json.loads(json.dumps(base))
        bad_em["caption"] = "Bad em dash \u2014 here"
        good = json.loads(json.dumps(base))
        good["caption"] = "Clean hyphen - here"

        replies = [json.dumps(bad_em), json.dumps(good), json.dumps({"pass": True, "issues": []})]
        calls = {"n": 0}

        def fake_llm(sys_p, usr_p):
            out = replies[calls["n"]]
            calls["n"] += 1
            return out

        script, notes = generate.generate_script(
            cfg,
            {"topic": "CRM automation", "pillar": "saas"},
            settings,
            llm=fake_llm,
            route={"route_id": "R1", "route_name": "code_motion"},
            originality_fn=lambda s: {"ok": True, "max_overlap": 0.05},
        )
        self.assertEqual(script["route_id"], "R1")
        self.assertIn("rejected by validator", notes[0])

        # Now verify originality_fn rejection blocks a copied script
        with self.assertRaises(RuntimeError) as ctx:
            generate.generate_script(
                cfg,
                {"topic": "CRM automation", "pillar": "saas"},
                settings,
                llm=lambda s, u: json.dumps(good),
                max_tries=1,
                originality_fn=lambda s: {"ok": False, "max_overlap": 0.62, "closest_shortcode": "ig_TEST"},
            )
        self.assertIn("too similar to reference reel ig_TEST", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
