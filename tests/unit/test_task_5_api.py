"""Unit tests for Task 5: REST API Endpoints."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client for API."""
    from app.main import app
    return TestClient(app)


class TestSensorEndpoints:
    """Tests for sensor-related endpoints."""

    def test_list_sensors_returns_list(self, client):
        """Verify GET /api/sensors returns a list."""
        response = client.get("/api/sensors")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_sensor_readings_returns_list(self, client):
        """Verify GET /api/sensors/{type}/readings returns a list."""
        response = client.get("/api/sensors/temperature/readings")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_sensor_readings_respects_limit(self, client):
        """Verify limit parameter is accepted."""
        response = client.get("/api/sensors/temperature/readings?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_sensor_readings_respects_offset(self, client):
        """Verify offset parameter is accepted."""
        response = client.get("/api/sensors/temperature/readings?offset=0")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_latest_reading_returns_404_when_empty(self, client):
        """Verify GET /api/sensors/{type}/latest returns 404 when no readings."""
        # Use a sensor type that will never have readings from other tests
        response = client.get("/api/sensors/nonexistent_sensor_type/latest")
        assert response.status_code == 404

    def test_get_sensor_health_returns_health_object(self, client):
        """Verify GET /api/sensors/{type}/health returns health status."""
        response = client.get("/api/sensors/temperature/health")
        assert response.status_code == 200
        data = response.json()
        assert "sensor_type" in data
        assert "status" in data
        assert data["sensor_type"] == "temperature"


class TestAnomalyEndpoints:
    """Tests for anomaly-related endpoints."""

    def test_get_anomalies_returns_list(self, client):
        """Verify GET /api/anomalies returns a list."""
        response = client.get("/api/anomalies")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_anomalies_with_filters(self, client):
        """Verify GET /api/anomalies accepts filter parameters."""
        response = client.get("/api/anomalies?sensor_type=temperature&severity=critical")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_anomaly_returns_404_for_nonexistent(self, client):
        """Verify GET /api/anomalies/{id} returns 404 for non-existent ID."""
        response = client.get("/api/anomalies/99999")
        assert response.status_code == 404

    def test_acknowledge_anomaly_returns_response(self, client):
        """Verify POST /api/anomalies/{id}/acknowledge returns response."""
        response = client.post("/api/anomalies/99999/acknowledge")
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "message" in data


class TestSystemEndpoints:
    """Tests for system-related endpoints."""

    def test_get_system_status_returns_status(self, client):
        """Verify GET /api/status returns system status."""
        response = client.get("/api/status")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "sensor_count" in data
        assert "total_readings" in data

    def test_trigger_reading_returns_list(self, client):
        """Verify POST /api/simulate/reading returns list."""
        response = client.post("/api/simulate/reading")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_trigger_reading_with_anomaly_flag(self, client):
        """Verify POST /api/simulate/reading accepts inject_anomaly."""
        response = client.post("/api/simulate/reading?inject_anomaly=true")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check_returns_healthy(self, client):
        """Verify GET /health returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data


class TestResponseModels:
    """Tests for response model schemas."""

    def test_sensor_health_response_schema(self, client):
        """Verify SensorHealthResponse has correct schema."""
        response = client.get("/api/sensors/temperature/health")
        assert response.status_code == 200
        data = response.json()
        # Required fields
        assert "sensor_type" in data
        assert "status" in data
        assert "recent_anomaly_count" in data
        # Status should be valid
        assert data["status"] in ["healthy", "warning", "critical"]

    def test_system_status_response_schema(self, client):
        """Verify SystemStatusResponse has correct schema."""
        response = client.get("/api/status")
        assert response.status_code == 200
        data = response.json()
        # Required fields
        assert "status" in data
        assert "uptime_seconds" in data
        assert "sensor_count" in data
        assert "total_readings" in data
        assert "total_anomalies" in data
        assert "unacknowledged_anomalies" in data
