"""
Report Model
"""
from datetime import datetime
from app import db


class Report(db.Model):
    """Model for generated reports."""
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)
    calculation_id = db.Column(db.Integer, db.ForeignKey('uncertainty_calculations.id'))
    calibration_id = db.Column(db.Integer, db.ForeignKey('calibrations.id'))
    report_type = db.Column(db.String(50), nullable=False)  # uncertainty_budget, calibration_certificate, etc.
    title = db.Column(db.String(255))
    file_path = db.Column(db.String(500))
    file_format = db.Column(db.String(10))  # pdf, xlsx
    generated_by = db.Column(db.String(255))
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    report_metadata = db.Column(db.JSON)

    def __repr__(self):
        return f'<Report {self.report_type} ({self.id})>'

    def to_dict(self):
        """Convert report to dictionary."""
        return {
            'id': self.id,
            'calculation_id': self.calculation_id,
            'calibration_id': self.calibration_id,
            'report_type': self.report_type,
            'title': self.title,
            'file_path': self.file_path,
            'file_format': self.file_format,
            'generated_by': self.generated_by,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None,
            'metadata': self.report_metadata
        }
