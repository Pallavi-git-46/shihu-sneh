import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, date

# =====================================================
# DATABASE CONNECTION
# =====================================================

conn = sqlite3.connect(
    "shishu.db",
    check_same_thread=False
)

# =====================================================
# CUSTOM UI
# =====================================================

st.markdown("""
<style>

.main {
    background-color: #f9fcff;
}

.history-card {
    background: linear-gradient(135deg,#d6f5ff,#eef9ff);
    padding: 25px;
    border-radius: 20px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
    margin-bottom: 20px;
}

.history-title {
    font-size: 30px;
    font-weight: bold;
    color: #0077b6;
}

.history-text {
    font-size: 18px;
    color: #444444;
}

.timeline-card {
    background-color: #ffffff;
    padding: 20px;
    border-radius: 15px;
    margin-bottom: 15px;
    border-left: 8px solid #00b4d8;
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
# PAGE FUNCTION
# =====================================================

def show_page():

    st.title("📜 Growth History")

    # =====================================================
    # HEADER CARD
    # =====================================================

    st.markdown("""
    <div class="history-card">

    <div class="history-title">
    📈 Monthly Growth Timeline
    </div>

    <div class="history-text">
    Track your child's growth,
    health progress, and wellness journey.
    </div>

    </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # BACK BUTTON
    # =====================================================

    if st.button(
        "⬅ Back to Dashboard",
        key="history_back_btn"
    ):

        st.session_state.page = "dashboard"

        st.rerun()

    st.divider()

    # =====================================================
    # CHECK ACTIVE CHILD
    # =====================================================

    if not st.session_state.active_child:

        st.warning(
            "⚠ Please select a child from dashboard"
        )

        return

    # =====================================================
    # LOAD CHILD
    # =====================================================

    child = st.session_state.active_child

    child_id = child[0]

    child_name = child[2]

    dob = child[3]

    gender = child[4]

    age_months = calculate_age_months(dob)

    # =====================================================
    # DISPLAY CHILD INFO
    # =====================================================

    st.subheader("🧒 Child Information")

    col1, col2 = st.columns(2)

    with col1:

        st.info(f"👦 Name: {child_name}")

        st.info(f"🎂 DOB: {dob}")

    with col2:

        st.info(f"📅 Current Age: {age_months} months")

        st.info(f"⚧ Gender: {gender}")

    st.divider()

    # =====================================================
    # FETCH MONTHLY HISTORY
    # =====================================================

    query = """
    SELECT
        month_number,
        weight,
        height,
        symptoms,
        bmi,
        health_status,
        created_at
    FROM growth_records
    WHERE child_id=?
    ORDER BY month_number
    """

    df = pd.read_sql(
        query,
        conn,
        params=(child_id,)
    )

    # =====================================================
    # EMPTY CHECK
    # =====================================================

    if df.empty:

        st.warning(
            "⚠ No growth history available yet"
        )

        return

    # =====================================================
    # SHOW DATAFRAME
    # =====================================================

    st.subheader("📋 Monthly Records Table")

    st.dataframe(df)

    st.divider()

    # =====================================================
    # TIMELINE VIEW
    # =====================================================

    st.subheader("📈 Child Growth Timeline")

    for _, row in df.iterrows():

        month = row["month_number"]

        weight = row["weight"]

        height = row["height"]

        bmi = row["bmi"]

        status = row["health_status"]

        symptoms = row["symptoms"]

        created_at = row["created_at"]

        timeline_text = f"""
📅 Month {month}

⚖ Weight: {weight} kg

📏 Height: {height} cm

📈 BMI: {round(bmi, 2)}

🩺 Status: {status}

📝 Symptoms: {symptoms}

🕒 Recorded At: {created_at}
"""

        # =====================================================
        # STATUS COLORS
        # =====================================================

        if status == "Healthy":

            st.success(timeline_text)

        elif status == "Underweight":

            st.warning(timeline_text)

        else:

            st.error(timeline_text)

    st.divider()

    # =====================================================
    # LATEST STATUS
    # =====================================================

    latest_status = df.iloc[-1]["health_status"]

    latest_bmi = df.iloc[-1]["bmi"]

    st.subheader("🩺 Current Health Summary")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Latest BMI",
            round(latest_bmi, 2)
        )

    with col2:

        st.metric(
            "Current Status",
            latest_status
        )

    # =====================================================
    # FINAL HEALTH MESSAGE
    # =====================================================

    if latest_status == "Healthy":

        st.success(
            "✅ Child growth is progressing well"
        )

    elif latest_status == "Underweight":

        st.warning(
            "⚠ Nutrition improvement recommended"
        )

    else:

        st.error(
            "🚨 Monitor child growth carefully"
        )

    st.balloons()