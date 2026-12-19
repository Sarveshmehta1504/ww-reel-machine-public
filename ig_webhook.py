#!/usr/bin/env python3
"""Custom Instagram Auto-DM, Comment-Reply, and AI Agent server, web UI & CLI (no Supabase required)."""
import argparse
import base64
import hmac
import html
import json
import os
import sqlite3
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from reelmachine.ig_automations import (
    DB_PATH,
    add_rule,
    delete_rule,
    generate_ai_reply,
    get_ig_credentials,
    handle_webhook_payload,
    init_db,
    list_ig_media,
    list_rules,
    load_env,
    poll_recent_comments,
    toggle_rule,
    verify_signature,
)


def _render_dashboard():
    load_env()
    rules = list_rules()
    conn = init_db()
    conn.row_factory = sqlite3.Row
    logs = [dict(r) for r in conn.execute("SELECT * FROM interaction_log ORDER BY id DESC LIMIT 25").fetchall()]
    sent_count = conn.execute("SELECT COUNT(*) FROM interaction_log WHERE status='sent'").fetchone()[0]
    conn.close()

    try:
        media_list = list_ig_media(limit=15)
    except Exception:
        media_list = []

    media_options = "<option value='*|All Reels &amp; Posts'>All Reels &amp; Posts (*)</option>"
    for m in media_list:
        mid = m["id"]
        mtype = m.get("media_product_type") or m.get("media_type") or "POST"
        cap = (m.get("caption") or "").replace("\n", " ")[:45] or m.get("permalink", mid)
        label = f"{mtype}: {cap}"
        media_options += f"<option value='{html.escape(mid)}|{html.escape(label)}'>{html.escape(label)} ({html.escape(mid)})</option>"

    rule_rows = "".join(
        f"<tr>"
        f"<td><span class='badge'>{html.escape(r.get('media_label') or r.get('media_id') or '*')}</span>"
        f"<br><small class='muted'>{html.escape(r.get('media_id') or '*')}</small></td>"
        f"<td><b>{'ANY COMMENT (*)' if r['keyword']=='*' else html.escape(r['keyword'])}</b>"
        f"<br><small class='muted'>{html.escape(r['match_type'])}</small></td>"
        f"<td>{html.escape(r['reply_comment'] or '-')}</td>"
        f"<td>{html.escape(r['dm_text'] or ('[AI Reply]' if r['use_ai'] else '-'))}</td>"
        f"<td><span class='pill {'on' if r['enabled'] else 'off'}'>{'ON' if r['enabled'] else 'OFF'}</span></td>"
        f"<td style='white-space:nowrap'>"
        f"<form method='POST' action='/ui/toggle' style='display:inline'>"
        f"<input type='hidden' name='id' value='{r['id']}'>"
        f"<input type='hidden' name='enabled' value='{0 if r['enabled'] else 1}'>"
        f"<button class='btn-sec' type='submit'>{'Disable' if r['enabled'] else 'Enable'}</button></form> "
        f"<form method='POST' action='/ui/delete' style='display:inline'>"
        f"<input type='hidden' name='id' value='{r['id']}'>"
        f"<button class='btn-del' type='submit'>Delete</button></form>"
        f"</td></tr>"
        for r in rules
    )

    log_rows = "".join(
        f"<tr><td>{html.escape(l['created_at'])}</td><td>{html.escape(l['event_type'])}</td>"
        f"<td><small>{html.escape(l.get('media_id') or '-')}</small></td>"
        f"<td>{html.escape(l['sender'])}</td><td>{html.escape(l['incoming_text'])}</td>"
        f"<td>{html.escape(l['matched_rule'])}</td><td>{html.escape(l['action_taken'])}</td>"
        f"<td>{html.escape(l['status'])} {html.escape(l['detail'])}</td></tr>"
        for l in logs
    )

    has_sec = "Set" if os.environ.get("FACEBOOK_APP_SECRET") else "Missing"
    has_tok = "Set in root .env" if os.environ.get("INSTAGRAM_WEBHOOK_VERIFY_TOKEN") else "Missing"
    has_ai = "Connected" if os.environ.get("ANTHROPIC_API_KEY") else "Fallback (add ANTHROPIC_API_KEY in .env)"

    return f"""<!doctype html><html><head><meta charset='utf-8'><title>followkar.ai — Auto-DM &amp; Comment Studio</title>
<style>
:root{{--bg:#0b0d12;--card:#141821;--bd:#262c3a;--tx:#e6edf3;--mu:#8b949e;--ac:#2f81f7;--ok:#238636;--warn:#da3633}}
*{{box-sizing:border-box}}body{{font-family:system-ui,-apple-system,sans-serif;max-width:1180px;margin:0 auto;padding:24px 18px;background:var(--bg);color:var(--tx)}}
h1,h2,h3{{margin:0 0 12px}}.muted{{color:var(--mu)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-bottom:20px}}
.stat{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:14px}}
.stat b{{font-size:20px;display:block;margin-top:4px}}
.card{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:18px;margin-bottom:22px}}
.row{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
label{{font-size:12px;color:var(--mu);display:block;margin-bottom:4px}}
input,textarea,select{{width:100%;padding:9px 10px;margin-bottom:12px;background:#0b0d12;color:#fff;border:1px solid var(--bd);border-radius:7px;font-size:13px}}
button{{padding:8px 14px;border-radius:7px;border:0;background:var(--ok);color:#fff;cursor:pointer;font-weight:600;font-size:13px}}
.btn-blue{{background:var(--ac)}}.btn-sec{{background:#30363d}}.btn-del{{background:var(--warn)}}
table{{width:100%;border-collapse:collapse;background:var(--card);border-radius:10px;overflow:hidden;margin-bottom:24px}}
th,td{{border-bottom:1px solid var(--bd);padding:10px 12px;text-align:left;font-size:13px;vertical-align:top}}
th{{background:#1a202c;color:var(--mu);font-weight:600}}
.badge{{background:#1f2937;color:#93c5fd;padding:2px 8px;border-radius:999px;font-size:12px;display:inline-block}}
.pill{{padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700}}
.pill.on{{background:#123d22;color:#3fb950}}.pill.off{{background:#3b1a1c;color:#f85149}}
@media(max-width:760px){{.row{{grid-template-columns:1fr}}}}
</style></head><body>
<h1>@followkar.ai — Auto-DM &amp; Comment Automation</h1>
<p class='muted'>Per-Reel keyword &amp; any-comment DM automation (Facebook Graph API + local SQLite, zero Supabase, no follow-gate).</p>

<div class='grid'>
  <div class='stat'><span class='muted'>Active Rules</span><b>{sum(1 for r in rules if r['enabled'])} / {len(rules)}</b></div>
  <div class='stat'><span class='muted'>Replies / DMs Sent</span><b>{sent_count}</b></div>
  <div class='stat'><span class='muted'>Webhook Security</span><b>HMAC {has_sec} · Token {has_tok}</b></div>
  <div class='stat'><span class='muted'>Claude AI Replies</span><b>{has_ai}</b></div>
</div>

<div class='card'>
  <h3>Create or Update Reel Automation Rule</h3>
  <form method='POST' action='/ui/add-rule'>
    <div class='row'>
      <div>
        <label>Target Reel / Post (only runs on selected Reel, or All)</label>
        <select name='media_choice'>{media_options}</select>
      </div>
      <div>
        <label>Trigger Keyword (case-insensitive, or type <code>*</code> for ANY comment)</label>
        <input name='keyword' placeholder='crm   (or * for any comment)' required>
      </div>
    </div>
    <div class='row'>
      <div>
        <label>Public Comment Reply (auto-posted under their comment)</label>
        <input name='reply_comment' value='Check your DM! Just sent you the link.'>
      </div>
      <div>
        <label>Match Mode</label>
        <select name='match_type'>
          <option value='contains'>Contains word (e.g. crm, CRM, send crm)</option>
          <option value='exact'>Exact word only</option>
          <option value='regex'>Regex pattern</option>
        </select>
      </div>
    </div>
    <label>Private DM Message + Website Link (sent directly to their DM, no follow needed)</label>
    <textarea name='dm_text' rows='2' placeholder='Hey! Here is our link: https://www.web-wizard.in'></textarea>
    <label><input type='checkbox' name='use_ai' value='1' style='width:auto;margin-right:6px'> Use Claude AI for reply (when DM text is blank)</label>
    <div style='display:flex;gap:10px;margin-top:6px'>
      <button type='submit'>Save Reel Rule</button>
    </div>
  </form>
  <form method='POST' action='/ui/poll' style='margin-top:12px'>
    <button class='btn-blue' type='submit'>Poll Recent Comments Now</button>
  </form>
</div>

<h3>Configured Rules ({len(rules)})</h3>
<table><tr><th>Target Reel</th><th>Trigger</th><th>Comment Reply</th><th>DM Message</th><th>Status</th><th>Actions</th></tr>
{rule_rows or "<tr><td colspan='6' class='muted'>No rules yet.</td></tr>"}
</table>

<h3>Recent Interaction Log</h3>
<table><tr><th>Time</th><th>Type</th><th>Media ID</th><th>User</th><th>Comment / DM</th><th>Matched Rule</th><th>Action</th><th>Status</th></tr>
{log_rows or "<tr><td colspan='8' class='muted'>No interactions logged yet.</td></tr>"}
</table>
</body></html>"""


