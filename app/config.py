"""
Application Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REPORTS_FOLDER = os.getenv('REPORTS_FOLDER', 'reports')

    # Monte Carlo default settings
    MC_DEFAULT_ITERATIONS = 100000
    MC_MAX_ITERATIONS = 1000000

    # Coverage factors for different confidence levels
    COVERAGE_FACTORS = {
        0.6827: 1.0,   # 68.27% (1 sigma)
        0.90: 1.645,   # 90%
        0.95: 1.96,    # 95%
        0.9545: 2.0,   # 95.45% (2 sigma)
        0.99: 2.576,   # 99%
        0.9973: 3.0,   # 99.73% (3 sigma)
    }


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql+psycopg://metrology:metrology@localhost:5432/metrology_db'
    )
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    REDIS_URL = os.getenv('REDIS_URL')


config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
