import streamlit as st
import sqlite3
from datetime import date

conn = sqlite3.connect("shishu.db", check_same_thread=False)
cursor = conn.cursor()

def show_page():
    from modules.translations import t
    lang = st.session_state.get("language", "en")

    # Check admin access
    cursor.execute("SELECT role FROM users WHERE id=?", (st.session_state.user_id,))
    row = cursor.fetchone()
    if not row or row[0] != "admin":
        st.error("🚫 Access Denied. Admin only.")
        if st.button("⬅ Back", key="admin_back_deny"):
            st.session_state.page = "dashboard"
            st.rerun()
        return

    st.markdown("""
    <style>
    .admin-header {
        background: linear-gradient(135deg, #1a237e, #283593);
        color: white;
        padding: 24px 32px;
        border-radius: 18px;
        margin-bottom: 28px;
    }
    .admin-header h1 { margin: 0; font-size: 28px; color: white; }
    .admin-header p { margin: 6px 0 0 0; opacity: 0.85; color: white; }
    .stat-box {
        background: white;
        border-radius: 14px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border-top: 4px solid;
    }
    .stat-box .num { font-size: 36px; font-weight: 700; }
    .stat-box .label { font-size: 13px; color: #666; margin-top: 4px; }
    </style>
    """, unsafe_allow_html=True)

    if st.button("⬅ Back to Dashboard", key="admin_back"):
        st.session_state.page = "dashboard"
        st.rerun()

    st.markdown("""
    <div class="admin-header">
        <h1>🛡️ Admin Panel</h1>
        <p>Shishu-Sneh Platform Management</p>
    </div>
    """, unsafe_allow_html=True)

    # Stats
    cursor.execute("SELECT COUNT(*) FROM users WHERE role != 'admin'")
    total_parents = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM children")
    total_children = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM growth_records")
    total_records = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM vaccination_records WHERE status='done'")
    total_vax_done = cursor.fetchone()[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👨‍👩‍👧 Parents", total_parents)
    c2.metric("👶 Children", total_children)
    c3.metric("📈 Growth Records", total_records)
    c4.metric("💉 Vaccinations Done", total_vax_done)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "👥 Users", "👶 Children", "💉 Vaccinations", "⚙️ Settings"
    ])

    with tab1:
        st.subheader("👥 Registered Users")
        cursor.execute("""
            SELECT u.id, u.username, u.email, u.role,
                   COUNT(DISTINCT c.id) as children_count
            FROM users u
            LEFT JOIN children c ON c.user_id = u.id
            GROUP BY u.id ORDER BY u.id
        """)
        users = cursor.fetchall()

        for user in users:
            uid, uname, email, role, child_count = user
            badge = "🛡️ Admin" if role == "admin" else "👤 Parent"
            with st.expander(f"{badge} — {uname} ({email or 'no email'}) | 👶 {child_count} children"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**ID:** {uid}")
                    st.write(f"**Role:** {role}")
                    st.write(f"**Email:** {email or '—'}")
                with col2:
                    st.write(f"**Children:** {child_count}")
                    if role != "admin":
                        if st.button(f"🔑 Make Admin", key=f"make_admin_{uid}"):
                            cursor.execute("UPDATE users SET role='admin' WHERE id=?", (uid,))
                            conn.commit()
                            st.success(f"{uname} is now admin")
                            st.rerun()
                        if st.button(f"🗑️ Delete User", key=f"del_user_{uid}"):
                            cursor.execute("DELETE FROM users WHERE id=?", (uid,))
                            conn.commit()
                            st.warning(f"User {uname} deleted")
                            st.rerun()

    with tab2:
        st.subheader("👶 All Children")
        cursor.execute("""
            SELECT c.id, c.child_name, c.dob, c.gender, u.username
            FROM children c
            JOIN users u ON u.id = c.user_id
            ORDER BY c.id
        """)
        children = cursor.fetchall()

        if children:
            for ch in children:
                cid, cname, dob, gender, parent = ch
                dob_date = None
                age_str = "—"
                try:
                    from datetime import datetime
                    dob_date = datetime.strptime(dob, "%Y-%m-%d").date()
                    months = (date.today().year - dob_date.year)*12 + date.today().month - dob_date.month
                    age_str = f"{months} months"
                except:
                    pass

                with st.expander(f"👶 {cname} — Parent: {parent} | Age: {age_str}"):
                    st.write(f"**DOB:** {dob} | **Gender:** {gender}")

                    # Growth summary
                    cursor.execute("SELECT COUNT(*), MAX(weight), MAX(height) FROM growth_records WHERE child_id=?", (cid,))
                    gr = cursor.fetchone()
                    st.write(f"📈 Growth records: {gr[0]} | Last weight: {gr[1] or '—'} kg | Last height: {gr[2] or '—'} cm")

                    # Vaccination summary
                    cursor.execute("SELECT COUNT(*) FROM vaccination_records WHERE child_id=? AND status='done'", (cid,))
                    vdone = cursor.fetchone()[0]
                    cursor.execute("SELECT COUNT(*) FROM vaccination_records WHERE child_id=?", (cid,))
                    vtotal = cursor.fetchone()[0]
                    st.write(f"💉 Vaccinations: {vdone}/{vtotal} done")
        else:
            st.info("No children registered yet.")

    with tab3:
        st.subheader("💉 Vaccination Overview")
        cursor.execute("""
            SELECT vr.vaccine_name, vr.status, vr.due_date, vr.given_date,
                   c.child_name, u.username
            FROM vaccination_records vr
            JOIN children c ON c.id = vr.child_id
            JOIN users u ON u.id = c.user_id
            ORDER BY vr.due_date
        """)
        vax_records = cursor.fetchall()

        overdue = [v for v in vax_records if v[1] == "overdue"]
        if overdue:
            st.error(f"🚨 {len(overdue)} overdue vaccination(s) across all children")
            for v in overdue[:10]:
                st.write(f"• **{v[4]}** ({v[5]}) — {v[0]} — Due: {v[2]}")

        st.divider()

        # Vaccine compliance per child
        cursor.execute("""
            SELECT c.child_name, u.username,
                   SUM(CASE WHEN vr.status='done' THEN 1 ELSE 0 END) as done,
                   COUNT(*) as total
            FROM vaccination_records vr
            JOIN children c ON c.id = vr.child_id
            JOIN users u ON u.id = c.user_id
            GROUP BY vr.child_id
        """)
        compliance = cursor.fetchall()

        st.write("**Vaccination Compliance by Child:**")
        for row in compliance:
            cname, parent, done, total = row
            pct = int(done/total*100) if total > 0 else 0
            st.write(f"👶 {cname} ({parent}): {done}/{total} ({pct}%)")
            st.progress(pct/100)

    with tab4:
        st.subheader("⚙️ Platform Settings")
        
        st.write("**Create New Admin Account**")
        new_admin_user = st.text_input("Username", key="new_admin_username")
        new_admin_pass = st.text_input("Password", type="password", key="new_admin_pass")
        new_admin_email = st.text_input("Email", key="new_admin_email")
        
        if st.button("➕ Create Admin", key="create_admin_btn"):
            if new_admin_user and new_admin_pass:
                cursor.execute("SELECT id FROM users WHERE username=?", (new_admin_user,))
                if cursor.fetchone():
                    st.error("Username already exists")
                else:
                    cursor.execute(
                        "INSERT INTO users (username, password, email, role) VALUES (?,?,?,?)",
                        (new_admin_user, new_admin_pass, new_admin_email, "admin")
                    )
                    conn.commit()
                    st.success(f"✅ Admin '{new_admin_user}' created")
            else:
                st.warning("Username and password required")

        st.divider()
        st.write("**Database Stats**")
        cursor.execute("SELECT COUNT(*) FROM vaccination_records")
        total_vax = cursor.fetchone()[0]
        st.info(f"Total vaccination records: {total_vax}")
        
        cursor.execute("SELECT COUNT(*) FROM growth_records")
        total_gr = cursor.fetchone()[0]
        st.info(f"Total growth records: {total_gr}")
