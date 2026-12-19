"""Custom Instagram Auto-DM, Comment-Reply, and AI Agent automation (no Supabase required).
Uses Facebook Graph API (graph.facebook.com/v21.0) + SQLite (data/ig_automation.db) + Claude AI.
Supports per-Reel (media_id) rules, case-insensitive keywords, '*' any-comment mode, and AI replies."""
import hashlib
import hmac
import json
import os
import re
import sqlite3
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "ig_automation.db"
GRAPH_BASE = "https://graph.facebook.com/v21.0"


def load_env():
    """Load .env and fallback Meta secret from postiz-app/.env without printing secrets."""
    for env_file in (ROOT / ".env", ROOT / "postiz-app" / ".env"):
        if not env_file.exists():
            continue
        for line in env_file.read_text().splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v


def get_ig_credentials():
    """Return (ig_user_id, access_token) from .env or connected Postiz Integration table."""
    load_env()
    uid = os.environ.get("IG_USER_ID", "").strip()
    tok = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if uid and tok:
        return uid, tok

    iid = os.environ.get("POSTIZ_IG_INTEGRATION_ID", "").strip()
    if iid:
        row = subprocess.check_output(
            [
                "docker", "exec", "postiz-postgres", "psql",
                "-U", "postiz-user", "-d", "postiz-db-local", "-t", "-A", "-c",
                f"SELECT \"internalId\", token FROM \"Integration\" WHERE id = '{iid}' AND disabled = false;",
            ],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
        if "|" in row:
            ig_id, raw_tok = row.split("|", 1)
            return ig_id.strip(), raw_tok.split("___")[0].strip()

    raise RuntimeError("Missing IG_USER_ID/IG_ACCESS_TOKEN in .env and no active Postiz Instagram integration found.")


def init_db(db_path=DB_PATH):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    cols = [r[1] for r in conn.execute("PRAGMA table_info(rules)").fetchall()]
    if cols and "media_id" not in cols:
        # Migrate legacy rules table to support per-Reel (media_id, keyword) uniqueness
        conn.execute("ALTER TABLE rules RENAME TO rules_legacy")
        cols = []
    if not cols:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                media_id TEXT NOT NULL DEFAULT '*',
                media_label TEXT DEFAULT '',
                keyword TEXT NOT NULL,
                match_type TEXT NOT NULL DEFAULT 'contains',
                reply_comment TEXT DEFAULT '',
                dm_text TEXT DEFAULT '',
                use_ai INTEGER NOT NULL DEFAULT 0,
                enabled INTEGER NOT NULL DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(media_id, keyword)
            )
        """)
        legacy = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='rules_legacy'").fetchone()
        if legacy:
            conn.execute("""
                INSERT OR IGNORE INTO rules (media_id, media_label, keyword, match_type, reply_comment, dm_text, use_ai, enabled, created_at)
                SELECT '*', 'All Reels & Posts', keyword, match_type, reply_comment, dm_text, use_ai, enabled, created_at FROM rules_legacy
            """)
            conn.execute("DROP TABLE rules_legacy")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS processed_events (
            event_id TEXT PRIMARY KEY,
            event_type TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS interaction_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            media_id TEXT DEFAULT '',
            sender TEXT DEFAULT '',
            incoming_text TEXT DEFAULT '',
            matched_rule TEXT DEFAULT '',
            action_taken TEXT DEFAULT '',
            status TEXT NOT NULL,
            detail TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    log_cols = [r[1] for r in conn.execute("PRAGMA table_info(interaction_log)").fetchall()]
    if "media_id" not in log_cols:
        conn.execute("ALTER TABLE interaction_log ADD COLUMN media_id TEXT DEFAULT ''")
    conn.commit()
    return conn


def add_rule(keyword, reply_comment="", dm_text="", use_ai=False, match_type="contains", media_id="*", media_label="", db_path=DB_PATH):
    conn = init_db(db_path)
    mid = (media_id or "*").strip()
    label = media_label.strip() or ("All Reels & Posts" if mid == "*" else f"Reel {mid}")
    conn.execute(
        """
        INSERT INTO rules (media_id, media_label, keyword, match_type, reply_comment, dm_text, use_ai, enabled)
        VALUES (?, ?, ?, ?, ?, ?, ?, 1)
        ON CONFLICT(media_id, keyword) DO UPDATE SET
            media_label=excluded.media_label,
            match_type=excluded.match_type,
            reply_comment=excluded.reply_comment,
            dm_text=excluded.dm_text,
            use_ai=excluded.use_ai,
            enabled=1
        """,
        (mid, label, keyword.strip().lower(), match_type, reply_comment, dm_text, 1 if use_ai else 0),
    )
    conn.commit()
    conn.close()


def list_rules(db_path=DB_PATH):
    conn = init_db(db_path)
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute("SELECT * FROM rules ORDER BY id DESC").fetchall()]
    conn.close()
    return rows


def toggle_rule(rule_id, enabled, db_path=DB_PATH):
    conn = init_db(db_path)
    conn.execute("UPDATE rules SET enabled = ? WHERE id = ?", (1 if enabled else 0, int(rule_id)))
    conn.commit()
    conn.close()


def delete_rule(rule_id, db_path=DB_PATH):
    conn = init_db(db_path)
    conn.execute("DELETE FROM rules WHERE id = ?", (int(rule_id),))
    conn.commit()
    conn.close()


def _match_in_subset(text_lower, subset):
    wildcard = None
    for r in subset:
        kw = r["keyword"].lower()
        if kw == "*":
            wildcard = r
            continue
        if r["match_type"] == "exact" and text_lower == kw:
            return r
        if r["match_type"] == "regex" and re.search(kw, text_lower):
            return r
        if r["match_type"] == "contains" and kw in text_lower:
            return r
    return wildcard


def match_rule(text, media_id="*", db_path=DB_PATH):
    """Match specific media_id rules first (keyword before '*'), then global '*' rules."""
    t = (text or "").strip().lower()
    rules = [r for r in list_rules(db_path) if r["enabled"]]
    if media_id and media_id != "*":
        specific = [r for r in rules if r.get("media_id") == media_id]
        hit = _match_in_subset(t, specific)
        if hit:
            return hit
    global_rules = [r for r in rules if r.get("media_id", "*") == "*"]
    return _match_in_subset(t, global_rules)


def verify_signature(raw_body: bytes, signature_header: str) -> bool:
    """Verify Meta X-Hub-Signature-256 using FACEBOOK_APP_SECRET."""
    load_env()
    secret = os.environ.get("FACEBOOK_APP_SECRET", "").strip()
    if not secret or not signature_header or not signature_header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header.strip())


def _graph_request(path, params=None, json_body=None, method="GET", token=None):
    if token is None:
        _, token = get_ig_credentials()
    q = {"access_token": token}
    if params and method == "GET":
        q.update(params)
    url = f"{GRAPH_BASE}/{path.lstrip('/')}?{urllib.parse.urlencode(q)}"
    data = None
    headers = {}
    if json_body is not None:
        data = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    elif params and method == "POST":
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Graph API {e.code}: {e.read().decode()[:300]}") from e


def list_ig_media(limit=15):
    """Fetch recent Instagram Reels and posts for the Reel selector UI."""
    ig_uid, tok = get_ig_credentials()
    res = _graph_request(
        f"{ig_uid}/media",
        params={"fields": "id,caption,media_type,media_product_type,timestamp,permalink", "limit": limit},
        token=tok,
    )
    return res.get("data", [])


def generate_ai_reply(incoming_text, context="Instagram DM/comment for @followkar.ai"):
    """Generate a short, natural reply using Anthropic Claude (ANTHROPIC_API_KEY in .env)."""
    load_env()
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return "Thanks for reaching out! Check out https://www.web-wizard.in or reply here if you need help."
    payload = {
        "model": "claude-haiku-4-5-20251001",
        "max_tokens": 180,
        "system": (
            f"You are the helpful social media assistant for {context}. "
            "Reply in 1-2 short, friendly, natural sentences. No hashtags, no markdown, no robotic phrasing."
        ),
        "messages": [{"role": "user", "content": incoming_text}],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode(),
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    res = json.loads(urllib.request.urlopen(req, timeout=30).read())
    return "".join(b.get("text", "") for b in res.get("content", []) if b.get("type") == "text").strip()


def _already_processed(conn, event_id):
    row = conn.execute("SELECT 1 FROM processed_events WHERE event_id = ?", (event_id,)).fetchone()
    return row is not None


def _mark_processed(conn, event_id, event_type, media_id, sender, text, rule_kw, action, status, detail=""):
    conn.execute(
        "INSERT OR IGNORE INTO processed_events (event_id, event_type) VALUES (?, ?)",
        (event_id, event_type),
    )
    conn.execute(
        """INSERT INTO interaction_log
           (event_id, event_type, media_id, sender, incoming_text, matched_rule, action_taken, status, detail)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (event_id, event_type, media_id, sender, text[:500], rule_kw, action, status, detail[:500]),
    )
    conn.commit()


