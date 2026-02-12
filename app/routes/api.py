"""REST API endpoints for LibreWatch."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.detector import get_default_detector
from app.models import AnomalyEvent, SensorReading
from app.simulator import get_default_simulator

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


class AcknowledgeResponse(BaseModel):
    """Response model for acknowledge operation."""
    success: bool
    message: str


@router.get("/sensors", response_model=list[str])
def list_sensors() -> list[str]:
    """
    List all configured sensor types.

    Returns:
        List of sensor type names
    """
    # Stub: returns empty list
    return []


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
    # Stub: returns empty list
    return []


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
    # Stub: raises 404
    raise HTTPException(status_code=404, detail="No readings found")


@router.get("/sensors/{sensor_type}/health", response_model=SensorHealthResponse)
def get_sensor_health(sensor_type: str) -> SensorHealthResponse:
    """
    Get health status for a sensor.

    Args:
        sensor_type: Type of sensor

    Returns:
        Health status summary
    """
    # Stub: returns healthy status
    return SensorHealthResponse(
        sensor_type=sensor_type,
        status="healthy",
        rolling_average=None,
        recent_anomaly_count=0,
        last_anomaly_time=None
    )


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
    # Stub: returns empty list
    return []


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
    # Stub: raises 404
    raise HTTPException(status_code=404, detail="Anomaly not found")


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
    # Stub: returns failure
    return AcknowledgeResponse(success=False, message="Anomaly not found")


@router.get("/status", response_model=SystemStatusResponse)
def get_system_status(db: Session = Depends(get_db)) -> SystemStatusResponse:
    """
    Get overall system status.

    Returns:
        System status summary
    """
    # Stub: returns basic status
    return SystemStatusResponse(
        status="running",
        uptime_seconds=0.0,
        sensor_count=0,
        total_readings=0,
        total_anomalies=0,
        unacknowledged_anomalies=0
    )


@router.post("/simulate/reading", response_model=list[SensorReadingResponse])
def trigger_reading(inject_anomaly: bool = False) -> list[SensorReadingResponse]:
    """
    Trigger generation of new sensor readings (for testing).

    Args:
        inject_anomaly: If True, force an anomalous reading

    Returns:
        Generated readings
    """
    # Stub: returns empty list
    return []
