#!/usr/bin/env python3
"""Web Wizard Reel Machine v3 - one CLI for every client.  python reel.py --help"""
from pathlib import Path
import argparse, json, os, shutil, sys, importlib
from reelmachine.util import ROOT, load_env, log, read_json, write_json, redact
from reelmachine.config import load_client, list_clients, load_settings

load_env()


def doctor(a):
    """Environment self-check. FAIL = blocks a core step, WARN = needed for an optional/keyed feature."""
    import platform
    rows = []  # (level, message)  level in OK / WARN / FAIL
    for b in ("ffmpeg", "ffprobe"):
        rows.append(("OK" if shutil.which(b) else "FAIL", f"{b} installed"))
    for m, level, hint in (("numpy", "FAIL", "pip install numpy"), ("PIL", "FAIL", "pip install pillow"),
                           ("faster_whisper", "WARN", "pip install faster-whisper (reel teardown transcripts)"),
                           ("edge_tts", "WARN", "pip install edge-tts (free test voice)"),
                           ("soundfile", "WARN", "pip install soundfile (only legacy machine.py / client_reel.py)")):
        try: importlib.import_module(m); rows.append(("OK", f"python module {m}"))
        except Exception: rows.append((level, f"python module {m} missing -> {hint}"))
    for k, need in (("ELEVEN_API_KEY", "ElevenLabs voice"), ("TELEGRAM_BOT_TOKEN", "approval buttons"), ("TELEGRAM_CHAT_ID", "approval buttons")):
        rows.append(("OK" if os.environ.get(k) else "WARN", f"{k} {'set' if os.environ.get(k) else 'NOT set'} (needed for {need})"))
    rows.append(("OK" if shutil.which("pango-view") else "WARN", "pango-view " + ("found" if shutil.which("pango-view") else "missing: Gujarati-client renderer may fail to draw text")))
    inter = os.path.expanduser("~/Library/Fonts/Inter-Bold.otf") if platform.system() == "Darwin" else "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
    rows.append(("OK" if os.path.exists(inter) else "FAIL", f"Inter font for web-wizard renderer: {inter}"))
    from eleven_web import account_slots, saved_accounts
    saved = saved_accounts()
    for slot in account_slots():
        status = "session saved" if slot in saved else f"no session saved -> python3 eleven_web.py login --account {slot}"
        rows.append(("OK" if slot in saved else "WARN", f"ElevenLabs web account {slot}: {status}"))
    try: importlib.import_module("playwright"); rows.append(("OK", "python module playwright"))
    except Exception: rows.append(("WARN", "python module playwright missing -> pip install playwright (only for elevenlabs_web)"))
    sess = ROOT / ".ig_session.json"
    if sess.exists():
        mode = oct(sess.stat().st_mode & 0o777)
        rows.append(("OK" if mode in ("0o600", "0o400") else "WARN", f".ig_session.json is an Instagram login credential (permissions {mode}); run chmod 600 on it; never zip or share it"))
    for c in list_clients():
        try:
            cfg = load_client(c)
            rows.append(("OK" if cfg["topics"] else "FAIL", f"client {c}: renderer={cfg['renderer']}, {len(cfg['topics'])} topics" + ("" if cfg["topics"] else f" -> add topics in clients/{c}/growth.json")))
        except Exception as e:
            rows.append(("FAIL", f"client {c}: {e}"))
    for lvl, msg in rows: print(f"{lvl:<5} {msg}")
    return 1 if any(l == "FAIL" for l, _ in rows) else 0


def cmd_daily(a):
    from reelmachine.daily import run_one
    clients = list_clients() if a.all else [a.client]
    if not a.all and not a.client: sys.exit("give --client <slug> or --all")
    fails = 0
    for c in clients:
        cfg = load_client(c)
        slots = [a.slot] if a.slot is not None else range(int(cfg.get("reels_per_day", 1)))
        if a.all and not cfg.get("daily_enabled", True): continue
        for s in slots:
            try:
                r = run_one(c, s, tts_backend=a.tts, script_path=a.script, topic=a.topic, feedback=a.feedback, redo=a.redo, change_topic=a.change_topic, send=not a.no_send, renderer=a.renderer, date=a.date, allow_template=a.allow_template)
                print(json.dumps({k: r[k] for k in ("client", "topic", "video", "gate", "approval")}, ensure_ascii=False, indent=1))
                fails += 0 if r["gate"]["pass"] else 1
            except Exception as e:
                fails += 1; log(c, "daily_failed", slot=s, error=str(e)); print(f"[{c}] FAILED: {redact(e)}")
                if not a.no_send:
                    try:
                        from reelmachine import approve
                        if approve.configured():
                            approve.notify(f"[{c} slot{s}] Failed: {redact(e)}")
                    except Exception:
                        pass
    return 1 if fails else 0


