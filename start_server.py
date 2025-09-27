#!/usr/bin/env python3
"""
EduTech AI Server Startup Script
This script provides an easy way to start the EduTech AI server with various options.
"""

import os
import sys
import argparse
import subprocess
import webbrowser
import time
import threading
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed."""
    try:
        import torch
        import transformers
        import flask
        import flask_cors
        import gtts
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def start_server(host="0.0.0.0", port=5000, debug=False):
    """Start the Flask server."""
    print(f"🚀 Starting EduTech AI Server on {host}:{port}")
    
    # Set environment variables
    os.environ['FLASK_ENV'] = 'development' if debug else 'production'
    
    # Import and run the server
    try:
        from edutech_api import app
        app.run(host=host, port=port, debug=debug)
    except ImportError as e:
        print(f"❌ Failed to import server: {e}")
        return False
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False

def open_browser(url, delay=3):
    """Open browser after a delay."""
    def _open():
        time.sleep(delay)
        try:
            webbrowser.open(url)
            print(f"🌐 Opened {url} in browser")
        except Exception as e:
            print(f"⚠️ Could not open browser: {e}")
    
    thread = threading.Thread(target=_open)
    thread.daemon = True
    thread.start()

def test_model():
    """Test the AI model functionality."""
    print("🧪 Testing AI Model...")
    try:
        from edutech_ai_model import EduTechAI
        
        # Initialize model
        ai = EduTechAI()
        
        # Test basic functionality
        test_prompt = "Explain saving money in simple terms"
        response = ai.generate_response(test_prompt, max_length=100)
        
        print(f"✅ Model test successful")
        print(f"Prompt: {test_prompt}")
        print(f"Response: {response}")
        return True
        
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="EduTech AI Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=5000, help="Port to bind to (default: 5000)")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    parser.add_argument("--no-browser", action="store_true", help="Don't open browser automatically")
    parser.add_argument("--test-only", action="store_true", help="Only test the model, don't start server")
    parser.add_argument("--install-deps", action="store_true", help="Install dependencies before starting")
    
    args = parser.parse_args()
    
    print("🎓 EduTech AI Server")
    print("=" * 50)
    
    # Install dependencies if requested
    if args.install_deps:
        if not install_dependencies():
            sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        if args.install_deps:
            sys.exit(1)
        else:
            print("Run with --install-deps to install dependencies")
            sys.exit(1)
    
    # Test model
    if not test_model():
        print("❌ Model test failed. Please check your setup.")
        sys.exit(1)
    
    if args.test_only:
        print("✅ Model test completed successfully")
        return
    
    # Start server
    server_url = f"http://{args.host}:{args.port}"
    
    if not args.no_browser:
        if args.host == "0.0.0.0":
            # For local development, use localhost
            open_browser(f"http://localhost:{args.port}")
        else:
            open_browser(server_url)
    
    print(f"🌐 Server will be available at: {server_url}")
    print(f"📄 Web interface: {server_url}/edutech_assistant.html")
    print(f"🔍 Health check: {server_url}/health")
    print(f"📚 API documentation: {server_url}/models/info")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        start_server(args.host, args.port, args.debug)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
