import streamlit as st
import sqlite3
import os
from datetime import date, datetime

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Shishu-Sneh",
    page_icon="👶",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── .env support (optional) ───────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── Database init ─────────────────────────────────────────────────────────────
import database  # runs init_db() on import

DB_PATH = os.environ.get("SHISHU_DB_PATH", "shishu.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

conn   = get_conn()
cursor = conn.cursor()

# ── Auth utils ────────────────────────────────────────────────────────────────
from modules.auth_utils import (
    hash_password, verify_password,
    check_password_strength, is_valid_email,
    generate_otp, otp_expiry_str, is_otp_valid,
)
from modules.email_service import send_otp

# ── Session defaults ──────────────────────────────────────────────────────────
_DEFAULTS = {
    "logged_in":    False,
    "page":         "login",
    "user_id":      None,
    "user_email":   "",
    "full_name":    "",
    "active_child": None,
    "language":     "en",
    "user_role":    "parent",
    # signup / forgot-pw flow
    "reg_email":    "",
    "reg_otp_sent": False,
    "reg_verified": False,
    "fp_step":      1,       # 1=enter email, 2=enter otp, 3=new password
    "fp_email":     "",
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Language selector ─────────────────────────────────────────────────────────
from modules.translations import t, LANGUAGE_OPTIONS

with st.sidebar:
    st.markdown("### 🌐 Language / भाषा / மொழி")
    lang_label = st.selectbox(
        "Select Language",
        list(LANGUAGE_OPTIONS.keys()),
        index=list(LANGUAGE_OPTIONS.values()).index(st.session_state.language),
        label_visibility="collapsed"
    )
    st.session_state.language = LANGUAGE_OPTIONS[lang_label]
    lang = st.session_state.language

    if st.session_state.logged_in:
        st.divider()
        st.markdown(f"👤 **{st.session_state.full_name or st.session_state.user_email}**")
        st.caption(f"📧 {st.session_state.user_email}")
        if st.session_state.user_role == "admin":
            st.markdown("🛡️ Administrator")
            if st.button("🛡️ Admin Panel", key="sidebar_admin"):
                st.session_state.page = "admin"
                st.rerun()
        if st.button("🚪 Logout", key="sidebar_logout", type="primary"):
            _logout()

def _logout():
    for k in list(_DEFAULTS.keys()):
        st.session_state[k] = _DEFAULTS[k]
    st.session_state.page = "login"
    st.rerun()

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');

*, body, .main { font-family: 'Nunito', sans-serif !important; }
.main { background: #f8f4ff !important; }
[data-testid="stSidebar"] { background: #1a1040 !important; }
[data-testid="stSidebar"] * { color: #e8e0ff !important; }
[data-testid="stSidebar"] select { background: #2d1f6e !important; }

.hero-card {
    background: linear-gradient(135deg, #6c3de0 0%, #c84b8f 60%, #f97316 100%);
    color: white; padding: 36px 40px; border-radius: 24px;
    margin-bottom: 28px; position: relative; overflow: hidden;
}
.hero-card::before {
    content: ''; position: absolute; top: -60px; right: -60px;
    width: 200px; height: 200px; background: rgba(255,255,255,0.08); border-radius: 50%;
}
.hero-card h1 { font-size: 32px; font-weight: 800; margin: 0 0 8px 0; }
.hero-card p  { font-size: 16px; opacity: 0.9; margin: 0; }

.auth-card {
    max-width: 480px; margin: 32px auto; background: white;
    border-radius: 24px; padding: 40px 44px;
    box-shadow: 0 8px 40px rgba(108,61,224,.14);
}
.auth-card h2 { color: #6c3de0; font-size: 26px; font-weight: 800; margin-bottom: 4px; }
.auth-card p  { color: #888; margin-bottom: 20px; font-size: 14px; }

.step-badge {
    display:inline-block; background:#ede7ff; color:#6c3de0;
    border-radius:20px; padding:4px 14px; font-size:13px; font-weight:700;
    margin-bottom:12px;
}

.feature-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin:20px 0; }
.feat-card {
    background:white; border-radius:16px; padding:22px 20px; text-align:center;
    cursor:pointer; transition:all .2s; box-shadow:0 2px 12px rgba(0,0,0,.06);
    border:2px solid transparent;
}
.feat-card:hover { transform:translateY(-3px); box-shadow:0 6px 20px rgba(108,61,224,.15); border-color:#6c3de0; }
.feat-card .icon  { font-size:36px; margin-bottom:10px; }
.feat-card .label { font-size:14px; font-weight:700; color:#333; }

.child-card {
    background:linear-gradient(135deg,#ede7ff,#fce4ec); border-radius:18px;
    padding:20px 24px; margin-bottom:18px; border-left:5px solid #6c3de0;
}

.response-box {
    background:linear-gradient(135deg,#f0fdf4,#f0f9ff); border-radius:18px;
    padding:24px 28px; border-left:5px solid #22c55e; margin-top:20px;
    font-size:15px; line-height:1.8;
}

div[data-testid="stButton"] > button {
    border-radius:12px !important; font-weight:700 !important;
    font-family:'Nunito',sans-serif !important; transition:all .2s !important;
}
div[data-testid="stButton"] > button:hover { transform:translateY(-1px); }

div[data-testid="stTextInput"] > div > div > input,
div[data-testid="stTextArea"] textarea {
    border-radius:10px !important; border:2px solid #e0d6ff !important;
    font-family:'Nunito',sans-serif !important;
}
div[data-testid="stTextInput"] > div > div > input:focus,
div[data-testid="stTextArea"] textarea:focus {
    border-color:#6c3de0 !important; box-shadow:0 0 0 3px rgba(108,61,224,.1) !important;
}

.stTabs [data-baseweb="tab-list"] { gap:8px; }
.stTabs [data-baseweb="tab"] {
    border-radius:10px !important; font-weight:600 !important;
    font-family:'Nunito',sans-serif !important;
}
</style>
""", unsafe_allow_html=True)

# ── Helper ────────────────────────────────────────────────────────────────────
def calc_age_months(dob: str) -> int:
    d = datetime.strptime(dob, "%Y-%m-%d").date()
    today = date.today()
    return (today.year - d.year) * 12 + today.month - d.month


# ═══════════════════════════════════════════════════════════════════════════════
# LOGIN PAGE
# ═══════════════════════════════════════════════════════════════════════════════
if st.session_state.page == "login":
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("""
        <div class="auth-card">
            <div style="text-align:center;font-size:52px;margin-bottom:8px">👶</div>
            <h2 style="text-align:center">Shishu-Sneh</h2>
            <p style="text-align:center">Child Healthcare Monitoring System</p>
        </div>
        """, unsafe_allow_html=True)

        email    = st.text_input("📧 Email Address", key="li_email", placeholder="you@example.com")
        password = st.text_input("🔒 Password",      key="li_pw",    type="password", placeholder="••••••••")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔐 Login", key="login_btn", use_container_width=True, type="primary"):
                if not email or not password:
                    st.warning("Please enter email and password.")
                else:
                    cursor.execute(
                        "SELECT id, full_name, email, password_hash, role, is_verified FROM users WHERE email=?",
                        (email.strip().lower(),)
                    )
                    user = cursor.fetchone()
                    if not user:
                        st.error("❌ No account found with that email.")
                    elif not verify_password(password, user[3] or ""):
                        st.error("❌ Incorrect password.")
                    elif not user[5]:
                        st.warning("📧 Your email is not verified. Please verify to continue.")
                        st.session_state.reg_email = email.strip().lower()
                        st.session_state.page      = "verify_email"
                        st.rerun()
                    else:
                        st.session_state.logged_in  = True
                        st.session_state.user_id    = user[0]
                        st.session_state.full_name  = user[1] or ""
                        st.session_state.user_email = user[2]
                        st.session_state.user_role  = user[4] or "parent"
                        st.session_state.page = "admin" if user[4] == "admin" else "dashboard"
                        st.rerun()
        with c2:
            if st.button("✏️ Create Account", key="goto_signup", use_container_width=True):
                st.session_state.page = "signup"
                st.rerun()

        st.markdown("---")
        if st.button("🔑 Forgot Password?", key="goto_fp", use_container_width=True):
            st.session_state.fp_step  = 1
            st.session_state.fp_email = ""
            st.session_state.page     = "forgot_password"
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# SIGNUP PAGE
# ═══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "signup":
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("""
        <div style="text-align:center;padding:20px 0 10px">
            <div style="font-size:44px">📝</div>
            <h2 style="color:#6c3de0;font-weight:800">Create Account</h2>
            <p style="color:#888">Join Shishu-Sneh for smart child healthcare</p>
        </div>
        """, unsafe_allow_html=True)

        full_name = st.text_input("👤 Full Name",       key="su_name",  placeholder="Jane Doe")
        email     = st.text_input("📧 Email Address",   key="su_email", placeholder="you@example.com")
        password  = st.text_input("🔒 Password",        key="su_pw",    type="password")
        confirm   = st.text_input("🔒 Confirm Password",key="su_cpw",   type="password")

        # Password strength hint
        if password:
            ok, msg = check_password_strength(password)
            if ok:
                st.success(msg)
            else:
                st.warning(f"⚠️ {msg}")

        st.markdown("---")

        # ── OTP flow ──────────────────────────────────────────────────────────
        if st.session_state.get("reg_verified"):
            st.success("✅ Email verified!")
        else:
            otp_col1, otp_col2 = st.columns([3, 1])
            with otp_col1:
                otp_input = st.text_input("🔢 Enter OTP (sent to your email)", key="su_otp", max_chars=6)
            with otp_col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("📤 Send OTP", key="su_send_otp", use_container_width=True):
                    em = (email or "").strip().lower()
                    if not is_valid_email(em):
                        st.error("Please enter a valid email first.")
                    else:
                        otp = generate_otp()
                        expiry = otp_expiry_str(10)
                        st.session_state.reg_email   = em
                        st.session_state._su_otp_val  = otp
                        st.session_state._su_otp_exp  = expiry
                        st.session_state.reg_otp_sent = True
                        ok, msg = send_otp(em, otp, "registration")
                        if ok:
                            if "DEMO MODE" in msg:
                                st.info(msg)
                            else:
                                st.success(f"✅ OTP sent to {em}")
                        else:
                            st.error(f"❌ {msg}")

            if st.session_state.get("reg_otp_sent") and st.button("✔️ Verify OTP", key="su_verify_otp"):
                stored_otp    = st.session_state.get("_su_otp_val", "")
                stored_expiry = st.session_state.get("_su_otp_exp", "")
                if not is_otp_valid(stored_expiry):
                    st.error("⏰ OTP expired. Please request a new one.")
                elif otp_input.strip() == stored_otp:
                    st.session_state.reg_verified = True
                    st.success("✅ Email verified!")
                    st.rerun()
                else:
                    st.error("❌ Invalid OTP. Please try again.")

        st.markdown("---")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("✅ Create Account", key="create_acc", use_container_width=True, type="primary"):
                em = (email or "").strip().lower()
                errs = []
                if not full_name.strip():    errs.append("Full name is required.")
                if not is_valid_email(em):   errs.append("Invalid email address.")
                if not password:             errs.append("Password is required.")
                if password != confirm:      errs.append("Passwords do not match.")
                pw_ok, pw_msg = check_password_strength(password)
                if not pw_ok:                errs.append(pw_msg)
                if not st.session_state.get("reg_verified"):
                    errs.append("Please verify your email with OTP first.")

                if errs:
                    for e in errs:
                        st.error(f"❌ {e}")
                else:
                    cursor.execute("SELECT id FROM users WHERE email=?", (em,))
                    if cursor.fetchone():
                        st.error("❌ An account with this email already exists.")
                    else:
                        cursor.execute(
                            "INSERT INTO users (full_name, email, password_hash, role, is_verified) VALUES (?,?,?,?,?)",
                            (full_name.strip(), em, hash_password(password), "parent", 1)
                        )
                        conn.commit()
                        st.success("✅ Account created! You can now log in.")
                        # Clean up signup state
                        for k in ["reg_email","reg_otp_sent","reg_verified","_su_otp_val","_su_otp_exp"]:
                            st.session_state.pop(k, None)
                        st.session_state.page = "login"
                        st.rerun()
        with c2:
            if st.button("⬅ Back to Login", key="back_login", use_container_width=True):
                for k in ["reg_email","reg_otp_sent","reg_verified","_su_otp_val","_su_otp_exp"]:
                    st.session_state.pop(k, None)
                st.session_state.page = "login"
                st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# EMAIL VERIFICATION PAGE (redirect when unverified user tries to log in)
# ═══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "verify_email":
    _, col, _ = st.columns([1, 2, 1])
    with col:
        em = st.session_state.get("reg_email", "")
        st.markdown(f"""
        <div style="text-align:center;padding:20px 0">
            <div style="font-size:52px">📧</div>
            <h2 style="color:#6c3de0;font-weight:800">Verify Your Email</h2>
            <p style="color:#888">We need to verify <strong>{em}</strong></p>
        </div>
        """, unsafe_allow_html=True)

        otp_input = st.text_input("🔢 Enter OTP", key="ve_otp", max_chars=6)

        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("📤 Send / Resend OTP", key="ve_send", use_container_width=True):
                if not em:
                    st.error("Email not found. Please go back to login.")
                else:
                    otp    = generate_otp()
                    expiry = otp_expiry_str(10)
                    st.session_state._ve_otp_val = otp
                    st.session_state._ve_otp_exp = expiry
                    ok, msg = send_otp(em, otp, "registration")
                    if ok:
                        st.success("✅ OTP sent!" if "DEMO" not in msg else "")
                        if "DEMO MODE" in msg:
                            st.info(msg)
                    else:
                        st.error(f"❌ {msg}")
        with c2:
            if st.button("✔️ Verify", key="ve_verify", use_container_width=True, type="primary"):
                stored_otp    = st.session_state.get("_ve_otp_val", "")
                stored_expiry = st.session_state.get("_ve_otp_exp", "")
                if not is_otp_valid(stored_expiry):
                    st.error("⏰ OTP expired. Please request a new one.")
                elif otp_input.strip() == stored_otp:
                    cursor.execute("UPDATE users SET is_verified=1 WHERE email=?", (em,))
                    conn.commit()
                    st.success("✅ Email verified! You can now log in.")
                    st.session_state.page = "login"
                    st.rerun()
                else:
                    st.error("❌ Invalid OTP.")
        with c3:
            if st.button("⬅ Back to Login", key="ve_back", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# FORGOT PASSWORD
# ═══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "forgot_password":
    _, col, _ = st.columns([1, 2, 1])
    with col:
        step = st.session_state.get("fp_step", 1)

        st.markdown(f"""
        <div style="text-align:center;padding:20px 0 10px">
            <div style="font-size:44px">🔑</div>
            <h2 style="color:#6c3de0;font-weight:800">Forgot Password</h2>
        </div>
        <div class="step-badge">Step {step} of 3</div>
        """, unsafe_allow_html=True)

        # ── Step 1: Enter email ───────────────────────────────────────────────
        if step == 1:
            st.markdown("**Enter your registered email address:**")
            fp_email = st.text_input("📧 Email", key="fp_em_input", placeholder="you@example.com")
            if st.button("📤 Send OTP", key="fp_send", use_container_width=True, type="primary"):
                em = (fp_email or "").strip().lower()
                if not is_valid_email(em):
                    st.error("Please enter a valid email address.")
                else:
                    cursor.execute("SELECT id FROM users WHERE email=? AND is_verified=1", (em,))
                    if not cursor.fetchone():
                        st.error("❌ No verified account found with that email.")
                    else:
                        otp    = generate_otp()
                        expiry = otp_expiry_str(10)
                        cursor.execute(
                            "UPDATE users SET otp_code=?, otp_expiry=? WHERE email=?",
                            (otp, expiry, em)
                        )
                        conn.commit()
                        ok, msg = send_otp(em, otp, "reset")
                        if ok:
                            st.session_state.fp_email = em
                            st.session_state.fp_step  = 2
                            if "DEMO MODE" in msg:
                                st.info(msg)
                            st.rerun()
                        else:
                            st.error(f"❌ {msg}")

        # ── Step 2: Verify OTP ────────────────────────────────────────────────
        elif step == 2:
            em = st.session_state.get("fp_email", "")
            st.markdown(f"Enter the OTP sent to **{em}**")
            otp_in = st.text_input("🔢 OTP", key="fp_otp_in", max_chars=6)

            c1, c2 = st.columns(2)
            with c1:
                if st.button("✔️ Verify OTP", key="fp_verify", use_container_width=True, type="primary"):
                    cursor.execute("SELECT otp_code, otp_expiry FROM users WHERE email=?", (em,))
                    row = cursor.fetchone()
                    if not row or not row[0]:
                        st.error("No OTP found. Please restart.")
                    elif not is_otp_valid(row[1]):
                        st.error("⏰ OTP expired. Please go back and resend.")
                    elif otp_in.strip() == row[0]:
                        st.session_state.fp_step = 3
                        st.rerun()
                    else:
                        st.error("❌ Invalid OTP.")
            with c2:
                if st.button("🔄 Resend OTP", key="fp_resend", use_container_width=True):
                    st.session_state.fp_step = 1
                    st.rerun()

        # ── Step 3: New password ──────────────────────────────────────────────
        elif step == 3:
            st.markdown("**Set your new password:**")
            new_pw  = st.text_input("🔒 New Password",     key="fp_npw",  type="password")
            conf_pw = st.text_input("🔒 Confirm Password", key="fp_cpw",  type="password")
            if new_pw:
                ok, msg = check_password_strength(new_pw)
                if ok:   st.success(msg)
                else:    st.warning(f"⚠️ {msg}")

            if st.button("✅ Reset Password", key="fp_reset", use_container_width=True, type="primary"):
                pw_ok, pw_msg = check_password_strength(new_pw)
                if not pw_ok:
                    st.error(f"❌ {pw_msg}")
                elif new_pw != conf_pw:
                    st.error("❌ Passwords do not match.")
                else:
                    em = st.session_state.get("fp_email", "")
                    cursor.execute(
                        "UPDATE users SET password_hash=?, otp_code=NULL, otp_expiry=NULL WHERE email=?",
                        (hash_password(new_pw), em)
                    )
                    conn.commit()
                    st.success("✅ Password reset successfully! Please log in.")
                    st.session_state.fp_step  = 1
                    st.session_state.fp_email = ""
                    st.session_state.page     = "login"
                    st.rerun()

        st.markdown("---")
        if st.button("⬅ Back to Login", key="fp_back", use_container_width=True):
            st.session_state.fp_step = 1
            st.session_state.page   = "login"
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "dashboard":
    greeting_emoji = "🌅" if datetime.now().hour < 12 else ("☀️" if datetime.now().hour < 17 else "🌙")
    name_display   = st.session_state.full_name or st.session_state.user_email

    st.markdown(f"""
    <div class="hero-card">
        <h1>{greeting_emoji} {t("welcome")}, {name_display}!</h1>
        <p>👶 Shishu-Sneh — Smart healthcare for your little one</p>
    </div>
    """, unsafe_allow_html=True)

    col_main, col_side = st.columns([3, 1])
    with col_main:
        st.subheader(f"👶 {t('select_child')}")
        cursor.execute("SELECT * FROM children WHERE user_id=?", (st.session_state.user_id,))
        children  = cursor.fetchall()
        child_map = {c[2]: c for c in children}

        if children:
            child_names = list(child_map.keys())
            selected = st.selectbox("", child_names, key="child_sel", label_visibility="collapsed")
            if st.button(f"🎈 {t('load_child')}", key="load_ch", type="primary"):
                st.session_state.active_child = child_map[selected]
                st.success(f"✅ {selected} loaded!")
                st.balloons()
        else:
            st.warning(f"⚠ {t('no_children')}")

    with col_side:
        if st.session_state.active_child:
            child = st.session_state.active_child
            cursor.execute("SELECT COUNT(*) FROM vaccination_records WHERE child_id=? AND status='done'", (child[0],))
            vdone = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM vaccination_records WHERE child_id=?", (child[0],))
            vtotal = cursor.fetchone()[0]
            if vtotal > 0:
                st.metric("💉 Vaccination", f"{vdone}/{vtotal}")
                st.progress(vdone / vtotal)

    if st.session_state.active_child:
        child = st.session_state.active_child
        child_id, child_name, dob, gender = child[0], child[2], child[3], child[4]
        age_months = calc_age_months(dob)
        st.markdown(f"""
        <div class="child-card">
            <div style="display:flex;gap:20px;flex-wrap:wrap;align-items:center">
                <span style="font-size:40px">🧒</span>
                <div>
                    <div style="font-size:22px;font-weight:800;color:#6c3de0">{child_name}</div>
                    <div style="color:#666;font-size:14px">
                        🎂 {dob} &nbsp;|&nbsp; 📅 {age_months} months &nbsp;|&nbsp; ⚧ {gender}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        cursor.execute("SELECT MAX(month_number) FROM growth_records WHERE child_id=?", (child_id,))
        latest = cursor.fetchone()[0]
        if latest is None:
            st.warning(f"⚠ Month 1 {t('pending_update')}")
        elif latest < age_months:
            st.warning(f"⚠ Month {latest+1} {t('pending_update')}")
        else:
            st.success(f"✅ {t('growth_up_to_date')}")

    st.divider()
    st.subheader(f"🌟 {t('explore_features')}")
    features = [
        ("👶", t("add_child"),       "child_profile"),
        ("📈", t("growth_tracker"),  "growth_tracker"),
        ("💉", t("vaccination"),     "vaccination"),
        ("🤖", t("ai_suggestions"),  "ai_suggestions"),
        ("📊", t("analytics"),       "analytics"),
        ("📜", t("history"),         "history"),
    ]
    cols = st.columns(3)
    for i, (icon, label, page) in enumerate(features):
        with cols[i % 3]:
            if st.button(f"{icon} {label}", key=f"feat_{page}", use_container_width=True):
                st.session_state.page = page
                st.rerun()

    if st.session_state.user_role == "admin":
        st.divider()
        if st.button("🛡️ Admin Panel", key="dash_admin", use_container_width=True, type="secondary"):
            st.session_state.page = "admin"
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# MODULE ROUTING
# ═══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "child_profile":
    from modules.child_profile import show_page; show_page()
elif st.session_state.page == "growth_tracker":
    from modules.growth_tracker import show_page; show_page()
elif st.session_state.page == "vaccination":
    from modules.vaccination import show_page; show_page()
elif st.session_state.page == "ai_suggestions":
    from modules.ai_suggestions import show_page; show_page()
elif st.session_state.page == "analytics":
    from modules.analytics import show_page; show_page()
elif st.session_state.page == "history":
    from modules.history import show_page; show_page()
elif st.session_state.page == "admin":
    from modules.admin import show_page; show_page()
else:
    st.session_state.page = "login"
    st.rerun()
