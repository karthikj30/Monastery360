import os

class Config:
    SECRET_KEY = 'hjshjhdjah kjshkjdhjs'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///instance/database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Mail settings - Gmail SMTP configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587  # Use TLS port for Gmail (more compatible with cloud platforms)
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = os.environ.get('EMAIL_USER', 'itihaasdairy@gmail.com')
    # Sanitize Gmail App Password (remove spaces if user copied with spaces)
    _raw_mail_password = os.environ.get('EMAIL_PASSWORD', 'opuo ywpj izjy qnxf')
    MAIL_PASSWORD = _raw_mail_password.replace(' ', '') if _raw_mail_password else None
    MAIL_DEFAULT_SENDER = os.environ.get('EMAIL_USER', 'itihaasdairy@gmail.com')
    MAIL_MAX_EMAILS = None
    MAIL_ASCII_ATTACHMENTS = False
    MAIL_DEBUG = True
    MAIL_SUPPRESS_SEND = False
    # Add timeout settings to prevent worker timeouts
    MAIL_TIMEOUT = 10  # 10 seconds timeout
    MAIL_CONNECT_TIMEOUT = 10  # 10 seconds connection timeout
    
    # Upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'website', 'static', 'uploads')
    
    # Google Maps API key
    GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', '') 