def _get_page_token(ig_uid, user_token):
    """Find the Page Access Token linked to ig_uid for /me/messages Comment-to-DM."""
    try:
        accts = _graph_request("me/accounts", params={"fields": "id,access_token,instagram_business_account"}, token=user_token)
        for p in accts.get("data", []):
            if (p.get("instagram_business_account") or {}).get("id") == ig_uid and p.get("access_token"):
                return p["access_token"]
    except Exception:
        pass
    return user_token


def process_comment(comment_id, text, media_id="*", sender_id="", sender_username="", parent_id="", dry_run=False, db_path=DB_PATH):
    """Handle one Instagram comment on a specific Reel/post: reply publicly and/or send Comment-to-DM."""
    ig_uid, tok = get_ig_credentials()
    conn = init_db(db_path)
    try:
        if _already_processed(conn, comment_id):
            return {"status": "skipped", "reason": "already_processed"}
        if parent_id:
            _mark_processed(conn, comment_id, "comment", media_id, sender_username or sender_id, text, "", "none", "skipped", "reply_not_top_level")
            return {"status": "skipped", "reason": "reply_not_top_level"}
        if sender_id == ig_uid or sender_username == "followkar.ai":
            _mark_processed(conn, comment_id, "comment", media_id, sender_username or sender_id, text, "", "none", "skipped", "own_comment")
            return {"status": "skipped", "reason": "own_comment"}

        rule = match_rule(text, media_id=media_id, db_path=db_path)
        if not rule:
            return {"status": "ignored", "reason": "no_matching_rule"}

        reply_comment = rule["reply_comment"]
        dm_text = rule["dm_text"]
        if rule["use_ai"]:
            ai_msg = generate_ai_reply(text, context="Instagram comment reply for @followkar.ai")
            if not dm_text and not reply_comment:
                reply_comment = ai_msg
            elif not dm_text:
                dm_text = ai_msg

        actions = []
        if dry_run:
            return {"status": "dry_run", "media_id": rule["media_id"], "rule": rule["keyword"], "reply_comment": reply_comment, "dm_text": dm_text}

        if reply_comment:
            _graph_request(f"{comment_id}/replies", params={"message": reply_comment}, method="POST", token=tok)
            actions.append("comment_reply")
        if dm_text:
            page_tok = _get_page_token(ig_uid, tok)
            _graph_request(
                "me/messages",
                json_body={"recipient": {"comment_id": comment_id}, "message": {"text": dm_text}},
                method="POST",
                token=page_tok,
            )
            actions.append("comment_to_dm")

        _mark_processed(conn, comment_id, "comment", media_id, sender_username or sender_id, text, f"{rule['media_id']}:{rule['keyword']}", ",".join(actions), "sent")
        return {"status": "sent", "media_id": rule["media_id"], "rule": rule["keyword"], "actions": actions}
    except Exception as e:
        _mark_processed(conn, comment_id, "comment", media_id, sender_username or sender_id, text, "", "error", "error", str(e))
        return {"status": "error", "error": str(e)}
    finally:
        conn.close()


