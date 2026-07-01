"""
OTP UI helpers (kept for backward-compatibility with any module that imports show_otp_form).
The actual OTP logic now lives in auth_utils + email_service.
"""
from modules.auth_utils import generate_otp, otp_expiry_str
from modules.email_service import send_otp

__all__ = ["generate_otp", "otp_expiry_str", "send_otp"]
