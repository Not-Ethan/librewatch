"""SQLAlchemy ORM models for LibreWatch."""

from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


class SensorType(PyEnum):
    """Enumeration of supported sensor types."""
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"
    VIBRATION = "vibration"


class SeverityLevel(PyEnum):
    """Anomaly severity levels."""
    WARNING = "warning"
    CRITICAL = "critical"


class SensorReading(Base):
    """
    Stores individual sensor measurements.

    Attributes:
        id: Primary key
        sensor_type: Type of sensor (temperature, humidity, etc.)
        value: Measured value
        unit: Unit of measurement
        timestamp: When the reading was taken
    """
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    sensor_type = Column(String, nullable=False, index=True)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    def to_dict(self) -> dict:
        """Convert reading to dictionary for API responses."""
        return {
            "id": self.id,
            "sensor_type": self.sensor_type,
            "value": self.value,
            "unit": self.unit,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class AnomalyEvent(Base):
    """
    Records detected anomalies in sensor readings.

    Attributes:
        id: Primary key
        sensor_type: Which sensor detected the anomaly
        value: The anomalous value
        expected_min: Expected minimum threshold
        expected_max: Expected maximum threshold
        threshold_violated: Which threshold was exceeded (min/max)
        severity: Warning or critical
        message: Description of the anomaly
        timestamp: When the anomaly was detected
        acknowledged: Whether an operator has acknowledged this alert
    """
    __tablename__ = "anomaly_events"

    id = Column(Integer, primary_key=True, index=True)
    sensor_type = Column(String, nullable=False, index=True)
    value = Column(Float, nullable=False)
    expected_min = Column(Float, nullable=False)
    expected_max = Column(Float, nullable=False)
    threshold_violated = Column(String, nullable=False)  # "min" or "max"
    severity = Column(String, nullable=False)  # SeverityLevel value
    message = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    acknowledged = Column(Boolean, default=False)

    def to_dict(self) -> dict:
        """Convert event to dictionary for API responses."""
        return {
            "id": self.id,
            "sensor_type": self.sensor_type,
            "value": self.value,
            "expected_min": self.expected_min,
            "expected_max": self.expected_max,
            "threshold_violated": self.threshold_violated,
            "severity": self.severity,
            "message": self.message,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "acknowledged": self.acknowledged,
        }


class SystemState(Base):
    """
    Tracks system-wide state changes for audit trail.

    Attributes:
        id: Primary key
        state: Current state (running, stopped, error)
        message: Description of state change
        timestamp: When the state changed
    """
    __tablename__ = "system_states"

    id = Column(Integer, primary_key=True, index=True)
    state = Column(String, nullable=False)  # "running", "stopped", "error"
    message = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    def to_dict(self) -> dict:
        """Convert state to dictionary for API responses."""
        return {
            "id": self.id,
            "state": self.state,
            "message": self.message,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }
