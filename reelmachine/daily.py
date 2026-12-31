"""One reel, end to end, per client/slot. Every stage is idempotent + resumable (runs/<client>/<date>/slot<N>/state.json)."""
import datetime, json, os, pathlib, shutil
from .util import ROOT, read_json, write_json, log, today, probe
from .config import load_client, load_settings
from . import planner, research, tts, renderers, quality, approve, generate, timing
from .scriptcheck import validate_script
from .state import Run
from .story_history import require_fresh

ORDER = ["preflight", "plan", "script", "voice", "render_gate", "approval"]


def preflight(cfg, settings):
    warns = []
    ra = research.age_days_of(research.rdir(cfg["slug"]) / "shortlist.json")
    if ra is None or ra > settings["research_stale_days"]:
        warns.append("viral research is stale/missing - run the weekly agent research task (research/%s/TASK.md); using the existing playbook" % cfg["slug"])
    ba = research.age_days_of(research.brief_path(cfg) if research.brief_path(cfg).exists() else None)
    if ba is None or ba > settings["brief_stale_days"]:
        warns.append("brand brief is stale/missing - run: python reel.py brief --client %s" % cfg["slug"])
    return warns


def run_one(slug, slot=0, tts_backend=None, script_path=None, topic=None, feedback=None, redo=False, change_topic=False,
            send=True, llm=None, date=None, _depth=0, renderer=None, allow_template=False):
    cfg, settings = load_client(slug), load_settings()
    if renderer:
        cfg["renderer"] = renderer
    date = date or today()
    run = Run(slug, date, slot); key = f"{slug}|{date}|{slot}"
    if redo:
        prev_manifest = read_json(run.dir / "manifest.json", {}) or {}
        renderer_changed = bool(renderer and prev_manifest.get("renderer") and prev_manifest.get("renderer") != renderer)
        run.invalidate_from("script" if (feedback or change_topic or renderer_changed) else "voice", ORDER)
        if change_topic: run.state["stages"].pop("plan", None)
    history = planner.load_history(slug)

    warns = run.stage("preflight", lambda: preflight(cfg, settings))
    for w in warns: log(slug, "warning", msg=w)

    def plan():
        if topic: return {"topic": topic, "pillar": None}
        prev = (run.state["stages"].get("plan", {}) or {}).get("result", {}) or {}
        pillar = planner.pick_pillar(cfg["pillars"], history, datetime.date.fromisoformat(date))
        return planner.pick_topic(cfg["topics"], history, datetime.date.fromisoformat(date), cfg["no_repeat_days"], exclude=[prev.get("topic")] if change_topic and prev.get("topic") else (), pillar=pillar)
    tp = run.stage("plan", plan)

    reg = renderers.REGISTRY[cfg["renderer"]]
    allowed = reg["allowed_vis"] + [reg["end_vis"]]
    prior = [e for e in history if not (e["date"] == date and e.get("slot") == slot)]
    last_first = next((e.get("layout_first") for e in reversed(prior) if e.get("layout_first")), None)
    last_layout = next((e.get("layout") for e in reversed(prior) if e.get("layout")), None)

    def script_stage():
        if script_path:
            s = json.loads(pathlib.Path(script_path).read_text(encoding="utf-8")); notes = ["script supplied from file"]
        else:
            brief = read_json(research.brief_path(cfg), {}) or {}
            s, notes = generate.generate_script(cfg, tp, settings, llm=llm, brief=brief, playbook=research.load_playbook(slug),
                                                history_tail=[{"topic": e["topic"], "hook": e.get("hook_formula")} for e in prior[-6:]],
                                                feedback=feedback, last_first_vis=last_first, last_layout=last_layout,
                                                allow_template=allow_template)
        errs, warn = validate_script(s, allowed, {**settings, "max_words": cfg["max_words"]}, last_first)
        errs += renderers.validate_schema(cfg["renderer"], s)
        if errs: raise RuntimeError("script rejected: " + "; ".join(errs))
        require_fresh(slug, s, run.dir)
        if not planner.differs_from_last(s, prior): warn.append("same visual sequence as the previous reel")
        write_json(run.dir / "script.json", s)
        return {"notes": notes, "warnings": warn}
    sres = run.stage("script", script_stage, outputs=["script.json"])
    script = read_json(run.dir / "script.json")

    backend = tts_backend or cfg.get("tts", {}).get("backend") or "elevenlabs"
    def voice_stage():
        s = read_json(run.dir / "script.json")
        vo, total, placeholder = tts.build_voice(s, run.dir, backend, cfg)
        write_json(run.dir / "timed_script.json", s)
        items = [w for b in s["beats"] for w in timing.word_times(b.get("vo", ""), b["start"], b["dur"])]
        write_json(run.dir / "captions.json", items); (run.dir / "captions.srt").write_text(timing.to_srt(items), encoding="utf-8")
        return {"total_sec": round(total, 2), "backend": backend, "placeholder": placeholder}
    vres = run.stage("voice", voice_stage, outputs=["vo.wav", "timed_script.json"])
    timed = read_json(run.dir / "timed_script.json")

    def render_gate():
        from . import naming
        rev = (_depth if _depth >= 1 else (1 if redo else None))
        out_name = naming.build_reel_filename(client=slug, topic=tp.get("topic"), revision=rev) if False else naming.build_reel_filename(client=slug, revision=rev)
        final = run.dir / out_name; attempts = []
        for n in range(1, settings["max_render_attempts"] + 1):
            out = run.dir / f"reel_try{n}.mp4"
            renderers.render(cfg, timed, run.dir / "vo.wav", out, run.dir)
            music = sorted((ROOT / "music").glob("*.mp3")) + sorted((ROOT / "music").glob("*.wav"))
            if music and not reg["bgm"]:
                mixed = run.dir / f"reel_try{n}_music.mp4"; renderers.mix_music(out, music[0], mixed); out = mixed
            rep = quality.run_gate(out, settings, cfg, timed, vres["placeholder"])
            if not rep["pass"] and set(rep["failed"]) <= {"loudness"}:
                fixed = quality.fix_loudness(str(out), str(run.dir / f"reel_try{n}_loud.mp4"))
                rep = quality.run_gate(fixed, settings, cfg, timed, vres["placeholder"]); rep["autofix"] = "loudnorm"; out = pathlib.Path(fixed)
            attempts.append({"attempt": n, "failed": rep["failed"]})
            if rep["pass"]: break
            log(slug, "gate_failed", attempt=n, why=quality.explain(rep))
            if n >= 2 and attempts[-1]["failed"] == attempts[-2]["failed"]:
                log(slug, "gate_deterministic", note="identical failure twice; re-rendering the same script cannot fix it"); break
            if set(rep["failed"]) & {"frozen_frames", "silence_gaps", "duration", "blank_frames", "hook_visible_2s", "end_card", "text_hygiene", "resolution", "fps"}:
                break  # content-level failure: a re-render of the same script is identical. Needs a script fix (handled below).
        shutil.copy(out, final); rep["attempts"] = attempts
        write_json(run.dir / "check.json", rep)
        return {"pass": rep["pass"], "approved_ready": rep["approved_ready"], "why": quality.explain(rep)}
    gres = run.stage("render_gate", render_gate, outputs=["check.json"])

    if not gres["pass"] and not script_path and _depth < settings["max_render_attempts"] - 1 and not vres["placeholder"]:
        fb = ((feedback + "\n") if feedback else "") + f"The previous version FAILED the automatic quality check: {gres['why']}. Rewrite so it passes (e.g. vary scenes so nothing stays static, keep each beat's voiceover continuous, keep total length within limits)."
        log(slug, "auto_fix_script", depth=_depth + 1, why=gres["why"])
        return run_one(slug, slot, tts_backend, None, tp["topic"], fb, True, False, send, llm, date, _depth + 1, renderer=renderer)

    planner.record(slug, {"date": date, "slot": slot, "topic": tp["topic"], "pillar": tp.get("pillar"), "hook_formula": script.get("hook_formula"),
                          "layout": list(planner.layout_fingerprint(script)), "layout_first": planner.first_vis(script),
                          "status": "pending" if gres["pass"] else "failed_gate"})

    def approval():
        from . import scriptcheck, naming
        rep = read_json(run.dir / "check.json")
        vid_path = naming.resolve_run_video(run.dir) or (run.dir / "final.mp4")
        run_id = f"{slug}|{date}|{slot}|{_depth + 1}"
        renderer_to_route = {"ww_v3": ("R1", "code_motion"), "toon": ("R2", "toon_2d")}
        rid, rname = renderer_to_route.get(cfg["renderer"], (script.get("route_id") or "R1", script.get("route_name") or cfg["renderer"]))
        manifest = {
            "run_id": run_id,
            "client": slug,
            "date": date,
            "slot": slot,
            "attempt": _depth + 1,
            "topic": tp["topic"],
            "renderer": cfg["renderer"],
            "route_id": rid,
            "route_name": rname,
            "voice_backend": vres.get("backend"),
            "assets": {"video": str(vid_path), "script": str(run.dir / "script.json")},
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        write_json(run.dir / "manifest.json", manifest)
        ti = scriptcheck.check_topic_integrity(tp, script)
        if not ti["ok"]:
            return {"sent": False, "why": "topic integrity failed: " + ti["reason"]}
        if vres["placeholder"]: return {"sent": False, "why": "placeholder voice (dry run) - never sent for approval"}
        if not gres["pass"]:
            approve.notify(f"{cfg.get('name', slug)}: today's reel failed the quality gate after {settings['max_render_attempts']} attempts. Reason: {gres['why']}")
            return {"sent": False, "why": "gate failed: " + gres["why"]}
        if not send or not approve.configured(): return {"sent": False, "why": "Telegram not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID) or --no-send"}
        return {"sent": approve.send_for_approval(vid_path, script, rep, run_id, cfg.get("name", slug), force_send=bool(redo or change_topic or renderer))}
    ares = run.stage("approval", approval)
    from . import naming as _naming
    _final_vid = _naming.resolve_run_video(run.dir) or (run.dir / "final.mp4")
    summary = {"client": slug, "date": date, "slot": slot, "topic": tp["topic"], "video": str(_final_vid), "gate": gres, "approval": ares, "warnings": warns + sres.get("warnings", [])}
    write_json(run.dir / "summary.json", summary)
    return summary
