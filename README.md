# 🎓 EduTech AI Assistant

A production-ready AI-powered educational assistant focused on financial literacy, lesson planning, and practical life skills for African users. Supports both Swahili and English languages with text-to-speech capabilities.

## ✨ Features

- **🤖 AI-Powered Assistant**: Built on GPT-2 architecture, fine-tunable for educational content
- **🌍 Bilingual Support**: Full support for Swahili and English languages
- **🔊 Text-to-Speech**: Optional voice output for generated responses
- **📚 Multiple Content Types**:
  - General conversation and Q&A
  - Structured lesson plan generation
  - Financial literacy tips
  - Interactive quiz creation
- **🎨 Modern Web Interface**: Responsive design with real-time chat
- **☁️ Cloud-Ready**: Docker support for easy deployment on Render, Railway, or any cloud platform
- **📱 Mobile-Friendly**: Works seamlessly on mobile and desktop devices

## 🚀 Quick Start

### Option 1: Using the Startup Script (Recommended)

```bash
# Install dependencies and start the server
python start_server.py --install-deps

# Or just start the server (if dependencies are already installed)
python start_server.py
```

### Option 2: Manual Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Start the server**:
```bash
python edutech_api.py
```

3. **Open the web interface**:
Navigate to `http://localhost:5000/edutech_assistant.html`

## 📁 Project Structure

```
├── edutech_ai_model.py     # Core AI model implementation
├── edutech_api.py          # Flask API server
├── edutech_assistant.html  # Web interface
├── requirements.txt        # Python dependencies
├── Dockerfile             # Docker configuration
├── start_server.py        # Startup script
└── README.md              # This file
```

## 🔧 Configuration

### Environment Variables

- `FLASK_ENV`: Set to 'development' for debug mode, 'production' for deployment
- `PYTHONPATH`: Set to the app directory

### Model Configuration

The system supports multiple model configurations:

- **Base Model**: GPT-2 (default, good for testing)
- **Fine-tuned Model**: Place your fine-tuned model in `./edutech_model/` directory

### API Endpoints

#### General AI Response
```
POST /generate
Content-Type: application/json

{
  "prompt": "Explain financial literacy to a 10-year-old in Swahili",
  "voice": true,
  "language": "sw",
  "max_length": 200,
  "temperature": 0.7,
  "type": "general"
}
```

#### Lesson Plan Generation
```
POST /lesson-plan
Content-Type: application/json

{
  "topic": "budgeting",
  "age_group": "10-12",
  "duration": "45 minutes",
  "language": "sw",
  "voice": true
}
```

#### Financial Tips
```
POST /financial-tip
Content-Type: application/json

{
  "context": "saving",
  "audience": "children",
  "language": "sw",
  "voice": true
}
```

#### Quiz Generation
```
POST /quiz
Content-Type: application/json

{
  "topic": "financial literacy",
  "difficulty": "easy",
  "language": "sw",
  "voice": true
}
```

#### System Endpoints
- `GET /health` - Health check
- `GET /models/info` - Model information

## 🌐 Deployment Options

### Local Development

1. **Start the server**:
```bash
python start_server.py
```

2. **Access the interface**: `http://localhost:5000/edutech_assistant.html`

### Using ngrok for Public Access

1. **Start the server**:
```bash
python start_server.py
```

2. **Expose with ngrok**:
```bash
ngrok http 5000
```

3. **Use the ngrok URL** in your web interface

### Cloud Deployment (Render/Railway)

#### Using Docker

1. **Build the image**:
```bash
docker build -t edutech-ai .
```

2. **Run locally**:
```bash
docker run -p 5000:5000 edutech-ai
```

3. **Deploy to Render**:
- Push your code to GitHub
- Connect to Render
- Render will automatically build using the Dockerfile

#### Direct Python Deployment

1. **Upload files to your cloud service**
2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Start the server**:
```bash
python edutech_api.py
```

## 🎯 Fine-tuning the Model

### Preparing Your Dataset

Create a JSON file with your training data:

```json
[
  {"text": "Explain what saving money means to a 12-year-old in Swahili."},
  {"text": "Create a lesson plan on assets vs liabilities for 10-year-olds."},
  {"text": "What is the importance of budgeting for a small business?"}
]
```

