"""
Type B Evaluation Service
Non-statistical methods for uncertainty evaluation
"""
import numpy as np
from typing import Dict, Optional, List


class TypeBEvaluator:
    """
    Type B evaluation of standard uncertainty.

    Type B evaluation uses means other than statistical analysis,
    such as:
    - Manufacturer specifications
    - Calibration certificates
    - Reference data from handbooks
    - Experience or general knowledge
    """

    # Distribution divisors for converting half-width to standard uncertainty
    DISTRIBUTIONS = {
        'rectangular': {
            'divisor': np.sqrt(3),
            'formula': 'u = a / sqrt(3)',
            'description': 'Uniform distribution between ±a',
            'variance_factor': 1/3
        },
        'triangular': {
            'divisor': np.sqrt(6),
            'formula': 'u = a / sqrt(6)',
            'description': 'Triangular distribution between ±a with peak at center',
            'variance_factor': 1/6
        },
        'normal': {
            'divisor': 1.0,
            'formula': 'u = σ (standard deviation)',
            'description': 'Normal (Gaussian) distribution',
            'variance_factor': 1.0
        },
        'u_shaped': {
            'divisor': np.sqrt(2),
            'formula': 'u = a / sqrt(2)',
            'description': 'U-shaped (arcsine) distribution',
            'variance_factor': 1/2
        },
        'trapezoidal': {
            'divisor': None,  # Depends on beta parameter
            'formula': 'u = a * sqrt((1 + β²) / 6)',
            'description': 'Trapezoidal distribution with top width = 2βa',
            'variance_factor': None
        }
    }

    @classmethod
    def evaluate(
        cls,
        half_width: float,
        distribution: str = 'rectangular',
        beta: Optional[float] = None,
        coverage_factor: Optional[float] = None,
        coverage_probability: Optional[float] = None
    ) -> Dict:
        """
        Evaluate Type B standard uncertainty from specified interval.

        Args:
            half_width: Half-width of the interval (a)
            distribution: Probability distribution type
            beta: For trapezoidal distribution (top width = 2*beta*a)
            coverage_factor: If the interval is already expanded (k)
            coverage_probability: If using expanded uncertainty from certificate

        Returns:
            Type B evaluation results
        """
        distribution = distribution.lower()

        if distribution not in cls.DISTRIBUTIONS:
            raise ValueError(f"Unknown distribution: {distribution}. "
                           f"Valid options: {list(cls.DISTRIBUTIONS.keys())}")

        dist_info = cls.DISTRIBUTIONS[distribution]

        # If expanded uncertainty is given, first convert to standard uncertainty
        effective_half_width = half_width
        if coverage_factor is not None and coverage_factor != 1.0:
            effective_half_width = half_width / coverage_factor

        # Calculate standard uncertainty based on distribution
        if distribution == 'trapezoidal':
            if beta is None:
                raise ValueError("Beta parameter required for trapezoidal distribution")
            if not (0 <= beta <= 1):
                raise ValueError("Beta must be between 0 and 1")
            # For trapezoidal: u = a * sqrt((1 + β²) / 6)
            standard_uncertainty = effective_half_width * np.sqrt((1 + beta**2) / 6)
            variance_factor = (1 + beta**2) / 6
        else:
            divisor = dist_info['divisor']
            standard_uncertainty = effective_half_width / divisor
            variance_factor = dist_info['variance_factor']

        return {
            'half_width': half_width,
            'effective_half_width': effective_half_width,
            'distribution': distribution,
            'standard_uncertainty': float(standard_uncertainty),
            'variance': float(standard_uncertainty ** 2),
            'variance_factor': variance_factor,
            'formula': dist_info['formula'],
            'description': dist_info['description'],
            'coverage_factor_applied': coverage_factor,
            'coverage_probability': coverage_probability,
            'beta': beta,
            'evaluation_type': 'B',
            'degrees_of_freedom': float('inf')  # Type B typically has infinite DOF
        }

    @classmethod
    def from_specification(
        cls,
        specification: str,
        value: Optional[float] = None
    ) -> Dict:
        """
        Parse manufacturer specification to extract uncertainty.

        Common formats:
        - "±0.1%" (percentage)
        - "±0.5 units" (absolute)
        - "0.1% + 1 digit" (percentage plus fixed)

        Args:
            specification: Specification string
            value: Measured value (needed for percentage specs)

        Returns:
            Parsed specification with uncertainty
        """
        import re

        result = {
            'specification': specification,
            'parsed': False
        }

        # Try to parse percentage
        pct_match = re.search(r'[±]?\s*(\d+\.?\d*)\s*%', specification)
        if pct_match:
            percentage = float(pct_match.group(1))
            if value is not None:
                half_width = abs(value) * percentage / 100
                result['percentage'] = percentage
                result['half_width'] = half_width
                result['parsed'] = True

                # Evaluate as rectangular (typical for specs)
                eval_result = cls.evaluate(half_width, 'rectangular')
                result.update(eval_result)

        # Try to parse absolute value
        abs_match = re.search(r'[±]?\s*(\d+\.?\d*)\s*(?!%)', specification)
        if abs_match and not result['parsed']:
            half_width = float(abs_match.group(1))
            result['half_width'] = half_width
            result['parsed'] = True

            eval_result = cls.evaluate(half_width, 'rectangular')
            result.update(eval_result)

        return result

    @classmethod
    def from_calibration_certificate(
        cls,
        uncertainty: float,
        coverage_factor: float = 2.0,
        coverage_probability: float = 0.95,
        distribution: str = 'normal'
    ) -> Dict:
        """
        Extract standard uncertainty from calibration certificate.

        Calibration certificates typically report expanded uncertainty
        with a coverage factor (usually k=2 for ~95% confidence).

        Args:
            uncertainty: Reported uncertainty (usually expanded)
            coverage_factor: Coverage factor used (k)
            coverage_probability: Coverage probability
            distribution: Assumed distribution (usually normal)

        Returns:
            Standard uncertainty
        """
        standard_uncertainty = uncertainty / coverage_factor

        return {
            'reported_uncertainty': uncertainty,
            'coverage_factor': coverage_factor,
            'coverage_probability': coverage_probability,
            'standard_uncertainty': float(standard_uncertainty),
            'distribution': distribution,
            'evaluation_type': 'B',
            'source': 'calibration_certificate',
            'degrees_of_freedom': 50  # Typical assumption for calibration labs
        }

    @classmethod
    def from_resolution(
        cls,
        resolution: float,
        distribution: str = 'rectangular'
    ) -> Dict:
        """
        Calculate uncertainty from instrument resolution/least count.

        The half-width is typically half the resolution.

        Args:
            resolution: Instrument resolution (e.g., 0.01 for 2 decimal places)
            distribution: Usually rectangular for digital displays

        Returns:
            Resolution uncertainty
        """
        half_width = resolution / 2

        result = cls.evaluate(half_width, distribution)
        result['resolution'] = resolution
        result['source'] = 'instrument_resolution'

        return result

    @classmethod
    def get_distributions_info(cls) -> List[Dict]:
        """Get information about all supported distributions."""
        info = []
        for name, data in cls.DISTRIBUTIONS.items():
            info.append({
                'name': name,
                'formula': data['formula'],
                'description': data['description'],
                'divisor': float(data['divisor']) if data['divisor'] else 'varies',
                'variance_factor': data['variance_factor']
            })
        return info

    @staticmethod
    def combine_type_b_components(
        components: List[Dict]
    ) -> Dict:
        """
        Combine multiple Type B uncertainty components.

        For uncorrelated components:
        u_combined = sqrt(sum(u_i²))

        Args:
            components: List of Type B evaluation results

        Returns:
            Combined uncertainty
        """
        if not components:
            raise ValueError("At least one component required")

        variances = []
        for comp in components:
            u = comp.get('standard_uncertainty', 0)
            variances.append(u ** 2)

        combined_variance = sum(variances)
        combined_uncertainty = np.sqrt(combined_variance)

        return {
            'component_count': len(components),
            'individual_uncertainties': [
                comp.get('standard_uncertainty', 0) for comp in components
            ],
            'combined_standard_uncertainty': float(combined_uncertainty),
            'combined_variance': float(combined_variance)
        }
