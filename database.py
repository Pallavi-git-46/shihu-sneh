import sqlite3
import os

DB_PATH = os.environ.get("SHISHU_DB_PATH", "shishu.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    # ── users ─────────────────────────────────────────────────────────────────
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name     TEXT NOT NULL,
        email         TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role          TEXT NOT NULL DEFAULT 'parent',
        is_verified   INTEGER NOT NULL DEFAULT 0,
        otp_code      TEXT,
        otp_expiry    TEXT,
        created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ── children ──────────────────────────────────────────────────────────────
    c.execute("""
    CREATE TABLE IF NOT EXISTS children (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id    INTEGER NOT NULL,
        child_name TEXT NOT NULL,
        dob        TEXT NOT NULL,
        gender     TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    # ── growth_records ────────────────────────────────────────────────────────
    c.execute("""
    CREATE TABLE IF NOT EXISTS growth_records (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id      INTEGER NOT NULL,
        month_number  INTEGER NOT NULL,
        weight        REAL,
        height        REAL,
        symptoms      TEXT,
        bmi           REAL,
        health_status TEXT,
        created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(child_id) REFERENCES children(id) ON DELETE CASCADE
    )
    """)

    # ── vaccination_records ───────────────────────────────────────────────────
    c.execute("""
    CREATE TABLE IF NOT EXISTS vaccination_records (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id     INTEGER NOT NULL,
        vaccine_name TEXT NOT NULL,
        given_date   TEXT,
        due_date     TEXT,
        status       TEXT NOT NULL DEFAULT 'pending',
        notes        TEXT,
        FOREIGN KEY(child_id) REFERENCES children(id) ON DELETE CASCADE
    )
    """)

    # ── indexes ───────────────────────────────────────────────────────────────
    c.execute("CREATE INDEX IF NOT EXISTS idx_users_email   ON users(email)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_children_user ON children(user_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_growth_child  ON growth_records(child_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_vacc_child    ON vaccination_records(child_id)")

    # ── migration: keep old username-based data alive ─────────────────────────
    # Add new columns to pre-existing DB that still uses the old schema
    _safe_alter(c, "users", "full_name",     "ALTER TABLE users ADD COLUMN full_name TEXT")
    _safe_alter(c, "users", "password_hash", "ALTER TABLE users ADD COLUMN password_hash TEXT")
    _safe_alter(c, "users", "is_verified",   "ALTER TABLE users ADD COLUMN is_verified INTEGER NOT NULL DEFAULT 0")
    _safe_alter(c, "users", "otp_code",      "ALTER TABLE users ADD COLUMN otp_code TEXT")
    _safe_alter(c, "users", "otp_expiry",    "ALTER TABLE users ADD COLUMN otp_expiry TEXT")
    _safe_alter(c, "users", "created_at",    "ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

    # Seed admin account (hashed password)
    from modules.auth_utils import hash_password
    c.execute("SELECT id FROM users WHERE email='admin@shishu.com'")
    if not c.fetchone():
        c.execute("""
            INSERT INTO users (full_name, email, password_hash, role, is_verified)
            VALUES (?,?,?,?,?)
        """, ("Administrator", "admin@shishu.com", hash_password("Admin@1234"), "admin", 1))

    conn.commit()
    conn.close()

def _safe_alter(cursor, table, col, sql):
    try:
        cursor.execute(sql)
    except Exception:
        pass

init_db()
