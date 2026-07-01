"""
Hybrid AI recommendation engine for Shishu-Sneh.

Architecture:
  1. Rule-Based Engine  – deterministic, always works, no network required.
  2. Claude AI Layer    – converts rule output to natural, parent-friendly text.
  3. Fallback           – if Claude is unavailable, rule output is returned as-is.
"""
import os
import json
import re
import urllib.request
import urllib.error

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_API_KEY  = os.environ.get("ANTHROPIC_API_KEY", "")


# ─────────────────────────────────────────────────────────────────────────────
# 1. RULE-BASED ENGINE
# ─────────────────────────────────────────────────────────────────────────────

def _parse_context(prompt: str) -> dict:
    """Extract numeric / text values from prompt string for rule engine."""
    ctx: dict = {}

    age_m = re.search(r"Age:\s*(\d+)\s*months", prompt, re.I)
    if age_m:
        ctx["age_months"] = int(age_m.group(1))

    weight_m = re.search(r"Weight:\s*([\d.]+)\s*kg", prompt, re.I)
    if weight_m:
        ctx["weight"] = float(weight_m.group(1))

    height_m = re.search(r"Height:\s*([\d.]+)\s*cm", prompt, re.I)
    if height_m:
        ctx["height"] = float(height_m.group(1))

    bmi_m = re.search(r"BMI:\s*([\d.]+)", prompt, re.I)
    if bmi_m:
        ctx["bmi"] = float(bmi_m.group(1))

    status_m = re.search(r"Health Status:\s*(.+)", prompt, re.I)
    if status_m:
        ctx["health_status"] = status_m.group(1).strip()

    ctx["symptoms"] = ""
    sym_m = re.search(r"Reported Symptoms:\s*(.+)", prompt, re.I)
    if sym_m:
        ctx["symptoms"] = sym_m.group(1).strip()

    ctx["concern"] = ""
    con_m = re.search(r"Parent Concern:\s*(.+)", prompt, re.I)
    if con_m:
        ctx["concern"] = con_m.group(1).strip()

    return ctx


def _rule_based_analysis(ctx: dict) -> dict:
    """
    Produce structured recommendations from child context.
    Returns a dict with keys: health, nutrition, development, preventive, alerts.
    """
    age     = ctx.get("age_months", 0)
    bmi     = ctx.get("bmi", 0)
    status  = ctx.get("health_status", "").lower()
    symptoms = ctx.get("symptoms", "").lower()
    concern  = ctx.get("concern", "").lower()

    health_points       = []
    nutrition_points    = []
    development_points  = []
    preventive_points   = []
    alerts              = []

    # ── Weight / BMI analysis ────────────────────────────────────────────────
    if "underweight" in status or bmi < 14:
        alerts.append("⚠️ Child appears underweight. Pediatric consultation recommended.")
        nutrition_points += [
            "Increase feeding frequency; offer calorie-dense foods.",
            "Breast milk or formula remains the primary nutrition source under 1 year.",
            "Introduce iron-rich foods (mashed lentils, pureed meat) after 6 months.",
            "Track weight weekly and maintain a growth diary.",
        ]
    elif "overweight" in status or bmi > 18:
        alerts.append("⚠️ BMI is above normal range. Consult a pediatrician.")
        nutrition_points += [
            "Focus on fruits, vegetables, and whole grains.",
            "Limit fruit juice and sugar-sweetened drinks.",
            "Encourage 30+ minutes of active play every day.",
        ]
    else:
        health_points.append("Growth metrics look healthy – keep up the great work!")
        nutrition_points += [
            "Continue age-appropriate balanced meals.",
            "Ensure adequate calcium (dairy/fortified foods) and iron intake.",
        ]

    # ── Age-specific development ─────────────────────────────────────────────
    if age <= 3:
        development_points += [
            "Tummy time (3–5 min sessions, several times a day) builds neck and core strength.",
            "Talk, sing, and read to your baby – language wiring starts now.",
            "Skin-to-skin contact strengthens the parent-child bond.",
        ]
    elif age <= 6:
        development_points += [
            "Introduce soft, single-ingredient pureed foods one at a time.",
            "Encourage sitting with support; watch for rolling milestones.",
            "High-contrast toys and mirrors stimulate visual development.",
        ]
    elif age <= 12:
        development_points += [
            "Introduce finger foods and cups as fine motor skills develop.",
            "Support pulling-to-stand and cruising along furniture.",
            "Simple 'peek-a-boo' and 'bye-bye' games build social cognition.",
        ]
    elif age <= 24:
        development_points += [
            "Encourage self-feeding; messy meals are great for sensory learning.",
            "Promote 12–15 words by 12 months; 50+ words by 24 months.",
            "Read picture books together daily for language development.",
        ]
    else:
        development_points += [
            "Structured play and brief social interactions build confidence.",
            "Limit screen time to 1 hour/day of quality content.",
            "Encourage simple pretend play and creative activities.",
        ]

    # ── Symptom-based guidance ───────────────────────────────────────────────
    sym_map = {
        "fever":   "Keep the child hydrated; consult a doctor if fever exceeds 38°C for >2 days.",
        "cough":   "Ensure adequate fluids; honey (>1 yr) soothes coughs. See a doctor if persistent.",
        "cold":    "Use saline nasal drops and a cool-mist humidifier; seek care if symptoms worsen.",
        "diarrhea":"ORS (oral rehydration solution) prevents dehydration; avoid sugary drinks.",
        "vomiting":"Small sips of ORS frequently; withhold solid foods for a few hours.",
        "rash":    "Avoid scratching; gentle moisturiser may help. See a dermatologist if spreading.",
        "sleep":   "Consistent bedtime routine helps. Avoid screens 1 hour before sleep.",
        "feeding": "Offer smaller, more frequent meals. Rule out oral motor issues with a specialist.",
    }
    for keyword, advice in sym_map.items():
        if keyword in symptoms or keyword in concern:
            health_points.append(advice)

    # ── Preventive defaults ──────────────────────────────────────────────────
    preventive_points += [
        "Stay on schedule with all recommended vaccinations.",
        "Regular well-child visits every 3 months for children under 2.",
        "Wash hands before feeding and after diaper changes.",
        "Babyproof home at every new developmental stage.",
    ]
    if age >= 6:
        preventive_points.append("Begin dental hygiene: wipe gums with a soft cloth after feeds.")
    if age >= 12:
        preventive_points.append("Annual vision and hearing screening is recommended.")

    return {
        "health":      health_points or ["Overall health is on track."],
        "nutrition":   nutrition_points,
        "development": development_points,
        "preventive":  preventive_points,
        "alerts":      alerts,
    }


