from flask import Flask, session
from flask_sqlalchemy import SQLAlchemy
try:
    from flask_migrate import Migrate
    _MIGRATIONS_ENABLED = True
except Exception as _e:
    print(f"WARNING: Flask-Migrate not available or failed to import: {_e}")
    _MIGRATIONS_ENABLED = False
from os import path
from flask_login import LoginManager, current_user
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from website.translations import translations
from website.chatbot import chatbot_bp
from flask_mail import Mail
from .email_utils import mail
try:
    from authlib.integrations.flask_client import OAuth
    _OAUTH_AVAILABLE = True
except Exception as _oauth_e:
    print(f"WARNING: Authlib not available: {_oauth_e}")
    _OAUTH_AVAILABLE = False
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception as _dotenv_e:
    print(f"WARNING: python-dotenv not available: {_dotenv_e}")
from flask_babel import Babel
import config  # Changed from relative import

db = SQLAlchemy()
migrate = Migrate() if _MIGRATIONS_ENABLED else None
DB_NAME = "database.db"

# Note: Removed spaCy dependency as it was unused and caused startup errors

def create_app(config_class=config.Config):  # Updated to use config.Config
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.config['SECRET_KEY'] = 'hjshjhdjah kjshkjdhjs'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
    
    # Add Google Maps API key configuration
    app.config['GOOGLE_MAPS_API_KEY'] = os.environ.get('GOOGLE_MAPS_API_KEY', '')
    
    if not app.config['GOOGLE_MAPS_API_KEY']:
        print("WARNING: Google Maps API key not set! Please set GOOGLE_MAPS_API_KEY environment variable.")
    
    # Create uploads directory if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Mail settings
    email_user = os.environ.get('EMAIL_USER')
    email_password = os.environ.get('EMAIL_PASSWORD')
    if email_password:
        # Remove spaces users sometimes copy into 16-char Gmail App Passwords
        email_password = email_password.replace(' ', '')
        if len(email_password) != 16:
            print("WARNING: EMAIL_PASSWORD (after sanitizing spaces) is not 16 characters. Check Gmail App Password.")
    
    if not email_user or not email_password:
        print("WARNING: Email credentials not set! Please set EMAIL_USER and EMAIL_PASSWORD environment variables.")
        print(f"Current EMAIL_USER: {'Set' if email_user else 'Not Set'}")
        print(f"Current EMAIL_PASSWORD: {'Set' if email_password else 'Not Set'}")
    
    # If SendGrid API key present, prefer using domain-based sender; otherwise fallback to Gmail SMTP config
    sendgrid_key_present = bool(os.environ.get('SENDGRID_API_KEY'))
    mail_server = 'smtp.gmail.com'
    mail_port = 587
    use_tls = True
    if sendgrid_key_present:
        # Keep minimal SMTP config (still needed for flask-mail init) but sending will use Web API first
        print("INFO: SENDGRID_API_KEY detected. SendGrid Web API will be primary email transport.")
    app.config.update(
        MAIL_SERVER=mail_server,
        MAIL_PORT=mail_port,
        MAIL_USE_TLS=use_tls,
        MAIL_USE_SSL=not use_tls and False,
        MAIL_USERNAME=email_user,
        MAIL_PASSWORD=email_password,
        MAIL_DEFAULT_SENDER=email_user,
        MAIL_MAX_EMAILS=None,
        MAIL_ASCII_ATTACHMENTS=False,
        MAIL_DEBUG=not sendgrid_key_present,  # reduce noise when using SendGrid
        MAIL_SUPPRESS_SEND=False,
        MAIL_TIMEOUT=10,
        MAIL_CONNECT_TIMEOUT=10
    )

    try:
        mail.init_app(app)
        with app.app_context():
            # Test email configuration
            mail.connect()
            print("Email configuration successful!")
            print(f"Using email: {email_user}")
            print("Make sure you have:")
            print("1. Enabled 2-Step Verification in your Google Account")
            print("2. Generated an App Password for this application")
            print("3. Used the App Password (not your regular Gmail password)")
    except Exception as e:
        print(f"Error initializing email: {str(e)}")
        print("Common issues:")
        print("1. Gmail 2-Step Verification not enabled")
        print("2. Using regular password instead of App Password")
        print("3. Incorrect App Password format")
        print("4. Gmail account security settings blocking access")

    db.init_app(app)
    if _MIGRATIONS_ENABLED and migrate is not None:
        migrate.init_app(app, db)

    from .views import views
    from .auth import auth
    from .merchandise import merchandise_bp

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')
    app.register_blueprint(chatbot_bp, url_prefix='/chatbot')
    app.register_blueprint(merchandise_bp)

    from .models import User, Note, Site, Category, Region, IsoCode, Booking, Guide, GuideDetails, Transaction, TourPackage, Review
    from .merchandise_models import Merchandise, CartItem, Order, OrderItem
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(id):
        return User.query.get(int(id))

    # Translation helper
    @app.context_processor
    def utility_processor():
        def _(key):
            lang = session.get('lang', 'en')
            return translations[lang].get(key, translations['en'].get(key, key))
        return dict(_=_)

    @app.context_processor
    def inject_user():
        return dict(user=current_user)

    # Language switcher route
    @app.route('/change-language', methods=['POST'])
    def change_language():
        from flask import request, jsonify
        data = request.get_json()
        lang = data.get('lang')
        if lang in translations:
            session['lang'] = lang
        return jsonify({'status': 'success'})

    with app.app_context():
        db.create_all()

    # Configure Google OAuth if Authlib present
    if _OAUTH_AVAILABLE:
        oauth = OAuth(app)
        google_client_id = os.environ.get('GOOGLE_OAUTH_CLIENT_ID')
        google_client_secret = os.environ.get('GOOGLE_OAUTH_CLIENT_SECRET')
        if not google_client_id or not google_client_secret:
            print("WARNING: Google OAuth CLIENT_ID/CLIENT_SECRET not set. Set GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_CLIENT_SECRET env vars.")
        oauth.register(
            name='google',
            client_id=google_client_id,
            client_secret=google_client_secret,
            access_token_url='https://oauth2.googleapis.com/token',
            access_token_params=None,
            authorize_url='https://accounts.google.com/o/oauth2/v2/auth',
            authorize_params={'prompt': 'consent', 'access_type': 'offline', 'response_type': 'code'},
            api_base_url='https://www.googleapis.com/oauth2/v3/',
            userinfo_endpoint='https://openidconnect.googleapis.com/v1/userinfo',
            client_kwargs={'scope': 'openid email profile'}
        )
        app.oauth = oauth
    else:
        app.oauth = None

    return app


def create_database(app):
    if not path.exists('instance/' + DB_NAME):
        with app.app_context():
            db.create_all()
        print('Created Database!')
