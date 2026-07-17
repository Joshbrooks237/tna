"""SQLite database setup and helpers.

Uses the stdlib sqlite3 module for full control and zero heavy ORM
dependencies. The database file lives next to the backend so all case
data stays local and private.
"""
import os
import sqlite3
from contextlib import contextmanager

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.join(DATA_DIR, "uploads"), exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "case.db")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    stored_path TEXT NOT NULL,
    doc_type TEXT DEFAULT 'other',
    mime_type TEXT,
    ocr_used INTEGER DEFAULT 0,
    extracted_text TEXT,
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER,
    fact TEXT NOT NULL,
    category TEXT,            -- date, name, address, amount, deadline, legal_ref, phrase, signature
    source TEXT,
    confidence TEXT DEFAULT 'medium',   -- high, medium, low
    needs_verification INTEGER DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS timeline_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_date TEXT,
    event TEXT NOT NULL,
    document_id INTEGER,
    document_source TEXT,
    confidence TEXT DEFAULT 'medium',
    status TEXT DEFAULT 'confirmed',   -- confirmed, recollection, unknown
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS legal_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    citation TEXT,
    category TEXT,
    summary TEXT,
    relevance TEXT,
    uncertainty TEXT,
    source_url TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_key TEXT NOT NULL,
    agent_name TEXT NOT NULL,
    content TEXT NOT NULL,
    is_red_team INTEGER DEFAULT 0,
    model_used TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS case_meta (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE TABLE IF NOT EXISTS actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT DEFAULT 'gather',   -- gather, verify, legal, logistics, negotiate, attorney
    notes TEXT,
    priority TEXT DEFAULT 'medium',   -- high, medium, low
    status TEXT DEFAULT 'todo',       -- todo, doing, done, waiting
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);
"""

STARTER_TIMELINE = [
    (None, "Family began living in the rental home (~17 years ago)", "confirmed", "high",
     "User recollection — confirm exact move-in date if possible"),
    (None, "Original property owner passed away", "recollection", "medium",
     "Confirm date of death and how title transferred"),
    (None, "Ownership transferred to heirs (exact form of ownership unknown)", "unknown", "low",
     "Determine: individuals, estate, trust, or LLC"),
    (None, "Tenants received a termination notice with approximately 60 days notice",
     "recollection", "medium", "Confirm exact service date and stated vacate date"),
    (None, "Exact method of service of the termination notice (personal / posted / mailed)",
     "unknown", "low", None),
    (None, "Whether AB 1482 exemption notice was ever properly delivered",
     "unknown", "low", None),
    (None, "Whether the home is covered by AB 1482 or exempt",
     "unknown", "low", None),
    (None, "Whether relocation assistance may apply",
     "unknown", "low", None),
    (None, "Whether any local Ventura County / city ordinance adds protections",
     "unknown", "low", None),
]


def init_db():
    with db() as conn:
        conn.executescript(SCHEMA)
        # seed legal entries once
        cur = conn.execute("SELECT COUNT(*) AS c FROM legal_entries")
        if cur.fetchone()["c"] == 0:
            from .legal_seed import LEGAL_SEED
            conn.executemany(
                """INSERT INTO legal_entries
                   (title, citation, category, summary, relevance, uncertainty, source_url)
                   VALUES (?,?,?,?,?,?,?)""",
                LEGAL_SEED,
            )
        # seed default case meta
        defaults = {
            "case_title": "Tenant Rights Case — Ventura County, CA",
            "location": "Ventura County, California",
            "tenancy_length": "Approximately 17 years",
            "situation": (
                "Original owner passed away; ownership transferred to heirs. "
                "Tenants received a termination notice with ~60 days notice. "
                "Questions exist about compliance with California tenant protection laws."
            ),
            "goal": (
                "Understand additional rights, possible additional time, relocation "
                "assistance eligibility, negotiation options, and whether documentation "
                "errors matter. The family is not trying to avoid moving."
            ),
        }
        for k, v in defaults.items():
            conn.execute(
                "INSERT OR IGNORE INTO case_meta (key, value) VALUES (?, ?)", (k, v)
            )
        # seed starter timeline once (only on empty timeline)
        if conn.execute("SELECT COUNT(*) AS c FROM timeline_events").fetchone()["c"] == 0:
            for event_date, event, status, confidence, source in STARTER_TIMELINE:
                conn.execute(
                    "INSERT INTO timeline_events "
                    "(event_date, event, document_source, confidence, status) "
                    "VALUES (?,?,?,?,?)",
                    (event_date, event, source, confidence, status),
                )
        # seed actions checklist once
        if conn.execute("SELECT COUNT(*) AS c FROM actions").fetchone()["c"] == 0:
            from .actions_seed import ACTIONS_SEED
            conn.executemany(
                "INSERT INTO actions (title, category, notes, priority) VALUES (?,?,?,?)",
                ACTIONS_SEED,
            )
