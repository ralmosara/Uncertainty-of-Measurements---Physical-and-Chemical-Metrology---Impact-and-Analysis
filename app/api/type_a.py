"""
Type A Evaluation API Endpoints
Statistical analysis for uncertainty evaluation
"""
from flask import request, jsonify
from app.api import api_bp
from app.services.type_a_evaluation import TypeAEvaluator
from app import db
from app.models import Measurement


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


@api_bp.route('/type-a/evaluate', methods=['POST'])
def evaluate_type_a():
    """
    Perform Type A evaluation on measurement data.

    Request body:
    {
        "values": [10.1, 10.2, 9.9, 10.0, 10.1, 10.0, 9.8, 10.2, 10.1, 10.0],
        "confidence_level": 0.95,
        "name": "Temperature readings",
        "unit": "°C",
        "save": false
    }
    """
    try:
        data = request.get_json()

        if not data or 'values' not in data:
            return api_response(
                False,
                errors="values array is required",
                status_code=400
            )

        values = data['values']
        if not isinstance(values, list) or len(values) == 0:
            return api_response(
                False,
                errors="values must be a non-empty array of numbers",
                status_code=400
            )

        confidence_level = data.get('confidence_level', 0.95)

        result = TypeAEvaluator.evaluate(values, confidence_level)

        # Add metadata
        result['name'] = data.get('name', 'Type A Evaluation')
        result['unit'] = data.get('unit')

        # Save measurement if requested
        if data.get('save', False):
            measurement = Measurement(
                name=result['name'],
                values=values,
                unit=data.get('unit'),
                measurand=data.get('measurand'),
                method='repeated_measurements'
            )
            db.session.add(measurement)
            db.session.commit()
            result['measurement_id'] = measurement.id

        return api_response(True, data=result, message="Type A evaluation completed")

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-a/pooled', methods=['POST'])
def calculate_pooled_std():
    """
    Calculate pooled standard deviation from multiple measurement groups.

    Request body:
    {
        "groups": [
            [10.1, 10.2, 9.9, 10.0],
            [10.0, 10.1, 10.2, 9.9, 10.1],
            [9.8, 10.0, 10.1, 10.0]
        ]
    }
    """
    try:
        data = request.get_json()

        if not data or 'groups' not in data:
            return api_response(
                False,
                errors="groups array is required",
                status_code=400
            )

        result = TypeAEvaluator.pooled_standard_deviation(data['groups'])

        return api_response(True, data=result)

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-a/outliers', methods=['POST'])
def detect_outliers():
    """
    Detect outliers in measurement data.

    Request body:
    {
        "values": [10.1, 10.2, 9.9, 10.0, 15.5, 10.1],
        "method": "grubbs",
        "alpha": 0.05
    }
    """
    try:
        data = request.get_json()

        if not data or 'values' not in data:
            return api_response(
                False,
                errors="values array is required",
                status_code=400
            )

        values = data['values']
        method = data.get('method', 'grubbs').lower()
        alpha = data.get('alpha', 0.05)

        if method == 'grubbs':
            result = TypeAEvaluator.grubbs_test(values, alpha)
        elif method == 'dixon':
            result = TypeAEvaluator.dixon_test(values, alpha)
        else:
            return api_response(
                False,
                errors=f"Unknown method: {method}. Use 'grubbs' or 'dixon'",
                status_code=400
            )

        result['method'] = method

        return api_response(True, data=result)

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-a/repeatability', methods=['POST'])
def analyze_repeatability():
    """
    Analyze measurement repeatability.

    Request body:
    {
        "values": [10.1, 10.2, 9.9, 10.0, 10.1, 10.0],
        "reference_value": 10.0
    }
    """
    try:
        data = request.get_json()

        if not data or 'values' not in data:
            return api_response(
                False,
                errors="values array is required",
                status_code=400
            )

        values = data['values']
        reference_value = data.get('reference_value')

        result = TypeAEvaluator.repeatability_analysis(values, reference_value)

        return api_response(True, data=result)

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-a/statistics/<int:measurement_id>', methods=['GET'])
def get_measurement_statistics(measurement_id):
    """Get statistics for a stored measurement."""
    try:
        measurement = Measurement.query.get_or_404(measurement_id)

        if not measurement.values:
            return api_response(
                False,
                errors="Measurement has no values",
                status_code=400
            )

        result = TypeAEvaluator.evaluate(measurement.values)
        result['measurement_id'] = measurement_id
        result['measurement_name'] = measurement.name
        result['unit'] = measurement.unit

        return api_response(True, data=result)

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)
