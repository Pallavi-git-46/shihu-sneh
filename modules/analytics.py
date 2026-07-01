import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# =====================================================
# DATABASE CONNECTION
# =====================================================

conn = sqlite3.connect(
    "shishu.db",
    check_same_thread=False
)

# =====================================================
# PAGE FUNCTION
# =====================================================

def show_page():

    st.title("📊 Growth Analytics Dashboard")

    # =====================================================
    # BACK BUTTON
    # =====================================================

    if st.button(
        "⬅ Back to Dashboard"
    ):

        st.session_state.page = "dashboard"

        st.rerun()

    st.divider()

    # =====================================================
    # ACTIVE CHILD CHECK
    # =====================================================

    if not st.session_state.active_child:

        st.warning(
            "⚠ Please select a child from dashboard"
        )

        return

    # =====================================================
    # CHILD DETAILS
    # =====================================================

    child = st.session_state.active_child

    child_id = child[0]

    child_name = child[2]

    st.subheader(
        f"👶 {child_name}'s Growth Analytics"
    )

    # =====================================================
    # LOAD DATA
    # =====================================================

    query = """
    SELECT
        month_number,
        weight,
        height,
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
            "⚠ No growth records available yet"
        )

        return

    # =====================================================
    # KPI CARDS
    # =====================================================

    latest_weight = df.iloc[-1]["weight"]

    latest_height = df.iloc[-1]["height"]

    latest_bmi = round(
        df.iloc[-1]["bmi"],
        2
    )

    latest_status = df.iloc[-1][
        "health_status"
    ]

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "⚖ Weight",
            f"{latest_weight} kg"
        )

    with col2:

        st.metric(
            "📏 Height",
            f"{latest_height} cm"
        )

    with col3:

        st.metric(
            "📊 BMI",
            latest_bmi
        )

    with col4:

        st.metric(
            "🩺 Status",
            latest_status
        )

    st.divider()

    # =====================================================
    # CHARTS
    # =====================================================

    col1, col2 = st.columns(2)

    # =====================================================
    # WEIGHT CHART
    # =====================================================

    with col1:

        st.subheader(
            "⚖ Weight Trend"
        )

        fig1, ax1 = plt.subplots(
            figsize=(5, 3)
        )

        ax1.plot(
            df["month_number"],
            df["weight"],
            marker="o"
        )

        ax1.set_xlabel(
            "Month"
        )

        ax1.set_ylabel(
            "Weight (kg)"
        )

        st.pyplot(fig1)

    # =====================================================
    # HEIGHT CHART
    # =====================================================

    with col2:

        st.subheader(
            "📏 Height Trend"
        )

        fig2, ax2 = plt.subplots(
            figsize=(5, 3)
        )

        ax2.plot(
            df["month_number"],
            df["height"],
            marker="o"
        )

        ax2.set_xlabel(
            "Month"
        )

        ax2.set_ylabel(
            "Height (cm)"
        )

        st.pyplot(fig2)

    # =====================================================
    # BMI CHART
    # =====================================================

    st.subheader(
        "📊 BMI Trend"
    )

    fig3, ax3 = plt.subplots(
        figsize=(6, 3)
    )

    ax3.plot(
        df["month_number"],
        df["bmi"],
        marker="o"
    )

    ax3.set_xlabel(
        "Month"
    )

    ax3.set_ylabel(
        "BMI"
    )

    st.pyplot(fig3)

    st.divider()

    # =====================================================
    # HEALTH SUMMARY
    # =====================================================

    st.subheader(
        "🩺 Growth Assessment"
    )

    if latest_status == "Normal Growth":

        st.success(
            "✅ Child growth is progressing normally"
        )

    elif latest_status == "Low Growth":

        st.warning(
            "⚠ Growth monitoring recommended"
        )

    else:

        st.error(
            "🚨 Growth requires attention"
        )

    st.divider()

    # =====================================================
    # GROWTH RECORDS TABLE
    # =====================================================

    st.subheader(
        "📋 Growth History Records"
    )

    st.dataframe(
        df,
        use_container_width=True
    )