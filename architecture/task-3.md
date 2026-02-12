# Task 3: Sensor Simulator

## System Overview

This task implements the sensor data generator that produces realistic time-series data for temperature, humidity, pressure, and vibration sensors. The simulator models realistic sensor behavior including base values, random noise, configurable drift over time, and occasional anomaly injection for testing the detection system. It integrates with the database layer to persist readings and provides both synchronous and asynchronous interfaces for use by the API and WebSocket handlers.

## Files to Implement

### app/simulator.py

**Responsibilities:**
- Generate realistic sensor readings with configurable parameters
- Model natural sensor drift and noise
- Inject anomalies on demand for testing
- Persist readings to database
- Provide async generator for real-time streaming

**Public Interface:**
```python
from dataclasses import dataclass
from typing import Generator, AsyncGenerator, Optional
from datetime import datetime
from app.models import SensorReading

@dataclass
class SensorConfig:
    """Configuration for a single sensor simulation."""
    sensor_type: str
    base_value: float
    noise_amplitude: float
    drift_rate: float  # Value change per second
    unit: str

@dataclass
class SimulatorConfig:
    """Overall simulator configuration."""
    sensors: list[SensorConfig]
    sampling_interval: float  # Seconds between readings
    anomaly_probability: float  # Chance of anomaly per reading (0.0-1.0)

class SensorSimulator:
    """
    Generates simulated sensor data for manufacturing line monitoring.

    The simulator produces realistic time-series data that includes:
    - Base values typical for each sensor type
    - Random noise within normal operating ranges
    - Gradual drift over time
    - Occasional anomalies for testing detection
    """

    def __init__(self, config: Optional[SimulatorConfig] = None):
        """
        Initialize simulator with configuration.

        Args:
            config: Simulator configuration. If None, uses defaults from app settings.
        """
        ...

    def generate_reading(self, sensor_type: str, inject_anomaly: bool = False) -> SensorReading:
        """
        Generate a single sensor reading.

        Args:
            sensor_type: Type of sensor (temperature, humidity, pressure, vibration)
            inject_anomaly: If True, force an anomalous value

        Returns:
            SensorReading object (not yet persisted to database)
        """
        ...

    def generate_all_readings(self, inject_anomaly: bool = False) -> list[SensorReading]:
        """
        Generate readings for all configured sensors.

        Args:
            inject_anomaly: If True, one random sensor will have an anomaly

        Returns:
            List of SensorReading objects
        """
        ...

    def save_reading(self, reading: SensorReading) -> SensorReading:
        """
        Persist a sensor reading to the database.

        Args:
            reading: The reading to save

        Returns:
            The saved reading with ID populated
        """
        ...

    def save_readings(self, readings: list[SensorReading]) -> list[SensorReading]:
        """
        Persist multiple sensor readings to the database.

        Args:
            readings: List of readings to save

        Returns:
            List of saved readings with IDs populated
        """
        ...

    def generate_and_save(self, inject_anomaly: bool = False) -> list[SensorReading]:
        """
        Generate readings for all sensors and save to database.

        Args:
            inject_anomaly: If True, one random sensor will have an anomaly

        Returns:
            List of persisted SensorReading objects
        """
        ...

    def stream_readings(self) -> Generator[list[SensorReading], None, None]:
        """
        Generator that yields sensor readings at configured interval.

        Yields:
            List of SensorReading objects for all sensors
        """
        ...

    async def stream_readings_async(self) -> AsyncGenerator[list[SensorReading], None]:
        """
        Async generator for real-time sensor streaming.

        Yields:
            List of SensorReading objects for all sensors
        """
        ...

    def reset(self) -> None:
        """Reset simulator state (drift values, etc.)."""
        ...

def get_default_simulator() -> SensorSimulator:
    """
    Factory function that creates a simulator with default settings.

    Returns:
        Configured SensorSimulator instance
    """
    ...
```

**Dependencies:**
- app.config (get_settings, Settings)
- app.models (SensorReading)
- app.database (get_db_context)

**Example Usage:**
```python
from app.simulator import SensorSimulator, get_default_simulator

# Using default configuration
simulator = get_default_simulator()

# Generate a single reading
reading = simulator.generate_reading("temperature")
print(f"{reading.sensor_type}: {reading.value} {reading.unit}")

# Generate and save all sensor readings
readings = simulator.generate_and_save()
for r in readings:
    print(f"{r.sensor_type}: {r.value}")

# Generate with forced anomaly
readings = simulator.generate_all_readings(inject_anomaly=True)

# Stream readings (synchronous)
for readings in simulator.stream_readings():
    print(f"Got {len(readings)} readings")
    break  # Just get one batch

# Stream readings (async - for WebSocket)
async for readings in simulator.stream_readings_async():
    await websocket.send_json([r.to_dict() for r in readings])
```

## Dependency Contracts (Read-Only)

### From task-2: app/config.py

```python
class Settings(BaseSettings):
    sensor_types: list[str]  # ["temperature", "humidity", "pressure", "vibration"]
    sampling_interval_seconds: float  # 1.0
    default_thresholds: Dict[str, Dict[str, float]]  # Threshold configs per sensor

def get_settings() -> Settings:
    ...
```

### From task-2: app/models.py

```python
class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id: int
    sensor_type: str
    value: float
    unit: str
    timestamp: datetime

    def to_dict(self) -> dict:
        ...
```

### From task-2: app/database.py

```python
@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """Context manager for database sessions."""
    ...
```

## Test Expectations

Tests should verify:
- `SensorSimulator` can be instantiated with default config
- `SensorSimulator` can be instantiated with custom `SimulatorConfig`
- `generate_reading()` returns a `SensorReading` with correct sensor_type
- `generate_reading()` returns values within expected range for normal operation
- `generate_reading(inject_anomaly=True)` returns values outside normal range
- `generate_all_readings()` returns readings for all configured sensor types
- Generated readings have correct units per sensor type
- `stream_readings()` yields readings at approximately the configured interval
- `reset()` resets drift accumulation
- Values include realistic noise (not constant)
- Drift causes gradual change in values over multiple readings
- `save_reading()` persists to database and returns reading with ID
- `save_readings()` persists multiple readings
- `generate_and_save()` both generates and persists readings
