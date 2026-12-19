"""Station 8 - Detailed Telegram approval & operator control panel. Never posts anything itself."""
import fcntl, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.parse, urllib.request, uuid
from .util import ROOT, read_json, write_json, redact, log, sh

MAX_TG_BYTES = 45 * 1024 * 1024


def bot_token():
    """Select TELEGRAM_DEV_BOT_TOKEN when REEL_ENV=dev (if set), else TELEGRAM_BOT_TOKEN."""
    env = (os.environ.get("REEL_ENV") or "dev").strip().lower()
    if env == "dev" and os.environ.get("TELEGRAM_DEV_BOT_TOKEN"):
        return os.environ["TELEGRAM_DEV_BOT_TOKEN"].strip()
    return (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()


def configured():
    return bool(bot_token() and os.environ.get("TELEGRAM_CHAT_ID"))


def _api(method, payload=None):
    url = f"https://api.telegram.org/bot{bot_token()}/{method}"
    data = json.dumps(payload or {}).encode()
    req = urllib.request.Request(url, data, {"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=70).read())


def acquire_listen_lock(lock_path=None):
    """Acquire non-blocking exclusive file lock; raise RuntimeError naming lock owner if held."""
    lp = pathlib.Path(lock_path) if lock_path else (ROOT / "data" / "telegram_listen.lock")
    lp.parent.mkdir(parents=True, exist_ok=True)
    fh = open(lp, "a+", encoding="utf-8")
    try:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        fh.seek(0)
        owner = fh.read().strip() or "unknown"
        fh.close()
        raise RuntimeError(f"Another telegram listener is already running (lock={lp}, owner_pid={owner}). Refusing duplicate poller.")
    fh.seek(0)
    fh.truncate(0)
    fh.write(str(os.getpid()))
    fh.flush()
    return fh


def telegram_doctor(send_test=False):
    """Check token, chat, webhook state, lock, and last update id."""
    env = (os.environ.get("REEL_ENV") or "dev").strip().lower()
    tok = bot_token()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    lp = ROOT / "data" / "telegram_listen.lock"
    lock_owner = None
    if lp.exists():
        try:
            fh = open(lp, "r", encoding="utf-8")
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            except BlockingIOError:
                lock_owner = fh.read().strip() or "unknown"
            finally:
                fh.close()
        except Exception:
            pass

    state = read_json(ROOT / "data" / "telegram_state.json", {}) or {}
    out = {
        "ok": bool(tok and chat),
        "reel_env": env,
        "using_dev_token": bool(env == "dev" and os.environ.get("TELEGRAM_DEV_BOT_TOKEN")),
        "token_set": bool(tok),
        "chat_id_set": bool(chat),
        "lock_held_by_pid": lock_owner,
        "last_update_id": state.get("offset", 0),
    }
    if tok:
        try:
            me = _api("getMe")
            wh = _api("getWebhookInfo")
            res = wh.get("result") or {}
            out["bot_username"] = (me.get("result") or {}).get("username")
            out["webhook_url"] = res.get("url", "")
            out["pending_updates"] = res.get("pending_update_count", 0)
            if send_test and chat:
                r = _api("sendMessage", {"chat_id": chat, "text": f"telegram-doctor OK (env={env}, bot=@{out['bot_username']})"})
                out["test_message_sent"] = bool(r.get("ok"))
        except Exception as e:
            out["ok"] = False
            out["api_error"] = redact(str(e))
    return out


def multipart(fields, file_field, file_path):
    """Build a multipart/form-data body -> (bytes, content_type)."""
    b = uuid.uuid4().hex; out = []
    for k, v in fields.items():
        out.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    p = pathlib.Path(file_path)
    out.append(f'--{b}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{p.name}"\r\nContent-Type: video/mp4\r\n\r\n'.encode())
    out.append(p.read_bytes()); out.append(f"\r\n--{b}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={b}"


def keyboard(key):
    return {
        "inline_keyboard": [
            [{"text": "Approve", "callback_data": f"approve|{key}"}, {"text": "Trial Reel", "callback_data": f"approve_trial|{key}"}],
            [{"text": "Redo", "callback_data": f"redo|{key}"}, {"text": "Change topic", "callback_data": f"topic|{key}"}],
        ]
    }


def control_keyboard(key):
    return {
        "inline_keyboard": [
            [{"text": "Approve", "callback_data": f"approve|{key}"}, {"text": "Trial Reel", "callback_data": f"approve_trial|{key}"}],
            [{"text": "Redo", "callback_data": f"redo|{key}"}, {"text": "Change topic", "callback_data": f"topic|{key}"}],
            [{"text": "Switch route", "callback_data": f"switch_route|{key}"}, {"text": "View script", "callback_data": f"script|{key}"}],
            [{"text": "Status", "callback_data": f"status|{key}"}],
        ]
    }


def brief_keyboard(key):
    return {
        "inline_keyboard": [
            [{"text": "Approve Brief & Script", "callback_data": f"approve_brief|{key}"}, {"text": "Redo Brief", "callback_data": f"redo_brief|{key}"}],
            [{"text": "Change topic", "callback_data": f"topic|{key}"}],
        ]
    }


WIRED_ROUTES = {"R1", "R2", "R3", "R4", "R5", "R7"}


def route_keyboard(key, routes_list=None):
    """Inline keyboard listing ONLY wired AND healthy routes (R1..R5, R7)."""
    if routes_list is None:
        from . import routes as rt_mod
        routes_list = rt_mod.check_all_routes()["routes"]
    rows, row = [], []
    for r in routes_list:
        if r["id"] not in WIRED_ROUTES or r.get("status", "available") == "unavailable":
            continue
        row.append({"text": f"{r['id']} {r['name']}", "callback_data": f"set_route|{key}|{r['id']}"})
        if len(row) == 2:
            rows.append(row); row = []
    if row:
        rows.append(row)
    rows.append([{"text": "Back", "callback_data": f"back|{key}"}])
    return {"inline_keyboard": rows}


def shrink(mp4, out):
    sh("ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-crf", "24", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", str(out))
    return out


def _parse_key(key):
    parts = str(key).split("|")
    c = parts[0] if len(parts) > 0 else "web-wizard"
    d = parts[1] if len(parts) > 1 else ""
    s = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    att = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 1
    return c, d, s, att


def send_for_approval(mp4, script, report, key, client_name, force_send=False):
    """Send Telegram-safe video + control buttons (deduped by run_id unless force_send=True, route read from manifest.json)."""
    from .util import probe
    mp4_p = pathlib.Path(mp4)
    if not mp4_p.exists():
        raise RuntimeError(f"Refusing to send missing video: {mp4}")
    info = probe(str(mp4_p))
    if info["width"] <= 0 or info["height"] <= 0 or info["duration"] <= 0:
        raise RuntimeError(f"Refusing to send unplayable/zero-duration video: {mp4} ({info})")
    if os.path.getsize(mp4_p) > MAX_TG_BYTES:
        mp4_p = pathlib.Path(shrink(mp4_p, mp4_p.with_name("tg_small.mp4")))
        info = probe(str(mp4_p))
        if info["width"] <= 0 or info["duration"] <= 0:
            raise RuntimeError(f"Refusing to send broken encoded video: {mp4_p}")

    manifest = read_json(mp4_p.parent / "manifest.json", {}) or {}
    route_tag = f"{manifest.get('route_id', script.get('route_id', ''))} {manifest.get('route_name', script.get('route_name', ''))}".strip() or "default"
    q_line = f"PASS ({info['duration']:.1f}s)" if report.get("pass") else f"FAIL ({', '.join(report.get('failed') or ['check logs'])})"
    head = (
        f"Reel approval ({key})\n"
        f"{client_name}: {script.get('title', '')}\n"
        f"Route: {route_tag} | Hook: {script.get('hook_formula', 'n/a')}\n"
        f"Quality: {q_line}"
    )

    chat = os.environ["TELEGRAM_CHAT_ID"]
    store_path = ROOT / "data" / "telegram_state.json"
    store = read_json(store_path, {}) or {}
    sent_runs = store.setdefault("sent_runs", {})
    if not force_send and key in sent_runs and sent_runs[key].get("message_id"):
        try:
            _api("editMessageCaption", {
                "chat_id": chat,
                "message_id": sent_runs[key]["message_id"],
                "caption": head[:1000],
                "reply_markup": control_keyboard(key),
            })
            return True
        except Exception:
            pass

    body, ctype = multipart({"chat_id": chat, "caption": head[:1000], "reply_markup": json.dumps(control_keyboard(key))}, "video", str(mp4_p))
    req = urllib.request.Request(f"https://api.telegram.org/bot{bot_token()}/sendVideo", body, {"content-type": ctype})
    r = json.loads(urllib.request.urlopen(req, timeout=300).read())
    msg_id = (r.get("result") or {}).get("message_id")
    if msg_id:
        sent_runs[key] = {"message_id": msg_id, "chat_id": chat}
        write_json(store_path, store)

    tags = " ".join((script.get("hashtags") or [])[:5])
    beats = script.get("beats") or []
    hook_vo = (beats[0].get("vo") or beats[0].get("cap") or "") if beats else ""
    cover_p = mp4_p.parent / "cover.jpg"
    if not cover_p.exists():
        cover_p = mp4_p.parent / "cover.png"
    txt = (
        f"HOOK: {hook_vo}\n\n"
        f"CAPTION:\n{script.get('caption', '')}\n\n"
        f"HASHTAGS ({len((script.get('hashtags') or [])[:5])}): {tags}\n\n"
        f"FIRST COMMENT: {script.get('first_comment', '')}"
    )
    _api("sendMessage", {"chat_id": chat, "text": txt[:4000]})
    if cover_p.exists():
        try:
            c_body, c_ctype = multipart({"chat_id": chat, "caption": f"Instagram Cover Thumbnail ({key})"}, "photo", str(cover_p))
            c_req = urllib.request.Request(f"https://api.telegram.org/bot{bot_token()}/sendPhoto", c_body, {"content-type": c_ctype})
            urllib.request.urlopen(c_req, timeout=120).read()
        except Exception:
            pass
    return r.get("ok", False)


def send_brief_for_approval(brief, table_read, key, client_name, script=None):
    """Send Phase 3 Creative Brief + Table-Read Script Doctor summary to Telegram (dev bot when REEL_ENV=dev)."""
    if not configured():
        return False
    chat = os.environ["TELEGRAM_CHAT_ID"]
    refs = ", ".join((r.get("id") if isinstance(r, dict) else str(r)) for r in (brief.get("references_used") or [])) or "none"
    rubric = brief.get("rubric_scores") or {}
    rubric_avg = round(sum(float(v or 0) for v in rubric.values()) / max(1, len(rubric)), 2) if rubric else 0.0
    tr_line = f"{'PASS' if table_read.get('pass') else 'FAIL'} ({table_read.get('score', 0)}/10, {table_read.get('word_count', 0)}w)" if table_read else "not run"
    hook_txt = (brief.get("selected_hook") or (script or {}).get("beats", [{}])[0].get("vo", ""))[:160]
    msg = (
        f"[CREATIVE BRIEF] {client_name}\n"
        f"Concept: {brief.get('concept', '')}\n"
        f"Route: {brief.get('route_id', 'R1')} | Goal: {brief.get('goal', 'leads')}\n"
        f"Refs used: {refs}\n"
        f"Brief Rubric: {rubric_avg}/10 | Table-Read: {tr_line}\n"
        f"Hook: {hook_txt}"
    )
    r = _api("sendMessage", {"chat_id": chat, "text": redact(msg)[:4000], "reply_markup": brief_keyboard(key)})
    return bool(r.get("ok"))


def send_cast_for_approval(client, name, sheet_path, bible=None):
    """Send Phase 4 Cast Sheet to dev Telegram bot for approval before locking."""
    if not configured():
        return False
    chat = os.environ["TELEGRAM_CHAT_ID"]
    b = bible or {}
    cap = (
        f"[CAST SHEET] {client}/{name}\n"
        f"Role/Age: {b.get('age', '')} | Wardrobe: {b.get('wardrobe', '')}\n"
        f"Poses: {len(b.get('body_poses', []))} | Expressions: {len(b.get('expressions', []))} | Mouths: {len(b.get('mouth_shapes', []))}"
    )
    sp = pathlib.Path(sheet_path)
    if sp.exists():
        body, ctype = multipart(
            {"chat_id": chat, "caption": redact(cap)[:1000], "reply_markup": json.dumps(brief_keyboard(f"cast|{client}|{name}"))},
            "photo",
            sp,
        )
        req = urllib.request.Request(f"https://api.telegram.org/bot{bot_token()}/sendPhoto", body, {"content-type": ctype})
        r = json.loads(urllib.request.urlopen(req, timeout=120).read())
        return bool(r.get("ok"))
    r = _api("sendMessage", {"chat_id": chat, "text": redact(cap)[:4000], "reply_markup": brief_keyboard(f"cast|{client}|{name}")})
    return bool(r.get("ok"))


def notify(text, reply_markup=None):
    if configured() and (text or "").strip():
        payload = {"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": redact(text)[:4000]}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        _api("sendMessage", payload)


def handle_update(
    update,
    on_approve,
    on_redo,
    on_topic,
    store=None,
    on_switch_route=None,
    on_set_route=None,
    on_script=None,
    on_status=None,
    on_command=None,
    on_redo_prompt=None,
    on_back=None,
    on_approve_trial=None,
):
    """Pure-ish dispatcher. Ignores every chat except TELEGRAM_CHAT_ID. Returns a short action string."""
    store = store if store is not None else {}
    allowed = str(os.environ.get("TELEGRAM_CHAT_ID", ""))
    cb = update.get("callback_query")
    if cb:
        if str(cb["message"]["chat"]["id"]) != allowed:
            return "ignored: foreign chat"
        cb_id = str(cb.get("id") or "")
        seen = store.setdefault("seen_callbacks", [])
        if cb_id and cb_id in seen:
            return "ignored: duplicate callback"
        if cb_id:
            seen.append(cb_id)
            if len(seen) > 200:
                del seen[:len(seen) - 200]
        parts = cb["data"].split("|")
        action = parts[0]
        msg_id = (cb.get("message") or {}).get("message_id")
        if action == "approve" and len(parts) >= 2:
            key = "|".join(parts[1:]); on_approve(key); return f"approved {key}"
        if action == "approve_trial" and len(parts) >= 2:
            key = "|".join(parts[1:]); (on_approve_trial or on_approve)(key); return f"approved_trial {key}"
        if action == "approve_brief" and len(parts) >= 2:
            key = "|".join(parts[1:]); on_approve(key); return f"approved_brief {key}"
        if action in ("redo", "redo_brief") and len(parts) >= 2:
            key = "|".join(parts[1:]); store["awaiting_feedback"] = key
            if on_redo_prompt:
                on_redo_prompt(key)
            return f"awaiting feedback for {key}"
        if action == "topic" and len(parts) >= 2:
            key = "|".join(parts[1:]); on_topic(key); return f"topic change {key}"
        if action == "switch_route" and len(parts) >= 2:
            key = "|".join(parts[1:])
            if on_switch_route:
                on_switch_route(key)
            return f"route picker {key}"
        if action == "set_route" and len(parts) >= 5:
            route_id = parts[-1]
            key = "|".join(parts[1:-1])
            if on_set_route:
                on_set_route(key, route_id)
            return f"set_route {key} -> {route_id}"
        if action == "script" and len(parts) >= 2:
            key = "|".join(parts[1:])
            if on_script:
                on_script(key)
            return f"script {key}"
        if action == "status" and len(parts) >= 2:
            key = "|".join(parts[1:])
            if on_status:
                on_status(key)
            return f"status {key}"
        if action == "back" and len(parts) >= 2:
            key = "|".join(parts[1:])
            if on_back:
                on_back(key, msg_id)
            return f"back {key}"
        return "ignored: unknown action"
    msg = update.get("message")
    if msg and str(msg["chat"]["id"]) == allowed and msg.get("text"):
        txt = msg["text"].strip()
        if txt.startswith("/") and on_command:
            return on_command(txt)
        if store.get("awaiting_feedback"):
            key = store.pop("awaiting_feedback"); on_redo(key, txt); return f"redo {key}"
    return "ignored"


def _spawn(*args):
    subprocess.Popen([sys.executable, str(ROOT / "reel.py"), *args], cwd=str(ROOT))


def _format_script_preview(client, date, slot):
    p = ROOT / "runs" / client / date / f"slot{slot}" / "script.json"
    if not p.exists():
        return f"No script found for {client} {date} slot{slot}."
    sc = read_json(p) or {}
    lines = [f"SCRIPT ({client} {date} slot{slot}): {sc.get('title', '')}"]
    for i, b in enumerate(sc.get("beats", [])):
        vo = b.get("vo") or b.get("cap") or ""
        lines.append(f"{i+1}. [{b.get('vis', '')}] {vo[:140]}")
    return "\n".join(lines)[:3900]


def _resolve_run_dir(c, d, s):
    p1 = ROOT / "runs" / c / d / f"slot{s}" if d else None
    if p1 and p1.exists():
        return p1
    p2 = ROOT / "runs" / d if d else None
    if p2 and p2.exists():
        return p2
    return None


def _format_metrics_msg(rep):
    ins = rep.get("insights") or {}
    return (
        f"24H REEL METRICS ({rep.get('run_key') or rep.get('media_id')}):\n"
        f"Views: {ins.get('views', 'n/a')} | Reach: {ins.get('reach', 'n/a')}\n"
        f"Likes: {rep.get('like_count', 'n/a')} | Comments: {rep.get('comments_count', 'n/a')}\n"
        f"Shares: {ins.get('shares', 'n/a')} | Saves: {ins.get('saved', 'n/a')}\n"
        f"Interactions: {ins.get('total_interactions', 'n/a')}\n"
        f"Link: {rep.get('permalink', '')}"
    )


def listen():
    """Long-poll Telegram and act on button presses & owner commands. Run as a service (deploy/ww-reel-listener.service)."""
    import threading
    store_path = ROOT / "data" / "telegram_state.json"
    store = read_json(store_path, {}) or {}
    offset = store.get("offset", 0)
    from . import planner, posting, routes as rt_mod
    from .config import list_clients, load_client

    def approve(key, trial=False):
        c, d, s, _ = _parse_key(key)
        approved = store.setdefault("approved_runs", {})
        if key in approved:
            notify(f"Already approved ({key} at {approved[key]}).")
            return
        import datetime, sqlite3
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
        approved[key] = ts
        planner.mark(c, d, s, "approved"); log(c, "approved", key=key)
        rdir = _resolve_run_dir(c, d, s)
        if rdir:
            sum_p = rdir / "summary.json"
            if sum_p.exists():
                sum_data = read_json(sum_p, {}) or {}
                sum_data["approval"] = {"approved": True, "approved_at": ts, "trial": trial}
                write_json(sum_p, sum_data)
        dbp = ROOT / "research" / "research.db"
        if dbp.exists():
            conn = sqlite3.connect(str(dbp))
            conn.execute("CREATE TABLE IF NOT EXISTS approvals (id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, client TEXT, approved_at TEXT)")
            conn.execute("INSERT INTO approvals (run_id, client, approved_at) VALUES (?, ?, ?)", (key, c, ts))
            conn.commit(); conn.close()
        if not posting.enabled():
            notify(f"Approved: {key} at {ts}. Nothing is posted automatically (POSTING_ENABLED={os.environ.get('POSTING_ENABLED', 'false')}).")
            return
        from . import naming
        vid_path = naming.resolve_run_video(rdir) if rdir else None
        if not rdir or not vid_path or not vid_path.exists():
            notify(f"Approved: {key} at {ts}, but no output reel video was found for posting.")
            return
        sc = read_json(rdir / "script.json", {}) or {}
        cap_body = (sc.get("caption") or sc.get("title") or "").strip()
        tags = " ".join((sc.get("hashtags") or [])[:5])
        full_caption = f"{cap_body}\n\n{tags}".strip() if tags else cap_body
        cover_p = rdir / "cover.jpg"
        if not cover_p.exists():
            cover_p = rdir / "cover.png"
        cover_arg = str(cover_p) if cover_p.exists() else None
        mode_lbl = "TRIAL REEL" if trial else "REEL"
        notify(f"Approved ({mode_lbl}): {key} at {ts}. Publishing to @followkar.ai with cover thumbnail...")

        def _publish_async():
            try:
                res = posting.publish(
                    c, d or "run", s, None, full_caption, {"status": "approved"},
                    video_path=str(vid_path),
                    cover_path=cover_arg,
                    run_dir=str(rdir),
                    trial=trial,
                )
                mid = res.get("media_id") if isinstance(res, dict) else str(res)
                link = res.get("permalink", "") if isinstance(res, dict) else ""
                notify(
                    f"PUBLISHED {mode_lbl} to @followkar.ai!\n"
                    f"Run: {key}\n"
                    f"Media ID: {mid}\n"
                    f"Link: {link or '(processing on IG)'}\n"
                    f"24h metrics scheduled automatically."
                )
                log(c, "published", key=key, media_id=mid, trial=trial)
            except Exception as e:
                notify(f"Publish failed for {key}: {redact(e)}")
                log(c, "publish_error", key=key, error=redact(e))

        threading.Thread(target=_publish_async, daemon=True).start()

    def redo_prompt(key):
        notify(f"Send your feedback for {key} in your next message (or /cancel to abort).")

    def redo(key, fb):
        c, d, s, _ = _parse_key(key)
        notify(f"Redo started for {key} with your feedback.")
        args = ["daily", "--client", c, "--slot", str(s), "--redo", "--feedback", fb]
        if d:
            args += ["--date", d]
            prev_m = read_json(ROOT / "runs" / c / d / f"slot{s}" / "manifest.json", {}) or {}
            if prev_m.get("renderer"):
                args += ["--renderer", prev_m["renderer"]]
        _spawn(*args)

    def topic(key):
        c, d, s, _ = _parse_key(key)
        notify(f"Picking a new topic and re-rendering {key}...")
        args = ["daily", "--client", c, "--slot", str(s), "--redo", "--change-topic"]
        if d:
            args += ["--date", d]
            prev_m = read_json(ROOT / "runs" / c / d / f"slot{s}" / "manifest.json", {}) or {}
            if prev_m.get("renderer"):
                args += ["--renderer", prev_m["renderer"]]
        _spawn(*args)

    def switch_route(key):
        notify(f"Pick a wired healthy route for {key}:", reply_markup=route_keyboard(key))

    def back_action(key, msg_id=None):
        chat = os.environ.get("TELEGRAM_CHAT_ID")
        if msg_id and chat:
            try:
                _api("editMessageText", {"chat_id": chat, "message_id": msg_id, "text": f"Route switch cancelled for {key}."})
                return
            except Exception:
                pass
        notify(f"Route switch cancelled for {key}.")

    def set_route(key, route_id):
        c, d, s, _ = _parse_key(key)
        rt = next((r for r in rt_mod.load_routes() if r["id"] == route_id), None)
        adapter = (rt.get("renderer") or rt.get("adapter") or "") if rt else ""
        renderer = {"flow_stills": "flow"}.get(adapter, adapter)
        if renderer in ("ww_v3", "toon", "zach", "ww_v2", "client", "flow"):
            notify(f"Re-running {key} with route {route_id} ({renderer})...")
            args = ["daily", "--client", c, "--slot", str(s), "--redo", "--renderer", renderer]
            if d:
                args += ["--date", d]
            _spawn(*args)
        elif route_id in ("R3", "R4", "R5"):
            label = {"R3": "In This Town 3D", "R4": "Boris 3D", "R5": "Astra 3D"}[route_id]
            notify(f"Launching {label} (`{route_id}`) for {key} and sending to Telegram...")
            args = ["route-render", "--client", c, "--slot", str(s), "--route", route_id, "--send"]
            if d:
                args += ["--date", d]
            _spawn(*args)
        else:
            notify(f"Route {route_id} is not wired for Telegram re-render.")

    def show_script(key):
        c, d, s, _ = _parse_key(key)
        notify(_format_script_preview(c, d, s))

    def show_status(key):
        lines = ["STATUS:"]
        for c in list_clients():
            last = sorted((ROOT / "runs" / c).glob("*/slot*/summary.json")) if (ROOT / "runs" / c).exists() else []
            s = read_json(last[-1]) if last else None
            if s:
                ap = s.get("approval")
                is_app = ap is True or (isinstance(ap, dict) and (ap.get("approved") or False))
                ap_str = "approved" if is_app else ("sent" if isinstance(ap, dict) and ap.get("sent") else "pending")
                lines.append(f"- {c}: {s['date']} slot{s['slot']} | gate={'PASS' if s['gate']['pass'] else 'FAIL'} | {ap_str}")
            else:
                lines.append(f"- {c}: no runs yet")
        notify("\n".join(lines))

    def handle_cmd(txt):
        parts = txt.split()
        cmd = parts[0].lower().split("@")[0]
        if cmd in ("/start", "/help"):
            notify(
                "Web Wizard Reel Machine Commands:\n"
                "/health - bot, lock & webhook health\n"
                "/status - latest run status per client\n"
                "/routes - live R1..R9 route health\n"
                "/flow - Google Flow pool status & credits\n"
                "/clients - configured clients & schedule status\n"
                "/plan [client] - 5-day topic & route plan\n"
                "/run <client> [renderer] - trigger daily reel\n"
                "/voices - voice catalog summary\n"
                "/logs [client] - recent log events\n"
                "/cancel - cancel pending redo feedback"
            )
            return f"cmd:{cmd.lstrip('/')}"
        if cmd == "/cancel":
            old = store.pop("awaiting_feedback", None)
            notify(f"Cancelled pending feedback for {old}." if old else "Nothing pending to cancel.")
            return "cmd:cancel"
        if cmd == "/health":
            doc = telegram_doctor(send_test=False)
            notify(f"HEALTH: env={doc['reel_env']} bot=@{doc.get('bot_username')} webhook={doc.get('webhook_url') or 'none'} lock_pid={doc.get('lock_held_by_pid')} last_update={doc.get('last_update_id')}")
            return "cmd:health"
        if cmd == "/status":
            show_status(""); return "cmd:status"
        if cmd == "/routes":
            res = rt_mod.check_all_routes()
            notify("ROUTES:\n" + "\n".join(f"{r['id']} {r['name']}: {r['status']} ({r['reason']})" for r in res["routes"]))
            return "cmd:routes"
        if cmd == "/clients":
            lines = ["CLIENTS:"]
            for c in list_clients():
                cfg = load_client(c)
                lines.append(f"- {c}: daily={'ON' if cfg.get('daily_enabled', True) else 'OFF'} | renderer={cfg.get('renderer')} | slots={cfg.get('reels_per_day', 1)}")
            notify("\n".join(lines))
            return "cmd:clients"
        if cmd == "/logs":
            target = parts[1] if len(parts) > 1 else "telegram"
            lp = ROOT / "logs" / f"{target}.jsonl"
            if not lp.exists():
                notify(f"No log file for {target}.")
                return f"cmd:logs:{target}"
            tail = lp.read_text(encoding="utf-8", errors="replace").splitlines()[-8:]
            notify(f"LOGS ({target}):\n" + ("\n".join(tail) if tail else "(empty)"))
            return f"cmd:logs:{target}"
        if cmd == "/plan":
            c = parts[1] if len(parts) > 1 else "web-wizard"
            import datetime
            cfg = load_client(c)
            cal = planner.build_calendar(cfg, planner.load_history(c), datetime.date.today(), 5)
            notify(f"PLAN ({c}):\n" + "\n".join(f"{e['date']} [{e['route_id']} {e['route_name']}] {e['topic']}" for e in cal))
            return f"cmd:plan:{c}"
        if cmd == "/run":
            c = parts[1] if len(parts) > 1 else "web-wizard"
            args = ["daily", "--client", c]
            if len(parts) > 2:
                args += ["--renderer", parts[2]]
            notify(f"Starting `reel.py {' '.join(args)}`...")
            _spawn(*args)
            return f"cmd:run:{c}"
        if cmd == "/voices":
            import sys as _sys
            _sys.path.insert(0, str(ROOT))
            import voices as v_mod
            cat = v_mod.load_voice_catalog()
            lines = ["VOICES (config/voices.json):"]
            for k, v in (cat.get("defaults") or {}).items():
                lines.append(f"- {k}: web={v.get('web_voice')} | edge={v.get('edge_voice')} | model={v.get('model_id')}")
            notify("\n".join(lines))
            return "cmd:voices"
        if cmd == "/metrics":
            reps = posting.check_due_metrics(force=True)
            if not reps:
                notify("No posted reels recorded yet.")
            else:
                for rep in reps[-3:]:
                    notify(_format_metrics_msg(rep))
            return "cmd:metrics"
        notify(f"Unknown command {cmd}. Send /help for commands.")
        return "cmd:unknown"

    _lock_fh = acquire_listen_lock()
    try:
        _api("deleteWebhook", {"drop_pending_updates": False})
    except Exception:
        pass
    try:
        _api("setMyCommands", {"commands": [
            {"command": "help", "description": "Show all operator commands"},
            {"command": "health", "description": "Bot, lock & webhook health"},
            {"command": "status", "description": "Latest reel run status per client"},
            {"command": "routes", "description": "Live R1..R9 route health"},
            {"command": "flow", "description": "Google Flow pool status & credits"},
            {"command": "clients", "description": "List configured clients"},
            {"command": "plan", "description": "5-day topic & route plan"},
            {"command": "run", "description": "Trigger daily reel generation"},
            {"command": "voices", "description": "Voice catalog summary"},
            {"command": "logs", "description": "Recent log events"},
            {"command": "cancel", "description": "Cancel pending redo feedback"},
        ]})
    except Exception:
        pass
    log("telegram", "listening", env=(os.environ.get("REEL_ENV") or "dev"))
    conflicts = 0
    conflict_logged = False
    last_metrics_check = 0.0
    while True:
        if time.time() - last_metrics_check > 900:
            last_metrics_check = time.time()
            try:
                for rep in posting.check_due_metrics(force=False):
                    notify(_format_metrics_msg(rep))
            except Exception as e:
                log("telegram", "metrics_check_error", error=redact(e))
        try:
            ups = _api("getUpdates", {"offset": offset, "timeout": 50}).get("result", [])
            conflicts = 0
            conflict_logged = False
        except urllib.error.HTTPError as e:
            if e.code == 409:
                conflicts += 1
                if not conflict_logged:
                    log("telegram", "conflict_409", cause="another poller or webhook is active on this bot token")
                    conflict_logged = True
                if conflicts >= 5:
                    log("telegram", "stopping_after_409", attempts=conflicts)
                    raise RuntimeError(f"Stopped after {conflicts} consecutive Telegram 409 Conflicts (another poller is active).")
                wait_s = min(60, 2 ** conflicts)
                time.sleep(wait_s)
                continue
            log("telegram", "poll_error", error=str(e)); time.sleep(5); continue
        except Exception as e:
            if "409" in str(e):
                conflicts += 1
                if not conflict_logged:
                    log("telegram", "conflict_409", cause="another poller or webhook is active on this bot token")
                    conflict_logged = True
                if conflicts >= 5:
                    raise RuntimeError(f"Stopped after {conflicts} consecutive Telegram 409 Conflicts.")
                time.sleep(min(60, 2 ** conflicts))
                continue
            log("telegram", "poll_error", error=str(e)); time.sleep(5); continue
        for u in ups:
            offset = u["update_id"] + 1
            try:
                res = handle_update(
                    u, approve, redo, topic, store,
                    on_switch_route=switch_route,
                    on_set_route=set_route,
                    on_script=show_script,
                    on_status=show_status,
                    on_command=handle_cmd,
                    on_redo_prompt=redo_prompt,
                    on_back=back_action,
                    on_approve_trial=lambda k: approve(k, trial=True),
                )
                if u.get("callback_query"):
                    try:
                        _api("answerCallbackQuery", {"callback_query_id": u["callback_query"]["id"], "text": res[:60]})
                    except Exception:
                        pass
            except Exception as e:
                log("telegram", "handler_error", error=str(e))
            store["offset"] = offset; write_json(store_path, store)