def process_dm(message_id, sender_id, text, is_echo=False, dry_run=False, db_path=DB_PATH):
    """Handle one incoming Instagram DM."""
    ig_uid, tok = get_ig_credentials()
    conn = init_db(db_path)
    try:
        if _already_processed(conn, message_id):
            return {"status": "skipped", "reason": "already_processed"}
        if is_echo or sender_id == ig_uid:
            _mark_processed(conn, message_id, "dm", "", sender_id, text, "", "none", "skipped", "own_echo")
            return {"status": "skipped", "reason": "own_echo"}

        rule = match_rule(text, media_id="*", db_path=db_path)
        if rule:
            rule_kw = rule["keyword"]
            reply_text = generate_ai_reply(text, context="Instagram DM for @followkar.ai") if rule["use_ai"] else rule["dm_text"]
        else:
            rule_kw = "ai_default"
            reply_text = generate_ai_reply(text, context="Instagram DM for @followkar.ai")

        if not reply_text:
            return {"status": "ignored", "reason": "empty_reply"}
        if dry_run:
            return {"status": "dry_run", "rule": rule_kw, "dm_text": reply_text}

        _graph_request(
            f"{ig_uid}/messages",
            json_body={"recipient": {"id": sender_id}, "message": {"text": reply_text}},
            method="POST",
            token=tok,
        )
        _mark_processed(conn, message_id, "dm", "", sender_id, text, rule_kw, "dm_reply", "sent")
        return {"status": "sent", "rule": rule_kw}
    except Exception as e:
        _mark_processed(conn, message_id, "dm", "", sender_id, text, "", "error", "error", str(e))
        return {"status": "error", "error": str(e)}
    finally:
        conn.close()


