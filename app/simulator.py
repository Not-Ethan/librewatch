"""Sensor data simulator for LibreWatch."""

import asyncio
import random
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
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
        self._last_reading_time: dict[str, float] = {s.sensor_type: time.time() for s in self._config.sensors}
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
        sensor_config = next(
            (s for s in self._config.sensors if s.sensor_type == sensor_type),
            None
        )
        if sensor_config is None:
            return SensorReading(
                sensor_type=sensor_type,
                value=0.0,
                unit="",
                timestamp=datetime.now(timezone.utc)
            )

        # Calculate time elapsed since last reading for drift
        current_time = time.time()
        last_time = self._last_reading_time.get(sensor_type, current_time)
        elapsed_seconds = current_time - last_time
        self._last_reading_time[sensor_type] = current_time

        # Update drift value (cumulative drift over time)
        drift_change = sensor_config.drift_rate * elapsed_seconds * random.choice([-1, 1])
        self._drift_values[sensor_type] = self._drift_values.get(sensor_type, 0.0) + drift_change

        # Generate noise
        noise = random.gauss(0, sensor_config.noise_amplitude)

        # Calculate the base value with drift and noise
        value = sensor_config.base_value + self._drift_values[sensor_type] + noise

        if inject_anomaly:
            # Get threshold info from settings to determine anomaly direction
            settings = get_settings()
            thresholds = settings.default_thresholds.get(sensor_type, {})
            min_val = thresholds.get("min", sensor_config.base_value - 10)
            max_val = thresholds.get("max", sensor_config.base_value + 10)
            threshold_range = max_val - min_val

            # Generate anomalous value outside normal range
            if random.random() < 0.5:
                # Below minimum
                value = min_val - threshold_range * random.uniform(0.2, 0.5)
            else:
                # Above maximum
                value = max_val + threshold_range * random.uniform(0.2, 0.5)

        return SensorReading(
            sensor_type=sensor_type,
            value=value,
            unit=sensor_config.unit,
            timestamp=datetime.now(timezone.utc)
        )

    def generate_all_readings(self, inject_anomaly: bool = False) -> list[SensorReading]:
        """
        Generate readings for all configured sensors.

        Args:
            inject_anomaly: If True, one random sensor will have an anomaly

        Returns:
            List of SensorReading objects
        """
        readings = []
        # Pick one random sensor to have an anomaly if inject_anomaly is True
        anomaly_sensor_idx = random.randint(0, len(self._config.sensors) - 1) if inject_anomaly and self._config.sensors else -1

        for idx, sensor_config in enumerate(self._config.sensors):
            sensor_anomaly = inject_anomaly and idx == anomaly_sensor_idx
            reading = self.generate_reading(sensor_config.sensor_type, inject_anomaly=sensor_anomaly)
            readings.append(reading)

        return readings

    def save_reading(self, reading: SensorReading) -> SensorReading:
        """
        Persist a sensor reading to the database.

        Args:
            reading: The reading to save

        Returns:
            The saved reading with ID populated
        """
        with get_db_context() as db:
            db.add(reading)
            db.commit()
            db.refresh(reading)
        return reading

    def save_readings(self, readings: list[SensorReading]) -> list[SensorReading]:
        """
        Persist multiple sensor readings to the database.

        Args:
            readings: List of readings to save

        Returns:
            List of saved readings with IDs populated
        """
        with get_db_context() as db:
            for reading in readings:
                db.add(reading)
            db.commit()
            for reading in readings:
                db.refresh(reading)
        return readings

    def generate_and_save(self, inject_anomaly: bool = False) -> list[SensorReading]:
        """
        Generate readings for all sensors and save to database.

        Args:
            inject_anomaly: If True, one random sensor will have an anomaly

        Returns:
            List of persisted SensorReading objects
        """
        readings = self.generate_all_readings(inject_anomaly=inject_anomaly)
        return self.save_readings(readings)

    def stream_readings(self) -> Generator[list[SensorReading], None, None]:
        """
        Generator that yields sensor readings at configured interval.

        Yields:
            List of SensorReading objects for all sensors
        """
        self._running = True
        while self._running:
            # Check if we should inject anomaly based on configured probability
            inject_anomaly = random.random() < self._config.anomaly_probability
            readings = self.generate_all_readings(inject_anomaly=inject_anomaly)
            yield readings
            time.sleep(self._config.sampling_interval)

    async def stream_readings_async(self) -> AsyncGenerator[list[SensorReading], None]:
        """
        Async generator for real-time sensor streaming.

        Yields:
            List of SensorReading objects for all sensors
        """
        self._running = True
        while self._running:
            # Check if we should inject anomaly based on configured probability
            inject_anomaly = random.random() < self._config.anomaly_probability
            readings = self.generate_all_readings(inject_anomaly=inject_anomaly)
            yield readings
            await asyncio.sleep(self._config.sampling_interval)

    def reset(self) -> None:
        """Reset simulator state (drift values, etc.)."""
        self._drift_values = {s.sensor_type: 0.0 for s in self._config.sensors}
        self._last_reading_time = {s.sensor_type: time.time() for s in self._config.sensors}
        self._running = False


def get_default_simulator() -> SensorSimulator:
    """
    Factory function that creates a simulator with default settings.

    Returns:
        Configured SensorSimulator instance
    """
    return SensorSimulator()
