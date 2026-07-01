import streamlit as st
import sqlite3
from datetime import datetime, date

# =====================================================
# DATABASE CONNECTION
# =====================================================

conn = sqlite3.connect(
    "shishu.db",
    check_same_thread=False
)

cursor = conn.cursor()

# =====================================================
# CUSTOM UI
# =====================================================

st.markdown("""
<style>

.main {
    background-color: #fdf6ff;
}

.big-card {
    background: linear-gradient(135deg, #ffe6f7, #e6f7ff);
    padding: 25px;
    border-radius: 20px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
    margin-bottom: 20px;
}

.milestone-card {
    background-color: #fff7e6;
    padding: 15px;
    border-radius: 15px;
    margin-bottom: 10px;
    border-left: 8px solid #ffb347;
}

.section-title {
    font-size: 28px;
    font-weight: bold;
    color: #ff4b91;
    margin-bottom: 10px;
}

.info-text {
    font-size: 18px;
    color: #444444;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# AGE CALCULATION
# =====================================================

def calculate_age_months(dob):

    dob_date = datetime.strptime(
        dob,
        "%Y-%m-%d"
    ).date()

    today = date.today()

    months = (
        (today.year - dob_date.year) * 12
        + today.month - dob_date.month
    )

    return months

# =====================================================
# DEVELOPMENTAL MILESTONES
# =====================================================

milestones = {

    1: [
        "Recognize mother voice",
        "Sleep peacefully"
    ],

    2: [
        "Smile socially",
        "Watch faces"
    ],

    3: [
        "Hold head briefly",
        "Recognize familiar people"
    ],

    4: [
        "Follow moving objects",
        "Laugh softly"
    ],

    5: [
        "Respond to sounds",
        "Roll slightly"
    ],

    6: [
        "Sit with support",
        "Recognize family members"
    ],

    7: [
        "Reach for toys",
        "Respond to own name"
    ],

    8: [
        "Sit without support",
        "Show curiosity"
    ],

    9: [
        "Start crawling",
        "Understand simple words"
    ],

    10: [
        "Stand with support",
        "Wave hands"
    ],

    11: [
        "Try walking",
        "Recognize objects"
    ],

    12: [
        "Say simple words",
        "Walk with support"
    ]
}

# =====================================================
# PAGE FUNCTION
# =====================================================

def show_page():

    st.title("📈 Monthly Growth Tracker")

    if st.button(
        "⬅ Back to Dashboard",
        key="growth_back_btn"
    ):

        st.session_state.page = "dashboard"

        st.rerun()

    st.divider()

    if not st.session_state.active_child:

        st.warning(
            "⚠ Please select a child from dashboard"
        )

        return

    child = st.session_state.active_child

    child_id = child[0]

    child_name = child[2]

    dob = child[3]

    gender = child[4]

    age_months = calculate_age_months(dob)

    # =====================================================
    # CHILD CARD
    # =====================================================

    st.markdown(f"""
    <div class="big-card">

    <div class="section-title">
    🧒 {child_name}'s Growth Journey
    </div>

    <div class="info-text">
    🎂 <b>Date of Birth:</b> {dob}<br><br>
    📅 <b>Current Age:</b> {age_months} months<br><br>
    ⚧ <b>Gender:</b> {gender}
    </div>

    </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # MILESTONES
    # =====================================================

    current_milestones = milestones.get(
        age_months,
        []
    )

    st.markdown(f"""
    <div class="section-title">
    🌟 {child_name} can now:
    </div>
    """, unsafe_allow_html=True)

    if current_milestones:

        for activity in current_milestones:

            st.markdown(f"""
            <div class="milestone-card">
            👶 {activity}
            </div>
            """, unsafe_allow_html=True)

    else:

        st.info(
            "No milestone data available yet"
        )

    st.divider()

    # =====================================================
    # CHECK MONTH RECORD
    # =====================================================

    cursor.execute("""
    SELECT MAX(month_number)
    FROM growth_records
    WHERE child_id=?
    """, (child_id,))

    latest_month = cursor.fetchone()[0]

    if latest_month is None:

        next_month = 1

    else:

        next_month = latest_month + 1

    if next_month > age_months:

        st.success(
            "✅ Growth records already updated"
        )

        return

    st.warning(
        f"⚠ Month {next_month} growth update pending"
    )

    st.divider()

    # =====================================================
    # GROWTH ENTRY
    # =====================================================

    st.subheader(
        f"📅 Month {next_month} Growth Entry"
    )

    col1, col2 = st.columns(2)

    with col1:

        weight = st.number_input(
            "Weight (kg)",
            min_value=1.0,
            max_value=100.0
        )

    with col2:

        height = st.number_input(
            "Height (cm)",
            min_value=30.0,
            max_value=250.0
        )

    symptoms = st.text_area(
        "Symptoms / Notes"
    )

    # =====================================================
    # SAVE RECORD
    # =====================================================

    if st.button(
        "💾 Save Monthly Record",
        key="save_growth_btn"
    ):

        height_m = height / 100

        bmi = weight / (height_m ** 2)

        if bmi < 18:

            health_status = "Underweight"

        elif bmi < 25:

            health_status = "Healthy"

        else:

            health_status = "Overweight"

        cursor.execute("""
        INSERT INTO growth_records
        (
            child_id,
            month_number,
            weight,
            height,
            symptoms,
            bmi,
            health_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (

            child_id,
            next_month,
            weight,
            height,
            symptoms,
            bmi,
            health_status
        ))

        conn.commit()

        st.success(
            f"✅ Month {next_month} record saved successfully"
        )

        st.metric(
            "BMI",
            round(bmi, 2)
        )

        st.info(
            f"🩺 Health Status: {health_status}"
        )

        st.balloons()