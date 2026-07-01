import streamlit as st
import sqlite3

conn = sqlite3.connect("shishu.db")

cursor = conn.cursor()

st.title("📝 Signup Page")

username = st.text_input("Create Username")

password = st.text_input(
    "Create Password",
    type="password"
)

confirm_password = st.text_input(
    "Confirm Password",
    type="password"
)

if st.button("Signup"):

    if username == "" or password == "":

        st.warning("Please fill all fields")

    elif password != confirm_password:

        st.error("Passwords do not match")

    else:

        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            st.error("Username already exists")

        else:

            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )

            conn.commit()

            st.success("✅ Account Created Successfully")