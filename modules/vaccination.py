import streamlit as st
import sqlite3
from datetime import datetime, date, timedelta

conn = sqlite3.connect("shishu.db", check_same_thread=False)
cursor = conn.cursor()

# Full India National Immunization Schedule
VACCINE_SCHEDULE = [
    {"name": "BCG", "due_months": 0, "description": "Protects against tuberculosis"},
    {"name": "Hepatitis B (Birth)", "due_months": 0, "description": "Prevents Hepatitis B infection"},
    {"name": "OPV 0 (Oral Polio)", "due_months": 0, "description": "First oral polio vaccine"},
    {"name": "OPV 1", "due_months": 1.5, "description": "6 weeks - Second oral polio"},
    {"name": "DPT 1", "due_months": 1.5, "description": "6 weeks - Diphtheria, Pertussis, Tetanus"},
    {"name": "Hepatitis B 1", "due_months": 1.5, "description": "6 weeks - Hepatitis B dose 1"},
    {"name": "Hib 1", "due_months": 1.5, "description": "6 weeks - Haemophilus influenzae type b"},
    {"name": "Rotavirus 1", "due_months": 1.5, "description": "6 weeks - Prevents rotavirus diarrhea"},
    {"name": "PCV 1", "due_months": 1.5, "description": "6 weeks - Pneumococcal conjugate"},
    {"name": "OPV 2", "due_months": 2.5, "description": "10 weeks"},
    {"name": "DPT 2", "due_months": 2.5, "description": "10 weeks"},
    {"name": "Hepatitis B 2", "due_months": 2.5, "description": "10 weeks"},
    {"name": "Hib 2", "due_months": 2.5, "description": "10 weeks"},
    {"name": "Rotavirus 2", "due_months": 2.5, "description": "10 weeks"},
    {"name": "OPV 3", "due_months": 3.5, "description": "14 weeks"},
    {"name": "DPT 3", "due_months": 3.5, "description": "14 weeks"},
    {"name": "Hepatitis B 3", "due_months": 3.5, "description": "14 weeks"},
    {"name": "Hib 3", "due_months": 3.5, "description": "14 weeks"},
    {"name": "Rotavirus 3", "due_months": 3.5, "description": "14 weeks"},
    {"name": "PCV 2", "due_months": 3.5, "description": "14 weeks"},
    {"name": "IPV", "due_months": 3.5, "description": "14 weeks - Inactivated Polio Vaccine"},
    {"name": "Influenza (Flu)", "due_months": 6, "description": "6 months - Annual flu vaccine"},
    {"name": "MMR 1", "due_months": 9, "description": "9 months - Measles, Mumps, Rubella"},
    {"name": "PCV Booster", "due_months": 9, "description": "9 months - Pneumococcal booster"},
    {"name": "MMR 2", "due_months": 15, "description": "15 months - Second MMR dose"},
    {"name": "Varicella 1", "due_months": 15, "description": "15 months - Chickenpox"},
    {"name": "Hepatitis A 1", "due_months": 12, "description": "12 months - Hepatitis A"},
    {"name": "Hepatitis A 2", "due_months": 18, "description": "18 months - Hepatitis A booster"},
    {"name": "DPT Booster 1", "due_months": 16, "description": "16-18 months - DPT booster"},
    {"name": "OPV Booster", "due_months": 16, "description": "16-18 months - Oral polio booster"},
    {"name": "Varicella 2", "due_months": 18, "description": "18 months - Chickenpox booster"},
    {"name": "Typhoid", "due_months": 24, "description": "2 years - Typhoid conjugate"},
    {"name": "DPT Booster 2", "due_months": 60, "description": "5 years - DPT second booster"},
    {"name": "OPV Booster 2", "due_months": 60, "description": "5 years - Oral polio booster"},
]

def get_due_date(dob_str, due_months):
    dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
    days = int(due_months * 30.44)
    return dob + timedelta(days=days)

