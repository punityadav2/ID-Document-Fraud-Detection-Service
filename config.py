"""
Configuration module for ID Document Fraud Detection Service
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration"""
    
    # Flask
    DEBUG = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
    ENV = os.getenv('FLASK_ENV', 'development')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Upload settings
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB default
    UPLOAD_FOLDER = os.getenv('UPLOAD_DIRECTORY', './uploads')
    ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,gif,bmp,pdf').split(','))
    
    # Image processing
    IMAGE_MAX_WIDTH = int(os.getenv('IMAGE_MAX_WIDTH', 2048))
    IMAGE_MAX_HEIGHT = int(os.getenv('IMAGE_MAX_HEIGHT', 2048))
    
    # Tesseract OCR
    TESSERACT_PATH = os.getenv('TESSERACT_PATH')
    
    # Groq LLM API
    GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')
    GROQ_MODEL = os.getenv('GROQ_MODEL', 'mixtral-8x7b-32768')
    GROQ_API_TIMEOUT = int(os.getenv('GROQ_API_TIMEOUT', 60))
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Create upload folder if it doesn't exist
    @staticmethod
    def init_app():
        """Initialize application configuration"""
        Path(Config.UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    MAX_FILE_SIZE = 5242880  # 5MB for testing


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False


def get_config():
    """Get appropriate configuration based on environment"""
    env = os.getenv('FLASK_ENV', 'development')
    
    if env == 'testing':
        return TestingConfig
    elif env == 'production':
        return ProductionConfig
    else:
        return DevelopmentConfig
