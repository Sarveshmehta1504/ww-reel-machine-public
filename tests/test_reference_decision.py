import unittest
from unittest.mock import patch
from reelmachine import decide, learning, routes


class TestReferences(unittest.TestCase):
    def setUp(self):
        self.catalog = routes.load_routes()
        self.ref = dict(duration_sec=74.388, medium="toy_3d", aspect="9:16")
        self.posts = [dict(status="published", post_id=f"{hook}{i}", age_hours=49,
                           duration_sec=68, format="dialogue_comedy", hook_formula=hook,
                           starts=100, held_3s=held, completions=ends, views=110, route_id=rid)
                      for hook, held, ends, rid in [("wow", 91, 8, "R3"), ("question", 79, 41, "R4")]
                      for i in range(3)]

    def choose(self, ref, **opts):
        return decide.decide("shop dialogue comedy", client="web-wizard", ref_dna=["midnight-fitting"],
                             reference=ref, routes_list=opts.get("catalog", self.catalog))

    def test_match(self):
        d = self.choose(self.ref)
        self.assertEqual(d["primary_route"]["route_id"], "R12")
        self.assertEqual(d["reference"]["target_frames_30fps"], 2232)
        self.assertEqual(d["voice_choice"]["primary_backend"], "elevenlabs")
        self.assertIsNone(d["voice_choice"]["edge_fallback"])
        self.assertIn("R17", d["excluded_routes"])
        for ref in [dict(self.ref, aspect="16:9"), dict(self.ref, medium="live_action"),
                    dict(self.ref, duration_sec=float("nan")), {}]:
            with self.assertRaises(ValueError):
                self.choose(ref)
        with self.assertRaises(ValueError):
            self.choose(self.ref, catalog=[r for r in self.catalog if r["id"] != "R12"])

    def test_scope(self):
        self.assertNotIn("R12", [r["route_id"] for r in self.choose(None)["evaluated_routes"]])
        with self.assertRaises(ValueError):
            decide.decide("comedy",client="other",reference=self.ref,ref_dna=["midnight-fitting"],routes_list=self.catalog)

    def test_learning(self):
        rows = learning.hook_signals(self.posts)
        self.assertEqual(rows["dialogue_comedy"]["60_to_89"][0]["hook"], "question")
        with patch.object(decide,"load_weights",return_value=decide.load_weights()),patch.object(
                decide,"read_json",return_value={"hook_signals":rows}):
            self.assertEqual(self.choose(self.ref)["hook_review"]["next_test"], "question")
            self.assertIsNone(self.choose(dict(self.ref,duration_sec=121))["hook_review"]["next_test"])

    def test_filters(self):
        for key,val in [("starts",0),("age_hours",47),("held_3s",102),("held_3s",True),
                        ("completions",81),("format","tutorial"),("duration_sec",119),
                        ("status","removed"),("post_id",None)]:
            rows=self.posts[:-1]*3+[dict(self.posts[-1], **{key:val})]
            self.assertEqual(learning.hook_signals(rows),{})
        rows=self.posts+[dict(self.posts[-1],status="archived")]
        self.assertFalse(learning.route_signals(rows))
        self.assertFalse(learning.hook_signals(rows))
