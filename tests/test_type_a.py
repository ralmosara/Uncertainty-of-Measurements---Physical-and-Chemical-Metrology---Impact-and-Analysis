"""
Tests for Type A Evaluation Service
"""
import pytest
import numpy as np
from app.services.type_a_evaluation import TypeAEvaluator


class TestTypeAEvaluator:
    """Test cases for Type A statistical evaluation."""

    def test_basic_evaluation(self):
        """Test basic Type A evaluation."""
        values = [10.1, 10.2, 9.9, 10.0, 10.1]

        result = TypeAEvaluator.evaluate(values)

        assert result['count'] == 5
        assert result['mean'] == pytest.approx(10.06, rel=0.01)
        assert result['degrees_of_freedom'] == 4
        assert 'standard_uncertainty' in result
        assert result['evaluation_type'] == 'A'

    def test_standard_uncertainty_formula(self):
        """Test that standard uncertainty equals s/sqrt(n)."""
        values = [1.0, 2.0, 3.0, 4.0, 5.0]

        result = TypeAEvaluator.evaluate(values)

        std = np.std(values, ddof=1)
        n = len(values)
        expected_uncertainty = std / np.sqrt(n)

        assert result['standard_uncertainty'] == pytest.approx(expected_uncertainty, rel=1e-6)

    def test_confidence_interval(self):
        """Test confidence interval calculation."""
        values = [10.0] * 10  # No variation
        values[0] = 9.0  # Add one different value

        result = TypeAEvaluator.evaluate(values, confidence_level=0.95)

        assert 'confidence_interval' in result
        assert result['confidence_interval']['lower'] < result['mean']
        assert result['confidence_interval']['upper'] > result['mean']

    def test_single_value(self):
        """Test with single value."""
        values = [10.0]

        result = TypeAEvaluator.evaluate(values)

        assert result['count'] == 1
        assert result['mean'] == 10.0
        assert result['standard_uncertainty'] == 0.0
        assert result['degrees_of_freedom'] == 0

    def test_pooled_standard_deviation(self):
        """Test pooled standard deviation calculation."""
        groups = [
            [10.1, 10.2, 9.9, 10.0],
            [10.0, 10.1, 10.2, 9.9, 10.1],
            [9.8, 10.0, 10.1, 10.0]
        ]

        result = TypeAEvaluator.pooled_standard_deviation(groups)

        assert 'pooled_standard_deviation' in result
        assert 'pooled_degrees_of_freedom' in result
        assert result['pooled_degrees_of_freedom'] == sum(len(g) - 1 for g in groups)

    def test_grubbs_test_no_outliers(self):
        """Test Grubbs test with no outliers."""
        values = [10.0, 10.1, 9.9, 10.0, 10.1, 9.9, 10.0]

        result = TypeAEvaluator.grubbs_test(values)

        assert result['outlier_count'] == 0

    def test_grubbs_test_with_outlier(self):
        """Test Grubbs test with clear outlier."""
        values = [10.0, 10.1, 9.9, 10.0, 10.1, 9.9, 20.0]  # 20.0 is outlier

        result = TypeAEvaluator.grubbs_test(values, alpha=0.05)

        assert result['outlier_count'] >= 1
        outlier_values = [o['value'] for o in result['outliers']]
        assert 20.0 in outlier_values

    def test_dixon_test(self):
        """Test Dixon Q test."""
        values = [10.0, 10.1, 9.9, 10.0, 15.0]  # 15.0 is potential outlier

        result = TypeAEvaluator.dixon_test(values)

        assert 'q_low' in result
        assert 'q_high' in result
        assert 'q_critical' in result

    def test_repeatability_analysis(self):
        """Test repeatability analysis."""
        values = [10.1, 10.2, 9.9, 10.0, 10.1, 10.0]

        result = TypeAEvaluator.repeatability_analysis(values)

        assert 'repeatability_standard_deviation' in result
        assert 'repeatability_limit_r' in result
        # r = 2.8 * s (for normal distribution)
        expected_r = 2.8 * result['repeatability_standard_deviation']
        assert result['repeatability_limit_r'] == pytest.approx(expected_r, rel=0.01)

    def test_repeatability_with_reference(self):
        """Test repeatability analysis with reference value."""
        values = [10.1, 10.2, 9.9, 10.0, 10.1, 10.0]
        reference = 10.0

        result = TypeAEvaluator.repeatability_analysis(values, reference)

        assert 'bias' in result
        assert result['reference_value'] == reference
        assert result['bias'] == pytest.approx(np.mean(values) - reference, rel=0.01)

    def test_empty_values_raises_error(self):
        """Test that empty values raises error."""
        with pytest.raises(ValueError):
            TypeAEvaluator.evaluate([])

    def test_insufficient_data_for_pooled(self):
        """Test pooled calculation with insufficient data."""
        groups = [[10.0], [10.0]]  # Each group needs at least 2 values

        with pytest.raises(ValueError):
            TypeAEvaluator.pooled_standard_deviation(groups)
