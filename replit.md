# Health-Care-Chatbot

## Overview

A multilingual healthcare chatbot web application built with Flask that provides general health information to users. The application features a conversational interface with support for English, Spanish, French, and German languages. The chatbot integrates with Google Gemini API to provide AI-powered responses to healthcare-related queries while maintaining appropriate disclaimers about the limitations of automated medical advice.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
The frontend is built with vanilla HTML, CSS, and JavaScript following a client-side rendering approach. The user interface features:
- **Component-based JavaScript**: Uses a `HealthchatBot` class to manage chat functionality and state
- **Responsive design**: CSS Grid and Flexbox layout for mobile-first responsive design
- **Real-time interaction**: Asynchronous communication with the backend via fetch API
- **Visual feedback**: Typing indicators and animated robot avatar for enhanced user experience

### Backend Architecture
The backend follows a simple Flask web framework pattern:
- **RESTful API design**: Separate endpoints for chat interactions and language-specific content
- **Stateless architecture**: Each API request is independent with no session management
- **Error handling**: Graceful degradation with localized error messages
- **CORS enabled**: Cross-origin requests supported for flexible deployment

### Language Support System
Implements a dictionary-based internationalization approach:
- **Static translation storage**: Predefined translations stored in Python dictionaries
- **Runtime language switching**: Dynamic content updates based on user selection
- **Fallback mechanism**: Defaults to English if unsupported language is requested

### AI Integration Pattern
Uses external AI service integration with proper abstraction:
- **API key management**: Environment-based configuration for security
- **Request/response handling**: Structured data flow between frontend, backend, and AI service
- **Error isolation**: AI service failures don't crash the entire application

## External Dependencies

### Third-party APIs
- **Google Gemini API**: Primary AI service for generating healthcare-related responses using gemini-2.5-flash model
- **Environment configuration**: API key management through system environment variables

### Frontend Libraries
- **No external JavaScript frameworks**: Vanilla JavaScript approach for minimal dependencies
- **Custom CSS**: No external CSS frameworks, using modern CSS features like Grid and Flexbox

### Backend Dependencies
- **Flask**: Core web framework for Python
- **Flask-CORS**: Cross-origin resource sharing support
- **Google GenAI**: Google's official library for Gemini API integration
- **Standard Python libraries**: os, json for configuration and data handling

### Deployment Requirements
- **Environment variables**: GEMINI_API_KEY must be configured
- **Static file serving**: Flask serves CSS and JavaScript assets
- **Template rendering**: Jinja2 templating for HTML generation