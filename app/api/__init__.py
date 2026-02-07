"""
API Blueprint Registration
"""
from flask import Blueprint, jsonify

api_bp = Blueprint('api', __name__)


@api_bp.route('/')
def api_index():
    """API v1 root endpoint."""
    return jsonify({
        'name': 'Metrology Uncertainty Management API',
        'version': 'v1',
        'endpoints': {
            'uncertainty': '/api/v1/uncertainty',
            'type_a': '/api/v1/type-a',
            'type_b': '/api/v1/type-b',
            'monte_carlo': '/api/v1/monte-carlo',
            'calibration': '/api/v1/calibration',
            'reports': '/api/v1/reports',
            'visualization': '/api/v1/visualization'
        }
    })


# Import routes after blueprint creation to avoid circular imports
from app.api import uncertainty
from app.api import type_a
from app.api import type_b
from app.api import monte_carlo
from app.api import calibration
from app.api import measurements
from app.api import reports
from app.api import visualization
