import streamlit as st
import sqlite3
from datetime import datetime, date

from modules.ai_model import generate_health_suggestion

conn = sqlite3.connect("shishu.db", check_same_thread=False)
cursor = conn.cursor()

def calc_age_months(dob):
    d = datetime.strptime(dob, "%Y-%m-%d").date()
    t = date.today()
    return (t.year - d.year) * 12 + t.month - d.month

def show_page():
    from modules.translations import t
    lang = st.session_state.get("language", "en")

    st.markdown("""
    <style>
    .ai-hero {
        background: linear-gradient(135deg, #0d0d2b, #1a1040, #2d1f6e);
        color: white;
        padding: 28px 32px;
        border-radius: 20px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    }
    .ai-hero::after {
        content: '🤖';
        position: absolute;
        right: 30px; top: 50%;
        transform: translateY(-50%);
        font-size: 72px;
        opacity: 0.2;
    }
    .ai-hero h2 { margin: 0 0 6px; font-size: 26px; }
    .ai-hero p { margin: 0; opacity: 0.8; }
    .response-box {
        background: linear-gradient(135deg, #f0fdf4, #f0f9ff);
        border-radius: 18px;
        padding: 24px 28px;
        border-left: 5px solid #22c55e;
        margin-top: 20px;
        font-size: 15px;
        line-height: 1.8;
    }
    </style>
    """, unsafe_allow_html=True)

    if st.button(f"⬅ {t('back_dashboard', lang)}", key="ai_back"):
        st.session_state.page = "dashboard"
        st.rerun()

    st.markdown(f"""
    <div class="ai-hero">
        <h2>🧠 {t('ai_suggestions', lang)}</h2>
        <p>Claude AI — personalized guidance for your child's health</p>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.active_child:
        st.warning(f"⚠ {t('select_child', lang)}")
        return

    child = st.session_state.active_child
    child_id, child_name, dob = child[0], child[2], child[3]
    age_months = calc_age_months(dob)

    cursor.execute("""
        SELECT month_number, weight, height, symptoms, bmi, health_status
        FROM growth_records WHERE child_id=?
        ORDER BY month_number DESC LIMIT 1
    """, (child_id,))
    rec = cursor.fetchone()

    if not rec:
        st.warning("⚠ No growth records yet. Add growth data first.")
        return

    month_number, weight, height, symptoms, bmi, health_status = rec

    # Metrics
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📅 Age", f"{age_months}m")
    c2.metric("⚖ Weight", f"{weight} kg")
    c3.metric("📏 Height", f"{height} cm")
    c4.metric("📊 BMI", round(bmi, 1))
    score = 95 if health_status == "Healthy" else (75 if "Under" in health_status else 82)
    c5.metric("🌟 Score", f"{score}%")

    st.info(f"📋 Latest: Month {month_number} — {health_status}")
    st.divider()

    concern = st.text_area(
        "💬 Any specific concerns? (optional)",
        placeholder="e.g. Not sleeping well, refusing food, frequent colds...",
        height=80
    )

    lang_instruction = {
        "hi": "Please respond in Hindi (हिंदी में जवाब दें).",
        "ta": "Please respond in Tamil (தமிழில் பதிலளிக்கவும்).",
        "en": ""
    }.get(lang, "")

    if st.button(f"🧠 {t('generate_ai', lang)}", key="gen_ai", type="primary", use_container_width=True):
        with st.spinner(f"✨ {t('ai_analyzing', lang)}"):
            prompt = f"""
Child Health Summary:
- Name: {child_name}
- Age: {age_months} months
- Weight: {weight} kg | Height: {height} cm | BMI: {round(bmi,2)}
- Health Status: {health_status}
- Reported Symptoms: {symptoms or 'None'}
- Parent Concern: {concern or 'General checkup'}

{lang_instruction}

Please provide advice under these 4 sections using emojis and bullet points:
1. 🔍 Health Analysis
2. 🥗 Nutrition Advice
3. 🌱 Development Guidance
4. 🛡️ Preventive Care

Keep it under 200 words, parent-friendly, and warm in tone.
"""
            try:
                response = generate_health_suggestion(prompt)
                st.markdown(f'<div class="response-box">{response}</div>', unsafe_allow_html=True)
                st.success(f"✅ AI analysis complete!")
            except Exception as e:
                st.error(f"❌ Error: {e}")