def handle_webhook_payload(payload, dry_run=False, db_path=DB_PATH):
    """Dispatch Meta Instagram webhook payload (comments with media_id + messaging DMs)."""
    results = []
    for entry in payload.get("entry", []):
        for ch in entry.get("changes", []):
            if ch.get("field") == "comments":
                val = ch.get("value", {})
                cid = val.get("id")
                txt = val.get("text", "")
                mid = (val.get("media") or {}).get("id", "*")
                frm = val.get("from", {})
                if cid:
                    results.append(process_comment(cid, txt, media_id=mid, sender_id=frm.get("id", ""), sender_username=frm.get("username", ""), parent_id=val.get("parent_id", ""), dry_run=dry_run, db_path=db_path))
        for msg_ev in entry.get("messaging", []):
            msg = msg_ev.get("message", {})
            mid = msg.get("mid")
            txt = msg.get("text", "")
            sender = msg_ev.get("sender", {}).get("id", "")
            if mid and txt:
                results.append(process_dm(mid, sender, txt, is_echo=bool(msg.get("is_echo")), dry_run=dry_run, db_path=db_path))
    return results


def poll_recent_comments(limit_media=5, dry_run=False, db_path=DB_PATH):
    """Poll recent Instagram media comments and process any matching new ones."""
    ig_uid, tok = get_ig_credentials()
    media = _graph_request(f"{ig_uid}/media", params={"fields": "id,caption,permalink", "limit": limit_media}, token=tok)
    results = []
    for m in media.get("data", []):
        comments = _graph_request(f"{m['id']}/comments", params={"fields": "id,text,username,from,timestamp"}, token=tok)
        for c in comments.get("data", []):
            frm = c.get("from", {})
            res = process_comment(
                c["id"],
                c.get("text", ""),
                media_id=m["id"],
                sender_id=frm.get("id", ""),
                sender_username=c.get("username") or frm.get("username", ""),
                dry_run=dry_run,
                db_path=db_path,
            )
            results.append({"media_id": m["id"], "comment_id": c["id"], "text": c.get("text", ""), **res})
    return results
