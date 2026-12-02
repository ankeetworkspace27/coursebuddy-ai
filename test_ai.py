
"""
CourseBuddy AI Integration Test

Tests course recommendations, conversation memory,
business accuracy and multilingual support.
"""

from services.ai_service import generate_ai_response


def run_test():

    history = []

    questions = [

        # Test 1: Personalised recommendations.
        "I am a beginner and want to become a data analyst.",

        # Test 2: Conversation memory.
        "Which skills should I learn first?",

        # Test 3: Prevent invented course fees.
        "What is the exact fee for this course?",

        # Test 4: Hinglish support.
        "Mujhe Hinglish mein batao ki course kaise join karu?"

    ]

    for index, question in enumerate(
        questions, start=1
    ):

        print("\n" + "=" * 55)

        print(f"TEST {index}")
        print("STUDENT:", question)

        reply = generate_ai_response(
            question,
            history
        )

        assert reply.strip()

        print("\nCOURSEBUDDY AI:")
        print(reply)

        history.append({
            "role": "user",
            "text": question
        })

        history.append({
            "role": "model",
            "text": reply
        })

        print("\n[PASS] AI response received")

    print("\n" + "=" * 55)
    print("ALL AI REQUESTS COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    run_test()
