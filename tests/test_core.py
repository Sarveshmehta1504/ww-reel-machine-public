import datetime, json, os, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from reelmachine import scoring, planner, scriptcheck, timing, quality, learning, approve, generate, config
from reelmachine.util import write_wav, read_wav

TODAY = datetime.date(2026, 11, 26)
SET = config.load_settings()


def good_script():
    beats = [{"vo": "Aapki shop mein roz parchi se order lena band karein, ye ek bada nuksaan hai.", "lines": [[["Parchi?", "hi"], ["Band karo", "big"]]], "vis": "hook_split"},
             {"vo": "Har order seedha kitchen screen par aata hai, galti ka chance bahut kam.", "lines": [[["Kitchen screen", "md"]]], "vis": "pillar_crm"},
             {"vo": "Bill, stock aur customer ka record ek hi jagah par rehta hai.", "lines": [[["Ek jagah", "hi"]]], "vis": "checklist"},
             {"vo": "Owner ko din ke end mein poora hisaab mobile par mil jata hai.", "lines": [[["Hisaab mobile par", "md"]]], "vis": "proof"},
             {"vo": "Demo dekhna ho to DM karein CRM, hum bata denge ki kya aapke liye sahi hai.", "lines": [[["DM", "sm"], ["CRM", "hi"]]], "vis": "cta"}]
    return {"title": "t", "caption": "Parchi system se thak gaye? DM CRM #crm #restaurant #ahmedabad #business #software", "beats": beats}


class Scoring(unittest.TestCase):
    def test_outlier_uses_median_and_floor(self):
        r = {"url": "u", "views": 50000, "post_date": "2026-11-26", "account_median_views": 5000}
        self.assertAlmostEqual(scoring.outlier_score(r, TODAY), 10.0)
        tiny = {"url": "t", "views": 4000, "post_date": "2026-11-26", "account_median_views": 40}
        self.assertAlmostEqual(scoring.outlier_score(tiny, TODAY), 4.0)  # floor 1000, not 100x

    def test_recent_beats_old_same_numbers(self):
        new = {"url": "a", "views": 10000, "post_date": "2026-11-25", "account_median_views": 2000}
        old = {"url": "b", "views": 10000, "post_date": "2026-10-01", "account_median_views": 2000}
        top, _ = scoring.rank_reels([old, new], 10, TODAY)
        self.assertEqual(top[0]["url"], "a")

    def test_rank_rejects_bad_rows_and_dedupes(self):
        rows = [{"url": "a", "views": 5, "post_date": "2026-11-20"}, {"url": "a", "views": 9, "post_date": "2026-11-20"}, {"views": 1}, {"url": "z", "views": "x", "post_date": "bad"}]
        top, bad = scoring.rank_reels(rows, 10, TODAY)
        self.assertEqual(len(top), 1); self.assertEqual(len(bad), 2)

    def test_median_from_recent_views(self):
        self.assertEqual(scoring.account_median({"account_recent_views": [1, 5, 9]}), 5.0)


class Planner(unittest.TestCase):
    topics = [{"topic": f"t{i}", "pillar": "education" if i % 2 else "offer"} for i in range(6)]

    def test_no_repeat_within_14_days(self):
        hist = [{"date": "2026-11-20", "topic": "t0"}, {"date": "2026-11-21", "topic": "t1"}]
        self.assertEqual(planner.pick_topic(self.topics, hist, TODAY)["topic"], "t2")

    def test_repeat_allowed_after_window(self):
        hist = [{"date": "2026-10-01", "topic": "t0"}]
        self.assertEqual(planner.pick_topic(self.topics, hist, TODAY)["topic"], "t0")

    def test_exhausted_topics_raise_clear_error(self):
        hist = [{"date": "2026-11-25", "topic": t["topic"]} for t in self.topics]
        with self.assertRaises(LookupError): planner.pick_topic(self.topics, hist, TODAY)

    def test_trending_first_and_change_topic_exclusion(self):
        self.assertEqual(planner.pick_topic(self.topics, [], TODAY, trending=["hot"])["topic"], "hot")
        self.assertEqual(planner.pick_topic(self.topics, [], TODAY, exclude=["t0"])["topic"], "t1")

    def test_pillar_balancing(self):
        hist = [{"date": "2026-11-2%d" % i, "pillar": "education"} for i in range(5)]
        self.assertEqual(planner.pick_pillar({"education": 0.5, "offer": 0.5}, hist, TODAY), "offer")

    def test_layout_never_same_twice_in_a_row(self):
        s = good_script(); fp = list(planner.layout_fingerprint(s))
        self.assertFalse(planner.differs_from_last(s, [{"layout": fp}]))
        s2 = good_script(); s2["beats"][1]["vis"] = "pillar_web"
        self.assertTrue(planner.differs_from_last(s2, [{"layout": fp}]))

    def test_calendar_multi_reel_per_day(self):
        cfg = {"topics": self.topics, "pillars": {"education": 0.5, "offer": 0.5}, "reels_per_day": 2, "no_repeat_days": 14}
        plan = planner.build_calendar(cfg, [], TODAY, 2)
        self.assertEqual(len(plan), 4); self.assertEqual(len({p["topic"] for p in plan}), 4)


