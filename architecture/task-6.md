# Task 6: WebSocket Real-time Stream

## System Overview

This task implements the WebSocket endpoint for streaming live sensor data to connected clients. It integrates with the sensor simulator to generate readings at regular intervals and broadcasts them to all connected WebSocket clients. The WebSocket handler also integrates with the anomaly detector to send real-time alerts when anomalies are detected. This enables the dashboard frontend to display live sensor values and alert notifications.

## Files to Implement

### app/routes/websocket.py

**Responsibilities:**
- Handle WebSocket connections for real-time data streaming
- Broadcast sensor readings to connected clients
- Send anomaly alerts in real-time
- Manage connection lifecycle (connect/disconnect)

**Public Interface:**
```python
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Set
import asyncio
import json

# Router for WebSocket endpoints
router: APIRouter = APIRouter(tags=["websocket"])

class ConnectionManager:
    """
    Manages WebSocket connections and broadcasting.

    Handles multiple client connections and provides methods
    for broadcasting messages to all connected clients.
    """

    def __init__(self):
        """Initialize connection manager with empty connection set."""
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        """
        Accept a new WebSocket connection.

        Args:
            websocket: The WebSocket connection to accept
        """
        ...

    def disconnect(self, websocket: WebSocket) -> None:
        """
        Remove a WebSocket connection.

        Args:
            websocket: The WebSocket connection to remove
        """
        ...

    async def broadcast(self, message: dict) -> None:
        """
        Send a message to all connected clients.

        Args:
            message: Dictionary to send as JSON
        """
        ...

    async def send_personal(self, websocket: WebSocket, message: dict) -> None:
        """
        Send a message to a specific client.

        Args:
            websocket: Target WebSocket connection
            message: Dictionary to send as JSON
        """
        ...

    @property
    def connection_count(self) -> int:
        """Return number of active connections."""
        ...

# Global connection manager instance
manager: ConnectionManager = ConnectionManager()

@router.websocket("/ws/sensors")
async def sensor_stream(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time sensor data streaming.

    Streams sensor readings at the configured sampling interval.
    Also sends anomaly alerts when detected.

    Message format for readings:
    {
        "type": "readings",
        "data": [
            {"sensor_type": "temperature", "value": 25.5, "unit": "°C", "timestamp": "..."},
            ...
        ]
    }

    Message format for anomalies:
    {
        "type": "anomaly",
        "data": {
            "sensor_type": "temperature",
            "value": 35.0,
            "severity": "critical",
            "message": "Temperature exceeded maximum threshold"
        }
    }

    Args:
        websocket: WebSocket connection
    """
    ...

@router.websocket("/ws/anomalies")
async def anomaly_stream(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time anomaly alerts only.

    Useful for clients that only want to receive alerts,
    not continuous sensor readings.

    Args:
        websocket: WebSocket connection
    """
    ...

async def start_sensor_broadcast() -> None:
    """
    Start the background task that generates and broadcasts sensor readings.

    Should be called on application startup.
    """
    ...

async def stop_sensor_broadcast() -> None:
    """
    Stop the background sensor broadcast task.

    Should be called on application shutdown.
    """
    ...

def get_connection_manager() -> ConnectionManager:
    """Return the global connection manager instance."""
    return manager
```

**Dependencies:**
- fastapi (APIRouter, WebSocket, WebSocketDisconnect)
- app.simulator (get_default_simulator, SensorSimulator)
- app.detector (get_default_detector, AnomalyDetector)
- app.models (SensorReading)

**Example Usage:**
```python
# In main.py
from fastapi import FastAPI
from app.routes.websocket import router as ws_router, start_sensor_broadcast, stop_sensor_broadcast

app = FastAPI()
app.include_router(ws_router)

@app.on_event("startup")
async def startup():
    asyncio.create_task(start_sensor_broadcast())

@app.on_event("shutdown")
async def shutdown():
    await stop_sensor_broadcast()

# JavaScript client:
# const ws = new WebSocket("ws://localhost:8000/ws/sensors");
# ws.onmessage = (event) => {
#     const msg = JSON.parse(event.data);
#     if (msg.type === "readings") {
#         updateSensorDisplay(msg.data);
#     } else if (msg.type === "anomaly") {
#         showAlert(msg.data);
#     }
# };
```

### app/main.py

**Responsibilities:**
- Create and configure FastAPI application
- Include all routers (API and WebSocket)
- Set up static file serving
- Configure startup/shutdown events
- Initialize database on startup

**Public Interface:**
```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from typing import AsyncGenerator

# Application instance
app: FastAPI

# Template engine for rendering HTML
templates: Jinja2Templates

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan context manager.

    Handles startup and shutdown events:
    - Initialize database
    - Start sensor broadcast
    - Stop sensor broadcast on shutdown
    """
    ...

# Routes
@app.get("/")
async def dashboard(request: Request):
    """
    Render the main dashboard page.

    Returns:
        HTML template response
    """
    ...

@app.get("/reports")
async def reports_page(request: Request):
    """
    Render the reports page.

    Returns:
        HTML template response
    """
    ...
```

**Dependencies:**
- fastapi (FastAPI, Request)
- fastapi.staticfiles (StaticFiles)
- fastapi.templating (Jinja2Templates)
- app.routes.api (api_router)
- app.routes.websocket (ws_router, start_sensor_broadcast, stop_sensor_broadcast)
- app.database (init_db)

**Example Usage:**
```bash
# Run the application
uvicorn app.main:app --reload

# Access endpoints:
# http://localhost:8000/ - Dashboard
# http://localhost:8000/api/sensors - REST API
# ws://localhost:8000/ws/sensors - WebSocket stream
```

## Dependency Contracts (Read-Only)

### From task-3: app/simulator.py

```python
class SensorSimulator:
    async def stream_readings_async(self) -> AsyncGenerator[list[SensorReading], None]:
        """Async generator for real-time sensor streaming."""
        ...

    def generate_and_save(self, inject_anomaly: bool = False) -> list[SensorReading]:
        ...

def get_default_simulator() -> SensorSimulator: ...
```

### From task-4: app/detector.py

```python
@dataclass
class DetectionResult:
    reading: SensorReading
    is_anomaly: bool
    severity: Optional[SeverityLevel]
    message: Optional[str]
    anomaly_event: Optional[AnomalyEvent]

class AnomalyDetector:
    def detect_and_save(self, readings: list[SensorReading]) -> list[DetectionResult]:
        ...

def get_default_detector() -> AnomalyDetector: ...
```

### From task-5: app/routes/api.py

```python
router: APIRouter  # REST API router
```

### From task-2: app/database.py

```python
def init_db() -> None:
    """Create all database tables."""
    ...
```

### From task-2: app/models.py

```python
class SensorReading(Base):
    def to_dict(self) -> dict: ...
```

## Test Expectations

Tests should verify:
- `ConnectionManager` accepts new WebSocket connections
- `ConnectionManager` removes disconnected clients
- `ConnectionManager.broadcast()` sends to all connected clients
- `ConnectionManager.send_personal()` sends to specific client
- `connection_count` property returns correct count
- WebSocket `/ws/sensors` accepts connections
- WebSocket `/ws/sensors` sends readings with correct message format
- WebSocket `/ws/sensors` includes anomaly alerts
- WebSocket `/ws/anomalies` only sends anomaly alerts
- `start_sensor_broadcast()` starts background task
- `stop_sensor_broadcast()` stops background task
- `app.main` includes API router at `/api`
- `app.main` includes WebSocket router
- `app.main` serves static files from `/static`
- Dashboard page renders at `/`
- Database is initialized on startup
- Application shuts down cleanly
