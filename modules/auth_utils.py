"""
Authentication utilities for Shishu-Sneh.
Uses PBKDF2-HMAC-SHA256 for password hashing (no third-party deps required).
"""
import hashlib
import hmac
import os
import re
import random
import string
from datetime import datetime, timedelta


# ── Password hashing ──────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    """Return a salted PBKDF2-SHA256 hash in hex format: <salt>$<hash>"""
    salt = os.urandom(16).hex()
    key  = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260_000)
    return f"{salt}${key.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time comparison of password against stored hash."""
    try:
        salt, key_hex = stored_hash.split("$", 1)
        expected = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260_000)
        return hmac.compare_digest(expected.hex(), key_hex)
    except Exception:
        return False


# ── Password strength ─────────────────────────────────────────────────────────

def check_password_strength(password: str) -> tuple[bool, str]:
    """Returns (ok, message). ok is True only when all rules pass."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?]", password):
        return False, "Password must contain at least one special character."
    return True, "Strong password ✅"


# ── Email validation ──────────────────────────────────────────────────────────

def is_valid_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


# ── OTP generation ────────────────────────────────────────────────────────────

def generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


def otp_expiry_str(minutes: int = 10) -> str:
    return (datetime.now() + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M:%S")


def is_otp_valid(otp_expiry_str_val: str) -> bool:
    try:
        expiry = datetime.strptime(otp_expiry_str_val, "%Y-%m-%d %H:%M:%S")
        return datetime.now() < expiry
    except Exception:
        return False
