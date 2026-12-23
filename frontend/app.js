
const API_URL = "http://127.0.0.1:8000";

const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const chatMessages = document.getElementById("chat-messages");
const loading = document.getElementById("loading");

// Create a session ID for this conversation
const sessionId = "frontend-" + Date.now();

// Add a message to the chat screen
function addMessage(role, message) {
    const messageElement = document.createElement("p");

    const label = document.createElement("strong");
    label.textContent = role + ": ";

    const content = document.createElement("span");
    content.textContent = message;

    messageElement.appendChild(label);
    messageElement.appendChild(content);

    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Handle chat form submission
chatForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) {
        return;
    }

    addMessage("You", message);

    messageInput.value = "";
    loading.hidden = false;

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        if (!response.ok) {
            throw new Error("Unable to get a response from the assistant.");
        }

        const data = await response.json();

        addMessage("Assistant", data.answer);

        // Display document sources
        if (data.sources && data.sources.length > 0) {
            const sourceElement = document.createElement("p");
            sourceElement.textContent = "Sources: " +
                data.sources.map(source =>
                    `${source.filename} (Page ${source.page ?? "N/A"})`
                ).join(", ");

            sourceElement.style.fontSize = "13px";
            sourceElement.style.color = "#64748b";

            chatMessages.appendChild(sourceElement);
        }

    } catch (error) {
        addMessage("Error", error.message);

    } finally {
        loading.hidden = true;
    }
});

// Document upload elements
const fileInput = document.getElementById("file-input");
const uploadButton = document.getElementById("upload-button");
const uploadStatus = document.getElementById("upload-status");

// Handle document upload
uploadButton.addEventListener("click", async function () {
    const file = fileInput.files[0];

    if (!file) {
        uploadStatus.textContent = "Please select a PDF or DOCX file.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadStatus.textContent = "Uploading document...";

    try {
        const response = await fetch(`${API_URL}/documents`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Document upload failed.");
        }

        uploadStatus.textContent =
            `Successfully uploaded ${data.filename}. ` +
            `${data.chunks_created} chunks created.`;

        fileInput.value = "";

    } catch (error) {
        uploadStatus.textContent = error.message;
    }
});

// Email draft elements
const draftButton = document.getElementById("draft-button");
const emailTone = document.getElementById("email-tone");
const emailSubject = document.getElementById("email-subject");
const emailBody = document.getElementById("email-body");
const draftStatus = document.getElementById("draft-status");

// Handle email draft
draftButton.addEventListener("click", async function () {
    draftStatus.textContent = "Generating email draft...";
    draftButton.disabled = true;

    try {
        const response = await fetch(`${API_URL}/draft-email`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session_id: sessionId,
                tone: emailTone.value
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to generate email draft.");
        }

        emailSubject.value = data.subject;
        emailBody.value = data.body;

        draftStatus.textContent = "Email draft generated successfully!";

    } catch (error) {
        draftStatus.textContent = error.message;

    } finally {
        draftButton.disabled = false;
    }
});
