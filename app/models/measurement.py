"""
Measurement Model
"""
from datetime import datetime
from app import db


class Measurement(db.Model):
    """Model for measurement data."""
    __tablename__ = 'measurements'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255))
    description = db.Column(db.Text)
    instrument_id = db.Column(db.Integer, db.ForeignKey('instruments.id'))
    measurement_date = db.Column(db.DateTime, default=datetime.utcnow)
    values = db.Column(db.JSON)  # Array of measured values
    unit = db.Column(db.String(50))
    measurand = db.Column(db.String(255))  # What is being measured
    method = db.Column(db.String(255))  # Measurement method
    conditions = db.Column(db.JSON)  # Environmental conditions (temperature, humidity, etc.)
    operator = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    uncertainty_calculations = db.relationship(
        'UncertaintyCalculation',
        backref='measurement',
        lazy='dynamic'
    )

    def __repr__(self):
        return f'<Measurement {self.name} ({self.id})>'

    def to_dict(self):
        """Convert measurement to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'instrument_id': self.instrument_id,
            'measurement_date': self.measurement_date.isoformat() if self.measurement_date else None,
            'values': self.values,
            'unit': self.unit,
            'measurand': self.measurand,
            'method': self.method,
            'conditions': self.conditions,
            'operator': self.operator,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'statistics': self.get_statistics()
        }

    def get_statistics(self):
        """Calculate basic statistics for the measurement values."""
        if not self.values or not isinstance(self.values, list) or len(self.values) == 0:
            return None

        import numpy as np
        values = np.array(self.values, dtype=float)

        return {
            'count': len(values),
            'mean': float(np.mean(values)),
            'std': float(np.std(values, ddof=1)) if len(values) > 1 else 0,
            'min': float(np.min(values)),
            'max': float(np.max(values)),
            'range': float(np.max(values) - np.min(values))
        }
