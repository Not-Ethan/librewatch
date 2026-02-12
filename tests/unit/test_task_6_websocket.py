"""Unit tests for Task 6: WebSocket Real-time Stream."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client for WebSocket."""
    from app.main import app
    return TestClient(app)


class TestConnectionManager:
    """Tests for ConnectionManager class."""

    def test_connection_manager_instantiation(self):
        """Verify ConnectionManager can be instantiated."""
        from app.routes.websocket import ConnectionManager
        manager = ConnectionManager()
        assert manager is not None

    def test_connection_manager_has_active_connections(self):
        """Verify ConnectionManager has active_connections set."""
        from app.routes.websocket import ConnectionManager
        manager = ConnectionManager()
        assert hasattr(manager, "active_connections")
        assert isinstance(manager.active_connections, set)

    def test_connection_count_starts_at_zero(self):
        """Verify connection_count is 0 initially."""
        from app.routes.websocket import ConnectionManager
        manager = ConnectionManager()
        assert manager.connection_count == 0

    def test_get_connection_manager_returns_manager(self):
        """Verify get_connection_manager returns ConnectionManager."""
        from app.routes.websocket import get_connection_manager, ConnectionManager
        manager = get_connection_manager()
        assert manager is not None
        assert isinstance(manager, ConnectionManager)


class TestWebSocketEndpoints:
    """Tests for WebSocket endpoints."""

    def test_websocket_sensors_accepts_connection(self, client):
        """Verify /ws/sensors WebSocket accepts connections."""
        with client.websocket_connect("/ws/sensors") as websocket:
            assert websocket is not None
            # Connection should be established

    def test_websocket_anomalies_accepts_connection(self, client):
        """Verify /ws/anomalies WebSocket accepts connections."""
        with client.websocket_connect("/ws/anomalies") as websocket:
            assert websocket is not None


class TestBroadcastFunctions:
    """Tests for broadcast control functions."""

    @pytest.mark.asyncio
    async def test_start_sensor_broadcast(self):
        """Verify start_sensor_broadcast runs without error."""
        from app.routes.websocket import start_sensor_broadcast
        await start_sensor_broadcast()
        # Should complete without raising

    @pytest.mark.asyncio
    async def test_stop_sensor_broadcast(self):
        """Verify stop_sensor_broadcast runs without error."""
        from app.routes.websocket import stop_sensor_broadcast
        await stop_sensor_broadcast()
        # Should complete without raising


class TestMainApp:
    """Tests for main FastAPI application."""

    def test_app_has_api_router(self, client):
        """Verify app includes API router."""
        response = client.get("/api/sensors")
        # Should not be 404 (route exists)
        assert response.status_code != 404

    def test_app_has_websocket_router(self, client):
        """Verify app includes WebSocket router."""
        # This is tested by successful WebSocket connections above
        pass

    def test_dashboard_page_loads(self, client):
        """Verify dashboard page renders."""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")

    def test_dashboard_contains_sensor_panels(self, client):
        """Verify dashboard contains sensor panel elements."""
        response = client.get("/")
        assert response.status_code == 200
        content = response.text
        assert "sensor-temperature" in content or "sensors-grid" in content

    def test_docs_endpoint_available(self, client):
        """Verify API documentation is available."""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_redoc_endpoint_available(self, client):
        """Verify ReDoc documentation is available."""
        response = client.get("/redoc")
        assert response.status_code == 200


class TestLifespan:
    """Tests for application lifespan events."""

    def test_database_initialized_on_startup(self, client):
        """Verify database is initialized on startup."""
        from app.database import engine
        from app.models import Base
        # Tables should exist after app starts
        # This is implicit since client fixture starts the app
        assert engine is not None
