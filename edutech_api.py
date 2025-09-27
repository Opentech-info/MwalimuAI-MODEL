from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import torch
import os
import logging
from tempfile import NamedTemporaryFile
import uuid
from datetime import datetime
from edutech_ai_model import EduTechAI
from gtts import gTTS
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Global model instance
ai_model = None

def initialize_model():
    """Initialize the AI model."""
    global ai_model
    try:
        # Try to load fine-tuned model first, fallback to base model
        model_path = "./edutech_model"
        if os.path.exists(model_path):
            logger.info(f"Loading fine-tuned model from {model_path}")
            ai_model = EduTechAI()
            ai_model.load_model(model_path)
        else:
            logger.info("Loading base GPT-2 model")
            ai_model = EduTechAI()
        logger.info("Model initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize model: {e}")
        raise

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "model_loaded": ai_model is not None,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/generate', methods=['POST'])
def generate_response():
    """
    Generate AI response endpoint.
    
    Expected JSON input:
    {
        "prompt": "user input text",
        "voice": true/false,  # optional, default false
        "language": "sw" | "en",  # optional, default "sw"
        "max_length": 200,  # optional
        "temperature": 0.7,  # optional
        "type": "general" | "lesson_plan" | "financial_tip" | "quiz"  # optional
    }
    """
    try:
        data = request.json
        
        if not data or 'prompt' not in data:
            return jsonify({"error": "Prompt is required"}), 400
        
        prompt = data['prompt']
        use_voice = data.get('voice', False)
        language = data.get('language', 'sw')
        max_length = data.get('max_length', 200)
        temperature = data.get('temperature', 0.7)
        response_type = data.get('type', 'general')
        
        logger.info(f"Generating response for prompt: {prompt[:100]}...")
        
        # Generate response based on type
        if response_type == 'lesson_plan':
            age_group = data.get('age_group', '10-12')
            duration = data.get('duration', '45 minutes')
            lesson_plan = ai_model.generate_lesson_plan(prompt, age_group, duration, language)
            response_text = lesson_plan['content']
            metadata = lesson_plan
        elif response_type == 'financial_tip':
            audience = data.get('audience', 'children')
            context = data.get('context', 'saving')
            response_text = ai_model.generate_financial_tip(context, audience, language)
            metadata = {"context": context, "audience": audience}
        elif response_type == 'quiz':
            difficulty = data.get('difficulty', 'easy')
            quiz = ai_model.generate_quiz_question(prompt, difficulty, language)
            response_text = f"Question: {quiz['question']}\n\n"
            for key, option in quiz['options'].items():
                response_text += f"{key}: {option}\n"
            metadata = quiz
        else:
            response_text = ai_model.generate_response(
                prompt, 
                max_length=max_length, 
                temperature=temperature
            )
            metadata = {}
        
        # Generate voice if requested
        audio_data = None
        if use_voice:
            try:
                tts = gTTS(text=response_text, lang=language)
                
                # Create temporary file
                temp_file = NamedTemporaryFile(delete=False, suffix=".mp3")
                tts.save(temp_file.name)
                
                # Read file and encode as base64
                with open(temp_file.name, 'rb') as audio_file:
                    audio_data = base64.b64encode(audio_file.read()).decode('utf-8')
                
                # Clean up temp file
                os.unlink(temp_file.name)
                
                logger.info("Voice audio generated successfully")
                
            except Exception as e:
                logger.error(f"Failed to generate voice: {e}")
                audio_data = None
        
        response = {
            "success": True,
            "response": response_text,
            "metadata": metadata,
            "language": language,
            "timestamp": datetime.now().isoformat()
        }
        
        if audio_data:
            response["audio"] = {
                "data": audio_data,
                "format": "mp3",
                "encoding": "base64"
            }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error generating response: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/lesson-plan', methods=['POST'])
