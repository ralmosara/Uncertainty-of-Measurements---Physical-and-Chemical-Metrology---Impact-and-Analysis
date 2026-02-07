"""
Uncertainty Calculation API Endpoints
"""
from flask import request, jsonify
from app.api import api_bp
from app.services.gum_calculator import GUMCalculator
from app import db
from app.models import UncertaintyCalculation, UncertaintyComponent


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


@api_bp.route('/uncertainty/calculate', methods=['POST'])
def calculate_uncertainty():
    """
    Calculate combined and expanded uncertainty using GUM method.

    Request body:
    {
        "name": "Temperature measurement",
        "result_value": 25.5,
        "unit": "°C",
        "components": [
            {
                "name": "repeatability",
                "standard_uncertainty": 0.1,
                "evaluation_type": "A",
                "degrees_of_freedom": 9
            },
            {
                "name": "resolution",
                "half_width": 0.05,
                "distribution": "rectangular",
                "evaluation_type": "B"
            }
        ],
        "coverage_probability": 0.95,
        "save": false
    }
    """
    try:
        data = request.get_json()

        if not data:
            return api_response(False, errors="Request body is required", status_code=400)

        components = data.get('components', [])
        if not components:
            return api_response(False, errors="At least one uncertainty component is required", status_code=400)

        # Process components
        processed_components = []
        for comp in components:
            processed = {
                'name': comp.get('name', 'Unnamed'),
                'evaluation_type': comp.get('evaluation_type', comp.get('type', 'B')),
                'distribution': comp.get('distribution', 'normal'),
                'sensitivity_coefficient': comp.get('sensitivity_coefficient', 1.0),
                'degrees_of_freedom': comp.get('degrees_of_freedom'),
                'value': comp.get('value')  # Explicitly get value
            }

            # Get standard uncertainty
            if 'standard_uncertainty' in comp:
                processed['standard_uncertainty'] = comp['standard_uncertainty']
            elif 'half_width' in comp:
                # Convert half-width to standard uncertainty based on distribution
                from app.services.type_b_evaluation import TypeBEvaluator
                dist = comp.get('distribution', 'rectangular')
                eval_result = TypeBEvaluator.evaluate(comp['half_width'], dist)
                processed['standard_uncertainty'] = eval_result['standard_uncertainty']
                processed['half_width'] = comp['half_width']
            elif 'value' in comp:
                processed['standard_uncertainty'] = comp['value']
            else:
                return api_response(
                    False,
                    # Restore original error message
                    errors=f"Component '{comp.get('name')}' must have standard_uncertainty, half_width, or value",
                    status_code=400
                )
                
            # Fallback: if value is missing but standard_uncertainty exists, use std_unc as value
            if processed.get('value') is None and 'standard_uncertainty' in processed:
                processed['value'] = processed['standard_uncertainty']

            processed_components.append(processed)

        # Get optional parameters
        result_value = data.get('result_value')
        coverage_probability = data.get('coverage_probability', 0.95)
        correlation_matrix = data.get('correlation_matrix')
        formula = data.get('formula')
        variables = data.get('variables')

        # Perform calculation
        result = GUMCalculator.full_calculation(
            components=processed_components,
            result_value=result_value,
            formula=formula,
            variables=variables,
            coverage_probability=coverage_probability,
            correlation_matrix=correlation_matrix
        )

        # Add metadata
        result['name'] = data.get('name', 'Uncertainty Calculation')
        result['unit'] = data.get('unit')
        result['method'] = 'GUM'

        # Save to database if requested
        if data.get('save', False):
            calculation = UncertaintyCalculation(
                name=result['name'],
                method='GUM',
                formula=formula,
                result_value=result_value,
                combined_uncertainty=result['combined_uncertainty'],
                expanded_uncertainty=result['expanded_uncertainty'],
                coverage_factor=result['coverage_factor'],
                coverage_probability=result['coverage_probability'],
                effective_degrees_of_freedom=result['effective_degrees_of_freedom'],
                unit=data.get('unit')
            )
            db.session.add(calculation)
            db.session.flush()

            # Save components
            for comp in result['components']:
                component = UncertaintyComponent(
                    calculation_id=calculation.id,
                    name=comp['name'],
                    evaluation_type=comp['evaluation_type'],
                    distribution=comp.get('distribution'),
                    value=comp.get('value', comp.get('standard_uncertainty')),
                    half_width=comp.get('half_width'),
                    standard_uncertainty=comp['standard_uncertainty'],
                    sensitivity_coefficient=comp.get('sensitivity_coefficient', 1.0),
                    contribution=comp.get('contribution'),
                    degrees_of_freedom=comp.get('degrees_of_freedom')
                )
                db.session.add(component)

            db.session.commit()
            result['id'] = calculation.id

        return api_response(True, data=result, message="Uncertainty calculated successfully")

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/uncertainty/expanded', methods=['POST'])
def calculate_expanded_uncertainty():
    """
    Calculate expanded uncertainty from combined uncertainty.

    Request body:
    {
        "combined_uncertainty": 0.15,
        "coverage_factor": 2.0,
        "coverage_probability": 0.95,
        "effective_degrees_of_freedom": 50
    }
    """
    try:
        data = request.get_json()

        if not data or 'combined_uncertainty' not in data:
            return api_response(
                False,
                errors="combined_uncertainty is required",
                status_code=400
            )

        result = GUMCalculator.calculate_expanded_uncertainty(
            combined_uncertainty=data['combined_uncertainty'],
            coverage_factor=data.get('coverage_factor'),
            coverage_probability=data.get('coverage_probability'),
            effective_dof=data.get('effective_degrees_of_freedom')
        )

        return api_response(True, data=result)

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/uncertainty/coverage-factors', methods=['GET'])
def get_coverage_factors():
    """Get table of coverage factors for different confidence levels."""
    try:
        table = GUMCalculator.get_coverage_factor_table()
        return api_response(True, data=table)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/uncertainty/sensitivity-coefficients', methods=['POST'])
