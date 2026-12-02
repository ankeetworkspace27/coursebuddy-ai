
"""
CourseBuddy - AI Follow-up Test

Tests personalised message generation
without modifying the database.
"""

from services.automation import generate_followup


sample_lead = {
    "full_name": "Test Student",
    "course_interest": "AI & Machine Learning",
    "experience_level": "Complete beginner",
    "budget": "10000 - 25000",
    "joining_timeline": "Within 30 days",
    "requirements": (
        "I want to learn artificial intelligence "
        "and build a career in technology."
    ),
    "consultation_interest": True,
    "lead_score": 60,
    "priority": "Warm"
}


print("=" * 55)
print("COURSEBUDDY - AI FOLLOW-UP TEST")
print("=" * 55)

message = generate_followup(sample_lead)

print("\nGenerated follow-up:\n")

print(message)

print("\n" + "=" * 55)
print("[PASS] AI FOLLOW-UP GENERATED")
print("=" * 55)
