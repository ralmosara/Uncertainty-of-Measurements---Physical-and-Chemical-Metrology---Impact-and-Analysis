"""
Type A Evaluation Service
Statistical analysis of measurement data for uncertainty evaluation
"""
import numpy as np
from scipy import stats
from typing import List, Dict, Optional, Tuple


class TypeAEvaluator:
    """
    Type A evaluation of standard uncertainty.

    Type A evaluation uses statistical analysis of series of observations.
    The standard uncertainty is the standard deviation of the mean:
    u(x̄) = s / sqrt(n)

    Where:
    - s is the experimental standard deviation
    - n is the number of observations
    """

    @staticmethod
    def evaluate(
        values: List[float],
        confidence_level: float = 0.95
    ) -> Dict:
        """
        Perform Type A evaluation on a series of measurements.

        Args:
            values: List of measurement values
            confidence_level: Confidence level for interval estimation

        Returns:
            Dictionary containing statistical analysis results
        """
        if not values or len(values) == 0:
            raise ValueError("At least one measurement value is required")

        values = np.array(values, dtype=float)
        n = len(values)

        # Basic statistics
        mean = float(np.mean(values))
        variance = float(np.var(values, ddof=1)) if n > 1 else 0.0
        std_dev = float(np.sqrt(variance))

        # Standard uncertainty of the mean
        std_uncertainty = std_dev / np.sqrt(n) if n > 1 else 0.0

        # Degrees of freedom
        degrees_of_freedom = n - 1

        # Confidence interval using t-distribution
        if n > 1:
            t_value = stats.t.ppf((1 + confidence_level) / 2, degrees_of_freedom)
            margin_of_error = t_value * std_uncertainty
            confidence_interval = (mean - margin_of_error, mean + margin_of_error)
        else:
            t_value = None
            margin_of_error = None
            confidence_interval = (mean, mean)

        return {
            'count': n,
            'mean': mean,
            'variance': variance,
            'standard_deviation': std_dev,
            'standard_uncertainty': float(std_uncertainty),
            'degrees_of_freedom': degrees_of_freedom,
            'min': float(np.min(values)),
            'max': float(np.max(values)),
            'range': float(np.max(values) - np.min(values)),
            'confidence_level': confidence_level,
            't_value': float(t_value) if t_value else None,
            'margin_of_error': float(margin_of_error) if margin_of_error else None,
            'confidence_interval': {
                'lower': float(confidence_interval[0]),
                'upper': float(confidence_interval[1])
            },
            'evaluation_type': 'A',
            'distribution': 'normal'
        }

    @staticmethod
    def pooled_standard_deviation(
        groups: List[List[float]]
    ) -> Dict:
        """
        Calculate pooled standard deviation from multiple measurement groups.

        s_p = sqrt(sum((n_i - 1) * s_i^2) / sum(n_i - 1))

        Args:
            groups: List of measurement groups

        Returns:
            Pooled statistics
        """
        if not groups:
            raise ValueError("At least one group is required")

        numerator = 0.0
        denominator = 0
        total_n = 0

        group_stats = []
        for i, group in enumerate(groups):
            if len(group) < 2:
                continue

            values = np.array(group, dtype=float)
            n = len(values)
            s = float(np.std(values, ddof=1))

            numerator += (n - 1) * (s ** 2)
            denominator += (n - 1)
            total_n += n

            group_stats.append({
                'group': i + 1,
                'count': n,
                'mean': float(np.mean(values)),
                'standard_deviation': s
            })

        if denominator == 0:
            raise ValueError("Insufficient data for pooled calculation")

        pooled_std = np.sqrt(numerator / denominator)
        pooled_dof = denominator

        return {
            'pooled_standard_deviation': float(pooled_std),
            'pooled_degrees_of_freedom': pooled_dof,
            'total_observations': total_n,
            'group_statistics': group_stats
        }

    @staticmethod
    def grubbs_test(
        values: List[float],
        alpha: float = 0.05
    ) -> Dict:
        """
        Perform Grubbs test for outlier detection.

        G = max(|x_i - x̄|) / s

        Args:
            values: List of measurement values
            alpha: Significance level

        Returns:
            Outlier detection results
        """
        values = np.array(values, dtype=float)
        n = len(values)

        if n < 3:
            return {
                'outliers': [],
                'message': 'At least 3 values required for Grubbs test'
            }

        mean = np.mean(values)
        std = np.std(values, ddof=1)

        if std == 0:
            return {
                'outliers': [],
                'message': 'Standard deviation is zero, no outliers possible'
            }

        # Calculate G statistic for each value
        g_values = np.abs(values - mean) / std

        # Critical value
        t_crit = stats.t.ppf(1 - alpha / (2 * n), n - 2)
        g_critical = ((n - 1) / np.sqrt(n)) * np.sqrt(t_crit ** 2 / (n - 2 + t_crit ** 2))

        # Find outliers
        outliers = []
        for i, (val, g) in enumerate(zip(values, g_values)):
            if g > g_critical:
                outliers.append({
                    'index': i,
                    'value': float(val),
                    'g_statistic': float(g),
                    'is_outlier': True
                })

        return {
            'mean': float(mean),
            'standard_deviation': float(std),
            'g_critical': float(g_critical),
            'alpha': alpha,
            'outliers': outliers,
            'outlier_count': len(outliers),
            'values_tested': n
        }

    @staticmethod
    def dixon_test(
        values: List[float],
        alpha: float = 0.05
    ) -> Dict:
        """
        Perform Dixon's Q test for outlier detection.

        Best for small samples (n < 25).

        Args:
            values: List of measurement values (sorted)
            alpha: Significance level

        Returns:
            Outlier detection results
        """
        values = np.sort(np.array(values, dtype=float))
        n = len(values)

        if n < 3:
            return {
                'outliers': [],
                'message': 'At least 3 values required for Dixon test'
            }

        # Dixon Q critical values for alpha=0.05
        q_critical_table = {
            3: 0.970, 4: 0.829, 5: 0.710, 6: 0.628,
            7: 0.569, 8: 0.608, 9: 0.564, 10: 0.530,
            11: 0.502, 12: 0.479, 13: 0.611, 14: 0.586,
            15: 0.565, 16: 0.546, 17: 0.529, 18: 0.514,
            19: 0.501, 20: 0.489, 21: 0.478, 22: 0.468,
            23: 0.459, 24: 0.451, 25: 0.443
        }

        if n > 25:
            return {
                'outliers': [],
                'message': 'Dixon test is best for n <= 25. Use Grubbs test instead.'
            }

        q_critical = q_critical_table.get(n, 0.5)
        range_val = values[-1] - values[0]

        if range_val == 0:
            return {
                'outliers': [],
                'message': 'Range is zero, no outliers possible'
            }

        # Test lowest value
        q_low = (values[1] - values[0]) / range_val
        low_is_outlier = q_low > q_critical

        # Test highest value
        q_high = (values[-1] - values[-2]) / range_val
        high_is_outlier = q_high > q_critical

        outliers = []
        if low_is_outlier:
            outliers.append({
                'position': 'low',
                'value': float(values[0]),
                'q_statistic': float(q_low),
                'is_outlier': True
            })
        if high_is_outlier:
            outliers.append({
                'position': 'high',
                'value': float(values[-1]),
                'q_statistic': float(q_high),
                'is_outlier': True
            })

        return {
            'q_critical': q_critical,
            'alpha': alpha,
            'q_low': float(q_low),
            'q_high': float(q_high),
            'outliers': outliers,
            'outlier_count': len(outliers),
            'values_tested': n,
            'sorted_values': values.tolist()
        }

    @staticmethod
    def repeatability_analysis(
        values: List[float],
        reference_value: Optional[float] = None
    ) -> Dict:
        """
        Analyze measurement repeatability.

        Args:
            values: Repeated measurement values under same conditions
            reference_value: Optional reference/true value for bias calculation

        Returns:
            Repeatability analysis results
        """
        values = np.array(values, dtype=float)
        n = len(values)

        if n < 2:
            raise ValueError("At least 2 measurements required for repeatability analysis")

        mean = float(np.mean(values))
        std = float(np.std(values, ddof=1))

        # Repeatability standard deviation
        repeatability = std

        # Repeatability limit (95% confidence)
        r = 2.8 * repeatability  # For normal distribution

        result = {
            'count': n,
            'mean': mean,
            'repeatability_standard_deviation': repeatability,
            'repeatability_limit_r': float(r),
            'relative_repeatability': float(repeatability / mean * 100) if mean != 0 else None,
            'degrees_of_freedom': n - 1
        }

        # Bias analysis if reference provided
        if reference_value is not None:
            bias = mean - reference_value
            result['reference_value'] = reference_value
            result['bias'] = float(bias)
            result['relative_bias'] = float(bias / reference_value * 100) if reference_value != 0 else None

        return result
