"""
Metrology Uncertainty Management System
Flask Application Factory
"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

from app.config import config

db = SQLAlchemy()
migrate = Migrate()


def create_app(config_name=None):
    """Create and configure the Flask application."""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)

    # Create reports folder if it doesn't exist
    reports_folder = app.config.get('REPORTS_FOLDER', 'reports')
    if not os.path.exists(reports_folder):
        os.makedirs(reports_folder)

    # Register blueprints
    from app.api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')

    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'healthy', 'service': 'Metrology Uncertainty System'}

    # Root endpoint
    @app.route('/')
    def index():
        return {
            'name': 'Metrology Uncertainty Management System',
            'version': '1.0.0',
            'description': 'API for physical and chemical metrology uncertainty analysis',
            'endpoints': {
                'health': '/health',
                'api': '/api/v1',
                'uncertainty': '/api/v1/uncertainty',
                'type_a': '/api/v1/type-a',
                'type_b': '/api/v1/type-b',
                'monte_carlo': '/api/v1/monte-carlo',
                'calibration': '/api/v1/calibration',
                'reports': '/api/v1/reports',
                'visualization': '/api/v1/visualization'
            }
        }

    return app
