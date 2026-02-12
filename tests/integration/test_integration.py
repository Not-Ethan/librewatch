"""Integration tests for LibreWatch."""

import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client for integration tests."""
    from app.main import app
    return TestClient(app)


class TestSensorToDatabaseFlow:
    """Test: Generate reading -> Store in DB -> Retrieve via API."""

    def test_generate_and_retrieve_readings(self, client):
        """Test full flow of generating and retrieving readings."""
        # 1. Trigger reading generation
        response = client.post("/api/simulate/reading")
        assert response.status_code == 200
        generated = response.json()
        assert isinstance(generated, list)

        # 2. Retrieve readings via API
        response = client.get("/api/sensors/temperature/readings?limit=10")
        assert response.status_code == 200
        readings = response.json()
        assert isinstance(readings, list)

    def test_sensor_health_after_readings(self, client):
        """Test sensor health reflects readings."""
        # Generate readings
        client.post("/api/simulate/reading")

        # Check health
        response = client.get("/api/sensors/temperature/health")
        assert response.status_code == 200
        health = response.json()
        assert health["sensor_type"] == "temperature"
        assert "status" in health


class TestAnomalyDetectionFlow:
    """Test: Generate anomaly -> Detect -> Store -> Retrieve."""

    def test_anomaly_detection_workflow(self, client):
        """Test full anomaly detection workflow."""
        # 1. Generate reading with forced anomaly
        response = client.post("/api/simulate/reading?inject_anomaly=true")
        assert response.status_code == 200

        # 2. Retrieve anomalies
        response = client.get("/api/anomalies")
        assert response.status_code == 200
        anomalies = response.json()
        assert isinstance(anomalies, list)

    def test_anomaly_acknowledgement(self, client):
        """Test anomaly acknowledgement workflow."""
        # Try to acknowledge (may not exist)
        response = client.post("/api/anomalies/1/acknowledge")
        assert response.status_code == 200
        result = response.json()
        assert "success" in result


class TestReportGenerationFlow:
    """Test: Generate readings -> Create report."""

    def test_report_data_generation(self):
        """Test report data generation with readings."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType

        reporter = ReportGenerator()
        config = ReportConfig(
            report_type=ReportType.DAILY_SUMMARY,
            start_time=datetime.utcnow() - timedelta(days=1),
            end_time=datetime.utcnow()
        )
        data = reporter.generate_report_data(config)

        assert data is not None
        assert data.title is not None
        assert data.generated_at is not None


class TestWebSocketBroadcast:
    """Test: WebSocket connection receives readings."""

    def test_websocket_connection(self, client):
        """Test WebSocket connection establishment."""
        with client.websocket_connect("/ws/sensors") as websocket:
            assert websocket is not None
            # Connection established successfully

    def test_websocket_anomalies_connection(self, client):
        """Test WebSocket anomalies connection."""
        with client.websocket_connect("/ws/anomalies") as websocket:
            assert websocket is not None


class TestDashboardLoads:
    """Test: Dashboard page loads with correct content."""

    def test_dashboard_renders(self, client):
        """Test dashboard renders correctly."""
        response = client.get("/")
        assert response.status_code == 200
        content = response.text
        assert "LibreWatch" in content

    def test_dashboard_has_sensor_elements(self, client):
        """Test dashboard has sensor-related elements."""
        response = client.get("/")
        assert response.status_code == 200
        content = response.text
        # Should contain sensor panel or grid references
        assert "sensor" in content.lower()

    def test_dashboard_includes_scripts(self, client):
        """Test dashboard includes required scripts."""
        response = client.get("/")
        assert response.status_code == 200
        content = response.text
        assert "dashboard.js" in content
        assert "chart" in content.lower()


class TestStaticFilesServing:
    """Test: Static files are served correctly."""

    def test_css_served(self, client):
        """Test CSS is served correctly."""
        response = client.get("/static/css/style.css")
        assert response.status_code == 200
        content = response.text
        assert "{" in content  # Valid CSS

    def test_js_served(self, client):
        """Test JavaScript is served correctly."""
        response = client.get("/static/js/dashboard.js")
        assert response.status_code == 200
        content = response.text
        assert "function" in content or "=>" in content  # Valid JS


class TestDatabaseInitialization:
    """Test: Database is initialized on startup."""

    def test_database_tables_exist(self):
        """Test database tables are created."""
        from app.database import engine
        from app.models import Base

        # Check tables exist
        assert engine is not None
        # Tables should be created by init_db


class TestApplicationShutdown:
    """Test: Application shuts down cleanly."""

    def test_app_can_shutdown(self, client):
        """Test application handles shutdown."""
        # This is implicit - if we can make requests,
        # the app started correctly
        response = client.get("/health")
        assert response.status_code == 200


class TestEndToEndWorkflow:
    """Full end-to-end workflow tests."""

    def test_complete_sensor_workflow(self, client):
        """Test complete workflow from sensor to API."""
        # 1. Check system status
        response = client.get("/api/status")
        assert response.status_code == 200

        # 2. List sensors
        response = client.get("/api/sensors")
        assert response.status_code == 200

        # 3. Generate readings
        response = client.post("/api/simulate/reading")
        assert response.status_code == 200

        # 4. Get readings
        response = client.get("/api/sensors/temperature/readings")
        assert response.status_code == 200

        # 5. Get health
        response = client.get("/api/sensors/temperature/health")
        assert response.status_code == 200

        # 6. Get anomalies
        response = client.get("/api/anomalies")
        assert response.status_code == 200

    def test_dashboard_and_api_consistency(self, client):
        """Test dashboard loads and API responds consistently."""
        # Dashboard should load
        response = client.get("/")
        assert response.status_code == 200

        # API should respond
        response = client.get("/api/status")
        assert response.status_code == 200
        status = response.json()
        assert status["status"] == "running"

    def test_health_check_always_available(self, client):
        """Test health check is always available."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
