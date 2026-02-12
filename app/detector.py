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
        sensor_type = reading.sensor_type
        value = reading.value

        # Get threshold config for this sensor type
        config = self._thresholds.get(sensor_type)
        if config is None:
            # No threshold configured, treat as not an anomaly
            return DetectionResult(
                reading=reading,
                is_anomaly=False,
                severity=None,
                message=None,
                threshold_violated=None,
                anomaly_event=None
            )

        is_anomaly = False
        severity = None
        message = None
        threshold_violated = None
        anomaly_event = None

        # Check if value is below minimum threshold
        if value < config.min_value:
            is_anomaly = True
            threshold_violated = "min"
            deviation = config.min_value - value
            # Critical if deviation is greater than warning_margin
            if deviation > config.warning_margin:
                severity = SeverityLevel.CRITICAL
                message = f"{sensor_type} reading {value}{config.unit} is critically below minimum threshold {config.min_value}{config.unit}"
            else:
                severity = SeverityLevel.WARNING
                message = f"{sensor_type} reading {value}{config.unit} is below minimum threshold {config.min_value}{config.unit}"

        # Check if value is above maximum threshold
        elif value > config.max_value:
            is_anomaly = True
            threshold_violated = "max"
            deviation = value - config.max_value
            # Critical if deviation is greater than warning_margin
            if deviation > config.warning_margin:
                severity = SeverityLevel.CRITICAL
                message = f"{sensor_type} reading {value}{config.unit} is critically above maximum threshold {config.max_value}{config.unit}"
            else:
                severity = SeverityLevel.WARNING
                message = f"{sensor_type} reading {value}{config.unit} is above maximum threshold {config.max_value}{config.unit}"

        # Create anomaly event if anomaly detected
        if is_anomaly:
            anomaly_event = AnomalyEvent(
                sensor_type=sensor_type,
                value=value,
                expected_min=config.min_value,
                expected_max=config.max_value,
                threshold_violated=threshold_violated,
                severity=severity.value,
                message=message,
                timestamp=reading.timestamp or datetime.utcnow(),
                acknowledged=False
            )

        return DetectionResult(
            reading=reading,
            is_anomaly=is_anomaly,
            severity=severity,
            message=message,
            threshold_violated=threshold_violated,
            anomaly_event=anomaly_event
        )

    def check_readings(self, readings: list[SensorReading]) -> list[DetectionResult]:
        """
        Analyze multiple readings for anomalies.

        Args:
            readings: List of sensor readings to analyze

        Returns:
            List of DetectionResult objects
        """
        return [self.check_reading(reading) for reading in readings]

    def get_rolling_average(self, sensor_type: str) -> Optional[float]:
        """
        Get current rolling average for a sensor type.

        Args:
            sensor_type: Type of sensor

        Returns:
            Rolling average value, or None if insufficient data
        """
        if sensor_type not in self._rolling_data:
            return None
        data = self._rolling_data[sensor_type]
        if len(data) == 0:
            return None
        return sum(data) / len(data)

    def update_rolling_average(self, reading: SensorReading) -> float:
        """
        Update rolling average with new reading.

        Args:
            reading: New sensor reading

        Returns:
            Updated rolling average
        """
        sensor_type = reading.sensor_type
        if sensor_type not in self._rolling_data:
            self._rolling_data[sensor_type] = deque(maxlen=self._window_size)
        self._rolling_data[sensor_type].append(reading.value)
        data = self._rolling_data[sensor_type]
        return sum(data) / len(data)

    def save_anomaly_event(self, result: DetectionResult) -> Optional[AnomalyEvent]:
        """
        Persist an anomaly event to the database.

        Args:
            result: Detection result containing anomaly details

        Returns:
            Persisted AnomalyEvent, or None if result was not an anomaly
        """
        if not result.is_anomaly or result.anomaly_event is None:
            return None

        with get_db_context() as db:
            db.add(result.anomaly_event)
            db.commit()
            db.refresh(result.anomaly_event)

        return result.anomaly_event

    def detect_and_save(self, readings: list[SensorReading]) -> list[DetectionResult]:
        """
        Analyze readings and persist any anomalies found.

        Args:
            readings: List of sensor readings

        Returns:
            List of DetectionResult objects
        """
        results = self.check_readings(readings)
        for result in results:
            if result.is_anomaly:
                self.save_anomaly_event(result)
        return results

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
        with get_db_context() as db:
            query = db.query(AnomalyEvent)
            if sensor_type is not None:
                query = query.filter(AnomalyEvent.sensor_type == sensor_type)
            query = query.order_by(AnomalyEvent.timestamp.desc())
            query = query.limit(limit)
            return query.all()

    def acknowledge_anomaly(self, anomaly_id: int) -> bool:
        """
        Mark an anomaly event as acknowledged.

        Args:
            anomaly_id: ID of the anomaly event

        Returns:
            True if successful, False if anomaly not found
        """
        with get_db_context() as db:
            event = db.query(AnomalyEvent).filter(AnomalyEvent.id == anomaly_id).first()
            if event is None:
                return False
            event.acknowledged = True
            db.commit()
            return True

    def get_sensor_health(self, sensor_type: str) -> dict:
        """
        Get health status summary for a sensor.

        Args:
            sensor_type: Type of sensor

        Returns:
            Dict with health metrics
        """
        rolling_average = self.get_rolling_average(sensor_type)
        recent_anomalies = self.get_recent_anomalies(sensor_type=sensor_type, limit=100)
        recent_anomaly_count = len(recent_anomalies)
        last_anomaly_time = recent_anomalies[0].timestamp if recent_anomalies else None

        # Determine status based on recent anomalies
        if recent_anomaly_count == 0:
            status = "healthy"
        else:
            # Check if any critical anomalies in recent events
            critical_count = sum(
                1 for a in recent_anomalies
                if a.severity == SeverityLevel.CRITICAL.value
            )
            if critical_count > 0:
                status = "critical"
            else:
                status = "warning"

        return {
            "sensor_type": sensor_type,
            "status": status,
            "rolling_average": rolling_average,
            "recent_anomaly_count": recent_anomaly_count,
            "last_anomaly_time": last_anomaly_time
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
