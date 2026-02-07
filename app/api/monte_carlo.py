"""
Monte Carlo Simulation API Endpoints
"""
from flask import request, jsonify, current_app
from app.api import api_bp
from app.services.monte_carlo import MonteCarloSimulator
from app.services.gum_calculator import GUMCalculator
from app import db
from app.models import UncertaintyCalculation


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


@api_bp.route('/monte-carlo/simulate', methods=['POST'])
def run_monte_carlo():
    """
    Run Monte Carlo simulation for uncertainty propagation.

    Request body:
    {
        "formula": "x + y * z",
        "variables": {
            "x": {
                "distribution": "normal",
                "mean": 10.0,
                "std": 0.1
            },
            "y": {
                "distribution": "normal",
                "mean": 5.0,
                "std": 0.05
            },
            "z": {
                "distribution": "uniform",
                "low": 1.9,
                "high": 2.1
            }
        },
        "iterations": 100000,
        "correlation_matrix": null,
        "seed": null,
        "save": false
    }
    """
    try:
        data = request.get_json()

        if not data:
            return api_response(False, errors="Request body is required", status_code=400)

        if 'formula' not in data or 'variables' not in data:
            return api_response(
                False,
                errors="'formula' and 'variables' are required",
                status_code=400
            )

        # Get parameters
        iterations = data.get('iterations', current_app.config.get('MC_DEFAULT_ITERATIONS', 100000))
        max_iterations = current_app.config.get('MC_MAX_ITERATIONS', 1000000)

        if iterations > max_iterations:
            return api_response(
                False,
                errors=f"Maximum iterations allowed: {max_iterations}",
                status_code=400
            )

        seed = data.get('seed')
        correlation_matrix = data.get('correlation_matrix')

        # Run simulation
        simulator = MonteCarloSimulator(iterations=iterations, seed=seed)
        result = simulator.simulate(
            formula=data['formula'],
            variables=data['variables'],
            correlation_matrix=correlation_matrix
        )

        # Add metadata
        result['name'] = data.get('name', 'Monte Carlo Simulation')

        # Save to database if requested
        if data.get('save', False):
            calculation = UncertaintyCalculation(
                name=result['name'],
                method='Monte Carlo',
                formula=data['formula'],
                result_value=result['statistics']['mean'],
                combined_uncertainty=result['statistics']['standard_deviation'],
                expanded_uncertainty=result['intervals']['95']['half_width'],
                coverage_factor=None,
                coverage_probability=0.95,
                monte_carlo_iterations=iterations,
                monte_carlo_results={
                    'input_variables': data['variables'],
                    'statistics': result['statistics'],
                    'intervals': result['intervals']
                }
            )
            db.session.add(calculation)
            db.session.commit()
            result['id'] = calculation.id

        return api_response(True, data=result, message="Monte Carlo simulation completed")

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/monte-carlo/compare-gum', methods=['POST'])
def compare_mc_gum():
    """
    Compare Monte Carlo results with GUM method.

    Request body:
    {
        "formula": "x + y",
        "variables": {
            "x": {"mean": 10.0, "std": 0.1},
            "y": {"mean": 5.0, "std": 0.05}
        },
        "iterations": 100000
    }
    """
    try:
        data = request.get_json()

        if not data or 'formula' not in data or 'variables' not in data:
            return api_response(
                False,
                errors="'formula' and 'variables' are required",
                status_code=400
            )

        iterations = data.get('iterations', 100000)

        # Run Monte Carlo
        simulator = MonteCarloSimulator(iterations=iterations)
        mc_result = simulator.simulate(
            formula=data['formula'],
            variables=data['variables']
        )

        # Prepare GUM components
        gum_components = []
        variable_values = {}
        for var_name, var_config in data['variables'].items():
            mean = var_config.get('mean', var_config.get('params', {}).get('mean', 0))
            std = var_config.get('std', var_config.get('params', {}).get('std', 0))

            variable_values[var_name] = mean
            gum_components.append({
                'name': var_name,
                'variable_name': var_name,
                'standard_uncertainty': std,
                'evaluation_type': 'B',
                'distribution': var_config.get('distribution', 'normal')
            })

        # Calculate GUM result
        gum_result = GUMCalculator.full_calculation(
            components=gum_components,
            formula=data['formula'],
            variables=variable_values,
            coverage_probability=0.95
        )

        # Compare
        comparison = MonteCarloSimulator.compare_with_gum(mc_result, gum_result)

        return api_response(True, data=comparison)

    except ValueError as e:
        return api_response(False, errors=str(e), status_code=400)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/monte-carlo/distributions', methods=['GET'])
def get_mc_distributions():
    """Get list of supported distributions for Monte Carlo simulation."""
    try:
        distributions = MonteCarloSimulator.get_supported_distributions()
        return api_response(True, data=distributions)
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/monte-carlo/results/<int:calculation_id>', methods=['GET'])
def get_mc_results(calculation_id):
    """Get Monte Carlo simulation results for a saved calculation."""
    try:
        calculation = UncertaintyCalculation.query.get_or_404(calculation_id)

        if calculation.method != 'Monte Carlo':
            return api_response(
                False,
                errors="This calculation was not performed using Monte Carlo method",
                status_code=400
            )

        return api_response(True, data={
            'id': calculation.id,
            'name': calculation.name,
            'formula': calculation.formula,
            'iterations': calculation.monte_carlo_iterations,
            'result_value': float(calculation.result_value) if calculation.result_value else None,
            'combined_uncertainty': float(calculation.combined_uncertainty) if calculation.combined_uncertainty else None,
            'expanded_uncertainty': float(calculation.expanded_uncertainty) if calculation.expanded_uncertainty else None,
            'results': calculation.monte_carlo_results,
            'created_at': calculation.created_at.isoformat() if calculation.created_at else None
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)
