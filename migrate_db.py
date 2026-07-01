"""
One-time migration script: converts old username-based users to the new
email-based schema. Safe to run multiple times (idempotent).

Usage:
    python migrate_db.py
"""
import sqlite3
import os
import sys

DB_PATH = os.environ.get("SHISHU_DB_PATH", "shishu.db")

def run():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}. Run the app first.")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    # Add new columns if missing
    safe_alter = lambda sql: c.execute(sql) if True else None
    for col, sql in [
        ("full_name",     "ALTER TABLE users ADD COLUMN full_name TEXT"),
        ("email",         "ALTER TABLE users ADD COLUMN email TEXT"),
        ("password_hash", "ALTER TABLE users ADD COLUMN password_hash TEXT"),
        ("role",          "ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'parent'"),
        ("is_verified",   "ALTER TABLE users ADD COLUMN is_verified INTEGER NOT NULL DEFAULT 0"),
        ("otp_code",      "ALTER TABLE users ADD COLUMN otp_code TEXT"),
        ("otp_expiry",    "ALTER TABLE users ADD COLUMN otp_expiry TEXT"),
        ("created_at",    "ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP"),
    ]:
        try:
            c.execute(sql)
            print(f"  Added column: {col}")
        except Exception:
            pass  # already exists

    # Migrate old plaintext passwords → hashed, email → username@shishu.local
    from modules.auth_utils import hash_password
    c.execute("SELECT id, username, password, email FROM users WHERE password_hash IS NULL OR password_hash = ''")
    rows = c.fetchall()
    for uid, username, plain_pw, old_email in rows:
        new_email = old_email or f"{username}@shishu.local"
        new_hash  = hash_password(plain_pw or "ChangeMe@1234")
        new_name  = username or "User"
        c.execute(
            "UPDATE users SET email=?, full_name=?, password_hash=?, is_verified=1 WHERE id=?",
            (new_email, new_name, new_hash, uid)
        )
        print(f"  Migrated user '{username}' → email '{new_email}'")

    conn.commit()
    conn.close()
    print("\n✅ Migration complete.")

if __name__ == "__main__":
    run()
