# Task 9: Integration & Polish

## System Overview

This task wires all components together, adds error handling, finalizes API documentation, and creates comprehensive project documentation. It ensures all pieces work together seamlessly, handles edge cases, and prepares the project for deployment. This includes updating main.py with proper middleware, creating the README, and performing end-to-end testing verification.

## Files to Implement

### README.md

**Responsibilities:**
- Project overview and purpose
- Installation instructions
- Usage guide
- API documentation overview
- Development setup
- Testing instructions

**Public Interface:**
```markdown
# LibreWatch

## Overview
{Project description}

## Quick Start
{Installation and running instructions}

## Features
{Feature list}

## API Endpoints
{Summary of available endpoints}

## Configuration
{Environment variables and settings}

## Development
{Setup for development}

## Testing
{How to run tests}
```

**Dependencies:**
- None

**Example Structure:**
```markdown
# LibreWatch

A real-time manufacturing line monitoring dashboard that simulates IoT sensor
data from glucose monitoring device production equipment, detects anomalies
using statistical thresholds, and logs events to a SQL database.

## Quick Start

### Prerequisites
- Python 3.11+
- pip

### Installation

1. Clone the repository
2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running

Start the server:
```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000 in your browser.

## Features

- **Real-time Sensor Monitoring**: Live dashboard with WebSocket updates
- **Anomaly Detection**: Statistical threshold monitoring with alerts
- **Event Logging**: SQL-based audit trail for all sensor readings
- **Validation Reports**: HTML/PDF reports for compliance documentation

## API Endpoints

### Sensors
- `GET /api/sensors` - List all sensor types
- `GET /api/sensors/{type}/readings` - Get historical readings
- `GET /api/sensors/{type}/latest` - Get most recent reading
- `GET /api/sensors/{type}/health` - Get sensor health status

### Anomalies
- `GET /api/anomalies` - List anomaly events
- `POST /api/anomalies/{id}/acknowledge` - Acknowledge an anomaly

### WebSocket
- `ws://host/ws/sensors` - Real-time sensor data stream

## Configuration

Environment variables (prefix with `LIBREWATCH_`):
- `DATABASE_URL` - SQLite database path (default: `sqlite:///./librewatch.db`)
- `SAMPLING_INTERVAL_SECONDS` - Sensor sampling rate (default: `1.0`)

## Testing

Run all tests:
```bash
pytest tests/
```

Run with coverage:
```bash
pytest tests/ --cov=app
```
```

### app/main.py (updates)

**Responsibilities:**
- Add CORS middleware for API access
- Add request logging middleware
- Configure proper exception handlers
- Enable API documentation (Swagger/OpenAPI)
- Finalize startup/shutdown events

**Public Interface:**
```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

# Application with full configuration
app: FastAPI = FastAPI(
    title="LibreWatch API",
    description="Real-time manufacturing line monitoring dashboard",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions with proper logging."""
    ...

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    """Handle validation errors."""
    ...

# Health check endpoint
@app.get("/health")
async def health_check() -> dict:
    """
    Health check endpoint for monitoring.

    Returns:
        {"status": "healthy", "version": "0.1.0"}
    """
    ...
```

**Dependencies:**
- All previous tasks
- fastapi.middleware.cors

**Example Usage:**
```bash
# Check API documentation
curl http://localhost:8000/docs

# Health check
curl http://localhost:8000/health
# {"status": "healthy", "version": "0.1.0"}
```

### tests/integration/test_integration.py (updates)

**Responsibilities:**
- End-to-end workflow tests
- Full system integration verification
- API + WebSocket + Database integration tests

**Public Interface:**
```python
import pytest
from httpx import AsyncClient
from app.main import app
from app.database import init_db

@pytest.fixture
async def client():
    """Async test client fixture."""
    ...

class TestFullWorkflow:
    """End-to-end integration tests."""

    async def test_sensor_to_database_flow(self, client):
        """Test: Generate reading -> Store in DB -> Retrieve via API."""
        ...

    async def test_anomaly_detection_flow(self, client):
        """Test: Generate anomaly -> Detect -> Store -> Retrieve."""
        ...

    async def test_report_generation_flow(self, client):
        """Test: Generate readings -> Create report."""
        ...

    async def test_websocket_broadcast(self, client):
        """Test: WebSocket connection receives readings."""
        ...

    async def test_dashboard_loads(self, client):
        """Test: Dashboard page loads with correct content."""
        ...
```

**Dependencies:**
- pytest
- httpx
- All application modules

## Dependency Contracts (Read-Only)

This task integrates all previous tasks. Key contracts:

### From task-2: app/database.py
```python
def init_db() -> None: ...
def get_db() -> Generator[Session, None, None]: ...
```

### From task-3: app/simulator.py
```python
def get_default_simulator() -> SensorSimulator: ...
```

### From task-4: app/detector.py
```python
def get_default_detector() -> AnomalyDetector: ...
```

### From task-5: app/routes/api.py
```python
router: APIRouter  # Prefix: /api
```

### From task-6: app/routes/websocket.py
```python
router: APIRouter
async def start_sensor_broadcast() -> None: ...
async def stop_sensor_broadcast() -> None: ...
```

### From task-7: app/reporter.py
```python
def get_default_reporter() -> ReportGenerator: ...
```

### From task-8: templates and static files
- templates/index.html
- static/css/style.css
- static/js/dashboard.js

## Test Expectations

Tests should verify:
- Application starts without errors
- Health check endpoint returns correct response
- CORS headers are present in responses
- API documentation is accessible at /docs
- Exception handlers return proper JSON responses
- Full workflow: sensor reading -> database -> API retrieval
- Full workflow: anomaly detection -> event creation -> API retrieval
- Full workflow: readings -> report generation
- WebSocket connections receive broadcast messages
- Dashboard page loads and includes all sensor panels
- Static files are served correctly
- Database is initialized on startup
- Application shuts down cleanly
- README contains all required sections
- README instructions are accurate
