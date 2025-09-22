class HealthchatBot {
    constructor() {
        this.currentLanguage = 'en';
        this.isTyping = false;
        this.initializeElements();
        this.bindEvents();
        this.loadWelcomeMessage();
    }

    initializeElements() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.languageSelect = document.getElementById('languageSelect');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.welcomeMessage = document.getElementById('welcomeMessage');
        this.disclaimer = document.getElementById('disclaimer');
    }

    bindEvents() {
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        this.languageSelect.addEventListener('change', () => {
            this.currentLanguage = this.languageSelect.value;
            this.loadWelcomeMessage();
        });

        // Auto-resize input
        this.messageInput.addEventListener('input', () => {
            this.sendButton.disabled = this.messageInput.value.trim() === '';
        });
    }

    async loadWelcomeMessage() {
        try {
            const response = await fetch(`/api/welcome/${this.currentLanguage}`);
            const data = await response.json();
            
            this.welcomeMessage.textContent = data.welcome;
            this.disclaimer.innerHTML = `<strong>⚠️ Important:</strong> ${data.disclaimer}`;
        } catch (error) {
            console.error('Error loading welcome message:', error);
        }
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message || this.isTyping) return;

        // Add user message to chat
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        this.sendButton.disabled = true;

        // Show typing indicator
        this.showTyping();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    language: this.currentLanguage
                })
            });

            const data = await response.json();
            
            // Hide typing indicator
            this.hideTyping();

            if (response.ok) {
                // Add bot response with typing animation
                setTimeout(() => {
                    this.addMessage(data.message, 'bot');
                }, 500);
            } else {
                this.addMessage(data.message || 'I apologize, but I\'m having trouble right now. Please try again later.', 'bot');
            }
        } catch (error) {
            this.hideTyping();
            console.error('Error sending message:', error);
            this.addMessage('I\'m sorry, I\'m having connection issues. Please check your internet and try again.', 'bot');
        }
    }

    addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        messageDiv.textContent = text;

        // Insert before typing indicator or at the end
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator.style.display !== 'none') {
            this.chatMessages.insertBefore(messageDiv, typingIndicator);
        } else {
            this.chatMessages.appendChild(messageDiv);
        }

        // Scroll to bottom
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;

        // Re-enable send button
        this.sendButton.disabled = this.messageInput.value.trim() === '';
    }

    showTyping() {
        this.isTyping = true;
        this.typingIndicator.style.display = 'flex';
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        this.sendButton.disabled = true;
    }

    hideTyping() {
        this.isTyping = false;
        this.typingIndicator.style.display = 'none';
        this.sendButton.disabled = this.messageInput.value.trim() === '';
    }
}

// Initialize the chatbot when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new HealthchatBot();
});