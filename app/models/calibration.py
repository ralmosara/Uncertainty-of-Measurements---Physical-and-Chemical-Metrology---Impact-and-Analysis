"""
Calibration Model
"""
from datetime import datetime
from app import db


class Calibration(db.Model):
    """Model for instrument calibrations."""
    __tablename__ = 'calibrations'

    id = db.Column(db.Integer, primary_key=True)
    instrument_id = db.Column(db.Integer, db.ForeignKey('instruments.id'), nullable=False)
    calibration_date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date)
    certificate_number = db.Column(db.String(100))
    performed_by = db.Column(db.String(255))
    laboratory = db.Column(db.String(255))
    reference_standard = db.Column(db.String(255))
    reference_standard_id = db.Column(db.Integer)
    uncertainty_value = db.Column(db.Numeric(20, 10))
    uncertainty_unit = db.Column(db.String(50))
    coverage_factor = db.Column(db.Numeric(5, 2), default=2.0)
    coverage_probability = db.Column(db.Numeric(5, 4), default=0.95)
    notes = db.Column(db.Text)
    certificate_file_path = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Calibration {self.certificate_number} for Instrument {self.instrument_id}>'

    def to_dict(self):
        """Convert calibration to dictionary."""
        return {
            'id': self.id,
            'instrument_id': self.instrument_id,
            'calibration_date': self.calibration_date.isoformat() if self.calibration_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'certificate_number': self.certificate_number,
            'performed_by': self.performed_by,
            'laboratory': self.laboratory,
            'reference_standard': self.reference_standard,
            'reference_standard_id': self.reference_standard_id,
            'uncertainty_value': float(self.uncertainty_value) if self.uncertainty_value else None,
            'uncertainty_unit': self.uncertainty_unit,
            'coverage_factor': float(self.coverage_factor) if self.coverage_factor else None,
            'coverage_probability': float(self.coverage_probability) if self.coverage_probability else None,
            'notes': self.notes,
            'certificate_file_path': self.certificate_file_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def get_traceability_chain(self):
        """Get the traceability chain for this calibration."""
        chain = [{
            'level': 0,
            'type': 'instrument',
            'name': self.instrument.name if self.instrument else 'Unknown',
            'calibration_date': self.calibration_date.isoformat() if self.calibration_date else None,
            'uncertainty': f"{self.uncertainty_value} {self.uncertainty_unit}" if self.uncertainty_value else None
        }]

        if self.reference_standard:
            chain.append({
                'level': 1,
                'type': 'reference_standard',
                'name': self.reference_standard,
                'laboratory': self.laboratory
            })

        return chain
