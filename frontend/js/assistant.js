(() => {
    const form = document.querySelector("#assistant-form");
    const input = document.querySelector("#assistant-message");
    const messages = document.querySelector("#chat-messages");
    const status = document.querySelector("#assistant-status");
    const sendButton = form?.querySelector("button[type='submit']");

    if (!form || !input || !messages || !status || !sendButton) {
        return;
    }

    const CONVERSATION_STORAGE_KEY = "mindtraceAssistantConversation";

    const loadConversation = () => {
        try {
            const savedConversation = JSON.parse(
                localStorage.getItem(CONVERSATION_STORAGE_KEY) || "[]"
            );

            if (!Array.isArray(savedConversation)) {
                return [];
            }

            return savedConversation
                .filter(
                    (entry) =>
                        (entry?.role === "user" || entry?.role === "assistant") &&
                        typeof entry.content === "string"
                )
                .slice(-12);
        } catch {
            return [];
        }
    };

    let history = loadConversation();

    const saveConversation = () => {
        try {
            localStorage.setItem(
                CONVERSATION_STORAGE_KEY,
                JSON.stringify(history)
            );
            return true;
        } catch {
            return false;
        }
    };

    const getLatestPredictionContext = () => {
        try {
            const savedHistory = JSON.parse(
                localStorage.getItem("mindtracePredictionHistory") || "[]"
            );
            const latestPrediction = savedHistory[0];

            if (!latestPrediction?.input || !latestPrediction?.prediction) {
                return null;
            }

            return {
                input_data: latestPrediction.input,
                score: latestPrediction.prediction.score,
                label: latestPrediction.prediction.label,
                summary: latestPrediction.prediction.summary,
                model_version: latestPrediction.prediction.modelVersion,
            };
        } catch {
            return null;
        }
      };

    const setStatus = (message, tone = "neutral") => {
        status.textContent = message;
        status.classList.remove("status-neutral", "status-success", "status-error");
        status.classList.add(`status-${tone}`);
    };

    const appendMessage = (role, content) => {
        const bubble = document.createElement("p");
        bubble.className =
            role === "user" ? "assistant-bubble user" : "assistant-bubble";
        bubble.textContent = content;
        messages.append(bubble);
        messages.scrollTop = messages.scrollHeight;
    };

    if (history.length > 0) {
        messages.replaceChildren();
        history.forEach((entry) => appendMessage(entry.role, entry.content));
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = input.value.trim();
        if (!message) {
            return;
        }

        appendMessage("user", message);
        input.value = "";
        sendButton.disabled = true;
        setStatus("Waiting for the local model...", "neutral");
        

        try {
            const predictionContext = getLatestPredictionContext();

            const result = await MindTraceAPI.sendChatMessage(
                message,
                history,
                predictionContext
            );
            
            appendMessage("assistant", result.reply);

            history = [
                ...history,
                { role: "user", content: message },
                { role: "assistant", content: result.reply },
            ].slice(-12);

            if (saveConversation()) {
                setStatus(`Reply received from ${result.model}.`, "success");
            } else {
                setStatus(
                    "Reply arrived, but this browser could not save the conversation.",
                    "error"
                );
              }
        } catch (error) {
            setStatus(error.message || "The chat request failed.", "error");
        } finally {
            sendButton.disabled = false;
            input.focus();
        }
    });
})();