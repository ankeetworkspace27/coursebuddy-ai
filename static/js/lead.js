
/*
===========================================
COURSEBUDDY - LEAD FORM CONTROLLER

Handles customer enquiries, API submission,
loading states and confirmation messages.
===========================================
*/

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("leadForm");
    const submitButton = document.getElementById("leadSubmit");
    const feedback = document.getElementById("leadFeedback");

    if (!form || !submitButton || !feedback) return;

    let submitting = false;


    // =====================================
    // DISPLAY FORM FEEDBACK
    // =====================================

    function showFeedback(message, type) {

        feedback.textContent = message;

        feedback.className =
            `cb-lead-feedback ${type}`;

        feedback.hidden = false;

    }


    // =====================================
    // SUBMIT CUSTOMER ENQUIRY
    // =====================================

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        if (submitting) return;

        submitting = true;

        submitButton.disabled = true;

        submitButton.textContent = "Submitting your enquiry...";

        feedback.hidden = true;

        const formData = new FormData(form);

        const lead = Object.fromEntries(formData.entries());

        // Convert checkbox to a real Boolean.

        lead.consultation_interest = form.querySelector(
            '[name="consultation_interest"]'
        ).checked;

        try {

            const response = await fetch("/api/leads", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(lead)

            });

            const result = await response.json();

            if (!response.ok || !result.success) {

                throw new Error(
                    result.error || "Submission failed."
                );

            }

            showFeedback(
                "✓ " + result.message,
                "success"
            );

            form.reset();

        } catch (error) {

            showFeedback(
                error.message || "Please try again.",
                "error"
            );

        } finally {

            submitting = false;

            submitButton.disabled = false;

            submitButton.textContent =
                "Find my learning path →";

        }

    });

});