class ScriptCheck(unittest.TestCase):
    allowed = ["hook_split", "pillar_crm", "checklist", "proof", "cta", "end"]

    def test_good_script_passes(self):
        errs, _ = scriptcheck.validate_script(good_script(), self.allowed, SET)
        self.assertEqual(errs, [])

    def test_unverifiable_claims_rejected(self):
        s = good_script(); s["beats"][3]["vo"] = "Hum guarantee dete hain ki aapki sales double your sales ho jayegi, 100% result pakka."
        errs, _ = scriptcheck.validate_script(s, self.allowed, SET)
        self.assertTrue(any("forbidden" in e for e in errs))

    def test_too_many_words_rejected(self):
        s = good_script(); s["beats"][1]["vo"] = " ".join(["shabd"] * 120)
        errs, _ = scriptcheck.validate_script(s, self.allowed, SET)
        self.assertTrue(any("max 110" in e for e in errs))

    def test_unsupported_vis_and_missing_cta(self):
        s = good_script(); s["beats"][2]["vis"] = "nope"; s["beats"][-1]["vis"] = "proof"
        errs, _ = scriptcheck.validate_script(s, self.allowed, SET)
        self.assertTrue(any("not supported" in e for e in errs)); self.assertTrue(any("CTA" in e for e in errs))

    def test_hygiene_flags_doubled_word_and_brackets(self):
        iss = scriptcheck.text_hygiene(["Free free demo", "ok (hmm", "fine"])
        self.assertEqual(len(iss), 2)

    def test_devanagari_words_counted(self):
        self.assertEqual(scriptcheck.words("एक बिज़नेस और चार टीमें"), ["एक", "बिज़नेस", "और", "चार", "टीमें"])


class Timing(unittest.TestCase):
    def test_timeline_contiguous_and_min_length(self):
        tl = timing.build_timeline([0.5, 3.0, 2.0], [False, False, True])
        self.assertEqual(tl[0][0], 0); self.assertAlmostEqual(tl[1][0], tl[0][0] + tl[0][1], 3)
        self.assertGreaterEqual(tl[0][1], 1.4); self.assertGreaterEqual(tl[2][1], 4.2)

    def test_word_times_cover_beat_in_order(self):
        w = timing.word_times("ek do teen chaar", 10.0, 4.0)
        self.assertEqual(len(w), 4); self.assertGreaterEqual(w[0][1], 10.0); self.assertLessEqual(w[-1][2], 14.0)
        self.assertEqual(timing.check_caption_sync(w, None), [])
        self.assertTrue(all(w[i][2] <= w[i + 1][1] + 1e-6 for i in range(3)))

    def test_longer_words_get_more_time(self):
        w = timing.word_times("a abcdefghij", 0, 3.0)
        self.assertGreater(w[1][2] - w[1][1], w[0][2] - w[0][1])

    def test_sync_checker_detects_disorder(self):
        self.assertTrue(timing.check_caption_sync([("a", 2, 3), ("b", 1, 1.5)], None))

    def test_srt_format(self):
        self.assertIn("00:00:01,500", timing.to_srt([("x", 1.5, 2.0)]))


