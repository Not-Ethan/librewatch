"""REST API endpoints for LibreWatch."""

import time
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.detector import get_default_detector
from app.models import AnomalyEvent, SensorReading
from app.simulator import get_default_simulator

router: APIRouter = APIRouter(prefix="/api", tags=["api"])

# Track startup time for uptime calculation
_startup_time: float = time.time()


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
    settings = get_settings()
    return settings.sensor_types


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
    try:
        query = db.query(SensorReading).filter(SensorReading.sensor_type == sensor_type)

        if start_time is not None:
            query = query.filter(SensorReading.timestamp >= start_time)
        if end_time is not None:
            query = query.filter(SensorReading.timestamp <= end_time)

        query = query.order_by(SensorReading.timestamp.desc())
        query = query.offset(offset).limit(limit)

        readings = query.all()
        return [SensorReadingResponse.model_validate(r) for r in readings]
    except OperationalError:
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
    try:
        reading = (
            db.query(SensorReading)
            .filter(SensorReading.sensor_type == sensor_type)
            .order_by(SensorReading.timestamp.desc())
            .first()
        )
    except OperationalError:
        reading = None
    if reading is None:
        raise HTTPException(status_code=404, detail="No readings found")
    return SensorReadingResponse.model_validate(reading)


@router.get("/sensors/{sensor_type}/health", response_model=SensorHealthResponse)
def get_sensor_health(sensor_type: str) -> SensorHealthResponse:
    """
    Get health status for a sensor.

    Args:
        sensor_type: Type of sensor

    Returns:
        Health status summary
    """
    try:
        detector = get_default_detector()
        health_data = detector.get_sensor_health(sensor_type)
        return SensorHealthResponse(
            sensor_type=health_data.get("sensor_type", sensor_type),
            status=health_data.get("status", "healthy"),
            rolling_average=health_data.get("rolling_average"),
            recent_anomaly_count=health_data.get("recent_anomaly_count", 0),
            last_anomaly_time=health_data.get("last_anomaly_time")
        )
    except OperationalError:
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
    try:
        query = db.query(AnomalyEvent)

        if sensor_type is not None:
            query = query.filter(AnomalyEvent.sensor_type == sensor_type)
        if severity is not None:
            query = query.filter(AnomalyEvent.severity == severity)
        if acknowledged is not None:
            query = query.filter(AnomalyEvent.acknowledged == acknowledged)

        query = query.order_by(AnomalyEvent.timestamp.desc())
        query = query.offset(offset).limit(limit)

        anomalies = query.all()
        return [AnomalyEventResponse.model_validate(a) for a in anomalies]
    except OperationalError:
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
    try:
        anomaly = db.query(AnomalyEvent).filter(AnomalyEvent.id == anomaly_id).first()
    except OperationalError:
        anomaly = None
    if anomaly is None:
        raise HTTPException(status_code=404, detail="Anomaly not found")
    return AnomalyEventResponse.model_validate(anomaly)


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
    try:
        anomaly = db.query(AnomalyEvent).filter(AnomalyEvent.id == anomaly_id).first()
    except OperationalError:
        anomaly = None
    if anomaly is None:
        return AcknowledgeResponse(success=False, message="Anomaly not found")

    anomaly.acknowledged = True
    db.commit()
    return AcknowledgeResponse(success=True, message="Anomaly acknowledged")


@router.get("/status", response_model=SystemStatusResponse)
def get_system_status(db: Session = Depends(get_db)) -> SystemStatusResponse:
    """
    Get overall system status.

    Returns:
        System status summary
    """
    settings = get_settings()
    uptime = time.time() - _startup_time

    try:
        total_readings = db.query(SensorReading).count()
        total_anomalies = db.query(AnomalyEvent).count()
        unacknowledged = db.query(AnomalyEvent).filter(AnomalyEvent.acknowledged == False).count()
    except OperationalError:
        total_readings = 0
        total_anomalies = 0
        unacknowledged = 0

    return SystemStatusResponse(
        status="running",
        uptime_seconds=uptime,
        sensor_count=len(settings.sensor_types),
        total_readings=total_readings,
        total_anomalies=total_anomalies,
        unacknowledged_anomalies=unacknowledged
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
    try:
        simulator = get_default_simulator()
        readings = simulator.generate_and_save(inject_anomaly=inject_anomaly)
        return [SensorReadingResponse.model_validate(r) for r in readings]
    except OperationalError:
        return []