class WebhookHandler(BaseHTTPRequestHandler):
    def _send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, loc="/"):
        self.send_response(303)
        self.send_header("Location", loc)
        self.end_headers()

    def _require_admin_auth(self):
        load_env()
        u = os.environ.get("IG_ADMIN_USER", "").strip()
        p = os.environ.get("IG_ADMIN_PASSWORD", "").strip()
        if not u or not p:
            return True
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Basic "):
            try:
                raw = base64.b64decode(auth[6:].strip()).decode("utf-8", errors="ignore")
                if ":" in raw:
                    cu, cp = raw.split(":", 1)
                    if hmac.compare_digest(cu, u) and hmac.compare_digest(cp, p):
                        return True
            except Exception:
                pass
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="IG Auto-DM Studio"')
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            if not self._require_admin_auth():
                return
            body = _render_dashboard().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/health":
            try:
                uid, _ = get_ig_credentials()
                self._send_json(200, {"ok": True, "ig_user_id": uid, "rules": len(list_rules())})
            except Exception as e:
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if parsed.path == "/stats":
            if not self._require_admin_auth():
                return
            conn = init_db()
            conn.row_factory = sqlite3.Row
            logs = [dict(r) for r in conn.execute("SELECT * FROM interaction_log ORDER BY id DESC LIMIT 20").fetchall()]
            conn.close()
            self._send_json(200, {"rules": list_rules(), "recent_logs": logs})
            return

        if parsed.path == "/webhook/instagram":
            load_env()
            qs = urllib.parse.parse_qs(parsed.query)
            mode = qs.get("hub.mode", [""])[0]
            token = qs.get("hub.verify_token", [""])[0]
            challenge = qs.get("hub.challenge", [""])[0]
            expected = os.environ.get("INSTAGRAM_WEBHOOK_VERIFY_TOKEN", "").strip()
            if mode == "subscribe" and expected and token == expected:
                body = challenge.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self._send_json(403, {"error": "Verification failed"})
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)

        if parsed.path in ("/ui/add-rule", "/ui/toggle", "/ui/delete", "/ui/poll"):
            if not self._require_admin_auth():
                return

        if parsed.path == "/ui/add-rule":
            form = urllib.parse.parse_qs(raw.decode())
            mc = form.get("media_choice", ["*|All Reels & Posts"])[0]
            mid, mlabel = mc.split("|", 1) if "|" in mc else (mc, mc)
            add_rule(
                form.get("keyword", [""])[0],
                reply_comment=form.get("reply_comment", [""])[0],
                dm_text=form.get("dm_text", [""])[0],
                use_ai=bool(form.get("use_ai")),
                match_type=form.get("match_type", ["contains"])[0],
                media_id=mid,
                media_label=mlabel,
            )
            self._redirect("/")
            return
        if parsed.path == "/ui/toggle":
            form = urllib.parse.parse_qs(raw.decode())
            toggle_rule(form.get("id", ["0"])[0], form.get("enabled", ["1"])[0] == "1")
            self._redirect("/")
            return
        if parsed.path == "/ui/delete":
            form = urllib.parse.parse_qs(raw.decode())
            delete_rule(form.get("id", ["0"])[0])
            self._redirect("/")
            return
        if parsed.path == "/ui/poll":
            poll_recent_comments(limit_media=5, dry_run=False)
            self._redirect("/")
            return

        if parsed.path != "/webhook/instagram":
            self._send_json(404, {"error": "Not found"})
            return

        sig = self.headers.get("X-Hub-Signature-256", "")
        if not verify_signature(raw, sig):
            self._send_json(403, {"error": "Invalid X-Hub-Signature-256"})
            return

        payload = json.loads(raw.decode() or "{}")
        results = handle_webhook_payload(payload)
        self._send_json(200, {"ok": True, "processed": results})

    def log_message(self, fmt, *args):
        pass


