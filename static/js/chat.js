document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chatForm");
    const userInput = document.getElementById("userInput");
    const chatMessages = document.getElementById("chatMessages");
    const sendButton = document.getElementById("sendButton");

    if (!chatForm || !userInput || !chatMessages || !sendButton) {
        console.error("Chat elements not found. Check index.html IDs.");
        return;
    }

    function appendInlineFormatting(element, text) {
        const markdownPattern = /(\*\*|__)(.+?)\1|(\*|_)([^*_]+)\3/g;
        let lastIndex = 0;
        let match;

        while ((match = markdownPattern.exec(text)) !== null) {
            element.appendChild(
                document.createTextNode(text.slice(lastIndex, match.index))
            );

            const formattedElement = document.createElement(match[1] ? "strong" : "em");
            formattedElement.textContent = match[2] || match[4];
            element.appendChild(formattedElement);
            lastIndex = markdownPattern.lastIndex;
        }

        element.appendChild(document.createTextNode(text.slice(lastIndex)));
    }

    function appendFormattedAnswer(element, answer) {
        const lines = answer.replace(/\r\n?/g, "\n").split("\n");
        let paragraphLines = [];
        let listElement = null;

        function flushParagraph() {
            if (!paragraphLines.length) return;

            const paragraph = document.createElement("p");
            appendInlineFormatting(paragraph, paragraphLines.join(" "));
            element.appendChild(paragraph);
            paragraphLines = [];
        }

        function flushList() {
            if (!listElement) return;
            element.appendChild(listElement);
            listElement = null;
        }

        lines.forEach((line) => {
            const trimmedLine = line.trim();

            if (!trimmedLine) {
                flushParagraph();
                flushList();
                return;
            }

            const headingMatch = trimmedLine.match(/^#{1,3}\s+(.+)$/);
            if (headingMatch) {
                flushParagraph();
                flushList();
                const heading = document.createElement("h3");
                appendInlineFormatting(heading, headingMatch[1]);
                element.appendChild(heading);
                return;
            }

            const unorderedMatch = trimmedLine.match(/^[-*]\s+(.+)$/);
            const orderedMatch = trimmedLine.match(/^\d+[.)]\s+(.+)$/);
            const listMatch = unorderedMatch || orderedMatch;

            if (listMatch) {
                flushParagraph();
                const listTag = orderedMatch ? "ol" : "ul";
                if (listElement && listElement.tagName.toLowerCase() !== listTag) {
                    flushList();
                }
                if (!listElement) {
                    listElement = document.createElement(listTag);
                }

                const item = document.createElement("li");
                appendInlineFormatting(item, listMatch[1]);
                listElement.appendChild(item);
                return;
            }

            flushList();
            paragraphLines.push(trimmedLine);
        });

        flushParagraph();
        flushList();
    }

    function appendSources(element, sources) {
        if (!Array.isArray(sources)) return;

        const validSources = [...new Set(
            sources.filter((source) => typeof source === "string" && source.trim())
        )];
        if (!validSources.length) return;

        const sourceList = document.createElement("div");
        sourceList.className = "message-sources";

        const label = document.createElement("span");
        label.className = "message-sources-label";
        label.textContent = "Sources";
        sourceList.appendChild(label);

        validSources.forEach((source) => {
            const sourceChip = document.createElement("span");
            sourceChip.className = "source-chip";
            sourceChip.textContent = source;
            sourceList.appendChild(sourceChip);
        });

        element.appendChild(sourceList);
    }

    function addMessage(message, sender, options = {}) {
        const messageElement = document.createElement("div");
        messageElement.classList.add("message", `${sender}-message`);

        if (sender === "bot") {
            const avatar = document.createElement("div");
            avatar.className = "message-avatar";
            avatar.setAttribute("aria-hidden", "true");

            const icon = document.createElement("i");
            icon.className = "fa-solid fa-robot";
            avatar.appendChild(icon);
            messageElement.appendChild(avatar);
        }

        const content = document.createElement("div");
        content.className = "message-content";

        const bubble = document.createElement("div");
        bubble.className = "message-bubble";
        if (options.formatMarkdown) {
            appendFormattedAnswer(bubble, message);
        } else {
            bubble.textContent = message;
        }
        content.appendChild(bubble);
        if (options.sources) {
            appendSources(content, options.sources);
        }

        messageElement.appendChild(content);
        chatMessages.appendChild(messageElement);

        chatMessages.scrollTop = chatMessages.scrollHeight;

        return messageElement;
    }

    // Show loading message
    function showLoading() {
        return addMessage("Thinking...", "bot");
    }

    // Send question to Flask backend
    async function sendMessage(question) {
        const cleanedQuestion = question.trim();

        if (!cleanedQuestion) return;

        addMessage(cleanedQuestion, "user");
        userInput.value = "";
        sendButton.disabled = true;

        const loadingMessage = showLoading();

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    question: cleanedQuestion
                })
            });

            const responseBody = await response.text();
            let data;

            try {
                data = responseBody.trim() ? JSON.parse(responseBody) : null;
            } catch {
                throw new Error(
                    `The server returned an invalid response (HTTP ${response.status}). Please try again.`
                );
            }

            loadingMessage.remove();

            if (!response.ok) {
                throw new Error(
                    data?.message || data?.error || `Request failed (HTTP ${response.status}).`
                );
            }

            if (!data || typeof data !== "object" || Array.isArray(data)) {
                throw new Error(
                    `The server returned an empty or invalid response (HTTP ${response.status}). Please try again.`
                );
            }

            addMessage(
                data.answer || "I couldn't generate an answer. Please try again.",
                "bot",
                { formatMarkdown: true, sources: data.sources }
            );

        } catch (error) {
            loadingMessage.remove();

            addMessage(
                error.message || "Sorry, something went wrong. Please try again.",
                "bot"
            );

            console.error("Chat API error:", error);

        } finally {
            sendButton.disabled = false;
            userInput.focus();
        }
    }

    // Handle form submission
    chatForm.addEventListener("submit", (event) => {
        event.preventDefault();
        sendMessage(userInput.value);
    });

    // Handle suggested questions
    document.querySelectorAll(".suggestion-btn").forEach((button) => {
        button.addEventListener("click", () => {
            const question =
                button.dataset.question || button.textContent.trim();

            sendMessage(question);
        });
    });
});