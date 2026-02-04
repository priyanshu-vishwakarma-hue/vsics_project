from flask import Flask, send_from_directory, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_mail import Mail
from flask_wtf.csrf import CSRFProtect
from flask_talisman import Talisman
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import os

from config import config

db = SQLAlchemy()
jwt = JWTManager()
mail = Mail()
csrf = CSRFProtect()
limiter = Limiter(key_func=get_remote_address)

def create_app(config_name='default'):
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(config[config_name])

    # Initialize extensions
    cors_origins = os.environ.get('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5000,http://127.0.0.1:5000').split(',')
    CORS(app, 
        resources={
            r"/api/*": {
                "origins": cors_origins,
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization", "X-CSRFToken"],
                "supports_credentials": True
            }
        },
        supports_credentials=True
    )
    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    
    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token', 'message': str(error)}), 422
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization token is missing', 'message': str(error)}), 401
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has been revoked'}), 401
    
    # Note: CSRF protection disabled for API-only application using JWT authentication
    # If you add form-based views, enable CSRF for those specific routes
    # csrf.init_app(app)
    
    limiter.init_app(app)
    
    # Configure security headers
    Talisman(app, 
        force_https=os.environ.get('FORCE_HTTPS', 'false').lower() == 'true',
        strict_transport_security=True,
        content_security_policy={
            'default-src': "'self'",
            'script-src': [
                "'self'",
                "'unsafe-inline'",
                "https://cdn.jsdelivr.net",
                "https://cdnjs.cloudflare.com"
            ],
            'style-src': [
                "'self'",
                "'unsafe-inline'",
                "https://cdn.jsdelivr.net",
                "https://cdnjs.cloudflare.com"
            ],
            'img-src': [
                "'self'",
                "data:",
                "https:",
                "https://images.unsplash.com"
            ],
            'font-src': [
                "'self'",
                "https://cdnjs.cloudflare.com",
                "https://cdn.jsdelivr.net"
            ],
            'connect-src': [
                "'self'",
                "http://localhost:5000",
                "http://127.0.0.1:5000",
                "https://cdn.jsdelivr.net"
            ],
            'frame-ancestors': "'none'"
        }
    )

    # Ensure upload folder exists
    upload_folder = app.config.get('UPLOAD_FOLDER') or os.path.join(
        os.path.abspath(os.path.dirname(__file__)), '..', 'uploads'
    )
    os.makedirs(upload_folder, exist_ok=True)

    # Register API blueprints under /api/*
    try:
        from .routes.auth import auth_bp
        from .routes.users import users_bp
        from .routes.events import events_bp
        from .routes.attendance import attendance_bp
        from .routes.finance import finance_bp
        from .routes.certificates import certificates_bp
        from .routes.announcements import announcements_bp
        from .routes.analytics import analytics_bp
        from .routes.media import media_bp
        from .routes.volunteers import volunteers_bp
    except Exception:
        from .routes import (
            auth_bp, users_bp, events_bp, attendance_bp, finance_bp,
            certificates_bp, announcements_bp, analytics_bp, media_bp, volunteers_bp
        )

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(events_bp, url_prefix='/api/events')
    app.register_blueprint(attendance_bp, url_prefix='/api/attendance')
    app.register_blueprint(finance_bp, url_prefix='/api/finance')
    app.register_blueprint(certificates_bp, url_prefix='/api/certificates')
    app.register_blueprint(announcements_bp, url_prefix='/api/announcements')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    app.register_blueprint(media_bp, url_prefix='/api/media')
    app.register_blueprint(volunteers_bp, url_prefix='/api')

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        try:
            db.session.rollback()
        except Exception:
            pass
        return jsonify({'error': 'Internal server error'}), 500

    @app.errorhandler(401)
    def unauthorized_error(error):
        return jsonify({'error': 'Unauthorized'}), 401

    @app.errorhandler(403)
    def forbidden_error(error):
        return jsonify({'error': 'Forbidden'}), 403

    # Serve frontend HTML as static files
    FRONTEND_FOLDER = os.path.abspath(
        os.path.join(os.path.dirname(__file__), '..', '..', 'frontend')
    )

    @app.route('/')
    def serve_index():
        return send_from_directory(FRONTEND_FOLDER, 'index.html')

    @app.route('/<path:filename>')
    def serve_frontend(filename):
        return send_from_directory(FRONTEND_FOLDER, filename)

    # Create database tables if they don't exist
    with app.app_context():
        try:
            # Test database connection
            db.engine.connect()
            print("✅ Database connected successfully")
            
            # Create tables
            db.create_all()
            print("✅ Database tables created successfully")
            
            # Show database info
            print(f"📊 Database URI: {app.config['SQLALCHEMY_DATABASE_URI'].split('://')[0]}://...")
            
        except Exception as e:
            print(f"❌ Database setup error: {e}")
            raise

    return app
