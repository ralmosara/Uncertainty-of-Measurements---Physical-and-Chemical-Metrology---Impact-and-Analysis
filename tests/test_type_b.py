"""
Tests for Type B Evaluation Service
"""
import pytest
import numpy as np
from app.services.type_b_evaluation import TypeBEvaluator


class TestTypeBEvaluator:
    """Test cases for Type B non-statistical evaluation."""

    def test_rectangular_distribution(self):
        """Test rectangular (uniform) distribution."""
        half_width = 0.5

        result = TypeBEvaluator.evaluate(half_width, 'rectangular')

        # u = a / sqrt(3)
        expected = half_width / np.sqrt(3)
        assert result['standard_uncertainty'] == pytest.approx(expected, rel=1e-6)
        assert result['distribution'] == 'rectangular'
        assert result['evaluation_type'] == 'B'

    def test_triangular_distribution(self):
        """Test triangular distribution."""
        half_width = 0.6

        result = TypeBEvaluator.evaluate(half_width, 'triangular')

        # u = a / sqrt(6)
        expected = half_width / np.sqrt(6)
        assert result['standard_uncertainty'] == pytest.approx(expected, rel=1e-6)

    def test_normal_distribution(self):
        """Test normal distribution (std = a)."""
        half_width = 0.1  # This is the standard deviation

        result = TypeBEvaluator.evaluate(half_width, 'normal')

        # For normal, u = σ (no division)
        assert result['standard_uncertainty'] == pytest.approx(half_width, rel=1e-6)

    def test_u_shaped_distribution(self):
        """Test U-shaped (arcsine) distribution."""
        half_width = 0.4

        result = TypeBEvaluator.evaluate(half_width, 'u_shaped')

        # u = a / sqrt(2)
        expected = half_width / np.sqrt(2)
        assert result['standard_uncertainty'] == pytest.approx(expected, rel=1e-6)

    def test_trapezoidal_distribution(self):
        """Test trapezoidal distribution."""
        half_width = 0.5
        beta = 0.5  # Top width is 2 * 0.5 * 0.5 = 0.5

        result = TypeBEvaluator.evaluate(half_width, 'trapezoidal', beta=beta)

        # u = a * sqrt((1 + β²) / 6)
        expected = half_width * np.sqrt((1 + beta**2) / 6)
        assert result['standard_uncertainty'] == pytest.approx(expected, rel=1e-6)

    def test_trapezoidal_requires_beta(self):
        """Test that trapezoidal distribution requires beta."""
        with pytest.raises(ValueError):
            TypeBEvaluator.evaluate(0.5, 'trapezoidal')

    def test_from_calibration_certificate(self):
        """Test extracting uncertainty from calibration certificate."""
        result = TypeBEvaluator.from_calibration_certificate(
            uncertainty=0.2,  # Expanded uncertainty
            coverage_factor=2.0,
            coverage_probability=0.95
        )

        # Standard uncertainty = expanded / k
        assert result['standard_uncertainty'] == pytest.approx(0.1, rel=1e-6)
        assert result['coverage_factor'] == 2.0

    def test_from_resolution(self):
        """Test uncertainty from instrument resolution."""
        result = TypeBEvaluator.from_resolution(resolution=0.01)

        # Half-width is resolution/2, then rectangular distribution
        expected = (0.01 / 2) / np.sqrt(3)
        assert result['standard_uncertainty'] == pytest.approx(expected, rel=1e-6)
        assert result['source'] == 'instrument_resolution'

    def test_from_specification_percentage(self):
        """Test parsing percentage specification."""
        result = TypeBEvaluator.from_specification("±0.1%", value=100.0)

        assert result['parsed'] == True
        # Half-width = 100 * 0.1% = 0.1
        # Standard uncertainty = 0.1 / sqrt(3)
        expected = 0.1 / np.sqrt(3)
        assert result['standard_uncertainty'] == pytest.approx(expected, rel=0.01)

    def test_combine_components(self):
        """Test combining multiple Type B components."""
        components = [
            TypeBEvaluator.evaluate(0.5, 'rectangular'),
            TypeBEvaluator.evaluate(0.3, 'triangular'),
            {'standard_uncertainty': 0.1}
        ]

        result = TypeBEvaluator.combine_type_b_components(components)

        # Combined = sqrt(sum of variances)
        u1 = 0.5 / np.sqrt(3)
        u2 = 0.3 / np.sqrt(6)
        u3 = 0.1
        expected = np.sqrt(u1**2 + u2**2 + u3**2)

        assert result['combined_standard_uncertainty'] == pytest.approx(expected, rel=0.01)

    def test_get_distributions_info(self):
        """Test getting distribution information."""
        info = TypeBEvaluator.get_distributions_info()

        assert len(info) > 0
        assert any(d['name'] == 'rectangular' for d in info)
        assert any(d['name'] == 'normal' for d in info)

    def test_unknown_distribution_raises_error(self):
        """Test that unknown distribution raises error."""
        with pytest.raises(ValueError):
            TypeBEvaluator.evaluate(0.5, 'unknown_distribution')

    def test_with_coverage_factor(self):
        """Test evaluation with pre-applied coverage factor."""
        # If we're given an expanded uncertainty
        result = TypeBEvaluator.evaluate(
            half_width=0.5,  # This is U, not u
            distribution='rectangular',
            coverage_factor=2.0
        )

        # effective_half_width = 0.5 / 2 = 0.25
        # u = 0.25 / sqrt(3)
        expected = (0.5 / 2.0) / np.sqrt(3)
        assert result['standard_uncertainty'] == pytest.approx(expected, rel=1e-6)

    def test_degrees_of_freedom(self):
        """Test that Type B has infinite degrees of freedom."""
        result = TypeBEvaluator.evaluate(0.5, 'rectangular')

        assert result['degrees_of_freedom'] == float('inf')
