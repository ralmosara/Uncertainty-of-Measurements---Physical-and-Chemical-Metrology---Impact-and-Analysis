"""
Uncertainty Calculation Models
"""
from datetime import datetime
from app import db


class UncertaintyComponent(db.Model):
    """Model for individual uncertainty components."""
    __tablename__ = 'uncertainty_components'

    id = db.Column(db.Integer, primary_key=True)
    calculation_id = db.Column(db.Integer, db.ForeignKey('uncertainty_calculations.id'), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    source = db.Column(db.String(255))  # Source of uncertainty
    evaluation_type = db.Column(db.String(10))  # 'A' or 'B'
    distribution = db.Column(db.String(50))  # normal, rectangular, triangular, etc.
    value = db.Column(db.Numeric(20, 10), nullable=False)  # Raw value or standard uncertainty
    half_width = db.Column(db.Numeric(20, 10))  # For Type B (a value)
    standard_uncertainty = db.Column(db.Numeric(20, 10))  # u(xi)
    sensitivity_coefficient = db.Column(db.Numeric(20, 10), default=1.0)  # ci = df/dxi
    contribution = db.Column(db.Numeric(20, 10))  # |ci| * u(xi)
    degrees_of_freedom = db.Column(db.Integer)  # vi
    unit = db.Column(db.String(50))

    def __repr__(self):
        return f'<UncertaintyComponent {self.name}>'

    def to_dict(self):
        """Convert component to dictionary."""
        return {
            'id': self.id,
            'calculation_id': self.calculation_id,
            'name': self.name,
            'description': self.description,
            'source': self.source,
            'evaluation_type': self.evaluation_type,
            'distribution': self.distribution,
            'value': float(self.value) if self.value else None,
            'half_width': float(self.half_width) if self.half_width else None,
            'standard_uncertainty': float(self.standard_uncertainty) if self.standard_uncertainty else None,
            'sensitivity_coefficient': float(self.sensitivity_coefficient) if self.sensitivity_coefficient else None,
            'contribution': float(self.contribution) if self.contribution else None,
            'degrees_of_freedom': self.degrees_of_freedom,
            'unit': self.unit
        }


class UncertaintyCalculation(db.Model):
    """Model for uncertainty calculations."""
    __tablename__ = 'uncertainty_calculations'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255))
    description = db.Column(db.Text)
    measurement_id = db.Column(db.Integer, db.ForeignKey('measurements.id'))
    method = db.Column(db.String(50), default='GUM')  # 'GUM' or 'Monte Carlo'
    formula = db.Column(db.String(500))  # Mathematical model
    result_value = db.Column(db.Numeric(20, 10))  # y value
    combined_uncertainty = db.Column(db.Numeric(20, 10))  # uc(y)
    expanded_uncertainty = db.Column(db.Numeric(20, 10))  # U
    coverage_factor = db.Column(db.Numeric(5, 2), default=2.0)  # k
    coverage_probability = db.Column(db.Numeric(5, 4), default=0.95)  # p
    effective_degrees_of_freedom = db.Column(db.Numeric(10, 2))  # veff (Welch-Satterthwaite)
    unit = db.Column(db.String(50))
    monte_carlo_iterations = db.Column(db.Integer)
    monte_carlo_results = db.Column(db.JSON)  # MC simulation results
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    components = db.relationship(
        'UncertaintyComponent',
        backref='calculation',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    reports = db.relationship('Report', backref='calculation', lazy='dynamic')

    def __repr__(self):
        return f'<UncertaintyCalculation {self.name} ({self.method})>'

    def to_dict(self, include_components=True):
        """Convert calculation to dictionary."""
        result = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'measurement_id': self.measurement_id,
            'method': self.method,
            'formula': self.formula,
            'result_value': float(self.result_value) if self.result_value else None,
            'combined_uncertainty': float(self.combined_uncertainty) if self.combined_uncertainty else None,
            'expanded_uncertainty': float(self.expanded_uncertainty) if self.expanded_uncertainty else None,
            'coverage_factor': float(self.coverage_factor) if self.coverage_factor else None,
            'coverage_probability': float(self.coverage_probability) if self.coverage_probability else None,
            'effective_degrees_of_freedom': float(self.effective_degrees_of_freedom) if self.effective_degrees_of_freedom else None,
            'unit': self.unit,
            'monte_carlo_iterations': self.monte_carlo_iterations,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_components:
            result['components'] = [c.to_dict() for c in self.components.all()]

        return result

    def get_uncertainty_budget(self):
        """Generate uncertainty budget summary."""
        components = self.components.all()
        total_contribution_squared = sum(
            float(c.contribution) ** 2 for c in components if c.contribution
        )

        budget = []
        for component in components:
            contribution = float(component.contribution) if component.contribution else 0
            percentage = (contribution ** 2 / total_contribution_squared * 100) if total_contribution_squared > 0 else 0

            budget.append({
                'name': component.name,
                'type': component.evaluation_type,
                'distribution': component.distribution,
                'standard_uncertainty': float(component.standard_uncertainty) if component.standard_uncertainty else 0,
                'sensitivity_coefficient': float(component.sensitivity_coefficient) if component.sensitivity_coefficient else 1,
                'contribution': contribution,
                'percentage': round(percentage, 2)
            })

        # Sort by contribution percentage (descending)
        budget.sort(key=lambda x: x['percentage'], reverse=True)

        return budget
