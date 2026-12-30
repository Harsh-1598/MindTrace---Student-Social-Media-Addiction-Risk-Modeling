(() => {
    const form = document.querySelector("#assistant-form");
    const input = document.querySelector("#assistant-message");
    const messages = document.querySelector("#chat-messages");
    const status = document.querySelector("#assistant-status");
    const sendButton = form?.querySelector("button[type='submit']");

    if (!form || !input || !messages || !status || !sendButton) {
        return;
    }

    let history = [];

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
            const result = await MindTraceAPI.sendChatMessage(message, history);
            appendMessage("assistant", result.reply);

            history = [
                ...history,
                { role: "user", content: message },
                { role: "assistant", content: result.reply },
            ].slice(-12);

            setStatus(`Reply received from ${result.model}.`, "success");
        } catch (error) {
            setStatus(error.message || "The chat request failed.", "error");
        } finally {
            sendButton.disabled = false;
            input.focus();
        }
    });
})();