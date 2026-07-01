"""
Gmail SMTP email service for Shishu-Sneh.
Configure via .env or environment variables:
    SMTP_EMAIL    – your Gmail address
    SMTP_PASSWORD – Gmail App Password (not your Google account password)

If env vars are absent the service runs in DEMO mode:
  the OTP is shown in a Streamlit info box (safe for local development).
"""
import os
import smtplib
import traceback
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT     = 587
SMTP_EMAIL    = os.environ.get("SMTP_EMAIL", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")

_DEMO_MODE = not (SMTP_EMAIL and SMTP_PASSWORD)


def _build_otp_email(to_email: str, otp: str, purpose: str = "registration") -> MIMEMultipart:
    subject_map = {
        "registration": "Shishu-Sneh – Verify Your Email",
        "reset":        "Shishu-Sneh – Password Reset OTP",
    }
    subject = subject_map.get(purpose, "Shishu-Sneh – OTP")

    body_html = f"""
    <html><body style="font-family:Arial,sans-serif;background:#f8f4ff;padding:20px">
      <div style="max-width:480px;margin:auto;background:#fff;border-radius:16px;
                  padding:32px;box-shadow:0 4px 24px rgba(108,61,224,.12)">
        <div style="text-align:center;font-size:48px;margin-bottom:8px">👶</div>
        <h2 style="color:#6c3de0;text-align:center;margin-top:0">Shishu-Sneh</h2>
        <p style="color:#444">Your One-Time Password (OTP) for
          {'email verification' if purpose=='registration' else 'password reset'} is:</p>
        <div style="background:#ede7ff;border-radius:12px;padding:20px;
                    text-align:center;margin:20px 0">
          <span style="font-size:36px;font-weight:900;letter-spacing:8px;
                       color:#6c3de0">{otp}</span>
        </div>
        <p style="color:#888;font-size:13px">
          ⏰ This OTP expires in <strong>10 minutes</strong>.<br>
          If you didn't request this, ignore this email.
        </p>
        <hr style="border:none;border-top:1px solid #eee;margin:24px 0">
        <p style="color:#aaa;font-size:11px;text-align:center">
          Shishu-Sneh – Child Healthcare Monitoring System
        </p>
      </div>
    </body></html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = SMTP_EMAIL or "noreply@shishu.app"
    msg["To"]      = to_email
    msg.attach(MIMEText(body_html, "html"))
    return msg


def send_otp(to_email: str, otp: str, purpose: str = "registration") -> tuple[bool, str]:
    """
    Send OTP email.
    Returns (success: bool, message: str).
    In DEMO mode returns (True, demo_message) and does NOT send a real email.
    """
    if _DEMO_MODE:
        demo_msg = (
            f"📧 **DEMO MODE** – No SMTP credentials found in environment.\n\n"
            f"OTP for `{to_email}` → **{otp}**\n\n"
            f"_(Set SMTP_EMAIL and SMTP_PASSWORD in your .env file to send real emails.)_"
        )
        return True, demo_msg

    try:
        msg = _build_otp_email(to_email, otp, purpose)
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.sendmail(SMTP_EMAIL, to_email, msg.as_string())
        return True, f"OTP sent to {to_email}"
    except smtplib.SMTPAuthenticationError:
        return False, "SMTP authentication failed. Check your SMTP_EMAIL and SMTP_PASSWORD."
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {e}"
    except Exception:
        return False, f"Unexpected error: {traceback.format_exc(limit=2)}"
