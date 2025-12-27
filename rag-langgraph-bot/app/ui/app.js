// Chat application JavaScript
const API_BASE = '';

let sessionId = `session_${Date.now()}`;

const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendButton = document.getElementById('send-button');
const clearButton = document.getElementById('clear-button');
const ingestButton = document.getElementById('ingest-button');

// Send message
async function sendMessage() {
    const message = chatInput.value.trim();
    if (!message) return;

    // Add user message to UI
    addMessage(message, 'user');
    chatInput.value = '';

    // Show loading indicator
    const loadingId = addMessage('Thinking...', 'bot', true);

    try {
        // Send to API
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Failed to get response');
        }

        // Update session ID if server returned a different one
        if (data.session_id) {
            sessionId = data.session_id;
        }
        
        // Update loading message with actual response
        updateMessage(loadingId, data.response, 'bot');
    } catch (error) {
        console.error('Error:', error);
        updateMessage(loadingId, `Error: ${error.message}`, 'bot');
    }
}

// Add message to chat
function addMessage(text, sender, isLoading = false) {
    const messageDiv = document.createElement('div');
    const messageId = `msg_${Date.now()}_${Math.random()}`;
    messageDiv.id = messageId;
    messageDiv.className = `message ${sender}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    if (isLoading) {
        contentDiv.innerHTML = '<span class="loading">' + text + '</span>';
    } else {
        contentDiv.textContent = text;
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageId;
}

// Update existing message
function updateMessage(messageId, text, sender) {
    const messageDiv = document.getElementById(messageId);
    if (messageDiv) {
        const contentDiv = messageDiv.querySelector('.message-content');
        if (contentDiv) {
            contentDiv.innerHTML = '';
            contentDiv.textContent = text;
        }
    }
}

// Clear chat
function clearChat() {
    chatMessages.innerHTML = `
        <div class="message bot-message">
            <div class="message-content">
                Chat cleared. How can I help you?
            </div>
        </div>
    `;
    sessionId = `session_${Date.now()}`;
}

// Ingest documents
async function ingestDocuments() {
    const originalText = ingestButton.textContent;
    ingestButton.textContent = 'Ingesting...';
    ingestButton.disabled = true;

    try {
        const response = await fetch(`${API_BASE}/ingest`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Ingestion failed');
        }

        alert(`Success: ${data.message}`);
    } catch (error) {
        console.error('Error:', error);
        alert(`Error: ${error.message}`);
    } finally {
        ingestButton.textContent = originalText;
        ingestButton.disabled = false;
    }
}

// Event listeners
sendButton.addEventListener('click', sendMessage);
clearButton.addEventListener('click', clearChat);
ingestButton.addEventListener('click', ingestDocuments);

chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

// Focus input on load
chatInput.focus();