class Quality(unittest.TestCase):
    def test_parse_volumedetect(self):
        self.assertEqual(quality.parse_volumedetect("mean_volume: -21.3 dB\nmax_volume: -1.0 dB"), (-21.3, -1.0))

    def test_silence_parse_and_end_card_exemption(self):
        err = "silence_start: 5.0\nsilence_end: 6.2 | silence_duration: 1.2\nsilence_start: 40.0"
        s = quality.parse_silences(err, 44.0)
        self.assertEqual(s, [(5.0, 6.2), (40.0, 44.0)])
        gaps = quality.silence_gaps(s, 44.0, 0.7, 4.7)   # real end beat is 4.2s (+ pad) -> 4.7 window
        self.assertEqual(gaps, [(5.0, 6.2)])   # end-card silence ignored, mid-reel gap flagged
        self.assertEqual(quality.silence_gaps([(38.0, 44.0)], 44.0, 0.7, 4.7), [(38.0, 44.0)])  # long silence BEFORE the end card is still flagged

    def test_short_silence_ok(self):
        self.assertEqual(quality.silence_gaps([(3.0, 3.5)], 30, 0.7, 4.7), [])


class Learning(unittest.TestCase):
    def test_needs_two_posts_per_value(self):
        posts = [{"hook_formula": "A", "views": 1000, "saves": 10}, {"hook_formula": "A", "views": 3000, "saves": 30}, {"hook_formula": "B", "views": 99999}]
        out = learning.summarize_performance(posts)["hook_formula"]
        self.assertEqual([x["value"] for x in out], ["A"])

    def test_dm_weight_dominates(self):
        self.assertGreater(learning.engagement_score({"dms": 5}), learning.engagement_score({"views": 500}))

    def test_playbook_merge_weights_by_outlier(self):
        pb = learning.merge_teardowns([{"hook_formula": "X", "outlier_score": 1, "duration_sec": 30}, {"hook_formula": "Y", "outlier_score": 8, "duration_sec": 40}])
        self.assertEqual(pb["top_hook_formulas"][0], "Y"); self.assertEqual(pb["best_duration_sec"], 35.0)


class Approval(unittest.TestCase):
    def setUp(self):
        os.environ["TELEGRAM_CHAT_ID"] = "111"
        self.log = []

    def _h(self, u, store):
        return approve.handle_update(u, lambda k: self.log.append(("approve", k)), lambda k, f: self.log.append(("redo", k, f)), lambda k: self.log.append(("topic", k)), store)

    def test_approve_button(self):
        self._h({"callback_query": {"id": "1", "data": "approve|web-wizard|2026-11-26|0", "message": {"chat": {"id": 111}}}}, {})
        self.assertEqual(self.log, [("approve", "web-wizard|2026-11-26|0")])

    def test_foreign_chat_ignored(self):
        r = self._h({"callback_query": {"id": "1", "data": "approve|x|y|0", "message": {"chat": {"id": 999}}}}, {})
        self.assertEqual(self.log, []); self.assertIn("foreign", r)

    def test_redo_flow_collects_feedback_text(self):
        store = {}
        self._h({"callback_query": {"id": "1", "data": "redo|c|d|0", "message": {"chat": {"id": 111}}}}, store)
        self._h({"message": {"chat": {"id": 111}, "text": "hook aur strong karo"}}, store)
        self.assertEqual(self.log, [("redo", "c|d|0", "hook aur strong karo")])

    def test_text_from_stranger_never_triggers_redo(self):
        store = {"awaiting_feedback": "c|d|0"}
        self._h({"message": {"chat": {"id": 222}, "text": "do it"}}, store)
        self.assertEqual(self.log, [])

    def test_multipart_has_file_and_fields(self):
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f: f.write(b"VID"); p = f.name
        body, ct = approve.multipart({"chat_id": "1"}, "video", p)
        self.assertIn(b'name="chat_id"', body); self.assertIn(b"VID", body); self.assertIn("boundary=", ct)

    def test_keyboard_has_all_approval_actions(self):
        kb = approve.keyboard("a|b|0")["inline_keyboard"]
        self.assertCountEqual(
            [b["callback_data"] for row in kb for b in row],
            [f"{action}|a|b|0" for action in ("approve", "approve_trial", "redo", "topic")],
        )
        self.assertTrue(all(len(b["callback_data"]) < 64 for r in kb for b in r))


