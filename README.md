# LibreWatch

A real-time manufacturing line monitoring dashboard that simulates IoT sensor data from glucose monitoring device production equipment, detects anomalies using statistical thresholds, and logs events to a SQL database.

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

### System
- `GET /api/status` - Get system status
- `POST /api/simulate/reading` - Trigger a sensor reading simulation
- `GET /health` - Health check endpoint

### WebSocket
- `ws://host/ws/sensors` - Real-time sensor data stream

### Documentation
- `GET /docs` - Swagger/OpenAPI documentation
- `GET /redoc` - ReDoc documentation
- `GET /openapi.json` - OpenAPI schema

## Configuration

Environment variables (prefix with `LIBREWATCH_`):
- `DATABASE_URL` - SQLite database path (default: `sqlite:///./librewatch.db`)
- `SAMPLING_INTERVAL_SECONDS` - Sensor sampling rate (default: `1.0`)

## Development

### Project Structure

```
app/
├── main.py           # FastAPI application entry point
├── config.py         # Configuration settings
├── database.py       # Database connection and session management
├── models.py         # SQLAlchemy models
├── schemas.py        # Pydantic schemas
├── simulator.py      # Sensor data simulator
├── detector.py       # Anomaly detection
├── reporter.py       # Report generation
└── routes/
    ├── api.py        # REST API endpoints
    └── websocket.py  # WebSocket handlers

templates/            # Jinja2 templates
static/               # CSS and JavaScript files
tests/                # Test suite
```

### Setup for Development

1. Create and activate virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run in development mode:
   ```bash
   uvicorn app.main:app --reload
   ```

## Testing

Run all tests:
```bash
pytest tests/
```

Run with coverage:
```bash
pytest tests/ --cov=app
```

Run specific test file:
```bash
pytest tests/unit/test_task_9_integration_polish.py -v
```
