"""
Input Validation Utilities
"""
from typing import List, Optional


VALID_DISTRIBUTIONS = [
    'normal', 'rectangular', 'uniform', 'triangular',
    'u_shaped', 'trapezoidal', 'lognormal', 't', 'beta', 'gamma'
]


def validate_positive(value: float, name: str = 'value') -> float:
    """
    Validate that a value is positive.

    Args:
        value: The value to validate
        name: Name of the parameter for error messages

    Returns:
        The validated value

    Raises:
        ValueError: If value is not positive
    """
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")
    return value


def validate_non_negative(value: float, name: str = 'value') -> float:
    """
    Validate that a value is non-negative.

    Args:
        value: The value to validate
        name: Name of the parameter for error messages

    Returns:
        The validated value

    Raises:
        ValueError: If value is negative
    """
    if value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}")
    return value


def validate_probability(value: float, name: str = 'probability') -> float:
    """
    Validate that a value is a valid probability (0-1).

    Args:
        value: The value to validate
        name: Name of the parameter for error messages

    Returns:
        The validated value

    Raises:
        ValueError: If value is not in [0, 1]
    """
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be between 0 and 1, got {value}")
    return value


def validate_distribution(distribution: str) -> str:
    """
    Validate that a distribution name is supported.

    Args:
        distribution: The distribution name

    Returns:
        The validated (lowercase) distribution name

    Raises:
        ValueError: If distribution is not supported
    """
    dist_lower = distribution.lower()
    if dist_lower not in VALID_DISTRIBUTIONS:
        raise ValueError(
            f"Unknown distribution: {distribution}. "
            f"Valid options: {VALID_DISTRIBUTIONS}"
        )
    return dist_lower


def validate_values_list(
    values: List[float],
    min_length: int = 1,
    name: str = 'values'
) -> List[float]:
    """
    Validate a list of numeric values.

    Args:
        values: The list to validate
        min_length: Minimum required length
        name: Name of the parameter for error messages

    Returns:
        The validated list

    Raises:
        ValueError: If validation fails
    """
    if not isinstance(values, list):
        raise ValueError(f"{name} must be a list")

    if len(values) < min_length:
        raise ValueError(
            f"{name} must have at least {min_length} element(s), "
            f"got {len(values)}"
        )

    # Validate each value is numeric
    validated = []
    for i, v in enumerate(values):
        try:
            validated.append(float(v))
        except (TypeError, ValueError):
            raise ValueError(f"{name}[{i}] must be numeric, got {type(v).__name__}")

    return validated


def validate_coverage_factor(k: float) -> float:
    """
    Validate coverage factor.

    Args:
        k: Coverage factor value

    Returns:
        Validated coverage factor

    Raises:
        ValueError: If coverage factor is invalid
    """
    if k <= 0:
        raise ValueError(f"Coverage factor must be positive, got {k}")
    if k > 10:
        raise ValueError(f"Coverage factor seems unusually high: {k}")
    return k
