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
            # Demo mode - provide sample healthcare responses
            return get_demo_response(user_message, language)
        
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

def get_demo_response(user_message, language):
    """Provide demo healthcare responses when API key is not available"""
    user_message_lower = user_message.lower()
    
    # Demo healthcare responses
    if any(word in user_message_lower for word in ['headache', 'head', 'pain']):
        responses = {
            'en': "For headaches, try resting in a quiet, dark room and staying hydrated. If headaches persist or are severe, please consult a healthcare professional.",
            'es': "Para dolores de cabeza, descanse en una habitación silenciosa y oscura y manténgase hidratado. Si los dolores de cabeza persisten o son severos, consulte a un profesional de la salud.",
            'fr': "Pour les maux de tête, reposez-vous dans une pièce calme et sombre et restez hydraté. Si les maux de tête persistent ou sont sévères, consultez un professionnel de la santé.",
            'de': "Bei Kopfschmerzen ruhen Sie sich in einem ruhigen, dunklen Raum aus und bleiben Sie hydratisiert. Wenn Kopfschmerzen anhalten oder schwerwiegend sind, konsultieren Sie einen Gesundheitsexperten."
        }
    elif any(word in user_message_lower for word in ['fever', 'temperature', 'hot']):
        responses = {
            'en': "For fever, rest and drink plenty of fluids. Monitor your temperature regularly. If fever is high (over 103°F/39.4°C) or persists, seek medical attention immediately.",
            'es': "Para la fiebre, descanse y beba muchos líquidos. Controle su temperatura regularmente. Si la fiebre es alta (más de 39.4°C) o persiste, busque atención médica inmediatamente.",
            'fr': "Pour la fièvre, reposez-vous et buvez beaucoup de liquides. Surveillez votre température régulièrement. Si la fièvre est élevée (plus de 39,4°C) ou persiste, consultez immédiatement un médecin.",
            'de': "Bei Fieber ruhen Sie sich aus und trinken Sie viel Flüssigkeit. Überwachen Sie Ihre Temperatur regelmäßig. Wenn das Fieber hoch ist (über 39,4°C) oder anhält, suchen Sie sofort einen Arzt auf."
        }
    elif any(word in user_message_lower for word in ['medication', 'medicine', 'pills']):
        responses = {
            'en': "It's important to take medications as prescribed by your doctor. Always follow the dosage instructions and never share medications with others. If you have questions about your medications, consult your pharmacist or doctor.",
            'es': "Es importante tomar los medicamentos según lo prescrito por su médico. Siempre siga las instrucciones de dosificación y nunca comparta medicamentos con otros. Si tiene preguntas sobre sus medicamentos, consulte a su farmacéutico o médico.",
            'fr': "Il est important de prendre les médicaments selon les prescriptions de votre médecin. Suivez toujours les instructions de dosage et ne partagez jamais de médicaments avec d'autres. Si vous avez des questions sur vos médicaments, consultez votre pharmacien ou médecin.",
            'de': "Es ist wichtig, Medikamente nach Anweisung Ihres Arztes einzunehmen. Befolgen Sie immer die Dosierungsanweisungen und teilen Sie niemals Medikamente mit anderen. Wenn Sie Fragen zu Ihren Medikamenten haben, wenden Sie sich an Ihren Apotheker oder Arzt."
        }
    else:
        responses = {
            'en': "Thank you for your question. For personalized medical advice, I recommend consulting with a healthcare professional. This is a demo response - for full AI-powered responses, a Perplexity API key is needed.",
            'es': "Gracias por su pregunta. Para consejos médicos personalizados, recomiendo consultar con un profesional de la salud. Esta es una respuesta de demostración - para respuestas completas impulsadas por IA, se necesita una clave API de Perplexity.",
            'fr': "Merci pour votre question. Pour des conseils médicaux personnalisés, je recommande de consulter un professionnel de la santé. Ceci est une réponse de démonstration - pour des réponses complètes alimentées par l'IA, une clé API Perplexity est nécessaire.",
            'de': "Vielen Dank für Ihre Frage. Für personalisierte medizinische Beratung empfehle ich, sich an einen Gesundheitsexperten zu wenden. Dies ist eine Demo-Antwort - für vollständige KI-gestützte Antworten ist ein Perplexity API-Schlüssel erforderlich."
        }
    
    return jsonify({'message': responses.get(language, responses['en'])})

@app.route('/api/welcome/<language>')
def get_welcome(language):
    return jsonify({
        'welcome': LANGUAGES.get(language, LANGUAGES['en'])['welcome'],
        'disclaimer': LANGUAGES.get(language, LANGUAGES['en'])['disclaimer']
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)