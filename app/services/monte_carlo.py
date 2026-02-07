"""
Monte Carlo Simulation Service
Numerical simulation method for uncertainty propagation
"""
import numpy as np
from scipy import stats
from typing import Dict, List, Optional, Callable
import json


class MonteCarloSimulator:
    """
    Monte Carlo method for uncertainty propagation.

    This method propagates probability distributions through a measurement
    model using random sampling, providing a more general approach than
    the GUM method, especially for:
    - Non-linear measurement functions
    - Non-Gaussian distributions
    - Complex correlations
    """

    SUPPORTED_DISTRIBUTIONS = {
        'normal': 'Normal (Gaussian) distribution',
        'uniform': 'Uniform (rectangular) distribution',
        'triangular': 'Triangular distribution',
        'lognormal': 'Log-normal distribution',
        't': "Student's t-distribution",
        'beta': 'Beta distribution',
        'gamma': 'Gamma distribution'
    }

    def __init__(self, iterations: int = 100000, seed: Optional[int] = None):
        """
        Initialize Monte Carlo simulator.

        Args:
            iterations: Number of Monte Carlo trials
            seed: Random seed for reproducibility
        """
        self.iterations = iterations
        self.seed = seed
        if seed is not None:
            np.random.seed(seed)

    def generate_samples(
        self,
        distribution: str,
        params: Dict,
        n: Optional[int] = None
    ) -> np.ndarray:
        """
        Generate random samples from specified distribution.

        Args:
            distribution: Distribution name
            params: Distribution parameters
            n: Number of samples (default: self.iterations)

        Returns:
            Array of random samples
        """
        n = n or self.iterations

        if distribution == 'normal':
            mean = params.get('mean', 0)
            std = params.get('std', params.get('standard_deviation', 1))
            return np.random.normal(mean, std, n)

        elif distribution == 'uniform':
            low = params.get('low', params.get('min', 0))
            high = params.get('high', params.get('max', 1))
            return np.random.uniform(low, high, n)

        elif distribution == 'triangular':
            left = params.get('left', params.get('min', 0))
            mode = params.get('mode', params.get('peak', 0.5))
            right = params.get('right', params.get('max', 1))
            return np.random.triangular(left, mode, right, n)

        elif distribution == 'lognormal':
            mean = params.get('mean', 0)
            sigma = params.get('sigma', params.get('std', 1))
            return np.random.lognormal(mean, sigma, n)

        elif distribution == 't':
            df = params.get('df', params.get('degrees_of_freedom', 10))
            loc = params.get('loc', params.get('mean', 0))
            scale = params.get('scale', params.get('std', 1))
            return stats.t.rvs(df, loc=loc, scale=scale, size=n)

        elif distribution == 'beta':
            a = params.get('a', params.get('alpha', 2))
            b = params.get('b', params.get('beta', 2))
            return np.random.beta(a, b, n)

        elif distribution == 'gamma':
            shape = params.get('shape', params.get('k', 2))
            scale = params.get('scale', params.get('theta', 1))
            return np.random.gamma(shape, scale, n)

        else:
            raise ValueError(f"Unsupported distribution: {distribution}")

    def simulate(
        self,
        formula: str,
        variables: Dict[str, Dict],
        correlation_matrix: Optional[np.ndarray] = None
    ) -> Dict:
        """
        Run Monte Carlo simulation for uncertainty propagation.

        Args:
            formula: Mathematical formula as string (e.g., "x + y * z")
            variables: Dictionary of variable configurations, each containing:
                - distribution: Distribution type
                - params: Distribution parameters (mean, std, etc.)
            correlation_matrix: Optional correlation matrix for correlated inputs

        Returns:
            Simulation results with statistics and distribution
        """
        n = self.iterations

        # Generate samples for each variable
        samples = {}
        var_names = list(variables.keys())

        if correlation_matrix is not None:
            # Generate correlated samples using Cholesky decomposition
            samples = self._generate_correlated_samples(variables, correlation_matrix)
        else:
            # Generate independent samples
            for var_name, var_config in variables.items():
                dist = var_config.get('distribution', 'normal')
                params = var_config.get('params', var_config)
                samples[var_name] = self.generate_samples(dist, params, n)

        # Evaluate formula for all samples
        try:
            # Create namespace for evaluation
            namespace = {**samples, 'np': np}
            results = eval(formula, {"__builtins__": {}}, namespace)
            results = np.array(results)
        except Exception as e:
            raise ValueError(f"Error evaluating formula: {e}")

        # Calculate statistics
        statistics = self._calculate_statistics(results)

        # Calculate percentile-based uncertainty intervals
        intervals = self._calculate_intervals(results)

        # Histogram data for visualization
        histogram = self._calculate_histogram(results)

        return {
            'iterations': n,
            'formula': formula,
            'variables': {
                name: {
                    'distribution': var.get('distribution', 'normal'),
                    'mean_sampled': float(np.mean(samples[name])),
                    'std_sampled': float(np.std(samples[name]))
                }
                for name, var in variables.items()
            },
            'statistics': statistics,
            'intervals': intervals,
            'histogram': histogram,
            'correlation_applied': correlation_matrix is not None
        }

    def _generate_correlated_samples(
        self,
        variables: Dict[str, Dict],
        correlation_matrix: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """Generate correlated samples using Cholesky decomposition."""
        var_names = list(variables.keys())
        n_vars = len(var_names)
        n = self.iterations

        # Verify correlation matrix
        correlation_matrix = np.array(correlation_matrix)
        if correlation_matrix.shape != (n_vars, n_vars):
            raise ValueError(f"Correlation matrix must be {n_vars}x{n_vars}")

        # Generate independent standard normal samples
        z = np.random.standard_normal((n_vars, n))

        # Apply Cholesky decomposition
        try:
            L = np.linalg.cholesky(correlation_matrix)
            correlated_z = L @ z
        except np.linalg.LinAlgError:
            raise ValueError("Correlation matrix is not positive definite")

        # Transform to desired distributions
        samples = {}
        for i, var_name in enumerate(var_names):
            var_config = variables[var_name]
            dist = var_config.get('distribution', 'normal')
            params = var_config.get('params', var_config)

            if dist == 'normal':
                mean = params.get('mean', 0)
                std = params.get('std', 1)
                samples[var_name] = mean + std * correlated_z[i]
            else:
                # For non-normal, use probability integral transform
                u = stats.norm.cdf(correlated_z[i])
                samples[var_name] = self._inverse_transform(dist, params, u)

        return samples

    def _inverse_transform(
        self,
        distribution: str,
        params: Dict,
        u: np.ndarray
    ) -> np.ndarray:
        """Apply inverse transform for non-normal distributions."""
        if distribution == 'uniform':
            low = params.get('low', 0)
            high = params.get('high', 1)
            return stats.uniform.ppf(u, low, high - low)
        elif distribution == 'triangular':
            c = params.get('mode', 0.5)
            return stats.triang.ppf(u, c)
        elif distribution == 'lognormal':
            s = params.get('sigma', 1)
            return stats.lognorm.ppf(u, s)
        else:
            # Default to normal
            mean = params.get('mean', 0)
            std = params.get('std', 1)
            return stats.norm.ppf(u, mean, std)

    def _calculate_statistics(self, results: np.ndarray) -> Dict:
        """Calculate comprehensive statistics from simulation results."""
        return {
            'mean': float(np.mean(results)),
            'median': float(np.median(results)),
            'standard_deviation': float(np.std(results)),
            'variance': float(np.var(results)),
            'min': float(np.min(results)),
            'max': float(np.max(results)),
            'skewness': float(stats.skew(results)),
            'kurtosis': float(stats.kurtosis(results))
        }

    def _calculate_intervals(self, results: np.ndarray) -> Dict:
        """Calculate percentile-based confidence intervals."""
        percentiles = {
            '68.27': (15.865, 84.135),  # 1 sigma equivalent
            '90': (5, 95),
            '95': (2.5, 97.5),
            '95.45': (2.275, 97.725),   # 2 sigma equivalent
            '99': (0.5, 99.5),
            '99.73': (0.135, 99.865)    # 3 sigma equivalent
        }

        intervals = {}
        for name, (low_pct, high_pct) in percentiles.items():
            low = float(np.percentile(results, low_pct))
            high = float(np.percentile(results, high_pct))
            intervals[name] = {
                'coverage_probability': float(name) / 100,
                'lower': low,
                'upper': high,
                'half_width': (high - low) / 2
            }

        return intervals

    def _calculate_histogram(
        self,
        results: np.ndarray,
        bins: int = 100
    ) -> Dict:
        """Calculate histogram data for visualization."""
        counts, bin_edges = np.histogram(results, bins=bins, density=True)

        return {
            'counts': counts.tolist(),
            'bin_edges': bin_edges.tolist(),
            'bin_centers': ((bin_edges[:-1] + bin_edges[1:]) / 2).tolist(),
            'bin_width': float(bin_edges[1] - bin_edges[0])
        }

    @classmethod
    def compare_with_gum(
        cls,
        mc_result: Dict,
        gum_result: Dict
    ) -> Dict:
        """
        Compare Monte Carlo results with GUM results.

        Args:
            mc_result: Monte Carlo simulation results
            gum_result: GUM calculation results

        Returns:
            Comparison analysis
        """
        mc_mean = mc_result['statistics']['mean']
        mc_std = mc_result['statistics']['standard_deviation']

        gum_value = gum_result.get('result_value', mc_mean)
        gum_uc = gum_result.get('combined_uncertainty', 0)

        # Calculate differences
        mean_diff = mc_mean - gum_value if gum_value else None
        std_diff = mc_std - gum_uc

        # Calculate expanded uncertainty comparison (95%)
        mc_95 = mc_result['intervals']['95']
        mc_expanded = mc_95['half_width']
        gum_expanded = gum_result.get('expanded_uncertainty', gum_uc * 2)

        return {
            'monte_carlo': {
                'mean': mc_mean,
                'standard_uncertainty': mc_std,
                'expanded_uncertainty_95': mc_expanded,
                'coverage_interval_95': mc_95
            },
            'gum': {
                'result_value': gum_value,
                'combined_uncertainty': gum_uc,
                'expanded_uncertainty': gum_expanded,
                'coverage_factor': gum_result.get('coverage_factor', 2.0)
            },
            'comparison': {
                'mean_difference': mean_diff,
                'uncertainty_difference': std_diff,
                'uncertainty_ratio': mc_std / gum_uc if gum_uc > 0 else None,
                'expanded_difference': mc_expanded - gum_expanded,
                'agreement': abs(std_diff / gum_uc) < 0.1 if gum_uc > 0 else None
            }
        }

    @classmethod
    def get_supported_distributions(cls) -> List[Dict]:
        """Get list of supported probability distributions."""
        return [
            {'name': name, 'description': desc}
            for name, desc in cls.SUPPORTED_DISTRIBUTIONS.items()
        ]
