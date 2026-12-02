
"""
CourseBuddy - Intelligent Lead Scoring Engine

Calculates customer interest using transparent
business rules.

Maximum score: 100

Hot Lead:  75 - 100
Warm Lead: 45 - 74
Cold Lead:  0 - 44
"""

import re


# ==========================================
# 1. SCORING CONFIGURATION
# ==========================================
# Future developers can adjust these values
# according to business requirements.

TIMELINE_SCORES = {
    "Within 7 days": 35,
    "Within 30 days": 25,
    "Within 3 months": 15,
    "Just exploring": 5
}

BUDGET_SCORES = {
    "Under 5000": 5,
    "5000 - 10000": 15,
    "10000 - 25000": 20,
    "Above 25000": 25,
    "Not decided": 0
}

VALID_COURSES = {
    "AI & Machine Learning",
    "Python Development",
    "Data Analytics",
    "Full Stack Development"
}


# ==========================================
# 2. LEAD PRIORITY CLASSIFICATION
# ==========================================

def classify_lead(score):

    if score >= 75:
        return "Hot"

    if score >= 45:
        return "Warm"

    return "Cold"


# ==========================================
# 3. RECOMMENDED BUSINESS ACTION
# ==========================================

def get_recommended_action(priority):

    actions = {
        "Hot": (
            "Prioritise personal consultation "
            "and contact the student."
        ),

        "Warm": (
            "Share personalised course information "
            "and schedule a follow-up."
        ),

        "Cold": (
            "Share learning resources "
            "and nurture student interest."
        )
    }

    return actions[priority]


# ==========================================
# 4. CALCULATE LEAD SCORE
# ==========================================

def calculate_lead_score(lead_data):

    breakdown = {
        "joining_timeline": 0,
        "budget": 0,
        "consultation_interest": 0,
        "course_interest": 0,
        "phone": 0
    }

    # Joining urgency: maximum 35 points.

    timeline = lead_data.get(
        "joining_timeline", ""
    )

    breakdown["joining_timeline"] = (
        TIMELINE_SCORES.get(timeline, 0)
    )

    # Financial readiness: maximum 25 points.

    budget = lead_data.get("budget", "")

    breakdown["budget"] = (
        BUDGET_SCORES.get(budget, 0)
    )

    # Consultation interest: maximum 25 points.

    if lead_data.get("consultation_interest") is True:

        breakdown["consultation_interest"] = 25

    # Specific course selection: maximum 10 points.

    course = lead_data.get(
        "course_interest", ""
    )

    if course in VALID_COURSES:

        breakdown["course_interest"] = 10

    # Valid-looking phone number: maximum 5 points.
    # This checks format, not actual ownership.

    phone = str(lead_data.get("phone") or "")

    digits = re.sub(r"\D", "", phone)

    if (
        10 <= len(digits) <= 15
        and len(set(digits)) > 1
    ):

        breakdown["phone"] = 5

    # Calculate final score.

    score = min(100, sum(breakdown.values()))

    priority = classify_lead(score)

    return {
        "lead_score": score,
        "priority": priority,
        "breakdown": breakdown,
        "recommended_action": get_recommended_action(
            priority
        )
    }
