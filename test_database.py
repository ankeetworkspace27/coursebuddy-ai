
"""
CourseBuddy - Database Integration Test

Verifies that the application can:
1. Insert a new lead.
2. Retrieve the saved lead.
3. Verify the stored information.
4. Delete the test record.
"""

from services.database import get_supabase, create_lead


def run_test():

    client = get_supabase()
    lead_id = None

    # Fictional customer data for testing.
    test_data = {
        "full_name": "CourseBuddy Test User",
        "email": "test@example.com",
        "phone": "0000000000",
        "course_interest": "Python Development",
        "experience_level": "Beginner",
        "budget": "Under 5000",
        "joining_timeline": "Within 30 days",
        "consultation_interest": True,
        "requirements": "Database integration test",
        "lead_score": 75,
        "priority": "Hot",
        "status": "New"
    }

    try:

        # TEST 1: Insert a new lead.
        lead = create_lead(test_data)
        lead_id = lead["id"]

        print("[PASS] Lead inserted successfully")
        print("Lead ID:", lead_id)

        # TEST 2: Retrieve the saved lead.
        response = (
            client.table("leads")
            .select("*")
            .eq("id", lead_id)
            .single()
            .execute()
        )

        assert response.data["email"] == test_data["email"]

        print("[PASS] Lead retrieved successfully")

        # TEST 3: Verify the stored lead score.
        assert response.data["lead_score"] == 75

        print("[PASS] Lead score stored correctly")

    finally:

        # Remove fictional test data.
        if lead_id:

            client.table("leads").delete().eq(
                "id", lead_id
            ).execute()

            # Verify that the record was removed.
            remaining = (
                client.table("leads")
                .select("id")
                .eq("id", lead_id)
                .execute()
            )

            assert not remaining.data

            print("[PASS] Test record cleaned up")

    print("\nALL DATABASE TESTS PASSED")


if __name__ == "__main__":
    run_test()
