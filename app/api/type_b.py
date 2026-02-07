"""
Type B Evaluation API Endpoints
Non-statistical methods for uncertainty evaluation
"""
from flask import request, jsonify
from app.api import api_bp
from app.services.type_b_evaluation import TypeBEvaluator


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


@api_bp.route('/type-b/evaluate', methods=['POST'])
def evaluate_type_b():
    """
    Perform Type B evaluation.

    Request body:
    {
        "half_width": 0.5,
        "distribution": "rectangular",
        "beta": null,
        "coverage_factor": null,
        "coverage_probability": null
    }
    """
    try:
        data = request.get_json()

        if not data or 'half_width' not in data:
            return api_response(
                False,
                errors="half_width is required",
                status_code=400
            )

        result = TypeBEvaluator.evaluate(
            half_width=data['half_width'],
            distribution=data.get('distribution', 'rectangular'),
            beta=data.get('beta'),
            coverage_factor=data.get('coverage_factor'),
            coverage_probability=data.get('coverage_probability')
        )

        return api_response(True, data=result, message="Type B evaluation completed")

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-b/from-specification', methods=['POST'])
def evaluate_from_specification():
    """
    Parse manufacturer specification and evaluate uncertainty.

    Request body:
    {
        "specification": "±0.1%",
        "value": 100.0
    }
    """
    try:
        data = request.get_json()

        if not data or 'specification' not in data:
            return api_response(
                False,
                errors="specification is required",
                status_code=400
            )

        result = TypeBEvaluator.from_specification(
            specification=data['specification'],
            value=data.get('value')
        )

        return api_response(True, data=result)

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-b/from-calibration', methods=['POST'])
def evaluate_from_calibration():
    """
    Extract standard uncertainty from calibration certificate.

    Request body:
    {
        "uncertainty": 0.5,
        "coverage_factor": 2.0,
        "coverage_probability": 0.95,
        "distribution": "normal"
    }
    """
    try:
        data = request.get_json()

        if not data or 'uncertainty' not in data:
            return api_response(
                False,
                errors="uncertainty is required",
                status_code=400
            )

        result = TypeBEvaluator.from_calibration_certificate(
            uncertainty=data['uncertainty'],
            coverage_factor=data.get('coverage_factor', 2.0),
            coverage_probability=data.get('coverage_probability', 0.95),
            distribution=data.get('distribution', 'normal')
        )

        return api_response(True, data=result)

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-b/from-resolution', methods=['POST'])
def evaluate_from_resolution():
    """
    Calculate uncertainty from instrument resolution.

    Request body:
    {
        "resolution": 0.01,
        "distribution": "rectangular"
    }
    """
    try:
        data = request.get_json()

        if not data or 'resolution' not in data:
            return api_response(
                False,
                errors="resolution is required",
                status_code=400
            )

        result = TypeBEvaluator.from_resolution(
            resolution=data['resolution'],
            distribution=data.get('distribution', 'rectangular')
        )

        return api_response(True, data=result)

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-b/distributions', methods=['GET'])
def get_distributions():
    """Get information about supported probability distributions."""
    try:
        distributions = TypeBEvaluator.get_distributions_info()
        return api_response(True, data=distributions)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/type-b/combine', methods=['POST'])
def combine_type_b_components():
    """
    Combine multiple Type B uncertainty components.

    Request body:
    {
        "components": [
            {"half_width": 0.5, "distribution": "rectangular"},
            {"half_width": 0.2, "distribution": "triangular"},
            {"standard_uncertainty": 0.1}
        ]
    }
    """
    try:
        data = request.get_json()

        if not data or 'components' not in data:
            return api_response(
                False,
                errors="components array is required",
                status_code=400
            )

        # Evaluate each component
        evaluated_components = []
        for comp in data['components']:
            if 'standard_uncertainty' in comp:
                evaluated_components.append({
                    'standard_uncertainty': comp['standard_uncertainty']
                })
            elif 'half_width' in comp:
                result = TypeBEvaluator.evaluate(
                    half_width=comp['half_width'],
                    distribution=comp.get('distribution', 'rectangular')
                )
                evaluated_components.append(result)
            else:
                return api_response(
                    False,
                    errors="Each component must have 'standard_uncertainty' or 'half_width'",
                    status_code=400
                )

        result = TypeBEvaluator.combine_type_b_components(evaluated_components)

        return api_response(True, data=result)

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)
