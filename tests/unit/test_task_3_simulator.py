"""Unit tests for Task 3: Sensor Simulator."""

import pytest
from datetime import datetime


class TestSensorSimulator:
    """Tests for SensorSimulator class."""

    def test_simulator_instantiation_default(self):
        """Verify SensorSimulator can be instantiated with defaults."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        assert simulator is not None

    def test_simulator_instantiation_custom_config(self):
        """Verify SensorSimulator can be instantiated with custom config."""
        from app.simulator import SensorSimulator, SimulatorConfig, SensorConfig
        config = SimulatorConfig(
            sensors=[
                SensorConfig(
                    sensor_type="temperature",
                    base_value=25.0,
                    noise_amplitude=1.0,
                    drift_rate=0.01,
                    unit="°C"
                )
            ],
            sampling_interval=0.5,
            anomaly_probability=0.1
        )
        simulator = SensorSimulator(config=config)
        assert simulator is not None

    def test_generate_reading_returns_sensor_reading(self):
        """Verify generate_reading returns a SensorReading."""
        from app.simulator import SensorSimulator
        from app.models import SensorReading
        simulator = SensorSimulator()
        reading = simulator.generate_reading("temperature")
        assert reading is not None
        assert isinstance(reading, SensorReading)
        assert reading.sensor_type == "temperature"

    def test_generate_reading_has_correct_sensor_type(self):
        """Verify reading has correct sensor_type."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        reading = simulator.generate_reading("humidity")
        assert reading.sensor_type == "humidity"

    def test_generate_reading_has_value(self):
        """Verify reading has a numeric value."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        reading = simulator.generate_reading("temperature")
        assert isinstance(reading.value, (int, float))

    def test_generate_reading_has_unit(self):
        """Verify reading has a unit."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        reading = simulator.generate_reading("temperature")
        assert reading.unit is not None
        assert isinstance(reading.unit, str)

    def test_generate_reading_has_timestamp(self):
        """Verify reading has a timestamp."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        reading = simulator.generate_reading("temperature")
        assert reading.timestamp is not None
        assert isinstance(reading.timestamp, datetime)

    def test_generate_all_readings_returns_list(self):
        """Verify generate_all_readings returns a list."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        readings = simulator.generate_all_readings()
        assert isinstance(readings, list)

    def test_generate_and_save_returns_list(self):
        """Verify generate_and_save returns a list."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        readings = simulator.generate_and_save()
        assert isinstance(readings, list)

    def test_save_reading_returns_reading(self):
        """Verify save_reading returns the reading."""
        from app.simulator import SensorSimulator
        from app.models import SensorReading
        simulator = SensorSimulator()
        reading = SensorReading(
            sensor_type="temperature",
            value=25.0,
            unit="°C",
            timestamp=datetime.utcnow()
        )
        result = simulator.save_reading(reading)
        assert result is not None
        assert isinstance(result, SensorReading)

    def test_save_readings_returns_list(self):
        """Verify save_readings returns a list."""
        from app.simulator import SensorSimulator
        from app.models import SensorReading
        simulator = SensorSimulator()
        readings = [
            SensorReading(
                sensor_type="temperature",
                value=25.0,
                unit="°C",
                timestamp=datetime.utcnow()
            )
        ]
        result = simulator.save_readings(readings)
        assert isinstance(result, list)

    def test_reset_clears_state(self):
        """Verify reset clears drift values."""
        from app.simulator import SensorSimulator
        simulator = SensorSimulator()
        # Generate some readings to accumulate drift
        simulator.generate_reading("temperature")
        simulator.reset()
        # After reset, drift should be zero
        assert simulator._drift_values["temperature"] == 0.0


class TestSimulatorConfig:
    """Tests for SimulatorConfig dataclass."""

    def test_simulator_config_defaults(self):
        """Verify SimulatorConfig has sensible defaults."""
        from app.simulator import SimulatorConfig
        config = SimulatorConfig()
        assert config.sampling_interval == 1.0
        assert config.anomaly_probability == 0.05
        assert isinstance(config.sensors, list)


class TestSensorConfig:
    """Tests for SensorConfig dataclass."""

    def test_sensor_config_creation(self):
        """Verify SensorConfig can be created."""
        from app.simulator import SensorConfig
        config = SensorConfig(
            sensor_type="temperature",
            base_value=25.0,
            noise_amplitude=1.0,
            drift_rate=0.01,
            unit="°C"
        )
        assert config.sensor_type == "temperature"
        assert config.base_value == 25.0


class TestGetDefaultSimulator:
    """Tests for get_default_simulator factory."""

    def test_get_default_simulator_returns_simulator(self):
        """Verify factory returns SensorSimulator."""
        from app.simulator import get_default_simulator, SensorSimulator
        simulator = get_default_simulator()
        assert simulator is not None
        assert isinstance(simulator, SensorSimulator)
