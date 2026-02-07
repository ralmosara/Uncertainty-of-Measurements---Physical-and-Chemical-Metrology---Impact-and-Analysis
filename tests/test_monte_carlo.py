"""
Tests for Monte Carlo Simulation Service
"""
import pytest
import numpy as np
from app.services.monte_carlo import MonteCarloSimulator


class TestMonteCarloSimulator:
    """Test cases for Monte Carlo uncertainty simulation."""

    def test_basic_simulation(self):
        """Test basic Monte Carlo simulation."""
        simulator = MonteCarloSimulator(iterations=10000, seed=42)

        result = simulator.simulate(
            formula="x + y",
            variables={
                'x': {'distribution': 'normal', 'mean': 10.0, 'std': 0.1},
                'y': {'distribution': 'normal', 'mean': 5.0, 'std': 0.05}
            }
        )

        assert 'statistics' in result
        assert 'intervals' in result
        assert result['iterations'] == 10000

        # Mean should be close to 15
        assert result['statistics']['mean'] == pytest.approx(15.0, rel=0.01)

        # Std should be sqrt(0.1^2 + 0.05^2) ≈ 0.112
        expected_std = np.sqrt(0.1**2 + 0.05**2)
        assert result['statistics']['standard_deviation'] == pytest.approx(expected_std, rel=0.1)

    def test_uniform_distribution(self):
        """Test simulation with uniform distribution."""
        simulator = MonteCarloSimulator(iterations=10000, seed=42)

        result = simulator.simulate(
            formula="x",
            variables={
                'x': {'distribution': 'uniform', 'low': 0, 'high': 10}
            }
        )

        # Mean should be 5
        assert result['statistics']['mean'] == pytest.approx(5.0, rel=0.05)

    def test_triangular_distribution(self):
        """Test simulation with triangular distribution."""
        simulator = MonteCarloSimulator(iterations=10000, seed=42)

        result = simulator.simulate(
            formula="x",
            variables={
                'x': {'distribution': 'triangular', 'left': 0, 'mode': 5, 'right': 10}
            }
        )

        # Mean of triangular should be (left + mode + right) / 3 = 5
        assert result['statistics']['mean'] == pytest.approx(5.0, rel=0.05)

    def test_nonlinear_formula(self):
        """Test simulation with nonlinear formula."""
        simulator = MonteCarloSimulator(iterations=10000, seed=42)

        result = simulator.simulate(
            formula="x ** 2 + np.sin(y)",
            variables={
                'x': {'distribution': 'normal', 'mean': 2.0, 'std': 0.1},
                'y': {'distribution': 'normal', 'mean': 0, 'std': 0.1}
            }
        )

        # E[x^2] ≈ μ^2 + σ^2 = 4 + 0.01 = 4.01
        # E[sin(y)] ≈ 0 for small y
        assert result['statistics']['mean'] == pytest.approx(4.01, rel=0.05)

    def test_coverage_intervals(self):
        """Test that coverage intervals are calculated correctly."""
        simulator = MonteCarloSimulator(iterations=100000, seed=42)

        result = simulator.simulate(
            formula="x",
            variables={
                'x': {'distribution': 'normal', 'mean': 0, 'std': 1}
            }
        )

        intervals = result['intervals']

        # 95% interval for standard normal should be approximately ±1.96
        assert intervals['95']['lower'] == pytest.approx(-1.96, rel=0.1)
        assert intervals['95']['upper'] == pytest.approx(1.96, rel=0.1)

    def test_histogram_generation(self):
        """Test histogram data generation."""
        simulator = MonteCarloSimulator(iterations=10000, seed=42)

        result = simulator.simulate(
            formula="x",
            variables={
                'x': {'distribution': 'normal', 'mean': 0, 'std': 1}
            }
        )

        histogram = result['histogram']

        assert 'bin_edges' in histogram
        assert 'bin_centers' in histogram
        assert 'counts' in histogram
        assert len(histogram['bin_edges']) == len(histogram['counts']) + 1

    def test_reproducibility_with_seed(self):
        """Test that results are reproducible with same seed."""
        result1 = MonteCarloSimulator(iterations=1000, seed=42).simulate(
            formula="x + y",
            variables={
                'x': {'distribution': 'normal', 'mean': 10, 'std': 1},
                'y': {'distribution': 'normal', 'mean': 5, 'std': 0.5}
            }
        )

        result2 = MonteCarloSimulator(iterations=1000, seed=42).simulate(
            formula="x + y",
            variables={
                'x': {'distribution': 'normal', 'mean': 10, 'std': 1},
                'y': {'distribution': 'normal', 'mean': 5, 'std': 0.5}
            }
        )

        assert result1['statistics']['mean'] == result2['statistics']['mean']

    def test_compare_with_gum(self):
        """Test GUM comparison functionality."""
        simulator = MonteCarloSimulator(iterations=50000, seed=42)

        mc_result = simulator.simulate(
            formula="x + y",
            variables={
                'x': {'distribution': 'normal', 'mean': 10, 'std': 0.1},
                'y': {'distribution': 'normal', 'mean': 5, 'std': 0.05}
            }
        )

        gum_result = {
            'result_value': 15.0,
            'combined_uncertainty': np.sqrt(0.1**2 + 0.05**2),
            'expanded_uncertainty': 2 * np.sqrt(0.1**2 + 0.05**2),
            'coverage_factor': 2.0
        }

        comparison = MonteCarloSimulator.compare_with_gum(mc_result, gum_result)

        assert 'monte_carlo' in comparison
        assert 'gum' in comparison
        assert 'comparison' in comparison

        # For linear model with normal inputs, MC and GUM should agree
        assert comparison['comparison']['uncertainty_ratio'] == pytest.approx(1.0, rel=0.1)

    def test_supported_distributions(self):
        """Test getting supported distributions."""
        distributions = MonteCarloSimulator.get_supported_distributions()

        assert len(distributions) > 0
        dist_names = [d['name'] for d in distributions]
        assert 'normal' in dist_names
        assert 'uniform' in dist_names

    def test_invalid_formula_raises_error(self):
        """Test that invalid formula raises error."""
        simulator = MonteCarloSimulator(iterations=100)

        with pytest.raises(ValueError):
            simulator.simulate(
                formula="invalid_syntax +++",
                variables={'x': {'mean': 0, 'std': 1}}
            )

    def test_correlated_inputs(self):
        """Test simulation with correlated inputs."""
        simulator = MonteCarloSimulator(iterations=10000, seed=42)

        # Positive correlation should increase variance
        correlation_matrix = [[1.0, 0.8], [0.8, 1.0]]

        result = simulator.simulate(
            formula="x + y",
            variables={
                'x': {'distribution': 'normal', 'mean': 0, 'std': 1},
                'y': {'distribution': 'normal', 'mean': 0, 'std': 1}
            },
            correlation_matrix=correlation_matrix
        )

        # With correlation, std should be larger than sqrt(2)
        # For r=0.8: var = 1 + 1 + 2*1*1*0.8 = 3.6, std = 1.9
        assert result['statistics']['standard_deviation'] > np.sqrt(2)
        assert result['correlation_applied'] == True

    def test_generate_samples_normal(self):
        """Test normal sample generation."""
        simulator = MonteCarloSimulator(iterations=10000, seed=42)

        samples = simulator.generate_samples(
            'normal',
            {'mean': 100, 'std': 10}
        )

        assert len(samples) == 10000
        assert np.mean(samples) == pytest.approx(100, rel=0.05)
        assert np.std(samples) == pytest.approx(10, rel=0.1)