def create_lesson_plan():
    """Specialized endpoint for lesson plan generation."""
    try:
        data = request.json
        
        topic = data.get('topic', '')
        age_group = data.get('age_group', '10-12')
        duration = data.get('duration', '45 minutes')
        language = data.get('language', 'sw')
        use_voice = data.get('voice', False)
        
        if not topic:
            return jsonify({"error": "Topic is required"}), 400
        
        lesson_plan = ai_model.generate_lesson_plan(topic, age_group, duration, language)
        
        # Generate voice if requested
        audio_data = None
        if use_voice:
            try:
                tts = gTTS(text=lesson_plan['content'], lang=language)
                temp_file = NamedTemporaryFile(delete=False, suffix=".mp3")
                tts.save(temp_file.name)
                
                with open(temp_file.name, 'rb') as audio_file:
                    audio_data = base64.b64encode(audio_file.read()).decode('utf-8')
                
                os.unlink(temp_file.name)
            except Exception as e:
                logger.error(f"Failed to generate voice for lesson plan: {e}")
        
        response = {
            "success": True,
            "lesson_plan": lesson_plan,
            "timestamp": datetime.now().isoformat()
        }
        
        if audio_data:
            response["audio"] = {
                "data": audio_data,
                "format": "mp3",
                "encoding": "base64"
            }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error creating lesson plan: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/financial-tip', methods=['POST'])
def get_financial_tip():
    """Specialized endpoint for financial tip generation."""
    try:
        data = request.json
        
        context = data.get('context', 'saving')
        audience = data.get('audience', 'children')
        language = data.get('language', 'sw')
        use_voice = data.get('voice', False)
        
        tip = ai_model.generate_financial_tip(context, audience, language)
        
        # Generate voice if requested
        audio_data = None
        if use_voice:
            try:
                tts = gTTS(text=tip, lang=language)
                temp_file = NamedTemporaryFile(delete=False, suffix=".mp3")
                tts.save(temp_file.name)
                
                with open(temp_file.name, 'rb') as audio_file:
                    audio_data = base64.b64encode(audio_file.read()).decode('utf-8')
                
                os.unlink(temp_file.name)
            except Exception as e:
                logger.error(f"Failed to generate voice for financial tip: {e}")
        
        response = {
            "success": True,
            "tip": tip,
            "context": context,
            "audience": audience,
            "language": language,
            "timestamp": datetime.now().isoformat()
        }
        
        if audio_data:
            response["audio"] = {
                "data": audio_data,
                "format": "mp3",
                "encoding": "base64"
            }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error generating financial tip: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/quiz', methods=['POST'])
def create_quiz():
    """Specialized endpoint for quiz generation."""
    try:
        data = request.json
        
        topic = data.get('topic', '')
        difficulty = data.get('difficulty', 'easy')
        language = data.get('language', 'sw')
        use_voice = data.get('voice', False)
        
        if not topic:
            return jsonify({"error": "Topic is required"}), 400
        
        quiz = ai_model.generate_quiz_question(topic, difficulty, language)
        
        # Generate voice for question if requested
        audio_data = None
        if use_voice:
            try:
                question_text = f"Question: {quiz['question']}. "
                for key, option in quiz['options'].items():
                    question_text += f"Option {key}: {option}. "
                
                tts = gTTS(text=question_text, lang=language)
                temp_file = NamedTemporaryFile(delete=False, suffix=".mp3")
                tts.save(temp_file.name)
                
                with open(temp_file.name, 'rb') as audio_file:
                    audio_data = base64.b64encode(audio_file.read()).decode('utf-8')
                
                os.unlink(temp_file.name)
            except Exception as e:
                logger.error(f"Failed to generate voice for quiz: {e}")
        
        response = {
            "success": True,
            "quiz": quiz,
            "timestamp": datetime.now().isoformat()
        }
        
        if audio_data:
            response["audio"] = {
                "data": audio_data,
                "format": "mp3",
                "encoding": "base64"
            }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error creating quiz: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/models/info', methods=['GET'])
def get_model_info():
    """Get information about the loaded model."""
    try:
        if ai_model is None:
            return jsonify({"error": "Model not loaded"}), 500
        
        info = {
            "model_name": ai_model.model_name,
            "device": ai_model.device,
            "supports_swahili": True,
            "supports_english": True,
            "features": [
                "General conversation",
                "Lesson plan generation",
                "Financial tips",
                "Quiz creation",
                "Text-to-speech"
            ],
            "languages": ["sw", "en"],
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify(info)
        
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    # Initialize model before starting the server
    print("Initializing EduTech AI Model...")
    initialize_model()
    
    # Start the Flask server
    print("Starting EduTech API Server...")
    print("Server will be available at: http://localhost:5000")
    print("Available endpoints:")
    print("  POST /generate - Generate AI response")
    print("  POST /lesson-plan - Create lesson plan")
    print("  POST /financial-tip - Get financial tip")
    print("  POST /quiz - Create quiz question")
    print("  GET /models/info - Get model information")
    print("  GET /health - Health check")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
