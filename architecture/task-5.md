# Task 5: REST API Endpoints

## System Overview

This task implements the FastAPI REST API endpoints for LibreWatch. The API provides HTTP endpoints for retrieving sensor data, configuration, anomaly history, and system status. It integrates with the simulator and detector services to expose their functionality over HTTP. The API uses dependency injection for database sessions and follows REST conventions for resource-oriented design.

## Files to Implement

### app/routes/api.py

**Responsibilities:**
- Define REST endpoints for sensor data retrieval
- Provide endpoints for anomaly event management
- Expose system status and configuration endpoints
- Handle request validation and error responses

**Public Interface:**
```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from pydantic import BaseModel

# Router to be included in main app
router: APIRouter = APIRouter(prefix="/api", tags=["api"])

# Request/Response Models
class SensorReadingResponse(BaseModel):
    """API response model for sensor readings."""
    id: int
    sensor_type: str
    value: float
    unit: str
    timestamp: datetime

    class Config:
        from_attributes = True

class AnomalyEventResponse(BaseModel):
    """API response model for anomaly events."""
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

    class Config:
        from_attributes = True

class SensorHealthResponse(BaseModel):
    """API response model for sensor health status."""
    sensor_type: str
    status: str  # "healthy", "warning", "critical"
    rolling_average: Optional[float]
    recent_anomaly_count: int
    last_anomaly_time: Optional[datetime]

class SystemStatusResponse(BaseModel):
    """API response model for system status."""
    status: str  # "running", "stopped", "error"
    uptime_seconds: float
    sensor_count: int
    total_readings: int
    total_anomalies: int
    unacknowledged_anomalies: int

class AcknowledgeRequest(BaseModel):
    """Request model for acknowledging anomalies."""
    anomaly_id: int

class AcknowledgeResponse(BaseModel):
    """Response model for acknowledge operation."""
    success: bool
    message: str

# Endpoints

@router.get("/sensors", response_model=list[str])
def list_sensors() -> list[str]:
    """
    List all configured sensor types.

    Returns:
        List of sensor type names
    """
    ...

@router.get("/sensors/{sensor_type}/readings", response_model=list[SensorReadingResponse])
def get_sensor_readings(
    sensor_type: str,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    db: Session = Depends(get_db)
) -> list[SensorReadingResponse]:
    """
    Get historical readings for a sensor.

    Args:
        sensor_type: Type of sensor
        limit: Maximum number of readings to return
        offset: Number of readings to skip
        start_time: Filter readings after this time
        end_time: Filter readings before this time

    Returns:
        List of sensor readings
    """
    ...

@router.get("/sensors/{sensor_type}/latest", response_model=SensorReadingResponse)
def get_latest_reading(
    sensor_type: str,
    db: Session = Depends(get_db)
) -> SensorReadingResponse:
    """
    Get the most recent reading for a sensor.

    Args:
        sensor_type: Type of sensor

    Returns:
        Most recent sensor reading

    Raises:
        HTTPException: 404 if no readings exist
    """
    ...

@router.get("/sensors/{sensor_type}/health", response_model=SensorHealthResponse)
def get_sensor_health(sensor_type: str) -> SensorHealthResponse:
    """
    Get health status for a sensor.

    Args:
        sensor_type: Type of sensor

    Returns:
        Health status summary
    """
    ...

@router.get("/anomalies", response_model=list[AnomalyEventResponse])
def get_anomalies(
    sensor_type: Optional[str] = None,
    severity: Optional[str] = None,
    acknowledged: Optional[bool] = None,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
) -> list[AnomalyEventResponse]:
    """
    Get anomaly events with optional filters.

    Args:
        sensor_type: Filter by sensor type
        severity: Filter by severity level
        acknowledged: Filter by acknowledgement status
        limit: Maximum number of events to return
        offset: Number of events to skip

    Returns:
        List of anomaly events
    """
    ...

@router.get("/anomalies/{anomaly_id}", response_model=AnomalyEventResponse)
def get_anomaly(
    anomaly_id: int,
    db: Session = Depends(get_db)
) -> AnomalyEventResponse:
    """
    Get a specific anomaly event.

    Args:
        anomaly_id: ID of the anomaly event

    Returns:
        Anomaly event details

    Raises:
        HTTPException: 404 if not found
    """
    ...

@router.post("/anomalies/{anomaly_id}/acknowledge", response_model=AcknowledgeResponse)
def acknowledge_anomaly(
    anomaly_id: int,
    db: Session = Depends(get_db)
) -> AcknowledgeResponse:
    """
    Mark an anomaly as acknowledged.

    Args:
        anomaly_id: ID of the anomaly to acknowledge

    Returns:
        Acknowledge operation result
    """
    ...

@router.get("/status", response_model=SystemStatusResponse)
def get_system_status(db: Session = Depends(get_db)) -> SystemStatusResponse:
    """
    Get overall system status.

    Returns:
        System status summary
    """
    ...

@router.post("/simulate/reading")
def trigger_reading(inject_anomaly: bool = False) -> list[SensorReadingResponse]:
    """
    Trigger generation of new sensor readings (for testing).

    Args:
        inject_anomaly: If True, force an anomalous reading

    Returns:
        Generated readings
    """
    ...
```

