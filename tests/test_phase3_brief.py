import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reelmachine import approve, brief as brief_mod, generate
from reelmachine.config import load_client, load_settings


def _valid_brief():
    return {
        "version": 1,
        "client": "web-wizard",
        "concept": "WhatsApp AI bot saves 2 hours daily for local jewellery shops",
        "goal": "leads",
        "route_id": "R1",
        "language": "hi-en",
        "references_used": [{"id": "ref_2", "borrowed_pattern": "number-driven 2-4s cut cadence"}],
        "hook_options": [
            "Har roz 2 ghante WhatsApp replies mein waste ho rahe hain?",
            "Ek jewellery shop ne 400 inquiries automate kaise ki?",
        ],
        "selected_hook": "Har roz 2 ghante WhatsApp replies mein waste ho rahe hain?",
        "visual_direction": {"palette": ["#111111", "#D4AF37"], "cut_cadence_sec": "2-4", "style": "stat_explainer"},
        "beat_outline": [
            {"role": "hook", "duration_sec": 3, "visual_idea": "Shop owner buried in phone notifications", "vo_intent": "2 ghante daily waste"},
            {"role": "problem_stat", "duration_sec": 6, "visual_idea": "Missed lead counter ticks up", "vo_intent": "60% inquiries late reply"},
            {"role": "solution_ui", "duration_sec": 8, "visual_idea": "WhatsApp AI bot instant catalog reply", "vo_intent": "Instant reply in 3 seconds"},
            {"role": "proof_compare", "duration_sec": 7, "visual_idea": "Manual vs Automated speed bar", "vo_intent": "2 hours saved daily"},
            {"role": "cta", "duration_sec": 4, "visual_idea": "Comment AUTO card", "vo_intent": "Comment AUTO for demo"},
        ],
        "assets_used": ["assets/web wizard /logo.png"],
        "rubric_scores": {
            "hook_power": 8,
            "story_escalation": 8,
            "visual_specificity": 8,
            "originality_and_brand_fit": 9,
            "cta_and_conversion": 8,
        },
    }


def _valid_script():
    return {
        "title": "WhatsApp AI bot saves 2 hours daily",
        "hook_formula": "number-proof",
        "caption": "Local shop owners save 2 hours daily with WhatsApp automation. Comment AUTO.",
        "hashtags": ["#webwizard", "#whatsappautomation", "#aibot", "#businessindia", "#crm"],
        "first_comment": "Comment AUTO for a live demo.",
        "beats": [
            {"vis": "hook_question", "vo": "Har roz 2 ghante WhatsApp replies mein waste ho rahe hain?", "cap": "2 hrs daily waste?"},
            {"vis": "stat_counter", "vo": "Customer 10 minute wait kare toh competitor ke paas chala jata hai.", "cap": "10 min = lost lead", "value": "10 min", "label": "Lead Dropoff", "sub": "Slow reply cost"},
            {"vis": "chat", "vo": "WhatsApp AI bot 3 second mein price, photo aur availability bhej deta hai.", "cap": "3 sec instant reply", "lines": ["Price?", "Here is catalog + booking link"]},
            {"vis": "before_after", "vo": "Pehle manual typing, ab automated booking aur follow-up 24x7.", "cap": "Manual vs Auto", "left_tag": "Before", "right_tag": "After", "right_big": "2 hrs saved"},
            {"vis": "cta", "vo": "Apni shop ke liye live demo chahiye toh comment karo AUTO.", "cap": "Comment AUTO", "headline": "Comment AUTO"},
        ],
    }


