
import os
import secrets
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))

def generate_secret_key():
    """Generate a cryptographically secure secret key"""
    return secrets.token_urlsafe(32)

def validate_secret_key(key):
    """Validate that a secret key meets security requirements"""
    if not key:
        return False
    if key in ['dev-key-123', 'jwt-secret-123', 'your-secret-key-here']:
        return False
    if len(key) < 32:
        return False
    return True

class Config:
    # Critical: These must be set via environment variables
    SECRET_KEY = os.environ.get('SECRET_KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
    
    # Validate secret keys on startup
    if not validate_secret_key(SECRET_KEY):
        raise ValueError(
            "SECRET_KEY environment variable must be set with a secure value (minimum 32 characters). "
            "Generate one with: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
        )
    
    if not validate_secret_key(JWT_SECRET_KEY):
        raise ValueError(
            "JWT_SECRET_KEY environment variable must be set with a secure value (minimum 32 characters). "
            "Generate one with: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
        )
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)  # Reduced from 24 hours to 15 minutes
    JWT_TOKEN_LOCATION = ['headers']  # Accept JWT from Authorization header
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size

    # Email configuration (development defaults)
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'localhost'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 25)
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME') or None
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD') or None
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS') in ['true', '1', 'True']
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL') in ['true', '1', 'True']
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER') or 'noreply@example.com'
    MAIL_SUPPRESS_SEND = True  # don't send real emails by default in development
    MAIL_DEBUG = True

class DevelopmentConfig(Config):
    DEBUG = True
    MAIL_SUPPRESS_SEND = True
    MAIL_DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    MAIL_SUPPRESS_SEND = False
    MAIL_DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
