# Task 4: Anomaly Detection

## System Overview

This task implements the statistical anomaly detection engine for LibreWatch. The detector monitors sensor readings against configurable thresholds (upper/lower control limits), computes rolling averages to detect drift, and generates anomaly events when readings exceed acceptable ranges. It integrates with the database to store anomaly events and provides methods for both real-time detection and historical analysis.

## Files to Implement

### app/detector.py

**Responsibilities:**
- Monitor sensor readings against configured thresholds
- Compute rolling averages for trend detection
- Classify anomalies by severity (warning vs critical)
- Persist anomaly events to database
- Provide real-time detection for streaming data

**Public Interface:**
```python
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from app.models import SensorReading, AnomalyEvent, SeverityLevel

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
        ...

    def check_reading(self, reading: SensorReading) -> DetectionResult:
        """
        Analyze a sensor reading for anomalies.

        Args:
            reading: The sensor reading to analyze

        Returns:
            DetectionResult with anomaly status and details
        """
        ...

    def check_readings(self, readings: list[SensorReading]) -> list[DetectionResult]:
        """
        Analyze multiple readings for anomalies.

        Args:
            readings: List of sensor readings to analyze

        Returns:
            List of DetectionResult objects
        """
        ...

    def get_rolling_average(self, sensor_type: str) -> Optional[float]:
        """
        Get current rolling average for a sensor type.

        Args:
            sensor_type: Type of sensor

        Returns:
            Rolling average value, or None if insufficient data
        """
        ...

    def update_rolling_average(self, reading: SensorReading) -> float:
        """
        Update rolling average with new reading.

        Args:
            reading: New sensor reading

        Returns:
            Updated rolling average
        """
        ...

    def save_anomaly_event(self, result: DetectionResult) -> Optional[AnomalyEvent]:
        """
        Persist an anomaly event to the database.

        Args:
            result: Detection result containing anomaly details

        Returns:
            Persisted AnomalyEvent, or None if result was not an anomaly
        """
        ...

    def detect_and_save(self, readings: list[SensorReading]) -> list[DetectionResult]:
        """
        Analyze readings and persist any anomalies found.

        Args:
            readings: List of sensor readings

        Returns:
            List of DetectionResult objects
        """
        ...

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
        ...

    def acknowledge_anomaly(self, anomaly_id: int) -> bool:
        """
        Mark an anomaly event as acknowledged.

        Args:
            anomaly_id: ID of the anomaly event

        Returns:
            True if successful, False if anomaly not found
        """
        ...

    def get_sensor_health(self, sensor_type: str) -> dict:
        """
        Get health status summary for a sensor.

        Args:
            sensor_type: Type of sensor

        Returns:
            Dict with health metrics:
            {
                "sensor_type": str,
                "status": "healthy" | "warning" | "critical",
                "rolling_average": float,
                "recent_anomaly_count": int,
                "last_anomaly_time": datetime | None
            }
        """
        ...

    def reset(self) -> None:
        """Reset detector state (rolling averages, etc.)."""
        ...

def get_default_detector() -> AnomalyDetector:
    """
    Factory function that creates a detector with default settings.

    Returns:
        Configured AnomalyDetector instance
    """
    ...
```

**Dependencies:**
- app.config (get_settings, Settings)
- app.models (SensorReading, AnomalyEvent, SeverityLevel)
- app.database (get_db_context)

**Example Usage:**
```python
from app.detector import AnomalyDetector, get_default_detector
from app.models import SensorReading
from datetime import datetime

# Create detector with defaults
detector = get_default_detector()

# Check a single reading
reading = SensorReading(
    sensor_type="temperature",
    value=35.0,  # Above max threshold
    unit="°C",
    timestamp=datetime.utcnow()
)
result = detector.check_reading(reading)

if result.is_anomaly:
    print(f"Anomaly detected: {result.message}")
    print(f"Severity: {result.severity}")
    # Save to database
    detector.save_anomaly_event(result)

# Check multiple readings at once
results = detector.detect_and_save(readings)
anomalies = [r for r in results if r.is_anomaly]
print(f"Found {len(anomalies)} anomalies")

# Get health status
health = detector.get_sensor_health("temperature")
print(f"Temperature sensor status: {health['status']}")

# Get recent anomalies
recent = detector.get_recent_anomalies(sensor_type="temperature", limit=10)
for event in recent:
    print(f"{event.timestamp}: {event.message}")
```

## Dependency Contracts (Read-Only)

### From task-2: app/config.py

```python
class Settings(BaseSettings):
    default_thresholds: Dict[str, Dict[str, float]] = {
        "temperature": {"min": 18.0, "max": 28.0, "unit": "°C"},
        "humidity": {"min": 30.0, "max": 70.0, "unit": "%"},
        "pressure": {"min": 14.0, "max": 16.0, "unit": "PSI"},
        "vibration": {"min": 0.0, "max": 5.0, "unit": "mm/s"},
    }
    rolling_window_size: int = 10
    alert_threshold_multiplier: float = 1.5

def get_settings() -> Settings:
    ...
```

### From task-2: app/models.py

```python
class SeverityLevel(PyEnum):
    WARNING = "warning"
    CRITICAL = "critical"

class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id: int
    sensor_type: str
    value: float
    unit: str
    timestamp: datetime

    def to_dict(self) -> dict:
        ...

class AnomalyEvent(Base):
    __tablename__ = "anomaly_events"

    id: int
    sensor_type: str
    value: float
    expected_min: float
    expected_max: float
    threshold_violated: str
    severity: str
    message: str
    timestamp: datetime
    acknowledged: bool

    def to_dict(self) -> dict:
        ...
```

### From task-2: app/database.py

```python
@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    ...
```

## Test Expectations

Tests should verify:
- `AnomalyDetector` can be instantiated with default config
- `AnomalyDetector` can be instantiated with custom thresholds
- `check_reading()` returns `is_anomaly=False` for values within thresholds
- `check_reading()` returns `is_anomaly=True` for values below min threshold
- `check_reading()` returns `is_anomaly=True` for values above max threshold
- Severity is `WARNING` when value is near threshold boundary
- Severity is `CRITICAL` when value significantly exceeds threshold
- `threshold_violated` is correctly set to "min" or "max"
- `check_readings()` processes multiple readings correctly
- `get_rolling_average()` returns None when insufficient readings
- `update_rolling_average()` correctly computes rolling average
- Rolling average uses configured window size
- `save_anomaly_event()` persists event to database
- `detect_and_save()` both detects and persists anomalies
- `get_recent_anomalies()` retrieves events from database
- `get_recent_anomalies()` filters by sensor_type when specified
- `acknowledge_anomaly()` updates event in database
- `get_sensor_health()` returns correct status based on recent anomalies
- `reset()` clears rolling average state
