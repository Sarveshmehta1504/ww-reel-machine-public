import unittest

import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("research_dna", pathlib.Path(__file__).resolve().parent.parent / "research" / "dna.py")
dna = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dna)


class DnaTests(unittest.TestCase):
    def test_originality_check_blocks_high_overlap(self):
        card = {
            "structure": {
                "hook_text": "Are Mira aaj dukane koi aavyu j nathi",
                "transcript": "Are Mira aaj dukane koi aavyu j nathi Google ma tamari dukaan che",
            }
        }
        copied = dna.originality_check("Are Mira aaj dukane koi aavyu j nathi Google ma tamari dukaan che", card)
        self.assertTrue(copied["blocked"])
        self.assertFalse(copied["original"])

        fresh = dna.originality_check("In this town every slow reply loses a paying customer before noon", card)
        self.assertFalse(fresh["blocked"])
        self.assertTrue(fresh["original"])

    def test_originality_check_blocks_shot_structure_similarity(self):
        card = {
            "structure": {"hook_text": "alpha beta", "transcript": "gamma delta"},
            "shot_list": [
                {"framing": "close-up", "cut_type": "open"},
                {"framing": "medium", "cut_type": "hard_cut"},
                {"framing": "medium", "cut_type": "hard_cut"},
            ],
        }
        same_shots = [
            {"framing": "close-up", "cut_type": "open"},
            {"framing": "medium", "cut_type": "hard_cut"},
            {"framing": "medium", "cut_type": "hard_cut"},
        ]
        res = dna.originality_check("completely fresh script words here", card, candidate_shots=same_shots)
        self.assertTrue(res["blocked"])
        self.assertGreater(res["shot_similarity"], 0.75)

    def test_list_refs_includes_ref2_production_bar(self):
        res = dna.list_refs()
        self.assertTrue(res["ok"])
        ids = {c["id"] for c in res["refs"]}
        self.assertIn("ref_2", ids)

    def test_hook_type_classification(self):
        self.assertEqual(dna._classify_hook_type("Why did Nokia fail in 2012?"), "curiosity-gap")
        self.assertEqual(dna._classify_hook_type("3 mistakes killing your shop"), "stakes-warning")
        self.assertEqual(dna._classify_hook_type("95 million posts every day"), "number-proof")
        self.assertEqual(dna._classify_hook_type(""), "visual-hook")


if __name__ == "__main__":
    unittest.main()