def calculate_sensitivity_coefficients():
    """
    Calculate sensitivity coefficients numerically.

    Request body:
    {
        "formula": "x + y * z",
        "variables": {
            "x": 10.0,
            "y": 5.0,
            "z": 2.0
        }
    }
    """
    try:
        data = request.get_json()

        if not data or 'formula' not in data or 'variables' not in data:
            return api_response(
                False,
                errors="formula and variables are required",
                status_code=400
            )

        sensitivities = GUMCalculator.calculate_sensitivity_coefficients(
            formula=data['formula'],
            variables=data['variables']
        )

        return api_response(True, data={
            'formula': data['formula'],
            'variables': data['variables'],
            'sensitivity_coefficients': sensitivities
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/uncertainty/welch-satterthwaite', methods=['POST'])
def calculate_effective_dof():
    """
    Calculate effective degrees of freedom using Welch-Satterthwaite.

    Request body:
    {
        "components": [
            {"contribution": 0.1, "degrees_of_freedom": 9},
            {"contribution": 0.05, "degrees_of_freedom": null}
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

        v_eff = GUMCalculator.welch_satterthwaite(data['components'])

        return api_response(True, data={
            'effective_degrees_of_freedom': v_eff,
            'is_infinite': v_eff == float('inf')
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/uncertainty/calculations', methods=['GET'])
def list_calculations():
    """List all saved uncertainty calculations."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        calculations = UncertaintyCalculation.query.order_by(
            UncertaintyCalculation.created_at.desc()
        ).paginate(page=page, per_page=per_page)

        return api_response(True, data={
            'calculations': [c.to_dict(include_components=False) for c in calculations.items],
            'total': calculations.total,
            'pages': calculations.pages,
            'current_page': page
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/uncertainty/calculations/<int:calculation_id>', methods=['GET'])
def get_calculation(calculation_id):
    """Get a specific uncertainty calculation with components."""
    try:
        calculation = UncertaintyCalculation.query.get_or_404(calculation_id)
        return api_response(True, data=calculation.to_dict(include_components=True))

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/uncertainty/calculations/<int:calculation_id>/budget', methods=['GET'])
def get_uncertainty_budget(calculation_id):
    """Get uncertainty budget for a calculation."""
    try:
        calculation = UncertaintyCalculation.query.get_or_404(calculation_id)
        budget = calculation.get_uncertainty_budget()

        return api_response(True, data={
            'calculation_id': calculation_id,
            'name': calculation.name,
            'combined_uncertainty': float(calculation.combined_uncertainty) if calculation.combined_uncertainty else None,
            'expanded_uncertainty': float(calculation.expanded_uncertainty) if calculation.expanded_uncertainty else None,
            'budget': budget
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)