def cmd_plan(a):
    import datetime
    from reelmachine import planner
    cfg = load_client(a.client)
    for e in planner.build_calendar(cfg, planner.load_history(a.client), datetime.date.today(), a.days):
        rt = f"[{e['route_id']} {e['route_name']}]" if e.get("route_id") else ""
        print(e["date"], f"slot{e['slot']}", f"[{e['pillar']}]", rt, e["topic"])


def cmd_brief(a):
    from reelmachine import research
    cfg = load_client(a.client)
    if getattr(a, "score_brief", None):
        from reelmachine import brief as brief_mod
        data = read_json(a.score_brief)
        res = brief_mod.score_brief(data)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("ok") else 1
    if getattr(a, "concept", None):
        import pathlib
        from reelmachine import brief as brief_mod
        res = brief_mod.build_workorder(
            a.client,
            a.concept,
            goal=getattr(a, "goal", "leads"),
            route_id=getattr(a, "route", None),
            ref_ids=getattr(a, "refs", None),
            out_dir=pathlib.Path(a.out) if getattr(a, "out", None) else None,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    out = research.refresh_brief(cfg, llm=None)
    print("brief refreshed:", research.brief_path(cfg), "(keys: %s)" % ", ".join(out.keys()))


def cmd_table_read(a):
    import pathlib
    from reelmachine import approve, brief as brief_mod
    from reelmachine.util import today
    cfg = load_client(a.client)
    script = read_json(a.script)
    if not script:
        sys.exit(f"Could not read script JSON: {a.script}")
    brief_data = read_json(a.brief) if getattr(a, "brief", None) else None
    out_dir = pathlib.Path(a.out) if getattr(a, "out", None) else pathlib.Path(a.script).resolve().parent
    topic_str = a.topic or (brief_data or {}).get("concept") or script.get("title") or "reel"
    rep = brief_mod.table_read_doctor(script, cfg, topic_str, brief=brief_data, out_dir=out_dir)
    if getattr(a, "send", False) and approve.configured():
        key = f"{a.client}|{today()}|0"
        rep["telegram_sent"] = approve.send_brief_for_approval(
            brief_data or {"concept": topic_str, "route_id": script.get("route_id", "R1"), "goal": "leads", "references_used": []},
            rep,
            key,
            cfg.get("name", a.client),
            script=script,
        )
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 0 if rep.get("pass") else 1


def cmd_research_task(a):
    from reelmachine import research
    print("wrote", research.write_agent_task(a.client, load_client(a.client)))


def cmd_ingest(a):
    from reelmachine import research
    top, bad = research.ingest(a.client, a.file)
    for r in top: print(f"{r['outlier_score']:>7}  {r['views']:>9} views  {r['url']}")
    for r, w in bad: print("rejected:", r.get("url"), "-", w)


def cmd_teardown(a):
    from reelmachine import research
    pb = research.build_playbook(a.client)
    print("playbook built from teardowns:" if pb else "no teardown JSON files in research/%s/teardowns/ yet (the agent writes them; see skills/.../SKILL.md)" % a.client)
    if pb: print(json.dumps(pb, ensure_ascii=False, indent=1))


def cmd_learn_perf(a):
    from reelmachine import learning
    posts = json.load(open(a.file, encoding="utf-8"))
    summary = learning.summarize_performance(posts)
    summary["route_signals"] = learning.route_signals(posts)
    summary["hook_signals"] = learning.hook_signals(posts)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    write_json(ROOT / "data" / a.client / "performance_summary.json", summary)


def cmd_voices(a):
    from reelmachine import tts
    import voices as v_mod
    cat = v_mod.load_voice_catalog()
    print("=== Configured Voice Catalog (config/voices.json) ===")
    for k, v in (cat.get("defaults") or {}).items():
        print(f"lang={k:<6} web={v.get('web_voice'):<38} edge={v.get('edge_voice'):<24} model={v.get('model_id')}")
    for rid, ov in (cat.get("route_overrides") or {}).items():
        print(f"route={rid:<5} web={ov.get('web_voice', '-'):<38} wpm={ov.get('target_wpm', '-')} ({ov.get('persona', '')})")
    try:
        d = tts.list_voices()
        for v in d["voices"].get("voices", []): print(v["voice_id"], "|", v["name"], "|", (v.get("labels") or {}).get("language", ""))
        for m in d["models"]: print("model:", m["model_id"], "|", ", ".join(l["name"] for l in m.get("languages", [])[:6]))
    except Exception as e:
        print(f"[live API voices skipped: {redact(str(e))}]")


def cmd_status(a):
    import pathlib
    for c in list_clients():
        base = ROOT / "runs" / c
        last = sorted(base.glob("*/slot*/summary.json")) if base.exists() else []
        s = read_json(last[-1]) if last else None
        print(f"{c:22} " + (f"{s['date']} slot{s['slot']} gate={'PASS' if s['gate']['pass'] else 'FAIL'} approval={s['approval']}" if s else "no runs yet"))


def cmd_route_render(a):
    import datetime, pathlib, subprocess
    from reelmachine import approve, quality, routes as rt_mod
    from reelmachine.util import today
    d = a.date or today()
    cfg = load_client(a.client)
    settings = load_settings()
    rt = next((r for r in rt_mod.load_routes() if r["id"] == a.route), None)
    if not rt:
        sys.exit(f"Unknown route: {a.route}")
    slug = f"{a.client}_{d}_s{a.slot}".replace("-", "_")
    if a.route == "R4":
        cmd = [sys.executable, str(ROOT / "boris.py"), "viral-reel", "--slug", slug]
        search_roots = [ROOT / "runs" / "boris-3d" / slug]
    elif a.route == "R3":
        cmd = [sys.executable, str(ROOT / "town.py"), "web-wizard"]
        search_roots = [ROOT / "runs" / "in-this-town", ROOT / "runs" / "town"]
    elif a.route == "R5":
        cmd = [sys.executable, str(ROOT / "astra.py"), "web-wizard"]
        search_roots = [ROOT / "runs" / "astra"]
    else:
        sys.exit(f"route-render supports R3, R4, R5 (got {a.route})")

    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    if proc.returncode != 0:
        msg = (proc.stderr or proc.stdout or f"exit {proc.returncode}")[-400:]
        if a.send and approve.configured():
            approve.notify(f"{a.route} failed for {a.client} {d} slot{a.slot}: {msg}")
        sys.exit(msg)

    mp4s = []
    for sr in search_roots:
        if sr.exists():
            mp4s.extend(sr.rglob("*.mp4"))
    mp4s = [p for p in mp4s if p.stat().st_size > 10000]
    if not mp4s:
        sys.exit(f"No output .mp4 produced by {a.route}")
    src_mp4 = max(mp4s, key=lambda p: p.stat().st_mtime)

    from reelmachine import naming
    run_dir = ROOT / "runs" / a.client / d / f"slot{a.slot}"
    run_dir.mkdir(parents=True, exist_ok=True)
    final_mp4 = run_dir / naming.build_reel_filename(client=a.client)
    shutil.copy2(src_mp4, final_mp4)
    sc = read_json(run_dir / "script.json", {}) or {"title": f"{cfg.get('name', a.client)} ({rt['name']})", "hook_formula": a.route, "caption": f"{cfg.get('name', a.client)} - {rt['label']}", "hashtags": ["#webwizard", "#3d", "#reelsindia"], "first_comment": "Comment DEMO for details."}
    rep = quality.run_gate(final_mp4, settings, cfg, placeholder_voice=False)
    write_json(run_dir / "check.json", rep)
    run_id = f"{a.client}|{d}|{a.slot}|{a.route}"
    write_json(run_dir / "manifest.json", {
        "run_id": run_id, "client": a.client, "date": d, "slot": a.slot,
        "topic": sc.get("title", rt["name"]), "renderer": rt.get("adapter", a.route),
        "route_id": a.route, "route_name": rt["name"],
        "assets": {"video": str(final_mp4), "script": str(run_dir / "script.json")},
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    sent = False
    if a.send and approve.configured():
        sent = approve.send_for_approval(final_mp4, {**sc, "route_id": a.route, "route_name": rt["name"]}, rep, run_id, cfg.get("name", a.client), force_send=True)
    print(json.dumps({"ok": True, "route": a.route, "video": str(final_mp4), "gate_pass": rep["pass"], "sent": sent}, indent=2))
    return 0


def main():
    p = argparse.ArgumentParser(prog="reel.py"); sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("doctor").set_defaults(fn=doctor)
    d = sp.add_parser("daily", help="research-if-stale -> script -> voice -> render -> gate -> Telegram approval"); d.set_defaults(fn=cmd_daily)
    d.add_argument("--client"); d.add_argument("--all", action="store_true"); d.add_argument("--slot", type=int); d.add_argument("--tts", choices=["elevenlabs", "elevenlabs_web", "edge", "silent"])
    d.add_argument("--script"); d.add_argument("--topic"); d.add_argument("--feedback"); d.add_argument("--redo", action="store_true"); d.add_argument("--change-topic", action="store_true"); d.add_argument("--no-send", action="store_true"); d.add_argument("--renderer"); d.add_argument("--date"); d.add_argument("--allow-template", action="store_true", help="Unit-test/debug only: allow template script fallback")
    rr = sp.add_parser("route-render", help="Render R3/R4/R5 3D route and optionally send to Telegram"); rr.set_defaults(fn=cmd_route_render)
    rr.add_argument("--client", required=True); rr.add_argument("--slot", type=int, default=0); rr.add_argument("--date"); rr.add_argument("--route", required=True, choices=["R3", "R4", "R5"]); rr.add_argument("--send", action="store_true")
    for n, fn, extra in (("plan", cmd_plan, ["--days"]), ("research-task", cmd_research_task, []), ("research-ingest", cmd_ingest, ["--file"]),
                         ("teardown", cmd_teardown, []), ("learn-perf", cmd_learn_perf, ["--file"])):
        s = sp.add_parser(n); s.set_defaults(fn=fn); s.add_argument("--client", required=True)
        if "--days" in extra: s.add_argument("--days", type=int, default=14)
        if "--file" in extra: s.add_argument("--file", required=(n == "learn-perf"))
    br = sp.add_parser("brief", help="Refresh client brief or build Phase 3 WORKORDER_BRIEF.md (--concept)")
    br.set_defaults(fn=cmd_brief); br.add_argument("--client", required=True)
    br.add_argument("--concept"); br.add_argument("--goal", default="leads", choices=["leads", "views", "authority"])
    br.add_argument("--route"); br.add_argument("--refs", nargs="*"); br.add_argument("--out"); br.add_argument("--score-brief")
    tr = sp.add_parser("table-read", help="Phase 3 Table-Read Script Doctor on script.json")
    tr.set_defaults(fn=cmd_table_read); tr.add_argument("--client", required=True); tr.add_argument("--script", required=True)
    tr.add_argument("--brief"); tr.add_argument("--topic"); tr.add_argument("--out"); tr.add_argument("--send", action="store_true")
    ast = sp.add_parser("assets", help="Phase 4 Bespoke Asset Factory workorder, cast lock, and --check")
    ast.add_argument("run_dir", nargs="?", help="Run directory containing brief.json / WORKORDER_ASSETS.json")
    ast.add_argument("--client", default="web-wizard")
    ast.add_argument("--route", default="R2")
    ast.add_argument("--check", action="store_true")
    ast.add_argument("--cast-init")
    ast.add_argument("--cast-lock")
    ast.add_argument("--unlock")
    ast.add_argument("--send-cast")
    def _cmd_assets(a):
        from pathlib import Path
        from reelmachine import approve, assets as ast_mod
        if a.unlock:
            print(json.dumps(ast_mod.unlock_cast(a.client, a.unlock), indent=2))
            return 0
        if a.cast_init:
            p = ast_mod.init_cast_bible(a.client, a.cast_init, {})
            print(json.dumps({"ok": True, "bible": str(p)}, indent=2))
            return 0
        if a.cast_lock:
            print(json.dumps(ast_mod.lock_cast(a.client, a.cast_lock), indent=2))
            return 0
        if a.send_cast:
            cdir = ast_mod.cast_dir(a.client, a.send_cast)
            sent = approve.send_cast_for_approval(a.client, a.send_cast, cdir / "cast_sheet.png", read_json(cdir / "bible.json", {}))
            print(json.dumps({"ok": True, "sent": sent}, indent=2))
            return 0
        if not a.run_dir:
            sys.exit("give run_dir or --cast-init / --cast-lock / --unlock / --send-cast")
        rdir = Path(a.run_dir)
        if a.check:
            res = ast_mod.check_asset_workorder(rdir)
            print(json.dumps(res, indent=2))
            return 0 if res.get("ok") else 1
        wo = ast_mod.build_asset_workorder(rdir, client=a.client, route_id=a.route)
        print(json.dumps({"ok": True, "workorder": str(rdir / "WORKORDER_ASSETS.json"), "items": len(wo["items"])}, indent=2))
        return 0
    ast.set_defaults(fn=_cmd_assets)
    nv = sp.add_parser("novelty", help="Phase 7 Novelty & Reference gate against last 20 reels")
    nv.add_argument("run_dir", help="Run directory containing assets/ and brief.json/script.json")
    def _cmd_novelty(a):
        from pathlib import Path
        from reelmachine import novelty
        rdir = Path(a.run_dir)
        nov = novelty.check_novelty(rdir)
        ref = novelty.check_reference_gate(rdir)
        out = {"ok": bool(nov["ok"] and ref["ok"]), "novelty": nov, "reference_gate": ref}
        print(json.dumps(out, indent=2))
        return 0 if out["ok"] else 1
    nv.set_defaults(fn=_cmd_novelty)
    sp.add_parser("voices").set_defaults(fn=cmd_voices); sp.add_parser("status").set_defaults(fn=cmd_status)
    sp.add_parser("selftest", help="Verify environment and run quick toon render check").set_defaults(
        fn=lambda a: __import__("reelmachine.tools", fromlist=["x"]).run_selftest())
    ac = sp.add_parser("art-check", help="Validate drop-in toon art packs in assets/toon/<char>/")
    ac.add_argument("chars", nargs="*")
    ac.set_defaults(fn=lambda a: __import__("reelmachine.tools", fromlist=["x"]).run_art_check(a.chars))
    rv = sp.add_parser("review", help="Generate 12-frame contact sheets and pacing comparison vs reference")
    rv.add_argument("--video", required=True)
    rv.add_argument("--ref", default=str(__import__("pathlib").Path(__file__).resolve().parent / "assets" / "web wizard " / "referance" / "ref_2.mp4"))
    rv.set_defaults(fn=lambda a: __import__("reelmachine.tools", fromlist=["x"]).run_review(a.video, a.ref))
    sp.add_parser("listen", help="Telegram button listener (run as a service)").set_defaults(fn=lambda a: __import__("reelmachine.approve", fromlist=["x"]).listen())
    lr = sp.add_parser("learn", help="Phase A ReelDNA intake from mp4, folder, URL, or reference_urls.txt")
    lr.add_argument("target")
    lr.add_argument("--max-per-profile", type=int, default=2)
    lr.add_argument("--model", default="small")
    lr.set_defaults(fn=lambda a: (sys.path.insert(0, str(ROOT / "research")), print(json.dumps(__import__("dna").learn(a.target, max_per_profile=a.max_per_profile, model_size=a.model), indent=2))) and 0)
    rf = sp.add_parser("refs", help="List ReelDNA cards and which briefs/runs each influenced")
    rf.add_argument("--json", action="store_true")
    def _cmd_refs(a):
        sys.path.insert(0, str(ROOT / "research"))
        res = __import__("dna").list_refs()
        if a.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"ReelDNA cards: {res['count']}")
            for c in res["refs"]:
                inf = f" -> influenced: {', '.join(c['influenced'])}" if c["influenced"] else ""
                print(f"- {c['id']:<18} {str(c['hook_type']):<16} {str(c['method']):<28} {c['duration_sec']}s {c['wpm']}wpm{inf}")
        return 0
    rf.set_defaults(fn=_cmd_refs)
    rt = sp.add_parser("routes", help="Phase B route catalog R1..R9 and live doctor health checks")
    rt.add_argument("--check", action="store_true", help="Run live health checks on every route")
    rt.add_argument("--json", action="store_true", help="Output JSON")
    def _cmd_routes(a):
        from reelmachine import routes as rt_mod
        res = rt_mod.check_all_routes() if a.check else {"ok": True, "routes": rt_mod.load_routes()}
        if a.json:
            print(json.dumps(res, indent=2))
        else:
            for r in res["routes"]:
                st = r.get("status", "configured")
                print(f"{r['id']:<4} {r['name']:<18} {st:<12} {r.get('reason', r['entrypoint'])}")
        return 0
    rt.set_defaults(fn=_cmd_routes)
    dc = sp.add_parser("decide", help="Phase C Director decision engine -> decision.json + decision.md")
    dc.add_argument("--concept", required=True)
    dc.add_argument("--client", default="web-wizard")
    dc.add_argument("--reference", type=Path, help="Reference JSON with medium, aspect, duration_sec and optional hook_formula")
    dc.add_argument("--ref-tag", action="append", default=[])
    dc.add_argument("--lang", default="hi")
    dc.add_argument("--goal", default="leads", choices=["views", "leads", "authority"])
    dc.add_argument("--out", default=str(ROOT / "runs" / "decisions" / "latest"))
    dc.set_defaults(fn=lambda a: (print(json.dumps(__import__("reelmachine.decide", fromlist=["x"]).decide(a.concept, client=a.client, reference=json.loads(a.reference.read_text()) if a.reference else None, ref_dna=a.ref_tag, lang=a.lang, goal=a.goal, out_dir=__import__("pathlib").Path(a.out)), indent=2)) or 0))
    sp.add_parser("review-week", help="Phase E weekly continue/iterate/kill review from research.db").set_defaults(
        fn=lambda a: (print(json.dumps(__import__("reelmachine.learning", fromlist=["x"]).review_week(), indent=2)) or 0))
    ac_new = sp.add_parser("add-client", help="Phase F scaffold a new client channel + onboarding checklist")
    ac_new.add_argument("slug")
    ac_new.add_argument("--name")
    ac_new.add_argument("--lang", default="hi-en")
    ac_new.add_argument("--instagram", default="")
    ac_new.set_defaults(fn=lambda a: (print(json.dumps(__import__("reelmachine.director", fromlist=["x"]).add_client(a.slug, name=a.name, lang=a.lang, instagram=a.instagram), indent=2)) or 0))
    mk = sp.add_parser("make", help="Phase F orchestrated Director pipeline -> decision + video + sheet + post.md + insta-p8")
    mk.add_argument("--concept", required=True)
    mk.add_argument("--client", default="web-wizard")
    mk.add_argument("--lang", default="hi")
    mk.add_argument("--goal", default="leads")
    mk.add_argument("--tts", default="elevenlabs_web", choices=["elevenlabs", "elevenlabs_web", "edge", "silent"])
    mk.add_argument("--script")
    mk.add_argument("--send", action="store_true")
    mk.set_defaults(fn=lambda a: (print(json.dumps(__import__("reelmachine.director", fromlist=["x"]).make_reel(a.concept, client=a.client, lang=a.lang, goal=a.goal, tts_backend=a.tts, send=a.send, script_path=a.script), indent=2)) or 0))
    sch = sp.add_parser("schedule", help="Phase F scheduler queue (add or list)")
    sch.add_argument("--client", default="web-wizard")
    sch.add_argument("--concept")
    sch.add_argument("--publish-at", default="2026-12-14T10:00:00")
    sch.add_argument("--lang", default="hi-en")
    sch.add_argument("--route")
    sch.set_defaults(fn=lambda a: (print(json.dumps(__import__("reelmachine.director", fromlist=["x"]).schedule_enqueue(a.client, a.concept, a.publish_at, lang=a.lang, route_id=a.route) if a.concept else {"ok": True, "queue": __import__("reelmachine.director", fromlist=["x"]).schedule_list()}, indent=2)) or 0))
    sp.add_parser("docs-sync", help="Phase G regenerate docs/SYSTEM_MAP.md from code").set_defaults(
        fn=lambda a: (print(json.dumps(__import__("reelmachine.docs_sync", fromlist=["x"]).sync_docs(), indent=2)) or 0))
    td = sp.add_parser("telegram-doctor", help="Check Telegram bot token, chat, webhook, lock, and last update id")
    td.add_argument("--send", action="store_true", help="Send one diagnostic test message")
    td.set_defaults(fn=lambda a: (res := __import__("reelmachine.approve", fromlist=["x"]).telegram_doctor(send_test=a.send), print(json.dumps(res, indent=2)), 0 if res.get("ok") else 1)[-1])
    mt = sp.add_parser("metrics", help="Fetch 24h Instagram metrics for posted reels")
    mt.add_argument("--force", action="store_true", help="Fetch even if 24h window has not elapsed yet")
    mt.set_defaults(fn=lambda a: (print(json.dumps(__import__("reelmachine.posting", fromlist=["x"]).check_due_metrics(force=a.force), indent=2)) or 0))
    a = p.parse_args()
    sys.exit(a.fn(a) or 0)


if __name__ == "__main__":
    main()