**Dependencies:**
- fastapi (APIRouter, Depends, HTTPException, Query)
- app.database (get_db)
- app.models (SensorReading, AnomalyEvent)
- app.config (get_settings)
- app.simulator (get_default_simulator)
- app.detector (get_default_detector)

**Example Usage:**
```python
# In main.py
from fastapi import FastAPI
from app.routes.api import router as api_router

app = FastAPI(title="LibreWatch API")
app.include_router(api_router)

# Client usage:
# GET /api/sensors -> ["temperature", "humidity", "pressure", "vibration"]
# GET /api/sensors/temperature/readings?limit=10
# GET /api/sensors/temperature/latest
# GET /api/sensors/temperature/health
# GET /api/anomalies?sensor_type=temperature&severity=critical
# POST /api/anomalies/123/acknowledge
# GET /api/status
# POST /api/simulate/reading?inject_anomaly=true
```

### app/routes/__init__.py

**Responsibilities:**
- Export routers for inclusion in main app
- Provide convenient imports

**Public Interface:**
```python
from app.routes.api import router as api_router

# After Task 6, also export:
# from app.routes.websocket import router as websocket_router

__all__ = ["api_router"]
```

**Dependencies:**
- app.routes.api

**Example Usage:**
```python
from app.routes import api_router

app.include_router(api_router)
```

## Dependency Contracts (Read-Only)

### From task-2: app/database.py

```python
def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a database session."""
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

    def to_dict(self) -> dict: ...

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

    def to_dict(self) -> dict: ...
```

### From task-2: app/config.py

```python
class Settings(BaseSettings):
    sensor_types: list[str]

def get_settings() -> Settings: ...
```

### From task-3: app/simulator.py

```python
class SensorSimulator:
    def generate_and_save(self, inject_anomaly: bool = False) -> list[SensorReading]: ...

def get_default_simulator() -> SensorSimulator: ...
```

### From task-4: app/detector.py

```python
class AnomalyDetector:
    def get_sensor_health(self, sensor_type: str) -> dict: ...
    def acknowledge_anomaly(self, anomaly_id: int) -> bool: ...

def get_default_detector() -> AnomalyDetector: ...
```

## Test Expectations

Tests should verify:
- `GET /api/sensors` returns list of configured sensor types
- `GET /api/sensors/{type}/readings` returns list of readings
- `GET /api/sensors/{type}/readings` respects limit and offset parameters
- `GET /api/sensors/{type}/readings` filters by time range when provided
- `GET /api/sensors/{type}/latest` returns most recent reading
- `GET /api/sensors/{type}/latest` returns 404 when no readings exist
- `GET /api/sensors/{type}/health` returns health status object
- `GET /api/anomalies` returns list of anomaly events
- `GET /api/anomalies` filters by sensor_type, severity, acknowledged
- `GET /api/anomalies/{id}` returns specific anomaly
- `GET /api/anomalies/{id}` returns 404 for non-existent ID
- `POST /api/anomalies/{id}/acknowledge` marks anomaly as acknowledged
- `GET /api/status` returns system status summary
- `POST /api/simulate/reading` generates new readings
- `POST /api/simulate/reading?inject_anomaly=true` generates anomalous reading
- Invalid sensor types return appropriate error responses
- Response models match expected schema
