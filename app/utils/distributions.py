"""
Distribution Utilities
Helper functions for probability distributions in uncertainty evaluation
"""
import numpy as np
from typing import Dict, Optional, Tuple


# Distribution parameters
DISTRIBUTION_PARAMS = {
    'normal': {
        'divisor': 1.0,
        'variance_factor': 1.0,
        'description': 'Normal (Gaussian) distribution'
    },
    'rectangular': {
        'divisor': np.sqrt(3),
        'variance_factor': 1/3,
        'description': 'Uniform distribution between ±a'
    },
    'uniform': {
        'divisor': np.sqrt(3),
        'variance_factor': 1/3,
        'description': 'Uniform distribution (same as rectangular)'
    },
    'triangular': {
        'divisor': np.sqrt(6),
        'variance_factor': 1/6,
        'description': 'Triangular distribution with peak at center'
    },
    'u_shaped': {
        'divisor': np.sqrt(2),
        'variance_factor': 1/2,
        'description': 'U-shaped (arcsine) distribution'
    }
}


def get_distribution_divisor(distribution: str) -> float:
    """
    Get the divisor for converting half-width to standard uncertainty.

    For a half-width 'a', the standard uncertainty is: u = a / divisor

    Args:
        distribution: Distribution name

    Returns:
        Divisor value
    """
    dist = distribution.lower()
    if dist in DISTRIBUTION_PARAMS:
        return DISTRIBUTION_PARAMS[dist]['divisor']
    return 1.0  # Default to normal


def calculate_variance_factor(distribution: str, beta: Optional[float] = None) -> float:
    """
    Calculate variance factor for a distribution.

    The variance of a distribution with half-width 'a' is: var = a² × factor

    Args:
        distribution: Distribution name
        beta: Beta parameter for trapezoidal distribution

    Returns:
        Variance factor
    """
    dist = distribution.lower()

    if dist == 'trapezoidal':
        if beta is None:
            raise ValueError("Beta parameter required for trapezoidal distribution")
        return (1 + beta**2) / 6

    if dist in DISTRIBUTION_PARAMS:
        return DISTRIBUTION_PARAMS[dist]['variance_factor']

    return 1.0  # Default


def half_width_to_std_uncertainty(
    half_width: float,
    distribution: str,
    beta: Optional[float] = None
) -> float:
    """
    Convert half-width to standard uncertainty.

    Args:
        half_width: The half-width of the interval (a)
        distribution: Probability distribution type
        beta: For trapezoidal distribution

    Returns:
        Standard uncertainty
    """
    dist = distribution.lower()

    if dist == 'trapezoidal':
        if beta is None:
            raise ValueError("Beta required for trapezoidal distribution")
        return half_width * np.sqrt((1 + beta**2) / 6)

    divisor = get_distribution_divisor(dist)
    return half_width / divisor


def std_uncertainty_to_half_width(
    std_uncertainty: float,
    distribution: str,
    beta: Optional[float] = None
) -> float:
    """
    Convert standard uncertainty to half-width.

    Args:
        std_uncertainty: The standard uncertainty
        distribution: Probability distribution type
        beta: For trapezoidal distribution

    Returns:
        Half-width
    """
    dist = distribution.lower()

    if dist == 'trapezoidal':
        if beta is None:
            raise ValueError("Beta required for trapezoidal distribution")
        return std_uncertainty / np.sqrt((1 + beta**2) / 6)

    divisor = get_distribution_divisor(dist)
    return std_uncertainty * divisor


def get_distribution_info(distribution: str) -> Dict:
    """
    Get information about a distribution.

    Args:
        distribution: Distribution name

    Returns:
        Dictionary with distribution information
    """
    dist = distribution.lower()

    if dist in DISTRIBUTION_PARAMS:
        params = DISTRIBUTION_PARAMS[dist]
        return {
            'name': dist,
            'divisor': params['divisor'],
            'variance_factor': params['variance_factor'],
            'description': params['description'],
            'formula': f"u = a / {params['divisor']:.4f}"
        }

    if dist == 'trapezoidal':
        return {
            'name': 'trapezoidal',
            'divisor': 'varies with beta',
            'variance_factor': '(1 + β²) / 6',
            'description': 'Trapezoidal distribution with top width = 2βa',
            'formula': 'u = a × sqrt((1 + β²) / 6)'
        }

    return {
        'name': dist,
        'divisor': 1.0,
        'variance_factor': 1.0,
        'description': 'Unknown distribution, using normal',
        'formula': 'u = σ'
    }


def calculate_degrees_of_freedom_type_b(
    relative_uncertainty_of_u: float = 0.25
) -> float:
    """
    Estimate degrees of freedom for Type B evaluation.

    Based on the reliability of the estimated uncertainty.
    v = 0.5 × (Δu/u)^(-2)

    Args:
        relative_uncertainty_of_u: Relative uncertainty of the uncertainty estimate

    Returns:
        Estimated degrees of freedom
    """
    if relative_uncertainty_of_u <= 0:
        return float('inf')

    return 0.5 * (1 / relative_uncertainty_of_u) ** 2
