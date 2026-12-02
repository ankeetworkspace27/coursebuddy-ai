
"""
CourseBuddy - Lead Scoring Tests

Tests Hot, Warm and Cold classifications,
score boundaries and incomplete customer data.
"""

import unittest

from services.lead_scoring import (
    calculate_lead_score,
    classify_lead
)


class TestLeadScoring(unittest.TestCase):

    # ======================================
    # TEST 1: HIGH-INTEREST CUSTOMER
    # ======================================

    def test_hot_lead(self):

        lead = {
            "joining_timeline": "Within 7 days",
            "budget": "Above 25000",
            "consultation_interest": True,
            "course_interest": "Data Analytics",
            "phone": "9876501234"
        }

        result = calculate_lead_score(lead)

        self.assertEqual(result["lead_score"], 100)
        self.assertEqual(result["priority"], "Hot")


    # ======================================
    # TEST 2: MEDIUM-INTEREST CUSTOMER
    # ======================================

    def test_warm_lead(self):

        lead = {
            "joining_timeline": "Within 30 days",
            "budget": "5000 - 10000",
            "consultation_interest": False,
            "course_interest": "Python Development",
            "phone": "9876501234"
        }

        result = calculate_lead_score(lead)

        self.assertEqual(result["lead_score"], 55)
        self.assertEqual(result["priority"], "Warm")


    # ======================================
    # TEST 3: LOW-INTEREST CUSTOMER
    # ======================================

    def test_cold_lead(self):

        lead = {
            "joining_timeline": "Just exploring",
            "budget": "Not decided",
            "consultation_interest": False,
            "course_interest": "Not sure yet",
            "phone": ""
        }

        result = calculate_lead_score(lead)

        self.assertEqual(result["lead_score"], 5)
        self.assertEqual(result["priority"], "Cold")


    # ======================================
    # TEST 4: EMPTY CUSTOMER DATA
    # ======================================

    def test_empty_lead(self):

        result = calculate_lead_score({})

        self.assertEqual(result["lead_score"], 0)
        self.assertEqual(result["priority"], "Cold")


    # ======================================
    # TEST 5: CLASSIFICATION BOUNDARIES
    # ======================================

    def test_priority_boundaries(self):

        self.assertEqual(classify_lead(0), "Cold")
        self.assertEqual(classify_lead(44), "Cold")
        self.assertEqual(classify_lead(45), "Warm")
        self.assertEqual(classify_lead(74), "Warm")
        self.assertEqual(classify_lead(75), "Hot")
        self.assertEqual(classify_lead(100), "Hot")


    # ======================================
    # TEST 6: INVALID PHONE NUMBER
    # ======================================

    def test_invalid_phone(self):

        result = calculate_lead_score({
            "phone": "0000000000"
        })

        self.assertEqual(
            result["breakdown"]["phone"], 0
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
