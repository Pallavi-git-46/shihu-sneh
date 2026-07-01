import streamlit as st
import sqlite3

# =====================================================
# DATABASE CONNECTION
# =====================================================

conn = sqlite3.connect("shishu.db")

cursor = conn.cursor()

# =====================================================
# SESSION STATE
# =====================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# =====================================================
# LOGIN PAGE
# =====================================================

st.title("🔐 Login Page")

username = st.text_input("Username")

password = st.text_input(
    "Password",
    type="password"
)

if st.button("Login"):

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()

    if user:

        st.session_state.logged_in = True
        st.session_state.username = username

        st.success("✅ Login Successful")

    else:

        st.error("Invalid Username or Password")

# =====================================================
# LOGOUT
# =====================================================

if st.session_state.logged_in:

    st.success(f"Logged in as {st.session_state.username}")

    if st.button("Logout"):

        st.session_state.logged_in = False

        st.warning("Logged Out")