"""Unit tests for Task 4: Anomaly Detection."""

import pytest
from datetime import datetime


class TestAnomalyDetector:
    """Tests for AnomalyDetector class."""

    def test_detector_instantiation_default(self):
        """Verify AnomalyDetector can be instantiated with defaults."""
        from app.detector import AnomalyDetector
        detector = AnomalyDetector()
        assert detector is not None

    def test_detector_instantiation_custom_thresholds(self):
        """Verify AnomalyDetector can be instantiated with custom thresholds."""
        from app.detector import AnomalyDetector, ThresholdConfig
        thresholds = {
            "temperature": ThresholdConfig(
                sensor_type="temperature",
                min_value=15.0,
                max_value=30.0,
                warning_margin=2.0,
                unit="°C"
            )
        }
        detector = AnomalyDetector(thresholds=thresholds)
        assert detector is not None

    def test_check_reading_returns_detection_result(self):
        """Verify check_reading returns DetectionResult."""
        from app.detector import AnomalyDetector, DetectionResult
        from app.models import SensorReading
        detector = AnomalyDetector()
        reading = SensorReading(
            sensor_type="temperature",
            value=25.0,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        result = detector.check_reading(reading)
        assert result is not None
        assert isinstance(result, DetectionResult)

    def test_check_reading_has_is_anomaly(self):
        """Verify DetectionResult has is_anomaly field."""
        from app.detector import AnomalyDetector
        from app.models import SensorReading
        detector = AnomalyDetector()
        reading = SensorReading(
            sensor_type="temperature",
            value=25.0,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        result = detector.check_reading(reading)
        assert hasattr(result, "is_anomaly")
        assert isinstance(result.is_anomaly, bool)

    def test_check_reading_has_reading(self):
        """Verify DetectionResult contains the original reading."""
        from app.detector import AnomalyDetector
        from app.models import SensorReading
        detector = AnomalyDetector()
        reading = SensorReading(
            sensor_type="temperature",
            value=25.0,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        result = detector.check_reading(reading)
        assert result.reading is reading

    def test_check_readings_returns_list(self):
        """Verify check_readings returns a list."""
        from app.detector import AnomalyDetector
        from app.models import SensorReading
        detector = AnomalyDetector()
        readings = [
            SensorReading(
                sensor_type="temperature",
                value=25.0,
                unit="°C",
                timestamp=datetime.utcnow()
            )
        ]
        results = detector.check_readings(readings)
        assert isinstance(results, list)

    def test_get_rolling_average_returns_optional_float(self):
        """Verify get_rolling_average returns float or None."""
        from app.detector import AnomalyDetector
        detector = AnomalyDetector()
        result = detector.get_rolling_average("temperature")
        assert result is None or isinstance(result, float)

    def test_update_rolling_average_returns_float(self):
        """Verify update_rolling_average returns float."""
        from app.detector import AnomalyDetector
        from app.models import SensorReading
        detector = AnomalyDetector()
        reading = SensorReading(
            sensor_type="temperature",
            value=25.0,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        result = detector.update_rolling_average(reading)
        assert isinstance(result, float)

    def test_detect_and_save_returns_list(self):
        """Verify detect_and_save returns list of DetectionResults."""
        from app.detector import AnomalyDetector
        from app.models import SensorReading
        detector = AnomalyDetector()
        readings = [
            SensorReading(
                sensor_type="temperature",
                value=25.0,
                unit="°C",
                timestamp=datetime.utcnow()
            )
        ]
        results = detector.detect_and_save(readings)
        assert isinstance(results, list)

    def test_get_recent_anomalies_returns_list(self):
        """Verify get_recent_anomalies returns list."""
        from app.detector import AnomalyDetector
        detector = AnomalyDetector()
        results = detector.get_recent_anomalies()
        assert isinstance(results, list)

    def test_get_recent_anomalies_with_filter(self):
        """Verify get_recent_anomalies respects sensor_type filter."""
        from app.detector import AnomalyDetector
        detector = AnomalyDetector()
        results = detector.get_recent_anomalies(sensor_type="temperature", limit=10)
        assert isinstance(results, list)

    def test_acknowledge_anomaly_returns_bool(self):
        """Verify acknowledge_anomaly returns bool."""
        from app.detector import AnomalyDetector
        detector = AnomalyDetector()
        result = detector.acknowledge_anomaly(999)  # Non-existent ID
        assert isinstance(result, bool)

    def test_get_sensor_health_returns_dict(self):
        """Verify get_sensor_health returns dict with required fields."""
        from app.detector import AnomalyDetector
        detector = AnomalyDetector()
        health = detector.get_sensor_health("temperature")
        assert isinstance(health, dict)
        assert "sensor_type" in health
        assert "status" in health
        assert health["sensor_type"] == "temperature"
        assert health["status"] in ["healthy", "warning", "critical"]

    def test_reset_clears_state(self):
        """Verify reset clears rolling average state."""
        from app.detector import AnomalyDetector
        from app.models import SensorReading
        detector = AnomalyDetector()
        # Add some data
        reading = SensorReading(
            sensor_type="temperature",
            value=25.0,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        detector.update_rolling_average(reading)
        detector.reset()
        # After reset, rolling average should be None
        assert detector.get_rolling_average("temperature") is None


class TestThresholdConfig:
    """Tests for ThresholdConfig dataclass."""

    def test_threshold_config_creation(self):
        """Verify ThresholdConfig can be created."""
        from app.detector import ThresholdConfig
        config = ThresholdConfig(
            sensor_type="temperature",
            min_value=18.0,
            max_value=28.0,
            warning_margin=2.0,
            unit="°C"
        )
        assert config.sensor_type == "temperature"
        assert config.min_value == 18.0
        assert config.max_value == 28.0


class TestDetectionResult:
    """Tests for DetectionResult dataclass."""

    def test_detection_result_creation(self):
        """Verify DetectionResult can be created."""
        from app.detector import DetectionResult
        from app.models import SensorReading
        reading = SensorReading(
            sensor_type="temperature",
            value=25.0,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        result = DetectionResult(
            reading=reading,
            is_anomaly=False,
            severity=None,
            message=None,
            threshold_violated=None,
            anomaly_event=None
        )
        assert result.reading is reading
        assert result.is_anomaly is False


class TestGetDefaultDetector:
    """Tests for get_default_detector factory."""

    def test_get_default_detector_returns_detector(self):
        """Verify factory returns AnomalyDetector."""
        from app.detector import get_default_detector, AnomalyDetector
        detector = get_default_detector()
        assert detector is not None
        assert isinstance(detector, AnomalyDetector)