class Generate(unittest.TestCase):
    cfg = {"slug": "web-wizard", "name": "Web Wizard", "renderer": "ww_v2", "language": "hi-en", "min_duration_sec": 25, "max_duration_sec": 45, "max_words": 110}

    def test_loop_feeds_errors_back_then_accepts(self):
        bad = good_script(); bad["beats"][1]["vo"] = "Hum guarantee dete hain 100% result sabko."
        replies = [json.dumps(bad), json.dumps(good_script()), json.dumps({"pass": True, "issues": []})]
        seen = []
        def llm(system, user):
            seen.append(user); return replies.pop(0)
        s, notes = generate.generate_script(self.cfg, {"topic": "x"}, SET, llm=llm)
        self.assertIn("REJECTED", seen[1]); self.assertIn("forbidden", seen[1]); self.assertTrue(notes[-1].endswith("accepted"))

    def test_editor_rejection_triggers_rewrite(self):
        replies = [json.dumps(good_script()), json.dumps({"pass": False, "issues": ["generic hook"]}), json.dumps(good_script()), json.dumps({"pass": True})]
        seen = []
        def llm(system, user): seen.append(user); return replies.pop(0)
        generate.generate_script(self.cfg, {"topic": "x"}, SET, llm=llm)
        self.assertIn("generic hook", seen[2])

    def test_gives_up_with_reasons(self):
        with self.assertRaises(RuntimeError) as c:
            generate.generate_script(self.cfg, {"topic": "x"}, SET, llm=lambda s, u: "not json", max_tries=2)
        self.assertIn("valid JSON", str(c.exception))

    def test_prompt_contains_hard_rules_and_feedback(self):
        sysm, usr = generate.build_prompt(self.cfg, {}, {}, {"topic": "T", "pillar": "offer"}, SET, feedback="make hook sharper")
        self.assertIn("max 110", sysm); self.assertIn("hook_split", sysm); self.assertIn("make hook sharper", usr)

    def test_parse_json_with_chatter(self):
        self.assertEqual(generate.parse_json('Sure! {"a": 1} done'), {"a": 1})


class Wav(unittest.TestCase):
    def test_roundtrip(self):
        p = pathlib.Path(tempfile.mkdtemp()) / "a.wav"; a = np.sin(np.linspace(0, 100, 4410)).astype(np.float32) * 0.5
        write_wav(p, a, 44100); b, sr = read_wav(p); self.assertEqual(sr, 44100); self.assertLess(float(np.abs(a - b).max()), 1e-3)


if __name__ == "__main__":
    unittest.main()


class V3Schema(unittest.TestCase):
    def setUp(self):
        from reelmachine import renderers
        self.R = renderers
        self.ex = json.load(open(pathlib.Path(__file__).resolve().parent.parent / "samples" / "ww_v3_example.json"))

    def test_shipped_example_is_valid(self):
        reg = self.R.REGISTRY["ww_v3"]
        errs, _ = scriptcheck.validate_script(self.ex, reg["allowed_vis"] + ["end"], SET)
        self.assertEqual(errs, []); self.assertEqual(self.R.validate_schema("ww_v3", self.ex), [])

    def test_missing_cap_and_bad_data_are_caught(self):
        s = json.loads(json.dumps(self.ex)); del s["beats"][0]["cap"]; s["beats"][1]["data"]["messages"][0]["from"] = "alien"
        e = self.R.validate_schema("ww_v3", s)
        self.assertTrue(any("cap" in x for x in e)); self.assertTrue(any("chat" in x for x in e))

    def test_stat_counter_requires_a_number(self):
        s = {"beats": [{"vis": "stat_counter", "cap": "x", "h1": "a", "data": {"value": "lots", "label": "l"}}]}
        self.assertTrue(self.R.validate_schema("ww_v3", s))

    def test_overlong_headline_rejected(self):
        s = json.loads(json.dumps(self.ex)); s["beats"][0]["h1"] = "x" * 40
        self.assertTrue(any("h1" in x for x in self.R.validate_schema("ww_v3", s)))

    def test_generator_rejects_same_layout_as_yesterday(self):
        cfg = {"slug": "web-wizard", "name": "WW", "renderer": "ww_v3", "language": "hi-en", "min_duration_sec": 25, "max_duration_sec": 45, "max_words": 110}
        fp = list(planner.layout_fingerprint(self.ex)); seen = []
        other = json.loads(json.dumps(self.ex)); other["beats"][1], other["beats"][2] = other["beats"][2], other["beats"][1]
        replies = [json.dumps(self.ex), json.dumps(other), json.dumps({"pass": True})]
        def llm(s, u): seen.append(u); return replies.pop(0)
        out, _ = generate.generate_script(cfg, {"topic": "t"}, SET, llm=llm, last_layout=fp)
        self.assertIn("same visual sequence", seen[1]); self.assertEqual(out["beats"][1]["vis"], "phone")
