"""Anomaly detection engine for LibreWatch."""

from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.config import get_settings
from app.database import get_db_context
from app.models import AnomalyEvent, SensorReading, SeverityLevel


@dataclass
class ThresholdConfig:
    """Threshold configuration for a sensor type."""
    sensor_type: str
    min_value: float
    max_value: float
    warning_margin: float  # How close to threshold triggers warning
    unit: str


@dataclass
class DetectionResult:
    """Result of analyzing a sensor reading."""
    reading: SensorReading
    is_anomaly: bool
    severity: Optional[SeverityLevel]
    message: Optional[str]
    threshold_violated: Optional[str]  # "min" or "max"
    anomaly_event: Optional[AnomalyEvent]  # Created if is_anomaly=True


class AnomalyDetector:
    """
    Statistical anomaly detection for sensor readings.

    Monitors readings against control limits and rolling averages
    to detect when sensors drift outside acceptable ranges.
    """

    def __init__(self, thresholds: Optional[dict[str, ThresholdConfig]] = None):
        """
        Initialize detector with threshold configuration.

        Args:
            thresholds: Dict mapping sensor_type to ThresholdConfig.
                       If None, uses defaults from app settings.
        """
        self._thresholds = thresholds or self._default_thresholds()
        settings = get_settings()
        self._window_size = settings.rolling_window_size
        self._rolling_data: dict[str, deque] = {
            sensor: deque(maxlen=self._window_size)
            for sensor in self._thresholds.keys()
        }

    def _default_thresholds(self) -> dict[str, ThresholdConfig]:
        """Create default thresholds from app settings."""
        settings = get_settings()
        thresholds = {}
        for sensor_type, config in settings.default_thresholds.items():
            min_val = config.get("min", 0.0)
            max_val = config.get("max", 100.0)
            margin = (max_val - min_val) * 0.1
            thresholds[sensor_type] = ThresholdConfig(
                sensor_type=sensor_type,
                min_value=min_val,
                max_value=max_val,
                warning_margin=margin,
                unit=str(config.get("unit", ""))
            )
        return thresholds

    def check_reading(self, reading: SensorReading) -> DetectionResult:
        """
        Analyze a sensor reading for anomalies.

        Args:
            reading: The sensor reading to analyze

        Returns:
            DetectionResult with anomaly status and details
        """
        # Stub: always returns not an anomaly
        return DetectionResult(
            reading=reading,
            is_anomaly=False,
            severity=None,
            message=None,
            threshold_violated=None,
            anomaly_event=None
        )

    def check_readings(self, readings: list[SensorReading]) -> list[DetectionResult]:
        """
        Analyze multiple readings for anomalies.

        Args:
            readings: List of sensor readings to analyze

        Returns:
            List of DetectionResult objects
        """
        # Stub: returns empty results
        return []

    def get_rolling_average(self, sensor_type: str) -> Optional[float]:
        """
        Get current rolling average for a sensor type.

        Args:
            sensor_type: Type of sensor

        Returns:
            Rolling average value, or None if insufficient data
        """
        # Stub: returns None
        return None

    def update_rolling_average(self, reading: SensorReading) -> float:
        """
        Update rolling average with new reading.

        Args:
            reading: New sensor reading

        Returns:
            Updated rolling average
        """
        # Stub: returns 0.0
        return 0.0

    def save_anomaly_event(self, result: DetectionResult) -> Optional[AnomalyEvent]:
        """
        Persist an anomaly event to the database.

        Args:
            result: Detection result containing anomaly details

        Returns:
            Persisted AnomalyEvent, or None if result was not an anomaly
        """
        # Stub: returns None
        return None

    def detect_and_save(self, readings: list[SensorReading]) -> list[DetectionResult]:
        """
        Analyze readings and persist any anomalies found.

        Args:
            readings: List of sensor readings

        Returns:
            List of DetectionResult objects
        """
        # Stub: returns empty list
        return []

    def get_recent_anomalies(
        self,
        sensor_type: Optional[str] = None,
        limit: int = 100
    ) -> list[AnomalyEvent]:
        """
        Retrieve recent anomaly events from database.

        Args:
            sensor_type: Filter by sensor type (optional)
            limit: Maximum number of events to return

        Returns:
            List of AnomalyEvent objects
        """
        # Stub: returns empty list
        return []

    def acknowledge_anomaly(self, anomaly_id: int) -> bool:
        """
        Mark an anomaly event as acknowledged.

        Args:
            anomaly_id: ID of the anomaly event

        Returns:
            True if successful, False if anomaly not found
        """
        # Stub: returns False
        return False

    def get_sensor_health(self, sensor_type: str) -> dict:
        """
        Get health status summary for a sensor.

        Args:
            sensor_type: Type of sensor

        Returns:
            Dict with health metrics
        """
        # Stub: returns basic health status
        return {
            "sensor_type": sensor_type,
            "status": "healthy",
            "rolling_average": None,
            "recent_anomaly_count": 0,
            "last_anomaly_time": None
        }

    def reset(self) -> None:
        """Reset detector state (rolling averages, etc.)."""
        self._rolling_data = {
            sensor: deque(maxlen=self._window_size)
            for sensor in self._thresholds.keys()
        }


def get_default_detector() -> AnomalyDetector:
    """
    Factory function that creates a detector with default settings.

    Returns:
        Configured AnomalyDetector instance
    """
    return AnomalyDetector()
