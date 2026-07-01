import streamlit as st
import sqlite3
from datetime import datetime

# =====================================================
# DATABASE CONNECTION
# =====================================================

conn = sqlite3.connect(
    "shishu.db",
    check_same_thread=False
)

cursor = conn.cursor()

# =====================================================
# PAGE FUNCTION
# =====================================================

def show_page():

    st.title("👶 Child Profile Management")

    # =====================================================
    # BACK BUTTON
    # =====================================================

    if st.button(
        "⬅ Back to Dashboard",
        key="back_dashboard_child"
    ):

        st.session_state.page = "dashboard"

        st.rerun()

    st.divider()

    # =====================================================
    # ADD CHILD FORM
    # =====================================================

    st.subheader("➕ Add New Child")

    with st.form("child_form"):

        child_name = st.text_input(
            "Child Name"
        )

        dob = st.date_input(
            "Date of Birth"
        )

        gender = st.selectbox(
            "Gender",
            [
                "Male",
                "Female",
                "Other"
            ]
        )

        submit = st.form_submit_button(
            "Save Child Profile"
        )

    # =====================================================
    # SAVE CHILD
    # =====================================================

    if submit:

        cursor.execute("""
        INSERT INTO children
        (
            user_id,
            child_name,
            dob,
            gender
        )
        VALUES (?, ?, ?, ?)
        """, (

            st.session_state.user_id,

            child_name,

            str(dob),

            gender
        ))

        conn.commit()

        st.success(
            "✅ Child Profile Added Successfully"
        )

        st.balloons()

    st.divider()

    # =====================================================
    # SHOW CHILDREN
    # =====================================================

    st.subheader("🧒 Your Children")

    cursor.execute("""
    SELECT *
    FROM children
    WHERE user_id=?
    """, (
        st.session_state.user_id,
    ))

    children = cursor.fetchall()

    # =====================================================
    # NO CHILDREN
    # =====================================================

    if not children:

        st.warning(
            "No child profiles added yet"
        )

        return

    # =====================================================
    # DISPLAY CHILDREN
    # =====================================================

    for child in children:

        child_id = child[0]

        child_name = child[2]

        dob = child[3]

        gender = child[4]

        st.info(f"""
        👶 Name: {child_name}

        🎂 DOB: {dob}

        ⚧ Gender: {gender}
        """)

        col1, col2 = st.columns(2)

        # =====================================================
        # EDIT BUTTON
        # =====================================================

        with col1:

            if st.button(
                f"✏ Edit {child_name}",
                key=f"edit_{child_id}"
            ):

                st.session_state.edit_child_id = child_id

        # =====================================================
        # DELETE BUTTON
        # =====================================================

        with col2:

            if st.button(
                f"🗑 Delete {child_name}",
                key=f"delete_{child_id}"
            ):

                # DELETE GROWTH RECORDS FIRST
                cursor.execute("""
                DELETE FROM growth_records
                WHERE child_id=?
                """, (child_id,))

                # DELETE CHILD
                cursor.execute("""
                DELETE FROM children
                WHERE id=?
                """, (child_id,))

                conn.commit()

                st.success(
                    f"{child_name} deleted successfully"
                )

                st.rerun()

        st.divider()

    # =====================================================
    # EDIT SECTION
    # =====================================================

    if "edit_child_id" in st.session_state:

        edit_id = st.session_state.edit_child_id

        cursor.execute("""
        SELECT *
        FROM children
        WHERE id=?
        """, (edit_id,))

        edit_child = cursor.fetchone()

        if edit_child:

            st.subheader("✏ Edit Child Profile")

            with st.form("edit_form"):

                updated_name = st.text_input(
                    "Child Name",
                    value=edit_child[2]
                )

                updated_dob = st.date_input(
                    "DOB",
                    value=datetime.strptime(
                        edit_child[3],
                        "%Y-%m-%d"
                    )
                )

                updated_gender = st.selectbox(
                    "Gender",
                    [
                        "Male",
                        "Female",
                        "Other"
                    ],
                    index=[
                        "Male",
                        "Female",
                        "Other"
                    ].index(edit_child[4])
                )

                update_submit = st.form_submit_button(
                    "Update Child"
                )

            # =====================================================
            # UPDATE CHILD
            # =====================================================

            if update_submit:

                cursor.execute("""
                UPDATE children
                SET
                    child_name=?,
                    dob=?,
                    gender=?
                WHERE id=?
                """, (

                    updated_name,

                    str(updated_dob),

                    updated_gender,

                    edit_id
                ))

                conn.commit()

                st.success(
                    "✅ Child Profile Updated"
                )

                del st.session_state.edit_child_id

                st.rerun()