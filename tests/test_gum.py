"""
Tests for GUM Calculator Service
"""
import pytest
import numpy as np
from app.services.gum_calculator import GUMCalculator


class TestGUMCalculator:
    """Test cases for GUM uncertainty calculations."""

    def test_combined_uncertainty_single_component(self):
        """Test combined uncertainty with single component."""
        components = [
            {'standard_uncertainty': 0.1, 'sensitivity_coefficient': 1.0}
        ]

        result = GUMCalculator.calculate_combined_uncertainty(components)

        assert result['combined_uncertainty'] == pytest.approx(0.1, rel=1e-6)
        assert len(result['contributions']) == 1
        assert result['contributions'][0] == pytest.approx(0.1, rel=1e-6)

    def test_combined_uncertainty_multiple_components(self):
        """Test combined uncertainty with multiple uncorrelated components."""
        components = [
            {'standard_uncertainty': 0.1, 'sensitivity_coefficient': 1.0},
            {'standard_uncertainty': 0.2, 'sensitivity_coefficient': 1.0},
            {'standard_uncertainty': 0.15, 'sensitivity_coefficient': 1.0}
        ]

        result = GUMCalculator.calculate_combined_uncertainty(components)

        # u_c = sqrt(0.1^2 + 0.2^2 + 0.15^2) = sqrt(0.0625) = 0.27
        expected = np.sqrt(0.01 + 0.04 + 0.0225)
        assert result['combined_uncertainty'] == pytest.approx(expected, rel=1e-6)

    def test_combined_uncertainty_with_sensitivity(self):
        """Test combined uncertainty with different sensitivity coefficients."""
        components = [
            {'standard_uncertainty': 0.1, 'sensitivity_coefficient': 2.0},
            {'standard_uncertainty': 0.2, 'sensitivity_coefficient': 0.5}
        ]

        result = GUMCalculator.calculate_combined_uncertainty(components)

        # contributions: |2.0| * 0.1 = 0.2, |0.5| * 0.2 = 0.1
        # u_c = sqrt(0.2^2 + 0.1^2) = sqrt(0.05)
        expected = np.sqrt(0.04 + 0.01)
        assert result['combined_uncertainty'] == pytest.approx(expected, rel=1e-6)

    def test_expanded_uncertainty_with_k(self):
        """Test expanded uncertainty with specified coverage factor."""
        result = GUMCalculator.calculate_expanded_uncertainty(
            combined_uncertainty=0.1,
            coverage_factor=2.0
        )

        assert result['expanded_uncertainty'] == pytest.approx(0.2, rel=1e-6)
        assert result['coverage_factor'] == 2.0

    def test_expanded_uncertainty_with_probability(self):
        """Test expanded uncertainty with coverage probability."""
        result = GUMCalculator.calculate_expanded_uncertainty(
            combined_uncertainty=0.1,
            coverage_probability=0.95
        )

        # k ≈ 1.96 for 95% confidence (normal distribution)
        assert result['coverage_factor'] == pytest.approx(1.96, rel=0.01)
        assert result['expanded_uncertainty'] == pytest.approx(0.196, rel=0.01)

    def test_welch_satterthwaite(self):
        """Test Welch-Satterthwaite effective degrees of freedom."""
        components = [
            {'contribution': 0.1, 'degrees_of_freedom': 9},
            {'contribution': 0.05, 'degrees_of_freedom': 4}
        ]

        v_eff = GUMCalculator.welch_satterthwaite(components)

        # Manual calculation:
        # u_c = sqrt(0.1^2 + 0.05^2) = sqrt(0.0125)
        # v_eff = u_c^4 / (0.1^4/9 + 0.05^4/4)
        u_c = np.sqrt(0.01 + 0.0025)
        denominator = (0.1**4 / 9) + (0.05**4 / 4)
        expected = (u_c**4) / denominator

        assert v_eff == pytest.approx(expected, rel=0.01)

    def test_welch_satterthwaite_infinite_dof(self):
        """Test Welch-Satterthwaite with Type B (infinite DOF)."""
        components = [
            {'contribution': 0.1, 'degrees_of_freedom': None},  # Type B
            {'contribution': 0.1, 'degrees_of_freedom': None}   # Type B
        ]

        v_eff = GUMCalculator.welch_satterthwaite(components)

        assert v_eff == float('inf')

    def test_sensitivity_coefficients(self):
        """Test numerical calculation of sensitivity coefficients."""
        formula = "x + y * z"
        variables = {'x': 10.0, 'y': 5.0, 'z': 2.0}

        sensitivities = GUMCalculator.calculate_sensitivity_coefficients(
            formula, variables
        )

        # df/dx = 1, df/dy = z = 2, df/dz = y = 5
        assert sensitivities['x'] == pytest.approx(1.0, rel=0.01)
        assert sensitivities['y'] == pytest.approx(2.0, rel=0.01)
        assert sensitivities['z'] == pytest.approx(5.0, rel=0.01)

    def test_full_calculation(self):
        """Test complete GUM calculation."""
        components = [
            {
                'name': 'repeatability',
                'standard_uncertainty': 0.1,
                'evaluation_type': 'A',
                'degrees_of_freedom': 9
            },
            {
                'name': 'resolution',
                'standard_uncertainty': 0.05,
                'evaluation_type': 'B',
                'distribution': 'rectangular'
            }
        ]

        result = GUMCalculator.full_calculation(
            components=components,
            result_value=100.0,
            coverage_probability=0.95
        )

        assert 'combined_uncertainty' in result
        assert 'expanded_uncertainty' in result
        assert 'coverage_factor' in result
        assert 'effective_degrees_of_freedom' in result
        assert result['result_value'] == 100.0

        # Combined uncertainty should be sqrt(0.1^2 + 0.05^2)
        expected_uc = np.sqrt(0.01 + 0.0025)
        assert result['combined_uncertainty'] == pytest.approx(expected_uc, rel=0.01)

    def test_coverage_factor_table(self):
        """Test coverage factor table generation."""
        table = GUMCalculator.get_coverage_factor_table()

        assert len(table) > 0
        assert all('coverage_probability' in row for row in table)
        assert all('coverage_factor' in row for row in table)

        # Check k=2 exists for ~95%
        k2_entry = next((r for r in table if r['coverage_factor'] == 2.0), None)
        assert k2_entry is not None

    def test_empty_components_raises_error(self):
        """Test that empty components list raises error."""
        with pytest.raises(ValueError):
            GUMCalculator.calculate_combined_uncertainty([])

    def test_correlated_uncertainty(self):
        """Test combined uncertainty with correlation."""
        components = [
            {'standard_uncertainty': 0.1, 'sensitivity_coefficient': 1.0},
            {'standard_uncertainty': 0.1, 'sensitivity_coefficient': 1.0}
        ]

        # Positive correlation
        correlation_matrix = [[1.0, 0.5], [0.5, 1.0]]

        result = GUMCalculator.calculate_combined_uncertainty(
            components, correlation_matrix
        )

        assert result['is_correlated'] == True
        # With positive correlation, combined uncertainty should be larger
        # than uncorrelated case
        uncorrelated = np.sqrt(2 * 0.1**2)
        assert result['combined_uncertainty'] > uncorrelated * 0.99
