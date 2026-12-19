"""SQLite storage layer for Web Wizard research (research/research.db)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH_DIR = ROOT / "research"
DB_PATH = RESEARCH_DIR / "research.db"
INBOX_DIR = RESEARCH_DIR / "inbox"
INBOX_REELS_DIR = INBOX_DIR / "reels"
TEARDOWNS_DIR = RESEARCH_DIR / "teardowns"
SHEETS_DIR = TEARDOWNS_DIR / "sheets"
TRANSCRIPTS_DIR = TEARDOWNS_DIR / "transcripts"
DNA_DIR = RESEARCH_DIR / "dna"


def get_conn(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    init_schema(conn)
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,            -- 'ig_saved' | 'viral_research' | 'local_reference'
            platform TEXT NOT NULL,          -- 'instagram' | 'youtube' | 'other'
            url TEXT,
            shortcode TEXT UNIQUE,
            creator_handle TEXT,
            collection_name TEXT,
            title TEXT,
            caption TEXT,
            hashtags TEXT,                   -- JSON array string
            post_type TEXT,                  -- 'reel' | 'short' | 'video' | 'post' | 'carousel'
            saved_order INTEGER,
            saved_at TEXT,
            view_count INTEGER,
            like_count INTEGER,
            account_median INTEGER,
            outlier_score REAL,
            niche TEXT,
            video_path TEXT,
            contact_sheet_path TEXT,
            transcript_path TEXT,
            status TEXT DEFAULT 'pending',
            fetched_at TEXT DEFAULT (datetime('now')),
            raw_json TEXT
        );

        CREATE TABLE IF NOT EXISTS teardowns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL UNIQUE REFERENCES posts(id) ON DELETE CASCADE,
            duration_sec REAL,
            width INTEGER,
            height INTEGER,
            fps REAL,
            cuts_count INTEGER,
            cuts_per_min REAL,
            word_count INTEGER,
            words_per_min REAL,
            hook_text TEXT,
            cta_text TEXT,
            visual_style TEXT,
            caption_style TEXT,
            transcript_text TEXT,
            analyzed_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS account_performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT NOT NULL,
            post_url TEXT,
            shortcode TEXT,
            caption TEXT,
            published_at TEXT,
            views INTEGER,
            reach INTEGER,
            likes INTEGER,
            comments INTEGER,
            shares INTEGER,
            saves INTEGER,
            avg_watch_sec REAL,
            imported_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS reel_dna (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL UNIQUE REFERENCES posts(id) ON DELETE CASCADE,
            shortcode TEXT UNIQUE,
            hook_type TEXT,
            method_primary TEXT,
            wpm REAL,
            cuts_per_min REAL,
            dna_json_path TEXT,
            dna_md_path TEXT,
            dna_json TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        """
    )
    conn.commit()


def upsert_post(conn: sqlite3.Connection, **fields: object) -> int:
    shortcode = fields.get("shortcode")
    if not shortcode:
        raise ValueError("shortcode is required for upsert_post")

    if "hashtags" in fields and isinstance(fields["hashtags"], (list, tuple)):
        fields["hashtags"] = json.dumps(list(fields["hashtags"]), ensure_ascii=False)
    if "raw_json" in fields and isinstance(fields["raw_json"], (dict, list)):
        fields["raw_json"] = json.dumps(fields["raw_json"], ensure_ascii=False)

    existing = conn.execute("SELECT id FROM posts WHERE shortcode = ?", (shortcode,)).fetchone()
    if existing:
        post_id = int(existing["id"])
        updates = {k: v for k, v in fields.items() if k != "shortcode" and v is not None}
        if updates:
            cols = ", ".join(f"{k} = ?" for k in updates)
            conn.execute(f"UPDATE posts SET {cols} WHERE id = ?", [*updates.values(), post_id])
            conn.commit()
        return post_id

    cols = ", ".join(fields.keys())
    placeholders = ", ".join("?" for _ in fields)
    cur = conn.execute(f"INSERT INTO posts ({cols}) VALUES ({placeholders})", list(fields.values()))
    conn.commit()
    return int(cur.lastrowid)


def upsert_teardown(conn: sqlite3.Connection, post_id: int, **fields: object) -> int:
    existing = conn.execute("SELECT id FROM teardowns WHERE post_id = ?", (post_id,)).fetchone()
    if existing:
        td_id = int(existing["id"])
        if fields:
            cols = ", ".join(f"{k} = ?" for k in fields)
            conn.execute(
                f"UPDATE teardowns SET {cols}, analyzed_at = datetime('now') WHERE id = ?",
                [*fields.values(), td_id],
            )
            conn.commit()
        return td_id

    data = {"post_id": post_id, **fields}
    cols = ", ".join(data.keys())
    placeholders = ", ".join("?" for _ in data)
    cur = conn.execute(f"INSERT INTO teardowns ({cols}) VALUES ({placeholders})", list(data.values()))
    conn.commit()
    return int(cur.lastrowid)


def upsert_dna(conn: sqlite3.Connection, post_id: int, **fields: object) -> int:
    if "dna_json" in fields and isinstance(fields["dna_json"], (dict, list)):
        fields["dna_json"] = json.dumps(fields["dna_json"], ensure_ascii=False)
    existing = conn.execute("SELECT id FROM reel_dna WHERE post_id = ?", (post_id,)).fetchone()
    if existing:
        dna_id = int(existing["id"])
        if fields:
            cols = ", ".join(f"{k} = ?" for k in fields)
            conn.execute(f"UPDATE reel_dna SET {cols}, created_at = datetime('now') WHERE id = ?", [*fields.values(), dna_id])
            conn.commit()
        return dna_id
    data = {"post_id": post_id, **fields}
    cols = ", ".join(data.keys())
    placeholders = ", ".join("?" for _ in data)
    cur = conn.execute(f"INSERT INTO reel_dna ({cols}) VALUES ({placeholders})", list(data.values()))
    conn.commit()
    return int(cur.lastrowid)
