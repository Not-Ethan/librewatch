"""Sensor data simulator for LibreWatch."""

import asyncio
import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import AsyncGenerator, Generator, Optional

from app.config import get_settings
from app.database import get_db_context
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
    sensors: list[SensorConfig] = field(default_factory=list)
    sampling_interval: float = 1.0  # Seconds between readings
    anomaly_probability: float = 0.05  # Chance of anomaly per reading (0.0-1.0)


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
        self._config = config or self._default_config()
        self._drift_values: dict[str, float] = {s.sensor_type: 0.0 for s in self._config.sensors}
        self._running = False

    def _default_config(self) -> SimulatorConfig:
        """Create default configuration from app settings."""
        settings = get_settings()
        sensors = []
        for sensor_type in settings.sensor_types:
            thresholds = settings.default_thresholds.get(sensor_type, {})
            min_val = thresholds.get("min", 0.0)
            max_val = thresholds.get("max", 100.0)
            base = (min_val + max_val) / 2
            noise = (max_val - min_val) * 0.05
            sensors.append(SensorConfig(
                sensor_type=sensor_type,
                base_value=base,
                noise_amplitude=noise,
                drift_rate=0.01,
                unit=str(thresholds.get("unit", ""))
            ))
        return SimulatorConfig(
            sensors=sensors,
            sampling_interval=settings.sampling_interval_seconds,
            anomaly_probability=0.05
        )

    def generate_reading(self, sensor_type: str, inject_anomaly: bool = False) -> SensorReading:
        """
        Generate a single sensor reading.

        Args:
            sensor_type: Type of sensor (temperature, humidity, pressure, vibration)
            inject_anomaly: If True, force an anomalous value

        Returns:
            SensorReading object (not yet persisted to database)
        """
        # Stub: returns a reading with base value
        sensor_config = next(
            (s for s in self._config.sensors if s.sensor_type == sensor_type),
            None
        )
        if sensor_config is None:
            return SensorReading(
                sensor_type=sensor_type,
                value=0.0,
                unit="",
                timestamp=datetime.utcnow()
            )
        return SensorReading(
            sensor_type=sensor_type,
            value=sensor_config.base_value,
            unit=sensor_config.unit,
            timestamp=datetime.utcnow()
        )

    def generate_all_readings(self, inject_anomaly: bool = False) -> list[SensorReading]:
        """
        Generate readings for all configured sensors.

        Args:
            inject_anomaly: If True, one random sensor will have an anomaly

        Returns:
            List of SensorReading objects
        """
        # Stub: returns empty list
        return []

    def save_reading(self, reading: SensorReading) -> SensorReading:
        """
        Persist a sensor reading to the database.

        Args:
            reading: The reading to save

        Returns:
            The saved reading with ID populated
        """
        # Stub: returns reading without persisting
        return reading

    def save_readings(self, readings: list[SensorReading]) -> list[SensorReading]:
        """
        Persist multiple sensor readings to the database.

        Args:
            readings: List of readings to save

        Returns:
            List of saved readings with IDs populated
        """
        # Stub: returns readings without persisting
        return readings

    def generate_and_save(self, inject_anomaly: bool = False) -> list[SensorReading]:
        """
        Generate readings for all sensors and save to database.

        Args:
            inject_anomaly: If True, one random sensor will have an anomaly

        Returns:
            List of persisted SensorReading objects
        """
        # Stub: returns empty list
        return []

    def stream_readings(self) -> Generator[list[SensorReading], None, None]:
        """
        Generator that yields sensor readings at configured interval.

        Yields:
            List of SensorReading objects for all sensors
        """
        # Stub: yields empty list once
        yield []

    async def stream_readings_async(self) -> AsyncGenerator[list[SensorReading], None]:
        """
        Async generator for real-time sensor streaming.

        Yields:
            List of SensorReading objects for all sensors
        """
        # Stub: yields empty list once
        yield []

    def reset(self) -> None:
        """Reset simulator state (drift values, etc.)."""
        self._drift_values = {s.sensor_type: 0.0 for s in self._config.sensors}


def get_default_simulator() -> SensorSimulator:
    """
    Factory function that creates a simulator with default settings.

    Returns:
        Configured SensorSimulator instance
    """
    return SensorSimulator()
