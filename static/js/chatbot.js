
/*
============================================
COURSEBUDDY AI - CHATBOT CONTROLLER

Responsibilities:
- Open and close chatbot
- Send messages to Flask
- Display Gemini responses
- Restore conversation history
- Handle loading and error states
============================================
*/

document.addEventListener("DOMContentLoaded", () => {

    const launcher = document.getElementById("chatLauncher");
    const chatWindow = document.getElementById("chatWindow");
    const closeButton = document.getElementById("closeChat");
    const resetButton = document.getElementById("resetChat");
    const messages = document.getElementById("chatMessages");
    const form = document.getElementById("chatForm");
    const input = document.getElementById("chatInput");
    const sendButton = document.getElementById("chatSend");
    const typing = document.getElementById("chatTyping");
    const suggestions = document.getElementById("chatSuggestions");
    const guidanceButton = document.getElementById("openGuidanceChat");

    if (!launcher || !chatWindow) return;

    let isBusy = false;
    let historyLoaded = false;


    // =====================================
    // 1. DISPLAY CHAT MESSAGES
    // =====================================

    function addMessage(text, role = "bot") {

        const bubble = document.createElement("div");

        bubble.className = `cb-message cb-message-${role}`;

        // Use textContent to prevent HTML injection.
        bubble.textContent = text;

        messages.appendChild(bubble);

        messages.scrollTop = messages.scrollHeight;

    }


    function showWelcome() {

        messages.replaceChildren();

        addMessage(
            "Hey there! 👋 I'm your CourseBuddy AI.\n\n" +
            "Tell me about your interests, experience or career goals. " +
            "Together, we'll find the right learning path for you."
        );

        suggestions.hidden = false;

    }


    // =====================================
    // 2. LOADING STATE
    // =====================================

    function setBusy(value) {

        isBusy = value;

        input.disabled = value;
        sendButton.disabled = value;
        resetButton.disabled = value;

        suggestions.querySelectorAll("button").forEach(button => {
            button.disabled = value;
        });

    }


    // =====================================
    // 3. RESTORE CHAT HISTORY
    // =====================================

    async function restoreHistory() {

        if (historyLoaded || isBusy) return;

        setBusy(true);

        try {

            const response = await fetch("/api/chat/history");

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error("History unavailable.");
            }

            if (data.history.length > 0) {

                messages.replaceChildren();

                data.history.forEach(item => {

                    addMessage(
                        item.text,
                        item.role === "user" ? "user" : "bot"
                    );

                });

                suggestions.hidden = true;

            }

            historyLoaded = true;

        } catch (error) {

            console.warn("Unable to restore chat history.");

        } finally {

            setBusy(false);

        }

    }


    // =====================================
    // 4. OPEN AND CLOSE CHATBOT
    // =====================================

    async function openChat() {

        chatWindow.hidden = false;

        launcher.setAttribute("aria-expanded", "true");

        await restoreHistory();

        if (!chatWindow.hidden) input.focus();

    }


    function closeChat() {

        chatWindow.hidden = true;

        launcher.setAttribute("aria-expanded", "false");

        launcher.focus();

    }


    launcher.addEventListener("click", () => {

        if (chatWindow.hidden) {
            openChat();
        } else {
            closeChat();
        }

    });


    closeButton.addEventListener("click", closeChat);


    if (guidanceButton) {

        guidanceButton.addEventListener("click", openChat);

    }


    document.addEventListener("keydown", event => {

        if (event.key === "Escape" && !chatWindow.hidden) {
            closeChat();
        }

    });


    // =====================================
    // 5. SEND MESSAGE TO FLASK API
    // =====================================

    async function sendMessage(text) {

        const message = text.trim();

        if (!message || isBusy || message.length > 2000) {
            return;
        }

        addMessage(message, "user");

        input.value = "";

        suggestions.hidden = true;

        typing.hidden = false;

        setBusy(true);

        try {

            const response = await fetch("/api/chat", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message
                })

            });

            const data = await response.json();

            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "Unable to generate response."
                );

            }

            addMessage(data.reply, "bot");

            historyLoaded = true;

        } catch (error) {

            addMessage(
                error.message || "Something went wrong. Please try again.",
                "error"
            );

            // Restore the message for easy retry.
            input.value = message;

        } finally {

            typing.hidden = true;

            setBusy(false);

            if (!chatWindow.hidden) input.focus();

        }

    }


    // =====================================
    // 6. MESSAGE FORM
    // =====================================

    form.addEventListener("submit", event => {

        event.preventDefault();

        sendMessage(input.value);

    });


    // =====================================
    // 7. QUICK CONVERSATION STARTERS
    // =====================================

    suggestions.querySelectorAll("button").forEach(button => {

        button.addEventListener("click", () => {

            sendMessage(button.dataset.message);

        });

    });


    // =====================================
    // 8. START A NEW CHAT
    // =====================================

    resetButton.addEventListener("click", async () => {

        if (isBusy) return;

        setBusy(true);

        try {

            const response = await fetch("/api/chat/reset", {
                method: "POST"
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error("Unable to reset conversation.");
            }

            showWelcome();

            historyLoaded = true;

            input.value = "";

        } catch (error) {

            addMessage(
                "Unable to start a new conversation. Please try again.",
                "error"
            );

        } finally {

            setBusy(false);

            if (!chatWindow.hidden) input.focus();

        }

    });


    // Initialise the chatbot.
    showWelcome();

});
