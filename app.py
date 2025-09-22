from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import os
import json

app = Flask(__name__)
CORS(app)

# Get Perplexity API key from environment
PERPLEXITY_API_KEY = os.getenv('PERPLEXITY_API_KEY')

# Multi-language support
LANGUAGES = {
    'en': {
        'welcome': 'Hello! I\'m your healthcare assistant. How can I help you today?',
        'error': 'I apologize, but I\'m having trouble processing your request right now.',
        'disclaimer': 'Important: This chatbot provides general health information only. For emergencies, call your local emergency number immediately.'
    },
    'es': {
        'welcome': '¡Hola! Soy tu asistente de salud. ¿Cómo puedo ayudarte hoy?',
        'error': 'Lo siento, pero estoy teniendo problemas para procesar tu solicitud en este momento.',
        'disclaimer': 'Importante: Este chatbot proporciona información general de salud únicamente. Para emergencias, llama inmediatamente a tu número de emergencia local.'
    },
    'fr': {
        'welcome': 'Bonjour! Je suis votre assistant de santé. Comment puis-je vous aider aujourd\'hui?',
        'error': 'Je m\'excuse, mais j\'ai des difficultés à traiter votre demande en ce moment.',
        'disclaimer': 'Important: Ce chatbot fournit uniquement des informations générales sur la santé. Pour les urgences, appelez immédiatement votre numéro d\'urgence local.'
    },
    'de': {
        'welcome': 'Hallo! Ich bin Ihr Gesundheitsassistent. Wie kann ich Ihnen heute helfen?',
        'error': 'Entschuldigung, aber ich habe Schwierigkeiten, Ihre Anfrage zu bearbeiten.',
        'disclaimer': 'Wichtig: Dieser Chatbot bietet nur allgemeine Gesundheitsinformationen. Bei Notfällen rufen Sie sofort Ihre örtliche Notrufnummer an.'
    }
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        user_message = data.get('message', '')
        language = data.get('language', 'en')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        if not PERPLEXITY_API_KEY:
            return jsonify({'error': 'API key not configured'}), 500
        
        # Prepare the system prompt for healthcare context
        system_prompt = f"""You are a helpful healthcare assistant chatbot. Provide supportive, informative responses about general health topics, symptoms, and wellness advice. 
        Always remind users that this is for informational purposes only and they should consult healthcare professionals for medical advice.
        Be empathetic and understanding. If asked about emergencies, always direct users to seek immediate medical attention.
        Respond in {language if language in ['en', 'es', 'fr', 'de'] else 'en'} language."""
        
        # Call Perplexity API
        response = requests.post(
            'https://api.perplexity.ai/chat/completions',
            headers={
                'Authorization': f'Bearer {PERPLEXITY_API_KEY}',
                'Content-Type': 'application/json'
            },
            json={
                'model': 'llama-3.1-sonar-small-128k-online',
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_message}
                ],
                'temperature': 0.7,
                'max_tokens': 300,
                'stream': False
            }
        )
        
        if response.status_code == 200:
            ai_response = response.json()
            message = ai_response['choices'][0]['message']['content']
            return jsonify({'message': message})
        else:
            error_msg = LANGUAGES.get(language, LANGUAGES['en'])['error']
            return jsonify({'message': error_msg}), 500
            
    except Exception as e:
        language = 'en'  # Default fallback
        error_msg = LANGUAGES.get(language, LANGUAGES['en'])['error']
        return jsonify({'message': error_msg}), 500

@app.route('/api/languages')
def get_languages():
    return jsonify(list(LANGUAGES.keys()))

@app.route('/api/welcome/<language>')
def get_welcome(language):
    return jsonify({
        'welcome': LANGUAGES.get(language, LANGUAGES['en'])['welcome'],
        'disclaimer': LANGUAGES.get(language, LANGUAGES['en'])['disclaimer']
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)