class TestPhase3BriefAndDoctor(unittest.TestCase):
    def test_build_workorder_consumes_research_and_usable_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "wo"
            res = brief_mod.build_workorder(
                "web-wizard",
                "WhatsApp AI bot saves 2 hours daily",
                goal="leads",
                ref_ids=["ref_2"],
                out_dir=out,
            )
            self.assertTrue(res["ok"])
            self.assertIn("ref_2", res["references_used"])
            wo_text = (out / "WORKORDER_BRIEF.md").read_text(encoding="utf-8")
            self.assertIn("Research Benchmarks", wo_text)
            self.assertIn("ref_2", wo_text)
            self.assertTrue((out / "brief_template.json").exists())

    def test_score_brief_valid_and_rejects_quarantined_or_em_dash(self):
        b = _valid_brief()
        ok_res = brief_mod.score_brief(b)
        self.assertTrue(ok_res["ok"], ok_res)
        self.assertGreaterEqual(ok_res["overall_score"], 8.0)

        bad_em = json.loads(json.dumps(b))
        bad_em["selected_hook"] = "Wait \u2014 what?"
        self.assertFalse(brief_mod.score_brief(bad_em)["ok"])

        bad_ref = json.loads(json.dumps(b))
        bad_ref["references_used"] = []
        self.assertFalse(brief_mod.score_brief(bad_ref)["ok"])

    def test_table_read_doctor_passes_valid_and_blocks_greeting_and_em_dash(self):
        cfg = load_client("web-wizard")
        st = load_settings()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "tr"
            rep = brief_mod.table_read_doctor(
                _valid_script(),
                cfg,
                "WhatsApp AI bot saves 2 hours daily",
                brief=_valid_brief(),
                settings=st,
                out_dir=out,
            )
            self.assertTrue(rep["pass"], rep)
            self.assertTrue((out / "table_read_report.json").exists())
            self.assertTrue((out / "table_read_report.md").exists())

            bad = _valid_script()
            bad["beats"][0]["vo"] = "Hey guys \u2014 welcome back to our channel!"
            rep_bad = brief_mod.table_read_doctor(bad, cfg, "WhatsApp AI bot saves 2 hours daily", settings=st)
            self.assertFalse(rep_bad["pass"])
            self.assertTrue(any("em dash" in e for e in rep_bad["blocking_issues"]))
            self.assertTrue(any("generic greeting" in e for e in rep_bad["blocking_issues"]))

    def test_generate_build_prompt_includes_creative_brief(self):
        cfg = load_client("web-wizard")
        st = load_settings()
        sys_p, _ = generate.build_prompt(
            cfg,
            {},
            {},
            {"topic": "WhatsApp AI bot"},
            st,
            creative_brief=_valid_brief(),
        )
        self.assertIn("CREATIVE DIRECTOR BRIEF", sys_p)
        self.assertIn("ref_2", sys_p)

    def test_dev_telegram_brief_approval_and_callback(self):
        sent = []
        with patch.dict(os.environ, {"REEL_ENV": "dev", "TELEGRAM_DEV_BOT_TOKEN": "devtok", "TELEGRAM_CHAT_ID": "12345"}), \
             patch("reelmachine.approve._api", side_effect=lambda m, p=None: sent.append((m, p)) or {"ok": True}):
            ok = approve.send_brief_for_approval(_valid_brief(), {"pass": True, "score": 9.2, "word_count": 64}, "web-wizard|2026-12-15|0", "Web Wizard", script=_valid_script())
            self.assertTrue(ok)
            self.assertEqual(sent[0][0], "sendMessage")
            self.assertIn("[CREATIVE BRIEF]", sent[0][1]["text"])

            approved, redos = [], []
            store = {}
            r1 = approve.handle_update(
                {"callback_query": {"id": "c1", "message": {"chat": {"id": "12345"}}, "data": "approve_brief|web-wizard|2026-12-15|0"}},
                lambda k: approved.append(k),
                lambda k, fb: redos.append((k, fb)),
                lambda k: None,
                store=store,
            )
            self.assertEqual(r1, "approved_brief web-wizard|2026-12-15|0")
            self.assertEqual(approved, ["web-wizard|2026-12-15|0"])


if __name__ == "__main__":
    unittest.main()