def main():
    p = argparse.ArgumentParser(description="Custom Instagram Auto-DM & Comment-Reply System")
    sub = p.add_subparsers(dest="cmd", required=True)

    s_srv = sub.add_parser("serve", help="Run webhook HTTP server & web UI")
    s_srv.add_argument("--host", default="127.0.0.1")
    s_srv.add_argument("--port", type=int, default=4202)

    s_add = sub.add_parser("add-rule", help="Add/update keyword automation rule")
    s_add.add_argument("--keyword", required=True, help="Keyword or '*' for any comment")
    s_add.add_argument("--media-id", default="*", help="Specific Instagram Reel/Post media_id, or '*' for all")
    s_add.add_argument("--media-label", default="", help="Friendly label for the Reel")
    s_add.add_argument("--reply", default="", help="Public comment reply text")
    s_add.add_argument("--dm", default="", help="Private DM text")
    s_add.add_argument("--ai", action="store_true", help="Use Claude AI to generate reply")
    s_add.add_argument("--match-type", default="contains", choices=["contains", "exact", "regex"])

    sub.add_parser("rules", help="List configured rules")

    s_poll = sub.add_parser("poll", help="Poll recent Instagram media comments")
    s_poll.add_argument("--limit", type=int, default=5)
    s_poll.add_argument("--dry-run", action="store_true")

    s_ai = sub.add_parser("test-ai", help="Test Claude AI reply generation")
    s_ai.add_argument("--text", required=True)

    sub.add_parser("doctor", help="Check credentials, DB, and Graph API connectivity")

    args = p.parse_args()
    load_env()

    if args.cmd == "serve":
        init_db()
        srv = ThreadingHTTPServer((args.host, args.port), WebhookHandler)
        print(f"IG Automation UI: http://{args.host}:{args.port}/ | Webhook: /webhook/instagram")
        srv.serve_forever()
    elif args.cmd == "add-rule":
        add_rule(
            args.keyword,
            reply_comment=args.reply,
            dm_text=args.dm,
            use_ai=args.ai,
            match_type=args.match_type,
            media_id=args.media_id,
            media_label=args.media_label,
        )
        print(json.dumps(list_rules(), indent=2))
    elif args.cmd == "rules":
        print(json.dumps(list_rules(), indent=2))
    elif args.cmd == "poll":
        print(json.dumps(poll_recent_comments(limit_media=args.limit, dry_run=args.dry_run), indent=2))
    elif args.cmd == "test-ai":
        print(generate_ai_reply(args.text))
    elif args.cmd == "doctor":
        uid, _ = get_ig_credentials()
        init_db()
        has_secret = bool(os.environ.get("FACEBOOK_APP_SECRET", "").strip())
        has_verify = bool(os.environ.get("INSTAGRAM_WEBHOOK_VERIFY_TOKEN", "").strip())
        has_ai = bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())
        print(json.dumps({
            "ok": True,
            "ig_user_id": uid,
            "db": str(DB_PATH),
            "facebook_app_secret_set": has_secret,
            "webhook_verify_token_set": has_verify,
            "anthropic_api_key_set": has_ai,
            "rules_count": len(list_rules()),
        }, indent=2))


if __name__ == "__main__":
    main()
