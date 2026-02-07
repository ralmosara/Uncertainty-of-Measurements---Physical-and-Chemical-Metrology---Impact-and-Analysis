"""
GUM Calculator Service
Implementation of the Guide to the Expression of Uncertainty in Measurement (GUM)
"""
import numpy as np
from scipy import stats
from typing import List, Dict, Optional, Tuple


class GUMCalculator:
    """
    Calculator for uncertainty propagation following GUM methodology.

    The GUM approach uses the law of propagation of uncertainty:
    u_c(y) = sqrt(sum((df/dxi)^2 * u^2(xi)) + 2*sum(sum((df/dxi)(df/dxj)*u(xi,xj))))

    For uncorrelated inputs:
    u_c(y) = sqrt(sum(ci^2 * u^2(xi)))

    Where ci = df/dxi (sensitivity coefficient)
    """

    # Coverage factors for normal distribution
    COVERAGE_FACTORS = {
        0.6827: 1.0,    # 68.27% (1 sigma)
        0.90: 1.645,    # 90%
        0.95: 1.96,     # 95%
        0.9545: 2.0,    # 95.45% (2 sigma)
        0.99: 2.576,    # 99%
        0.9973: 3.0,    # 99.73% (3 sigma)
    }

    @staticmethod
    def calculate_combined_uncertainty(
        components: List[Dict],
        correlation_matrix: Optional[np.ndarray] = None
    ) -> Dict:
        """
        Calculate combined standard uncertainty from uncertainty components.

        Args:
            components: List of uncertainty components, each with:
                - standard_uncertainty: u(xi)
                - sensitivity_coefficient: ci (default 1.0)
            correlation_matrix: Optional correlation matrix for correlated inputs

        Returns:
            Dictionary with combined uncertainty and contribution breakdown
        """
        n = len(components)
        if n == 0:
            raise ValueError("At least one uncertainty component is required")

        # Extract values
        uncertainties = np.array([
            float(c.get('standard_uncertainty', c.get('value', 0)))
            for c in components
        ])
        sensitivities = np.array([
            float(c.get('sensitivity_coefficient', 1.0))
            for c in components
        ])

        # Calculate contributions |ci * u(xi)|
        contributions = np.abs(sensitivities) * uncertainties

        # Calculate combined uncertainty
        if correlation_matrix is not None:
            # Correlated case
            correlation_matrix = np.array(correlation_matrix)
            if correlation_matrix.shape != (n, n):
                raise ValueError(f"Correlation matrix must be {n}x{n}")

            # u_c^2 = sum_i sum_j ci * cj * u(xi) * u(xj) * r(xi, xj)
            variance = 0.0
            for i in range(n):
                for j in range(n):
                    variance += (
                        sensitivities[i] * sensitivities[j] *
                        uncertainties[i] * uncertainties[j] *
                        correlation_matrix[i, j]
                    )
            combined_uncertainty = np.sqrt(variance)
        else:
            # Uncorrelated case: u_c = sqrt(sum(ci^2 * u^2(xi)))
            combined_uncertainty = np.sqrt(np.sum(contributions ** 2))

        # Calculate percentage contributions
        total_variance = combined_uncertainty ** 2
        percentages = (contributions ** 2 / total_variance * 100) if total_variance > 0 else np.zeros(n)

        return {
            'combined_uncertainty': float(combined_uncertainty),
            'contributions': contributions.tolist(),
            'percentages': percentages.tolist(),
            'is_correlated': correlation_matrix is not None
        }

    @staticmethod
    def calculate_expanded_uncertainty(
        combined_uncertainty: float,
        coverage_factor: Optional[float] = None,
        coverage_probability: Optional[float] = None,
        effective_dof: Optional[float] = None
    ) -> Dict:
        """
        Calculate expanded uncertainty U = k * u_c.

        Args:
            combined_uncertainty: Combined standard uncertainty u_c(y)
            coverage_factor: k value (if specified directly)
            coverage_probability: Desired coverage probability (e.g., 0.95)
            effective_dof: Effective degrees of freedom for t-distribution

        Returns:
            Dictionary with expanded uncertainty and coverage factor
        """
        if coverage_factor is not None:
            k = coverage_factor
            # Calculate approximate coverage probability for normal distribution
            p = 2 * stats.norm.cdf(k) - 1
        elif coverage_probability is not None:
            if effective_dof is not None and effective_dof < float('inf'):
                # Use t-distribution
                k = stats.t.ppf((1 + coverage_probability) / 2, effective_dof)
            else:
                # Use normal distribution
                k = stats.norm.ppf((1 + coverage_probability) / 2)
            p = coverage_probability
        else:
            # Default to k=2 (approximately 95% for normal)
            k = 2.0
            p = 0.9545

        expanded_uncertainty = k * combined_uncertainty

        return {
            'expanded_uncertainty': float(expanded_uncertainty),
            'coverage_factor': float(k),
            'coverage_probability': float(p),
            'effective_dof': float(effective_dof) if effective_dof else None
        }

    @staticmethod
    def welch_satterthwaite(
        components: List[Dict]
    ) -> float:
        """
        Calculate effective degrees of freedom using Welch-Satterthwaite equation.

        v_eff = u_c^4 / sum(u_i^4 / v_i)

        Where u_i = |ci| * u(xi) is the contribution of each component.

        Args:
            components: List of components with 'contribution' and 'degrees_of_freedom'

        Returns:
            Effective degrees of freedom
        """
        contributions = []
        dofs = []

        for c in components:
            contrib = float(c.get('contribution', 0))
            dof = c.get('degrees_of_freedom')

            if contrib > 0:
                contributions.append(contrib)
                # Type B typically has infinite DOF
                dofs.append(float(dof) if dof and dof > 0 else float('inf'))

        if not contributions:
            return float('inf')

        contributions = np.array(contributions)
        u_c = np.sqrt(np.sum(contributions ** 2))

        # Calculate denominator
        denominator = 0.0
        for u_i, v_i in zip(contributions, dofs):
            if v_i < float('inf'):
                denominator += (u_i ** 4) / v_i

        if denominator == 0:
            return float('inf')

        v_eff = (u_c ** 4) / denominator
        return float(v_eff)

    @staticmethod
    def calculate_sensitivity_coefficients(
        formula: str,
        variables: Dict[str, float],
        delta: float = 1e-8
    ) -> Dict[str, float]:
        """
        Calculate sensitivity coefficients numerically using finite differences.

        ci = df/dxi ≈ (f(xi + δ) - f(xi - δ)) / (2δ)

        Args:
            formula: Mathematical formula as string (e.g., "x + y * z")
            variables: Dictionary of variable names and their values
            delta: Step size for numerical differentiation

        Returns:
            Dictionary of sensitivity coefficients
        """
        # Evaluate base function
        try:
            f_base = eval(formula, {"__builtins__": {}}, {**variables, 'np': np})
        except Exception as e:
            raise ValueError(f"Error evaluating formula: {e}")

        sensitivities = {}

        for var_name, var_value in variables.items():
            # Forward difference
            vars_plus = variables.copy()
            vars_plus[var_name] = var_value + delta
            f_plus = eval(formula, {"__builtins__": {}}, {**vars_plus, 'np': np})

            # Backward difference
            vars_minus = variables.copy()
            vars_minus[var_name] = var_value - delta
            f_minus = eval(formula, {"__builtins__": {}}, {**vars_minus, 'np': np})

            # Central difference
            sensitivities[var_name] = (f_plus - f_minus) / (2 * delta)

        return sensitivities

    @classmethod
    def full_calculation(
        cls,
        components: List[Dict],
        result_value: Optional[float] = None,
        formula: Optional[str] = None,
        variables: Optional[Dict[str, float]] = None,
        coverage_probability: float = 0.95,
        correlation_matrix: Optional[np.ndarray] = None
    ) -> Dict:
        """
        Perform complete GUM uncertainty calculation.

        Args:
            components: List of uncertainty components
            result_value: The measured/calculated result value y
            formula: Optional formula for calculating sensitivity coefficients
            variables: Variable values for formula
            coverage_probability: Desired coverage probability
            correlation_matrix: Optional correlation matrix

        Returns:
            Complete calculation results
        """
        # Calculate sensitivity coefficients if formula provided
        if formula and variables:
            sensitivities = cls.calculate_sensitivity_coefficients(formula, variables)
            for comp in components:
                var_name = comp.get('variable_name', comp.get('name'))
                if var_name in sensitivities:
                    comp['sensitivity_coefficient'] = sensitivities[var_name]

        # Calculate combined uncertainty
        combined_result = cls.calculate_combined_uncertainty(
            components,
            correlation_matrix
        )

        # Update components with contributions
        for i, comp in enumerate(components):
            comp['contribution'] = combined_result['contributions'][i]
            comp['percentage'] = combined_result['percentages'][i]

        # Calculate effective degrees of freedom
        v_eff = cls.welch_satterthwaite(components)

        # Calculate expanded uncertainty
        expanded_result = cls.calculate_expanded_uncertainty(
            combined_result['combined_uncertainty'],
            coverage_probability=coverage_probability,
            effective_dof=v_eff
        )

        return {
            'result_value': result_value,
            'combined_uncertainty': combined_result['combined_uncertainty'],
            'expanded_uncertainty': expanded_result['expanded_uncertainty'],
            'coverage_factor': expanded_result['coverage_factor'],
            'coverage_probability': expanded_result['coverage_probability'],
            'effective_degrees_of_freedom': v_eff,
            'components': components,
            'is_correlated': combined_result['is_correlated']
        }

    @staticmethod
    def get_coverage_factor_table() -> List[Dict]:
        """Get table of coverage factors for different confidence levels."""
        table = []
        for prob, k in sorted(GUMCalculator.COVERAGE_FACTORS.items()):
            table.append({
                'coverage_probability': prob,
                'coverage_probability_percent': f"{prob * 100:.2f}%",
                'coverage_factor': k,
                'description': f"k={k} for {prob * 100:.2f}% confidence (normal distribution)"
            })
        return table
