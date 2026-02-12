"""Unit tests for Task 2: Database & Models."""

import pytest
from datetime import datetime


class TestSettings:
    """Tests for app.config.Settings."""

    def test_settings_instantiation(self):
        """Verify Settings can be instantiated with defaults."""
        from app.config import Settings
        settings = Settings()
        assert settings is not None

    def test_settings_has_database_url(self):
        """Verify Settings has database_url."""
        from app.config import Settings
        settings = Settings()
        assert hasattr(settings, "database_url")
        assert settings.database_url is not None
        assert "sqlite" in settings.database_url

    def test_settings_has_sensor_types(self):
        """Verify Settings has sensor_types list."""
        from app.config import Settings
        settings = Settings()
        assert hasattr(settings, "sensor_types")
        assert isinstance(settings.sensor_types, list)
        assert len(settings.sensor_types) == 4
        assert "temperature" in settings.sensor_types
        assert "humidity" in settings.sensor_types
        assert "pressure" in settings.sensor_types
        assert "vibration" in settings.sensor_types

    def test_settings_has_thresholds(self):
        """Verify Settings has default_thresholds."""
        from app.config import Settings
        settings = Settings()
        assert hasattr(settings, "default_thresholds")
        assert isinstance(settings.default_thresholds, dict)
        assert "temperature" in settings.default_thresholds
        assert "min" in settings.default_thresholds["temperature"]
        assert "max" in settings.default_thresholds["temperature"]

    def test_get_settings_returns_settings(self):
        """Verify get_settings returns Settings instance."""
        from app.config import get_settings
        settings = get_settings()
        assert settings is not None
        from app.config import Settings
        assert isinstance(settings, Settings)

    def test_settings_override(self):
        """Verify Settings can be overridden."""
        from app.config import Settings
        settings = Settings(sampling_interval_seconds=5.0)
        assert settings.sampling_interval_seconds == 5.0


class TestDatabase:
    """Tests for app.database module."""

    def test_engine_exists(self):
        """Verify database engine is created."""
        from app.database import engine
        assert engine is not None

    def test_session_local_exists(self):
        """Verify SessionLocal factory exists."""
        from app.database import SessionLocal
        assert SessionLocal is not None

    def test_get_db_yields_session(self):
        """Verify get_db yields a session."""
        from app.database import get_db
        gen = get_db()
        session = next(gen)
        assert session is not None
        try:
            next(gen)
        except StopIteration:
            pass

    def test_get_db_context_works(self):
        """Verify get_db_context context manager works."""
        from app.database import get_db_context
        with get_db_context() as session:
            assert session is not None


class TestSensorReading:
    """Tests for SensorReading model."""

    def test_sensor_reading_creation(self):
        """Verify SensorReading can be created."""
        from app.models import SensorReading
        reading = SensorReading(
            sensor_type="temperature",
            value=25.5,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        assert reading is not None
        assert reading.sensor_type == "temperature"
        assert reading.value == 25.5
        assert reading.unit == "°C"

    def test_sensor_reading_to_dict(self):
        """Verify to_dict returns correct structure."""
        from app.models import SensorReading
        reading = SensorReading(
            id=1,
            sensor_type="temperature",
            value=25.5,
            unit="°C",
            timestamp=datetime(2024, 1, 15, 10, 30, 0)
        )
        result = reading.to_dict()
        assert isinstance(result, dict)
        assert result["sensor_type"] == "temperature"
        assert result["value"] == 25.5
        assert result["unit"] == "°C"


class TestAnomalyEvent:
    """Tests for AnomalyEvent model."""

    def test_anomaly_event_creation(self):
        """Verify AnomalyEvent can be created."""
        from app.models import AnomalyEvent
        event = AnomalyEvent(
            sensor_type="temperature",
            value=35.0,
            expected_min=18.0,
            expected_max=28.0,
            threshold_violated="max",
            severity="critical",
            message="Temperature exceeded maximum threshold",
            timestamp=datetime.utcnow(),
            acknowledged=False
        )
        assert event is not None
        assert event.sensor_type == "temperature"
        assert event.value == 35.0
        assert event.severity == "critical"
        assert event.acknowledged is False

    def test_anomaly_event_to_dict(self):
        """Verify to_dict returns correct structure."""
        from app.models import AnomalyEvent
        event = AnomalyEvent(
            id=1,
            sensor_type="temperature",
            value=35.0,
            expected_min=18.0,
            expected_max=28.0,
            threshold_violated="max",
            severity="critical",
            message="Test message",
            timestamp=datetime(2024, 1, 15, 10, 30, 0),
            acknowledged=True
        )
        result = event.to_dict()
        assert isinstance(result, dict)
        assert result["sensor_type"] == "temperature"
        assert result["severity"] == "critical"
        assert result["acknowledged"] is True


class TestSystemState:
    """Tests for SystemState model."""

    def test_system_state_creation(self):
        """Verify SystemState can be created."""
        from app.models import SystemState
        state = SystemState(
            state="running",
            message="System started",
            timestamp=datetime.utcnow()
        )
        assert state is not None
        assert state.state == "running"

    def test_system_state_to_dict(self):
        """Verify to_dict returns correct structure."""
        from app.models import SystemState
        state = SystemState(
            id=1,
            state="running",
            message="System started",
            timestamp=datetime(2024, 1, 15, 10, 30, 0)
        )
        result = state.to_dict()
        assert isinstance(result, dict)
        assert result["state"] == "running"


class TestEnums:
    """Tests for model enums."""

    def test_sensor_type_enum(self):
        """Verify SensorType enum has expected values."""
        from app.models import SensorType
        assert SensorType.TEMPERATURE.value == "temperature"
        assert SensorType.HUMIDITY.value == "humidity"
        assert SensorType.PRESSURE.value == "pressure"
        assert SensorType.VIBRATION.value == "vibration"

    def test_severity_level_enum(self):
        """Verify SeverityLevel enum has expected values."""
        from app.models import SeverityLevel
        assert SeverityLevel.WARNING.value == "warning"
        assert SeverityLevel.CRITICAL.value == "critical"