def _format_rules_as_text(rules: dict) -> str:
    """Convert rule dict to readable markdown for fallback display."""
    sections = [
        ("🔍 Health Analysis",    rules["health"]),
        ("🥗 Nutrition Advice",   rules["nutrition"]),
        ("🌱 Development Guidance",rules["development"]),
        ("🛡️ Preventive Care",    rules["preventive"]),
    ]
    out = []
    if rules.get("alerts"):
        for a in rules["alerts"]:
            out.append(f"**{a}**\n")
    for title, points in sections:
        if points:
            out.append(f"**{title}**")
            for p in points:
                out.append(f"• {p}")
            out.append("")
    return "\n".join(out)


# ─────────────────────────────────────────────────────────────────────────────
# 2. CLAUDE AI LAYER
# ─────────────────────────────────────────────────────────────────────────────

def _call_claude(system: str, user_msg: str, max_tokens: int = 600) -> str:
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY not set")

    payload = json.dumps({
        "model":      "claude-sonnet-4-20250514",
        "max_tokens": max_tokens,
        "system":     system,
        "messages":   [{"role": "user", "content": user_msg}]
    }).encode("utf-8")

    req = urllib.request.Request(
        ANTHROPIC_API_URL,
        data=payload,
        headers={
            "Content-Type":       "application/json",
            "x-api-key":          ANTHROPIC_API_KEY,
            "anthropic-version":  "2023-06-01",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["content"][0]["text"]


# ─────────────────────────────────────────────────────────────────────────────
# 3. PUBLIC API
# ─────────────────────────────────────────────────────────────────────────────

def generate_health_suggestion(prompt: str) -> str:
    """
    Main entry point called by ai_suggestions.py.

    Flow:
      1. Run rule engine → structured recommendations.
      2. Try to pass those through Claude for polished, parent-friendly text.
      3. On any failure, return the rule-engine output directly.
    """
    ctx   = _parse_context(prompt)
    rules = _rule_based_analysis(ctx)
    rule_text = _format_rules_as_text(rules)

    # Detect language instruction from prompt
    lang_hint = ""
    if "Hindi" in prompt:
        lang_hint = "Respond in Hindi (हिंदी)."
    elif "Tamil" in prompt:
        lang_hint = "Respond in Tamil (தமிழ்)."

    system = (
        "You are a compassionate child healthcare assistant. "
        "Transform the structured health recommendations below into warm, "
        "parent-friendly language. Use the same 4 sections with emojis. "
        "Keep bullet points concise. Never diagnose – always say 'consult your doctor'. "
        "Total response under 250 words. "
        + lang_hint
    )

    ai_prompt = (
        f"Child context:\n{prompt}\n\n"
        f"Structured recommendations to rewrite:\n{rule_text}"
    )

    try:
        return _call_claude(system, ai_prompt)
    except Exception:
        # Graceful fallback – never show a blank response
        note = "\n\n*ℹ️ AI layer unavailable – showing evidence-based rule suggestions.*"
        return rule_text + note
