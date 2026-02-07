"""
Instrument Model
"""
from datetime import datetime
from app import db


class Instrument(db.Model):
    """Model for measuring instruments."""
    __tablename__ = 'instruments'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(100))
    manufacturer = db.Column(db.String(255))
    model = db.Column(db.String(255))
    serial_number = db.Column(db.String(100), unique=True)
    location = db.Column(db.String(255))
    status = db.Column(db.String(50), default='active')
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    calibrations = db.relationship('Calibration', backref='instrument', lazy='dynamic')
    measurements = db.relationship('Measurement', backref='instrument', lazy='dynamic')

    def __repr__(self):
        return f'<Instrument {self.name} ({self.serial_number})>'

    def to_dict(self):
        """Convert instrument to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'manufacturer': self.manufacturer,
            'model': self.model,
            'serial_number': self.serial_number,
            'location': self.location,
            'status': self.status,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'latest_calibration': self.get_latest_calibration()
        }

    def get_latest_calibration(self):
        """Get the most recent calibration."""
        calibration = self.calibrations.order_by(
            db.desc('calibration_date')
        ).first()
        if calibration:
            return {
                'id': calibration.id,
                'calibration_date': calibration.calibration_date.isoformat(),
                'due_date': calibration.due_date.isoformat() if calibration.due_date else None,
                'certificate_number': calibration.certificate_number
            }
        return None
