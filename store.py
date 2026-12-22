"""SQLite storage for StudioFlow projects."""
import os
import sqlite3
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studioflow.db")

FIELDS = [
    "client", "title", "email", "goal", "audience", "needs", "budget",
    "welcome_sent", "contract_signed", "deposit_paid", "access_ready",
    "kickoff_date", "phase", "phase_approved", "revisions_used",
    "revision_limit", "price_pressure", "unclear", "slow_replies",
    "boundary", "free_work", "delivered_on", "testimonial",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client TEXT NOT NULL,
    title TEXT NOT NULL,
    email TEXT DEFAULT '',
    goal TEXT DEFAULT '',
    audience TEXT DEFAULT '',
    needs TEXT DEFAULT '',
    budget INTEGER DEFAULT 0,
    welcome_sent INTEGER DEFAULT 0,
    contract_signed INTEGER DEFAULT 0,
    deposit_paid INTEGER DEFAULT 0,
    access_ready INTEGER DEFAULT 0,
    kickoff_date TEXT DEFAULT '',
    phase INTEGER DEFAULT 1,
    phase_approved INTEGER DEFAULT 0,
    revisions_used INTEGER DEFAULT 0,
    revision_limit INTEGER DEFAULT 2,
    price_pressure INTEGER DEFAULT 0,
    unclear INTEGER DEFAULT 0,
    slow_replies INTEGER DEFAULT 0,
    boundary INTEGER DEFAULT 0,
    free_work INTEGER DEFAULT 0,
    delivered_on TEXT DEFAULT '',
    testimonial TEXT DEFAULT ''
);
"""


def connect(db_path=None):
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    with connect(db_path) as conn:
        conn.execute(SCHEMA)
        count = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        if count == 0:
            for demo in demo_projects():
                _insert(conn, demo)


def _insert(conn, data):
    cols = [f for f in FIELDS if f in data]
    sql = f"INSERT INTO projects ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})"
    cur = conn.execute(sql, [data[c] for c in cols])
    return cur.lastrowid


def create_project(data, db_path=None):
    with connect(db_path) as conn:
        conn.execute(SCHEMA)
        return _insert(conn, data)


def list_projects(db_path=None):
    with connect(db_path) as conn:
        conn.execute(SCHEMA)
        rows = conn.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def get_project(project_id, db_path=None):
    with connect(db_path) as conn:
        conn.execute(SCHEMA)
        row = conn.execute("SELECT * FROM projects WHERE id = ?",
                           (project_id,)).fetchone()
    return dict(row) if row else None


def update_project(project_id, changes, db_path=None):
    cols = [f for f in FIELDS if f in changes]
    if not cols:
        return
    assignments = ", ".join(f"{c} = ?" for c in cols)
    with connect(db_path) as conn:
        conn.execute(SCHEMA)
        conn.execute(f"UPDATE projects SET {assignments} WHERE id = ?",
                     [changes[c] for c in cols] + [project_id])


def demo_projects():
    today = date.today()
    return [
        {  # healthy project, mid-flight, waiting on sign-off
            "client": "Nour El-Din Bakery", "title": "Full brand identity",
            "email": "hello@nourbakery.example",
            "goal": "Look established enough to win supermarket shelf space",
            "audience": "Families buying weekly groceries",
            "needs": "print,social", "budget": 28000,
            "welcome_sent": 1, "contract_signed": 1, "deposit_paid": 1,
            "access_ready": 1, "kickoff_date": (today - timedelta(days=9)).isoformat(),
            "phase": 2, "phase_approved": 0, "revisions_used": 1, "revision_limit": 2,
        },
        {  # red flags piling up before any work starts
            "client": "QuickFix Mobile Repairs", "title": "Logo refresh",
            "email": "owner@quickfix.example",
            "goal": "", "audience": "", "needs": "", "budget": 6000,
            "welcome_sent": 1, "contract_signed": 0, "deposit_paid": 0,
            "access_ready": 0, "kickoff_date": "",
            "phase": 1, "phase_approved": 0, "revisions_used": 0, "revision_limit": 2,
            "price_pressure": 1, "unclear": 1, "free_work": 1,
        },
        {  # delivered: testimonial, referral, follow-ups, one fitting add-on
            "client": "Saffron Table Restaurant", "title": "Menu and brand refresh",
            "email": "manager@saffrontable.example",
            "goal": "Fill weekday lunch service", "audience": "Office workers nearby",
            "needs": "social,training", "budget": 34000,
            "welcome_sent": 1, "contract_signed": 1, "deposit_paid": 1,
            "access_ready": 1, "kickoff_date": (today - timedelta(days=40)).isoformat(),
            "phase": 3, "phase_approved": 1, "revisions_used": 2, "revision_limit": 2,
            "delivered_on": (today - timedelta(days=6)).isoformat(),
            "testimonial": "Lunch bookings doubled in the first month.",
        },
    ]