def get_or_create_vaccine_records(child_id, dob):
    """Initialize vaccination records for a child if not already done"""
    cursor.execute("SELECT COUNT(*) FROM vaccination_records WHERE child_id=?", (child_id,))
    count = cursor.fetchone()[0]
    
    if count == 0:
        today = date.today()
        for vax in VACCINE_SCHEDULE:
            due = get_due_date(dob, vax["due_months"])
            status = "overdue" if due < today else "pending"
            cursor.execute("""
                INSERT INTO vaccination_records (child_id, vaccine_name, due_date, status, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (child_id, vax["name"], due.strftime("%Y-%m-%d"), status, vax["description"]))
        conn.commit()

def show_page():
    from modules.translations import t
    lang = st.session_state.get("language", "en")

    st.markdown("""
    <style>
    .vacc-header {
        background: linear-gradient(135deg, #e8f5e9, #c8e6c9);
        padding: 22px 28px;
        border-radius: 18px;
        margin-bottom: 24px;
        border-left: 6px solid #43a047;
    }
    .vacc-header h2 { color: #2e7d32; margin: 0 0 6px 0; font-size: 26px; }
    .vacc-header p { color: #555; margin: 0; }
    .vax-card {
        background: white;
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    }
    .status-done { border-left: 5px solid #43a047; }
    .status-pending { border-left: 5px solid #fb8c00; }
    .status-overdue { border-left: 5px solid #e53935; }
    .badge-done { background: #e8f5e9; color: #2e7d32; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }
    .badge-pending { background: #fff3e0; color: #e65100; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }
    .badge-overdue { background: #ffebee; color: #c62828; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }
    </style>
    """, unsafe_allow_html=True)

    if st.button(f"⬅ {t('back_dashboard', lang)}", key="vacc_back"):
        st.session_state.page = "dashboard"
        st.rerun()

    if not st.session_state.active_child:
        st.warning(f"⚠ {t('select_child', lang)}")
        return

    child = st.session_state.active_child
    child_id, _, child_name, dob, gender = child[0], child[1], child[2], child[3], child[4]

    dob_date = datetime.strptime(dob, "%Y-%m-%d").date()
    age_months = ((date.today().year - dob_date.year) * 12 + date.today().month - dob_date.month)

    st.markdown(f"""
    <div class="vacc-header">
        <h2>💉 {t('vaccination_schedule', lang)}</h2>
        <p>👶 {child_name} &nbsp;|&nbsp; 📅 {age_months} months old &nbsp;|&nbsp; ⚧ {gender}</p>
    </div>
    """, unsafe_allow_html=True)

    # Initialize records
    get_or_create_vaccine_records(child_id, dob)

    # Load all records
    cursor.execute("""
        SELECT id, vaccine_name, due_date, given_date, status, notes
        FROM vaccination_records WHERE child_id=? ORDER BY due_date
    """, (child_id,))
    records = cursor.fetchall()

    # Stats
    total = len(records)
    done_count = sum(1 for r in records if r[4] == "done")
    overdue_count = sum(1 for r in records if r[4] == "overdue")
    pending_count = sum(1 for r in records if r[4] == "pending")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📋 Total", total)
    c2.metric("✅ Done", done_count)
    c3.metric("⏳ Pending", pending_count)
    c4.metric("🚨 Overdue", overdue_count)

    progress = done_count / total if total > 0 else 0
    st.progress(progress, text=f"Vaccination Progress: {done_count}/{total} ({int(progress*100)}%)")

    st.divider()

    # Filter tabs
    tab1, tab2, tab3 = st.tabs([
        f"🚨 {t('overdue', lang)} ({overdue_count})",
        f"⏳ {t('upcoming_vaccines', lang)} ({pending_count})",
        f"✅ {t('completed_vaccines', lang)} ({done_count})"
    ])

    def render_vaccine_row(rec):
        rec_id, vname, due_date, given_date, status, notes = rec
        status_class = f"status-{status}"
        badge_class = f"badge-{status}"
        
        col1, col2, col3 = st.columns([3, 2, 1])
        with col1:
            st.markdown(f"**💉 {vname}**")
            st.caption(notes or "")
        with col2:
            st.caption(f"📅 Due: {due_date}")
            if given_date:
                st.caption(f"✅ Given: {given_date}")
        with col3:
            if status != "done":
                if st.button("✅ Done", key=f"done_{rec_id}"):
                    cursor.execute("""
                        UPDATE vaccination_records 
                        SET status='done', given_date=? WHERE id=?
                    """, (date.today().strftime("%Y-%m-%d"), rec_id))
                    conn.commit()
                    st.rerun()
            else:
                st.success("✅ Done")
        st.divider()

    with tab1:
        overdue_records = [r for r in records if r[4] == "overdue"]
        if overdue_records:
            st.warning("⚠️ These vaccines are past their due date. Please consult your pediatrician.")
            for rec in overdue_records:
                render_vaccine_row(rec)
        else:
            st.success("🎉 No overdue vaccines!")

    with tab2:
        pending_records = [r for r in records if r[4] == "pending"]
        if pending_records:
            for rec in pending_records:
                render_vaccine_row(rec)
        else:
            st.success("🎉 No pending vaccines at this time!")

    with tab3:
        done_records = [r for r in records if r[4] == "done"]
        if done_records:
            for rec in done_records:
                render_vaccine_row(rec)
        else:
            st.info("No completed vaccines yet.")

    st.divider()
    
    # Add custom vaccine
    with st.expander(f"➕ {t('add_vaccine', lang)}"):
        v1, v2 = st.columns(2)
        with v1:
            custom_name = st.text_input(t("vaccine_name", lang), key="custom_vax_name")
            custom_due = st.date_input(t("due_date", lang), key="custom_vax_due")
        with v2:
            custom_given = st.date_input(t("given_date", lang), value=None, key="custom_vax_given")
            custom_notes = st.text_input(t("notes", lang), key="custom_vax_notes")
        
        if st.button(f"💾 {t('save', lang)}", key="save_custom_vax"):
            if custom_name:
                status = "done" if custom_given else "pending"
                cursor.execute("""
                    INSERT INTO vaccination_records (child_id, vaccine_name, due_date, given_date, status, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    child_id, custom_name,
                    custom_due.strftime("%Y-%m-%d"),
                    custom_given.strftime("%Y-%m-%d") if custom_given else None,
                    status, custom_notes
                ))
                conn.commit()
                st.success("✅ Vaccine record added!")
                st.rerun()
