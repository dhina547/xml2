"""
Configuration module for Flask application.

Handles environment variables and application settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Project root directory
BASE_DIR = Path(__file__).parent

# Flask configuration
DEBUG = os.getenv('FLASK_ENV', 'production') == 'development'
SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Upload configuration
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500 MB max file size

# API configuration
API_TIMEOUT = 300  # 5 minutes for comparison
CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5000')

# Port configuration
PORT = int(os.getenv('PORT', 5000))
HOST = os.getenv('HOST', '0.0.0.0')

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
