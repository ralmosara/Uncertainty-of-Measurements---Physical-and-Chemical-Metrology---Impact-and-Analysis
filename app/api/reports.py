"""
Report Generation API Endpoints
"""
import os
from datetime import datetime
from flask import request, jsonify, send_file, current_app
from app.api import api_bp
from app import db
from app.models import UncertaintyCalculation, Calibration, Instrument, Report
from app.services.report_generator import ReportGenerator


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


def get_report_generator():
    """Get report generator instance."""
    reports_folder = current_app.config.get('REPORTS_FOLDER', 'reports')
    # Resolve to absolute path relative to project root (one level above app.root_path)
    if not os.path.isabs(reports_folder):
        project_root = os.path.dirname(current_app.root_path)
        reports_folder = os.path.join(project_root, reports_folder)
    return ReportGenerator(reports_folder)


@api_bp.route('/reports/uncertainty-budget', methods=['POST'])
def generate_uncertainty_budget():
    """
    Generate uncertainty budget report.

    Request body:
    {
        "calculation_id": 1,
        "format": "pdf",
        "filename": "my_report"
    }

    Or provide calculation data directly:
    {
        "calculation": {
            "name": "Temperature measurement",
            "result_value": 25.5,
            "unit": "°C",
            "combined_uncertainty": 0.15,
            "expanded_uncertainty": 0.30,
            "coverage_factor": 2.0,
            "coverage_probability": 0.95,
            "components": [...]
        },
        "format": "pdf"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return api_response(False, errors="Request body is required", status_code=400)

        # Get calculation data
        if 'calculation_id' in data:
            calculation = UncertaintyCalculation.query.get_or_404(data['calculation_id'])
            calc_data = calculation.to_dict(include_components=True)
        elif 'calculation' in data:
            calc_data = data['calculation']
        else:
            return api_response(
                False,
                errors="Either 'calculation_id' or 'calculation' data is required",
                status_code=400
            )

        file_format = data.get('format', 'pdf').lower()
        filename = data.get('filename')

        generator = get_report_generator()

        if file_format == 'pdf':
            if filename:
                filename = f"{filename}.pdf"
            filepath = generator.generate_uncertainty_budget_pdf(calc_data, filename)
        elif file_format in ['xlsx', 'excel']:
            if filename:
                filename = f"{filename}.xlsx"
            filepath = generator.generate_uncertainty_budget_excel(calc_data, filename)
        else:
            return api_response(
                False,
                errors=f"Unsupported format: {file_format}. Use 'pdf' or 'xlsx'",
                status_code=400
            )

        # Save report record
        report = Report(
            calculation_id=data.get('calculation_id'),
            report_type='uncertainty_budget',
            title=calc_data.get('name', 'Uncertainty Budget'),
            file_path=filepath,
            file_format=file_format
        )
        db.session.add(report)
        db.session.commit()

        return api_response(True, data={
            'report_id': report.id,
            'file_path': filepath,
            'format': file_format,
            'download_url': f"/api/v1/reports/{report.id}/download"
        }, message="Report generated successfully")

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/reports/calibration-certificate', methods=['POST'])
def generate_calibration_certificate():
    """
    Generate calibration certificate.

    Request body:
    {
        "calibration_id": 1,
        "filename": "certificate_001"
    }
    """
    try:
        data = request.get_json()

        if not data or 'calibration_id' not in data:
            return api_response(
                False,
                errors="'calibration_id' is required",
                status_code=400
            )

        calibration = Calibration.query.get_or_404(data['calibration_id'])
        instrument = calibration.instrument

        if not instrument:
            return api_response(
                False,
                errors="Calibration has no associated instrument",
                status_code=400
            )

        generator = get_report_generator()

        filename = data.get('filename')
        if filename:
            filename = f"{filename}.pdf"

        filepath = generator.generate_calibration_certificate_pdf(
            calibration.to_dict(),
            instrument.to_dict(),
            filename
        )

        # Save report record
        report = Report(
            calibration_id=calibration.id,
            report_type='calibration_certificate',
            title=f"Calibration Certificate - {calibration.certificate_number}",
            file_path=filepath,
            file_format='pdf'
        )
        db.session.add(report)
        db.session.commit()

        return api_response(True, data={
            'report_id': report.id,
            'file_path': filepath,
            'format': 'pdf',
            'download_url': f"/api/v1/reports/{report.id}/download"
        }, message="Calibration certificate generated successfully")

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/reports/monte-carlo', methods=['POST'])
def generate_monte_carlo_report():
    """
    Generate Monte Carlo simulation report.

    Request body:
    {
        "calculation_id": 1,
        "filename": "mc_report"
    }

    Or provide MC results directly:
    {
        "mc_result": {...},
        "filename": "mc_report"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return api_response(False, errors="Request body is required", status_code=400)

        if 'calculation_id' in data:
            calculation = UncertaintyCalculation.query.get_or_404(data['calculation_id'])
            if calculation.method != 'Monte Carlo':
                return api_response(
                    False,
                    errors="Calculation was not performed using Monte Carlo method",
                    status_code=400
                )
            mc_result = {
                'formula': calculation.formula,
                'iterations': calculation.monte_carlo_iterations,
                'statistics': calculation.monte_carlo_results.get('statistics', {}),
                'intervals': calculation.monte_carlo_results.get('intervals', {})
            }
        elif 'mc_result' in data:
            mc_result = data['mc_result']
        else:
            return api_response(
                False,
                errors="Either 'calculation_id' or 'mc_result' is required",
                status_code=400
            )

        generator = get_report_generator()

        filename = data.get('filename')
        if filename:
            filename = f"{filename}.pdf"

        filepath = generator.generate_monte_carlo_report_pdf(mc_result, filename)

        # Save report record
        report = Report(
            calculation_id=data.get('calculation_id'),
            report_type='monte_carlo',
            title='Monte Carlo Simulation Report',
            file_path=filepath,
            file_format='pdf'
        )
        db.session.add(report)
        db.session.commit()

        return api_response(True, data={
            'report_id': report.id,
            'file_path': filepath,
            'format': 'pdf',
            'download_url': f"/api/v1/reports/{report.id}/download"
        }, message="Monte Carlo report generated successfully")

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/reports/<int:report_id>/download', methods=['GET'])
def download_report(report_id):
    """Download a generated report."""
    try:
        report = Report.query.get_or_404(report_id)

        file_path = report.file_path
        # Resolve relative paths against project root
        if not os.path.isabs(file_path):
            project_root = os.path.dirname(current_app.root_path)
            file_path = os.path.join(project_root, file_path)

        if not os.path.exists(file_path):
            return api_response(
                False,
                errors="Report file not found",
                status_code=404
            )

        return send_file(
            file_path,
            as_attachment=True,
            download_name=os.path.basename(file_path)
        )

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/reports', methods=['GET'])
def list_reports():
    """List all generated reports."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        report_type = request.args.get('type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        query = Report.query

        if report_type:
            query = query.filter_by(report_type=report_type)

        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date)
                query = query.filter(Report.generated_at >= start_dt)
            except ValueError:
                pass

        if end_date:
            try:
                end_dt = datetime.fromisoformat(end_date)
                # Include the entire end day
                end_dt = end_dt.replace(hour=23, minute=59, second=59)
                query = query.filter(Report.generated_at <= end_dt)
            except ValueError:
                pass

        reports = query.order_by(
            Report.generated_at.desc()
        ).paginate(page=page, per_page=per_page)

        return api_response(True, data={
            'reports': [r.to_dict() for r in reports.items],
            'total': reports.total,
            'pages': reports.pages,
            'current_page': page
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/reports/<int:report_id>', methods=['DELETE'])
def delete_report(report_id):
    """Delete a report."""
    try:
        report = Report.query.get_or_404(report_id)

        # Delete file if exists - resolve relative paths against project root
        file_path = report.file_path
        if not os.path.isabs(file_path):
            project_root = os.path.dirname(current_app.root_path)
            file_path = os.path.join(project_root, file_path)
        if os.path.exists(file_path):
            os.remove(file_path)

        db.session.delete(report)
        db.session.commit()

        return api_response(True, message="Report deleted successfully")

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)
