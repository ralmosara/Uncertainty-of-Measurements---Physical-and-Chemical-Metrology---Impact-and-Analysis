"""
Calibration Management API Endpoints
"""
from datetime import datetime, date, timedelta
from flask import request, jsonify
from app.api import api_bp
from app import db
from app.models import Instrument, Calibration


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


# ===== Instrument Endpoints =====

@api_bp.route('/calibration/instruments', methods=['GET'])
def list_instruments():
    """List all instruments."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')

        query = Instrument.query

        if status:
            query = query.filter_by(status=status)

        instruments = query.order_by(Instrument.name).paginate(
            page=page, per_page=per_page
        )

        return api_response(True, data={
            'instruments': [i.to_dict() for i in instruments.items],
            'total': instruments.total,
            'pages': instruments.pages,
            'current_page': page
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/instruments', methods=['POST'])
def create_instrument():
    """
    Register a new instrument.

    Request body:
    {
        "name": "Digital Multimeter",
        "type": "electrical",
        "manufacturer": "Fluke",
        "model": "87V",
        "serial_number": "12345678",
        "location": "Lab A",
        "description": "Primary reference multimeter"
    }
    """
    try:
        data = request.get_json()

        if not data or 'name' not in data:
            return api_response(
                False,
                errors="'name' is required",
                status_code=400
            )

        # Check for duplicate serial number
        if data.get('serial_number'):
            existing = Instrument.query.filter_by(
                serial_number=data['serial_number']
            ).first()
            if existing:
                return api_response(
                    False,
                    errors=f"Instrument with serial number '{data['serial_number']}' already exists",
                    status_code=400
                )

        instrument = Instrument(
            name=data['name'],
            type=data.get('type'),
            manufacturer=data.get('manufacturer'),
            model=data.get('model'),
            serial_number=data.get('serial_number'),
            location=data.get('location'),
            status=data.get('status', 'active'),
            description=data.get('description')
        )

        db.session.add(instrument)
        db.session.commit()

        return api_response(
            True,
            data=instrument.to_dict(),
            message="Instrument registered successfully",
            status_code=201
        )

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/instruments/<int:instrument_id>', methods=['GET'])
def get_instrument(instrument_id):
    """Get instrument details."""
    try:
        instrument = Instrument.query.get_or_404(instrument_id)
        return api_response(True, data=instrument.to_dict())
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/instruments/<int:instrument_id>', methods=['PUT'])
def update_instrument(instrument_id):
    """Update instrument details."""
    try:
        instrument = Instrument.query.get_or_404(instrument_id)
        data = request.get_json()

        if 'name' in data:
            instrument.name = data['name']
        if 'type' in data:
            instrument.type = data['type']
        if 'manufacturer' in data:
            instrument.manufacturer = data['manufacturer']
        if 'model' in data:
            instrument.model = data['model']
        if 'serial_number' in data:
            instrument.serial_number = data['serial_number']
        if 'location' in data:
            instrument.location = data['location']
        if 'status' in data:
            instrument.status = data['status']
        if 'description' in data:
            instrument.description = data['description']

        db.session.commit()

        return api_response(
            True,
            data=instrument.to_dict(),
            message="Instrument updated successfully"
        )

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/instruments/<int:instrument_id>', methods=['DELETE'])
def delete_instrument(instrument_id):
    """Delete an instrument."""
    try:
        instrument = Instrument.query.get_or_404(instrument_id)
        db.session.delete(instrument)
        db.session.commit()

        return api_response(True, message="Instrument deleted successfully")

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


# ===== Calibration Endpoints =====

@api_bp.route('/calibration/certificates', methods=['GET'])
def list_calibrations():
    """List all calibration certificates."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        instrument_id = request.args.get('instrument_id', type=int)

        query = Calibration.query

        if instrument_id:
            query = query.filter_by(instrument_id=instrument_id)

        calibrations = query.order_by(
            Calibration.calibration_date.desc()
        ).paginate(page=page, per_page=per_page)

        return api_response(True, data={
            'calibrations': [c.to_dict() for c in calibrations.items],
            'total': calibrations.total,
            'pages': calibrations.pages,
            'current_page': page
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/certificates', methods=['POST'])
def create_calibration():
    """
    Add a calibration certificate.

    Request body:
    {
        "instrument_id": 1,
        "calibration_date": "2024-01-15",
        "due_date": "2025-01-15",
        "certificate_number": "CAL-2024-001",
        "performed_by": "John Doe",
        "laboratory": "Acme Calibration Lab",
        "reference_standard": "Primary Voltage Standard",
        "uncertainty_value": 0.001,
        "uncertainty_unit": "V",
        "coverage_factor": 2.0,
        "coverage_probability": 0.95,
        "notes": "Annual calibration"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return api_response(False, errors="Request body is required", status_code=400)

        required_fields = ['instrument_id', 'calibration_date']
        for field in required_fields:
            if field not in data:
                return api_response(
                    False,
                    errors=f"'{field}' is required",
                    status_code=400
                )

        # Verify instrument exists
        instrument = Instrument.query.get(data['instrument_id'])
        if not instrument:
            return api_response(
                False,
                errors=f"Instrument with id {data['instrument_id']} not found",
                status_code=404
            )

        # Parse dates
        cal_date = datetime.strptime(data['calibration_date'], '%Y-%m-%d').date()
        due_date = None
        if data.get('due_date'):
            due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()

        calibration = Calibration(
            instrument_id=data['instrument_id'],
            calibration_date=cal_date,
            due_date=due_date,
            certificate_number=data.get('certificate_number'),
            performed_by=data.get('performed_by'),
            laboratory=data.get('laboratory'),
            reference_standard=data.get('reference_standard'),
            reference_standard_id=data.get('reference_standard_id'),
            uncertainty_value=data.get('uncertainty_value'),
            uncertainty_unit=data.get('uncertainty_unit'),
            coverage_factor=data.get('coverage_factor', 2.0),
            coverage_probability=data.get('coverage_probability', 0.95),
            notes=data.get('notes')
        )

        db.session.add(calibration)
        db.session.commit()

        return api_response(
            True,
            data=calibration.to_dict(),
            message="Calibration certificate added successfully",
            status_code=201
        )

    except ValueError as e:
        return api_response(False, errors=f"Date parsing error: {e}", status_code=400)
    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/certificates/<int:calibration_id>', methods=['GET'])
def get_calibration(calibration_id):
    """Get calibration certificate details."""
    try:
        calibration = Calibration.query.get_or_404(calibration_id)
        return api_response(True, data=calibration.to_dict())
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/traceability/<int:instrument_id>', methods=['GET'])
def get_traceability(instrument_id):
    """Get traceability chain for an instrument."""
    try:
        instrument = Instrument.query.get_or_404(instrument_id)

        # Get latest calibration
        latest_cal = instrument.calibrations.order_by(
            Calibration.calibration_date.desc()
        ).first()

        if not latest_cal:
            return api_response(True, data={
                'instrument': instrument.to_dict(),
                'traceability_chain': [],
                'message': 'No calibration records found'
            })

        chain = latest_cal.get_traceability_chain()

        return api_response(True, data={
            'instrument': instrument.to_dict(),
            'latest_calibration': latest_cal.to_dict(),
            'traceability_chain': chain
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/calibration/due-dates', methods=['GET'])
def get_due_dates():
    """Get instruments with upcoming calibration due dates."""
    try:
        days_ahead = request.args.get('days', 30, type=int)
        include_overdue = request.args.get('include_overdue', True, type=bool)

        today = date.today()
        future_date = today + timedelta(days=days_ahead)

        query = Calibration.query.filter(
            Calibration.due_date.isnot(None)
        )

        if include_overdue:
            query = query.filter(Calibration.due_date <= future_date)
        else:
            query = query.filter(
                Calibration.due_date >= today,
                Calibration.due_date <= future_date
            )

        # Get only latest calibration per instrument
        subquery = db.session.query(
            Calibration.instrument_id,
            db.func.max(Calibration.calibration_date).label('max_date')
        ).group_by(Calibration.instrument_id).subquery()

        calibrations = query.join(
            subquery,
            db.and_(
                Calibration.instrument_id == subquery.c.instrument_id,
                Calibration.calibration_date == subquery.c.max_date
            )
        ).order_by(Calibration.due_date).all()

        result = []
        for cal in calibrations:
            days_until = (cal.due_date - today).days
            status = 'overdue' if days_until < 0 else 'upcoming'

            result.append({
                'instrument_id': cal.instrument_id,
                'instrument_name': cal.instrument.name if cal.instrument else None,
                'calibration_id': cal.id,
                'due_date': cal.due_date.isoformat(),
                'days_until_due': days_until,
                'status': status,
                'certificate_number': cal.certificate_number
            })

        return api_response(True, data={
            'due_dates': result,
            'total': len(result),
            'overdue_count': sum(1 for r in result if r['status'] == 'overdue'),
            'upcoming_count': sum(1 for r in result if r['status'] == 'upcoming')
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)
