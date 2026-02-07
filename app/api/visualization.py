"""
Visualization API Endpoints
Data endpoints for charts and graphs
"""
import numpy as np
from flask import request, jsonify
from app.api import api_bp
from app import db
from app.models import UncertaintyCalculation, Measurement


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


@api_bp.route('/visualization/pareto/<int:calculation_id>', methods=['GET'])
def get_pareto_data(calculation_id):
    """
    Get Pareto chart data for uncertainty contributions.

    Returns data sorted by contribution percentage for creating
    a Pareto chart (bar chart with cumulative line).
    """
    try:
        calculation = UncertaintyCalculation.query.get_or_404(calculation_id)
        budget = calculation.get_uncertainty_budget()

        if not budget:
            return api_response(
                False,
                errors="No uncertainty components found",
                status_code=400
            )

        # Calculate cumulative percentage
        cumulative = 0
        pareto_data = []
        for item in budget:
            cumulative += item['percentage']
            pareto_data.append({
                'name': item['name'],
                'contribution': item['contribution'],
                'percentage': item['percentage'],
                'cumulative_percentage': round(cumulative, 2)
            })

        return api_response(True, data={
            'calculation_id': calculation_id,
            'calculation_name': calculation.name,
            'combined_uncertainty': float(calculation.combined_uncertainty) if calculation.combined_uncertainty else None,
            'pareto': pareto_data,
            'chart_type': 'pareto'
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/visualization/histogram/<int:calculation_id>', methods=['GET'])
def get_histogram_data(calculation_id):
    """
    Get histogram data for Monte Carlo results.

    Returns histogram bins and counts for creating a distribution plot.
    """
    try:
        calculation = UncertaintyCalculation.query.get_or_404(calculation_id)

        if calculation.method != 'Monte Carlo':
            return api_response(
                False,
                errors="Histogram only available for Monte Carlo calculations",
                status_code=400
            )

        mc_results = calculation.monte_carlo_results
        if not mc_results:
            return api_response(
                False,
                errors="No Monte Carlo results found",
                status_code=400
            )

        statistics = mc_results.get('statistics', {})
        intervals = mc_results.get('intervals', {})

        # Generate histogram from statistics (if raw data not stored)
        mean = statistics.get('mean', 0)
        std = statistics.get('standard_deviation', 1)
        min_val = statistics.get('min', mean - 4*std)
        max_val = statistics.get('max', mean + 4*std)

        bins = 50
        bin_edges = np.linspace(min_val, max_val, bins + 1).tolist()
        bin_centers = ((np.array(bin_edges[:-1]) + np.array(bin_edges[1:])) / 2).tolist()

        # Approximate normal PDF for visualization
        from scipy import stats as scipy_stats
        pdf_values = scipy_stats.norm.pdf(bin_centers, mean, std)
        pdf_values = (pdf_values / pdf_values.max()).tolist()  # Normalize

        return api_response(True, data={
            'calculation_id': calculation_id,
            'calculation_name': calculation.name,
            'iterations': calculation.monte_carlo_iterations,
            'histogram': {
                'bin_edges': bin_edges,
                'bin_centers': bin_centers,
                'pdf_values': pdf_values
            },
            'statistics': statistics,
            'intervals': intervals,
            'chart_type': 'histogram'
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/visualization/control-chart/<int:measurement_id>', methods=['GET'])
def get_control_chart_data(measurement_id):
    """
    Get control chart data for measurement series.

    Returns data for X-bar and R (or S) control charts.
    """
    try:
        measurement = Measurement.query.get_or_404(measurement_id)

        if not measurement.values or len(measurement.values) < 2:
            return api_response(
                False,
                errors="Insufficient data for control chart",
                status_code=400
            )

        values = np.array(measurement.values, dtype=float)
        n = len(values)

        # Calculate statistics
        mean = float(np.mean(values))
        std = float(np.std(values, ddof=1))
        std_mean = std / np.sqrt(n)

        # Control limits (3-sigma)
        ucl = mean + 3 * std_mean
        lcl = mean - 3 * std_mean

        # Warning limits (2-sigma)
        uwl = mean + 2 * std_mean
        lwl = mean - 2 * std_mean

        # Individual data points with indices
        data_points = [
            {
                'index': i + 1,
                'value': float(v),
                'deviation': float((v - mean) / std_mean) if std_mean > 0 else 0
            }
            for i, v in enumerate(values)
        ]

        # Check for out-of-control points
        out_of_control = [
            p for p in data_points
            if p['value'] > ucl or p['value'] < lcl
        ]

        return api_response(True, data={
            'measurement_id': measurement_id,
            'measurement_name': measurement.name,
            'unit': measurement.unit,
            'statistics': {
                'mean': mean,
                'standard_deviation': std,
                'standard_error': std_mean,
                'count': n
            },
            'control_limits': {
                'center_line': mean,
                'ucl': float(ucl),
                'lcl': float(lcl),
                'uwl': float(uwl),
                'lwl': float(lwl)
            },
            'data_points': data_points,
            'out_of_control': out_of_control,
            'out_of_control_count': len(out_of_control),
            'chart_type': 'control_chart'
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/visualization/contribution-pie/<int:calculation_id>', methods=['GET'])
def get_contribution_pie_data(calculation_id):
    """
    Get pie chart data for uncertainty contributions.
    """
    try:
        calculation = UncertaintyCalculation.query.get_or_404(calculation_id)
        budget = calculation.get_uncertainty_budget()

        if not budget:
            return api_response(
                False,
                errors="No uncertainty components found",
                status_code=400
            )

        pie_data = [
            {
                'name': item['name'],
                'value': item['percentage'],
                'contribution': item['contribution']
            }
            for item in budget
        ]

        return api_response(True, data={
            'calculation_id': calculation_id,
            'calculation_name': calculation.name,
            'pie_data': pie_data,
            'chart_type': 'pie'
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/visualization/time-series/<int:measurement_id>', methods=['GET'])
def get_time_series_data(measurement_id):
    """
    Get time series data for measurements.
    """
    try:
        measurement = Measurement.query.get_or_404(measurement_id)

        if not measurement.values:
            return api_response(
                False,
                errors="No measurement values found",
                status_code=400
            )

        values = measurement.values
        n = len(values)

        # Calculate running mean and std
        running_mean = []
        running_std = []
        for i in range(1, n + 1):
            subset = values[:i]
            running_mean.append(float(np.mean(subset)))
            running_std.append(float(np.std(subset, ddof=1)) if i > 1 else 0)

        return api_response(True, data={
            'measurement_id': measurement_id,
            'measurement_name': measurement.name,
            'unit': measurement.unit,
            'values': values,
            'indices': list(range(1, n + 1)),
            'running_mean': running_mean,
            'running_std': running_std,
            'final_mean': running_mean[-1] if running_mean else None,
            'final_std': running_std[-1] if running_std else None,
            'chart_type': 'time_series'
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/visualization/correlation-matrix', methods=['POST'])
def calculate_correlation_matrix():
    """
    Calculate correlation matrix for multiple variables.

    Request body:
    {
        "variables": {
            "x": [1.1, 1.2, 1.0, 1.3, 1.1],
            "y": [2.1, 2.3, 2.0, 2.4, 2.2],
            "z": [3.0, 3.1, 2.9, 3.2, 3.0]
        }
    }
    """
    try:
        data = request.get_json()

        if not data or 'variables' not in data:
            return api_response(
                False,
                errors="'variables' dictionary is required",
                status_code=400
            )

        variables = data['variables']
        var_names = list(variables.keys())
        n_vars = len(var_names)

        if n_vars < 2:
            return api_response(
                False,
                errors="At least 2 variables required for correlation",
                status_code=400
            )

        # Create data matrix
        data_matrix = np.array([variables[name] for name in var_names])

        # Calculate correlation matrix
        correlation_matrix = np.corrcoef(data_matrix)

        # Format for response
        matrix_data = []
        for i, row_name in enumerate(var_names):
            row = {}
            for j, col_name in enumerate(var_names):
                row[col_name] = round(float(correlation_matrix[i, j]), 4)
            matrix_data.append({
                'variable': row_name,
                'correlations': row
            })

        # Heatmap data format
        heatmap_data = []
        for i, row_name in enumerate(var_names):
            for j, col_name in enumerate(var_names):
                heatmap_data.append({
                    'x': col_name,
                    'y': row_name,
                    'value': round(float(correlation_matrix[i, j]), 4)
                })

        return api_response(True, data={
            'variables': var_names,
            'matrix': matrix_data,
            'heatmap_data': heatmap_data,
            'raw_matrix': correlation_matrix.tolist(),
            'chart_type': 'correlation_matrix'
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/visualization/comparison-bar', methods=['POST'])
def get_comparison_bar_data():
    """
    Get bar chart data for comparing multiple calculations.

    Request body:
    {
        "calculation_ids": [1, 2, 3]
    }
    """
    try:
        data = request.get_json()

        if not data or 'calculation_ids' not in data:
            return api_response(
                False,
                errors="'calculation_ids' array is required",
                status_code=400
            )

        calculation_ids = data['calculation_ids']
        calculations = UncertaintyCalculation.query.filter(
            UncertaintyCalculation.id.in_(calculation_ids)
        ).all()

        if not calculations:
            return api_response(
                False,
                errors="No calculations found",
                status_code=404
            )

        comparison_data = []
        for calc in calculations:
            comparison_data.append({
                'id': calc.id,
                'name': calc.name,
                'method': calc.method,
                'result_value': float(calc.result_value) if calc.result_value else None,
                'combined_uncertainty': float(calc.combined_uncertainty) if calc.combined_uncertainty else None,
                'expanded_uncertainty': float(calc.expanded_uncertainty) if calc.expanded_uncertainty else None,
                'coverage_factor': float(calc.coverage_factor) if calc.coverage_factor else None,
                'unit': calc.unit
            })

        return api_response(True, data={
            'calculations': comparison_data,
            'count': len(comparison_data),
            'chart_type': 'comparison_bar'
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)
