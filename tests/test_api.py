"""
Tests for API Endpoints
"""
import pytest
import json


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test health check returns healthy status."""
        response = client.get('/health')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'


class TestRootEndpoint:
    """Test root endpoint."""

    def test_root_returns_api_info(self, client):
        """Test root endpoint returns API information."""
        response = client.get('/')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'name' in data
        assert 'version' in data
        assert 'endpoints' in data


class TestUncertaintyAPI:
    """Test uncertainty calculation endpoints."""

    def test_calculate_uncertainty(self, client):
        """Test uncertainty calculation endpoint."""
        payload = {
            "name": "Test calculation",
            "result_value": 100.0,
            "unit": "mm",
            "components": [
                {
                    "name": "repeatability",
                    "standard_uncertainty": 0.1,
                    "evaluation_type": "A",
                    "degrees_of_freedom": 9
                },
                {
                    "name": "resolution",
                    "half_width": 0.05,
                    "distribution": "rectangular",
                    "evaluation_type": "B"
                }
            ],
            "coverage_probability": 0.95
        }

        response = client.post(
            '/api/v1/uncertainty/calculate',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'combined_uncertainty' in data['data']
        assert 'expanded_uncertainty' in data['data']

    def test_calculate_uncertainty_missing_components(self, client):
        """Test that missing components returns error."""
        payload = {"name": "Test"}

        response = client.post(
            '/api/v1/uncertainty/calculate',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False

    def test_coverage_factors_endpoint(self, client):
        """Test coverage factors table endpoint."""
        response = client.get('/api/v1/uncertainty/coverage-factors')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert isinstance(data['data'], list)


class TestTypeAAPI:
    """Test Type A evaluation endpoints."""

    def test_type_a_evaluate(self, client):
        """Test Type A evaluation endpoint."""
        payload = {
            "values": [10.1, 10.2, 9.9, 10.0, 10.1, 10.0, 9.8, 10.2],
            "confidence_level": 0.95
        }

        response = client.post(
            '/api/v1/type-a/evaluate',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'mean' in data['data']
        assert 'standard_uncertainty' in data['data']

    def test_outlier_detection_grubbs(self, client):
        """Test Grubbs outlier detection."""
        payload = {
            "values": [10.0, 10.1, 9.9, 10.0, 10.1, 9.9, 20.0],
            "method": "grubbs"
        }

        response = client.post(
            '/api/v1/type-a/outliers',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'outliers' in data['data']


class TestTypeBAPI:
    """Test Type B evaluation endpoints."""

    def test_type_b_evaluate(self, client):
        """Test Type B evaluation endpoint."""
        payload = {
            "half_width": 0.5,
            "distribution": "rectangular"
        }

        response = client.post(
            '/api/v1/type-b/evaluate',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'standard_uncertainty' in data['data']

    def test_distributions_list(self, client):
        """Test distributions list endpoint."""
        response = client.get('/api/v1/type-b/distributions')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert isinstance(data['data'], list)


class TestMonteCarloAPI:
    """Test Monte Carlo simulation endpoints."""

    def test_monte_carlo_simulate(self, client):
        """Test Monte Carlo simulation endpoint."""
        payload = {
            "formula": "x + y",
            "variables": {
                "x": {"distribution": "normal", "mean": 10.0, "std": 0.1},
                "y": {"distribution": "normal", "mean": 5.0, "std": 0.05}
            },
            "iterations": 1000
        }

        response = client.post(
            '/api/v1/monte-carlo/simulate',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'statistics' in data['data']
        assert 'intervals' in data['data']

    def test_monte_carlo_distributions(self, client):
        """Test MC distributions endpoint."""
        response = client.get('/api/v1/monte-carlo/distributions')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True


class TestCalibrationAPI:
    """Test calibration management endpoints."""

    def test_create_instrument(self, client):
        """Test instrument creation."""
        payload = {
            "name": "Digital Multimeter",
            "type": "electrical",
            "manufacturer": "Fluke",
            "model": "87V",
            "serial_number": "TEST-001"
        }

        response = client.post(
            '/api/v1/calibration/instruments',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['name'] == "Digital Multimeter"

    def test_list_instruments(self, client):
        """Test instruments listing."""
        response = client.get('/api/v1/calibration/instruments')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'instruments' in data['data']


class TestMeasurementsAPI:
    """Test measurements endpoints."""

    def test_create_measurement(self, client):
        """Test measurement creation."""
        payload = {
            "name": "Temperature readings",
            "values": [25.1, 25.2, 25.0, 25.1],
            "unit": "°C"
        }

        response = client.post(
            '/api/v1/measurements',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] == True

    def test_list_measurements(self, client):
        """Test measurements listing."""
        response = client.get('/api/v1/measurements')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'measurements' in data['data']
