"""
Measurements Management API Endpoints
"""
from flask import request, jsonify
from app.api import api_bp
from app import db
from app.models import Measurement, Instrument


def api_response(success: bool, data=None, message: str = None, errors=None, status_code: int = 200):
    """Standard API response format."""
    response = {
        'success': success,
        'data': data,
        'message': message,
        'errors': errors
    }
    return jsonify(response), status_code


@api_bp.route('/measurements', methods=['GET'])
def list_measurements():
    """List all measurements."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        instrument_id = request.args.get('instrument_id', type=int)

        query = Measurement.query

        if instrument_id:
            query = query.filter_by(instrument_id=instrument_id)

        measurements = query.order_by(
            Measurement.measurement_date.desc()
        ).paginate(page=page, per_page=per_page)

        return api_response(True, data={
            'measurements': [m.to_dict() for m in measurements.items],
            'total': measurements.total,
            'pages': measurements.pages,
            'current_page': page
        })

    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/measurements', methods=['POST'])
def create_measurement():
    """
    Create a new measurement record.

    Request body:
    {
        "name": "Temperature measurement",
        "description": "Room temperature readings",
        "instrument_id": 1,
        "values": [25.1, 25.2, 25.0, 25.1, 25.3],
        "unit": "°C",
        "measurand": "Temperature",
        "method": "Direct measurement",
        "conditions": {
            "ambient_temperature": 23,
            "humidity": 50
        },
        "operator": "John Doe"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return api_response(False, errors="Request body is required", status_code=400)

        # Verify instrument if provided
        if data.get('instrument_id'):
            instrument = Instrument.query.get(data['instrument_id'])
            if not instrument:
                return api_response(
                    False,
                    errors=f"Instrument with id {data['instrument_id']} not found",
                    status_code=404
                )

        measurement = Measurement(
            name=data.get('name'),
            description=data.get('description'),
            instrument_id=data.get('instrument_id'),
            values=data.get('values'),
            unit=data.get('unit'),
            measurand=data.get('measurand'),
            method=data.get('method'),
            conditions=data.get('conditions'),
            operator=data.get('operator')
        )

        db.session.add(measurement)
        db.session.commit()

        return api_response(
            True,
            data=measurement.to_dict(),
            message="Measurement created successfully",
            status_code=201
        )

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/measurements/<int:measurement_id>', methods=['GET'])
def get_measurement(measurement_id):
    """Get measurement details."""
    try:
        measurement = Measurement.query.get_or_404(measurement_id)
        return api_response(True, data=measurement.to_dict())
    except Exception as e:
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/measurements/<int:measurement_id>', methods=['PUT'])
def update_measurement(measurement_id):
    """Update measurement record."""
    try:
        measurement = Measurement.query.get_or_404(measurement_id)
        data = request.get_json()

        if 'name' in data:
            measurement.name = data['name']
        if 'description' in data:
            measurement.description = data['description']
        if 'values' in data:
            measurement.values = data['values']
        if 'unit' in data:
            measurement.unit = data['unit']
        if 'measurand' in data:
            measurement.measurand = data['measurand']
        if 'method' in data:
            measurement.method = data['method']
        if 'conditions' in data:
            measurement.conditions = data['conditions']
        if 'operator' in data:
            measurement.operator = data['operator']

        db.session.commit()

        return api_response(
            True,
            data=measurement.to_dict(),
            message="Measurement updated successfully"
        )

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/measurements/<int:measurement_id>', methods=['DELETE'])
def delete_measurement(measurement_id):
    """Delete a measurement."""
    try:
        measurement = Measurement.query.get_or_404(measurement_id)
        db.session.delete(measurement)
        db.session.commit()

        return api_response(True, message="Measurement deleted successfully")

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)


@api_bp.route('/measurements/<int:measurement_id>/add-values', methods=['POST'])
def add_measurement_values(measurement_id):
    """
    Add additional values to an existing measurement.

    Request body:
    {
        "values": [25.2, 25.1, 25.0]
    }
    """
    try:
        measurement = Measurement.query.get_or_404(measurement_id)
        data = request.get_json()

        if not data or 'values' not in data:
            return api_response(
                False,
                errors="'values' array is required",
                status_code=400
            )

        # Append new values
        current_values = measurement.values or []
        new_values = data['values']

        if not isinstance(new_values, list):
            new_values = [new_values]

        measurement.values = current_values + new_values
        db.session.commit()

        return api_response(
            True,
            data=measurement.to_dict(),
            message=f"Added {len(new_values)} values to measurement"
        )

    except Exception as e:
        db.session.rollback()
        return api_response(False, errors=str(e), status_code=500)