### Fine-tuning Process

```python
from edutech_ai_model import EduTechAI
from datasets import load_dataset

# Load your dataset
dataset = load_dataset('json', data_files='training_data.json')

# Initialize model
ai = EduTechAI()

# Fine-tune
ai.fine_tune(
    dataset['train'],
    output_dir='./edutech_model',
    epochs=3,
    batch_size=2
)
```

## 📱 Web Interface Features

### Chat Interface
- Real-time conversation with AI assistant
- Message history
- Loading indicators
- Error handling

### Controls Panel
- **Voice Output Toggle**: Enable/disable text-to-speech
- **Language Selection**: Switch between Swahili and English
- **Response Type**: Choose between general, lesson plan, financial tip, or quiz
- **Response Length**: Control maximum response length
- **Creativity Level**: Adjust response randomness

### Quick Actions
- Pre-configured prompts for common use cases
- One-click access to frequent queries

## 🔍 Testing

### Test the Model
```bash
python start_server.py --test-only
```

### Test API Endpoints
```bash
# Health check
curl http://localhost:5000/health

# Model info
curl http://localhost:5000/models/info

# Generate response
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello", "language": "en"}'
```

## 🛠️ Development

### Adding New Features

1. **Extend the AI Model** (`edutech_ai_model.py`):
```python
def generate_custom_content(self, topic, style):
    # Your custom implementation
    pass
```

2. **Add API Endpoint** (`edutech_api.py`):
```python
@app.route('/custom-endpoint', methods=['POST'])
def custom_endpoint():
    # Your endpoint logic
    pass
```

3. **Update Web Interface** (`edutech_assistant.html`):
```javascript
async function callCustomEndpoint() {
    // Your frontend logic
}
```

### Customizing the System Prompt

Edit the system prompt in `edutech_ai_model.py` to change the AI's behavior:

```python
system_prompt = """You are EduTechGPT, a highly intelligent, interactive AI tutor...
# Customize this prompt to match your specific needs
"""
```

## 📊 Performance Considerations

### Hardware Requirements
- **CPU**: Modern multi-core processor recommended
- **RAM**: 4GB minimum, 8GB+ recommended
- **GPU**: Optional, but improves response time for larger models

### Model Size Options
- **GPT-2 Small**: ~117MB parameters, fast, good for testing
- **GPT-2 Medium**: ~345MB parameters, better quality
- **GPT-2 Large**: ~774MB parameters, best quality, requires more resources

### Optimization Tips
- Use smaller models for deployment on free tiers
- Enable GPU acceleration if available
- Cache frequently used responses
- Implement response streaming for better UX

## 🔒 Security Considerations

### Production Deployment
- Use HTTPS in production
- Implement rate limiting
- Add authentication for API endpoints
- Validate all input parameters
- Monitor for abuse

### Data Privacy
- No user data is stored by default
- All processing happens in real-time
- Audio files are temporary and automatically cleaned up

## 🐛 Troubleshooting

### Common Issues

#### Model Loading Errors
```bash
# Ensure you have enough disk space
df -h

# Check Python version (3.8+ recommended)
python --version
```

#### Port Already in Use
```bash
# Change port in startup script
python start_server.py --port 5001
```

#### Memory Issues
```bash
# Use a smaller model
# Or reduce batch size in fine-tuning
```

#### Dependency Issues
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

### Getting Help

1. Check the logs for error messages
2. Run the test script: `python start_server.py --test-only`
3. Verify all dependencies are installed
4. Check port availability

## 📈 Future Enhancements

### Planned Features
- [ ] Voice input support (speech-to-text)
- [ ] User authentication and profiles
- [ ] Conversation history
- [ ] Multi-language support expansion
- [ ] Advanced analytics dashboard
- [ ] Mobile app integration
- [ ] Offline mode support

### Model Improvements
- [ ] Support for larger models (GPT-3, LLaMA)
- [ ] Fine-tuning on African educational datasets
- [ ] Domain-specific adapters
- [ ] Real-time learning capabilities

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for the GPT-2 model architecture
- Hugging Face for the Transformers library
- Google for the Text-to-Speech service
- The African EdTech community for inspiration and feedback

---

**Made with ❤️ for African Education**
