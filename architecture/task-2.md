# Task 2: Database & Models

## System Overview

This task implements the data persistence layer for LibreWatch using SQLAlchemy ORM with SQLite. It defines the core data models (SensorReading, AnomalyEvent, SystemState) that store sensor measurements, detected anomalies, and system state changes. The database module provides session management and connection handling. The config module centralizes application settings. All other tasks that interact with stored data depend on these models.

## Files to Implement

### app/config.py

**Responsibilities:**
- Define application configuration settings using Pydantic BaseSettings
- Configure database URL, sensor thresholds, and sampling intervals
- Support environment variable overrides

**Public Interface:**
```python
from pydantic_settings import BaseSettings
from typing import Dict

class Settings(BaseSettings):
    """Application configuration settings."""

    # Database
    database_url: str = "sqlite:///./librewatch.db"

    # Sensor configuration
    sensor_types: list[str] = ["temperature", "humidity", "pressure", "vibration"]
    sampling_interval_seconds: float = 1.0

    # Threshold defaults (can be overridden per sensor)
    default_thresholds: Dict[str, Dict[str, float]] = {
        "temperature": {"min": 18.0, "max": 28.0, "unit": "°C"},
        "humidity": {"min": 30.0, "max": 70.0, "unit": "%"},
        "pressure": {"min": 14.0, "max": 16.0, "unit": "PSI"},
        "vibration": {"min": 0.0, "max": 5.0, "unit": "mm/s"},
    }

    # Anomaly detection
    rolling_window_size: int = 10
    alert_threshold_multiplier: float = 1.5

    class Config:
        env_prefix = "LIBREWATCH_"

def get_settings() -> Settings:
    """Return application settings singleton."""
    ...
```

**Dependencies:**
- pydantic-settings (external package)

**Example Usage:**
```python
from app.config import get_settings

settings = get_settings()
print(settings.database_url)  # "sqlite:///./librewatch.db"
print(settings.default_thresholds["temperature"]["max"])  # 28.0
```

### app/database.py

**Responsibilities:**
- Create SQLAlchemy engine and session factory
- Provide dependency injection function for FastAPI
- Initialize database tables on startup

**Public Interface:**
```python
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker
from contextlib import contextmanager
from typing import Generator

# Database engine (created on module load)
engine: Engine

# Session factory
SessionLocal: sessionmaker[Session]

def init_db() -> None:
    """Create all database tables. Call on application startup."""
    ...

def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a database session.
    Automatically closes session after request completes.
    """
    ...

@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """Context manager for database sessions outside of FastAPI requests."""
    ...
```

**Dependencies:**
- app.config (Settings, get_settings)
- app.models (Base - for table creation)

**Example Usage:**
```python
from app.database import get_db, init_db, get_db_context

# FastAPI dependency injection
@app.get("/items")
def get_items(db: Session = Depends(get_db)):
    return db.query(Item).all()

# Standalone usage
with get_db_context() as db:
    db.add(SensorReading(...))
    db.commit()
```

### app/models.py

**Responsibilities:**
- Define SQLAlchemy ORM models for all database tables
- Provide Base class for model inheritance
- Define relationships between models

**Public Interface:**
```python
from sqlalchemy import Column, Integer, Float, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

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

    id: int  # Column(Integer, primary_key=True)
    sensor_type: str  # Column(String, nullable=False)
    value: float  # Column(Float, nullable=False)
    unit: str  # Column(String, nullable=False)
    timestamp: datetime  # Column(DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        """Convert reading to dictionary for API responses."""
        ...

class AnomalyEvent(Base):
    """
    Records detected anomalies in sensor readings.

    Attributes:
        id: Primary key
        sensor_type: Which sensor detected the anomaly
        value: The anomalous value
        threshold_violated: Which threshold was exceeded (min/max)
        severity: Warning or critical
        timestamp: When the anomaly was detected
        acknowledged: Whether an operator has acknowledged this alert
    """
    __tablename__ = "anomaly_events"

    id: int
    sensor_type: str
    value: float
    expected_min: float
    expected_max: float
    threshold_violated: str  # "min" or "max"
    severity: str  # SeverityLevel value
    message: str
    timestamp: datetime
    acknowledged: bool  # Default False

    def to_dict(self) -> dict:
        """Convert event to dictionary for API responses."""
        ...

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

    id: int
    state: str  # "running", "stopped", "error"
    message: str
    timestamp: datetime

    def to_dict(self) -> dict:
        """Convert state to dictionary for API responses."""
        ...
```

**Dependencies:**
- sqlalchemy (external package)

**Example Usage:**
```python
from app.models import SensorReading, AnomalyEvent, SensorType, SeverityLevel
from app.database import get_db_context
from datetime import datetime

# Create a sensor reading
reading = SensorReading(
    sensor_type=SensorType.TEMPERATURE.value,
    value=25.5,
    unit="°C",
    timestamp=datetime.utcnow()
)

# Create an anomaly event
anomaly = AnomalyEvent(
    sensor_type=SensorType.TEMPERATURE.value,
    value=35.0,
    expected_min=18.0,
    expected_max=28.0,
    threshold_violated="max",
    severity=SeverityLevel.CRITICAL.value,
    message="Temperature exceeded maximum threshold",
    timestamp=datetime.utcnow(),
    acknowledged=False
)

with get_db_context() as db:
    db.add(reading)
    db.add(anomaly)
    db.commit()
```

## Dependency Contracts (Read-Only)

### From task-1: requirements.txt

The following packages must be available:
```
sqlalchemy==2.0.25
pydantic-settings>=2.0.0
```

### From task-1: app/__init__.py

The app package must be importable.

## Test Expectations

Tests should verify:
- Settings can be instantiated with default values
- Settings can be overridden via constructor arguments
- `get_settings()` returns a Settings instance
- Database engine is created with correct URL from settings
- `init_db()` creates all tables without errors
- `get_db()` yields a valid Session
- `get_db_context()` properly opens and closes sessions
- SensorReading can be created and persisted
- AnomalyEvent can be created and persisted
- SystemState can be created and persisted
- `to_dict()` methods return correct dictionary representations
- SensorType and SeverityLevel enums have expected values
