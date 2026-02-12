# LibreWatch

A real-time manufacturing line monitoring system that simulates IoT sensor data, detects anomalies using statistical thresholds, and generates validation reports. Built for production environments where equipment health monitoring and compliance documentation are critical.

## The Problem

Manufacturing lines generate continuous streams of sensor data that must be monitored for deviations. Traditional approaches either require expensive commercial solutions or cobbling together disparate tools. LibreWatch provides an integrated solution that handles data ingestion, anomaly detection, real-time visualization, and audit-ready reporting in a single, lightweight package.

## Features

- **Real-time Sensor Monitoring**: WebSocket-powered dashboard displays live readings from temperature, humidity, pressure, and vibration sensors with trend charts
- **Statistical Anomaly Detection**: Configurable thresholds with warning/critical severity levels and rolling average analysis
- **SQL Event Logging**: Complete audit trail of sensor readings and anomaly events with timestamps
- **Validation Reports**: Auto-generated HTML/PDF reports with sensor health summaries, anomaly history, and actionable recommendations
- **REST API**: Full CRUD operations for sensor data, anomalies, and system status

## Tech Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Web Framework | FastAPI | Async support, automatic OpenAPI docs, WebSocket handling |
| Database | SQLite + SQLAlchemy | Zero-config persistence, portable, ORM flexibility |
| Frontend | HTMX + Chart.js | Minimal JavaScript, real-time updates without SPA complexity |
| Templates | Jinja2 | Server-side rendering for dashboard and reports |
| PDF Export | WeasyPrint | Generates print-quality reports from HTML templates |

## Quick Start

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/librewatch.git
cd librewatch

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000 to view the dashboard.

### Running Tests

```bash
pytest tests/ -v
```

## Usage

### Dashboard

The main dashboard at `/` displays real-time sensor readings with:
- Live value updates via WebSocket
- Historical trend charts (last 50 readings)
- Color-coded health status (healthy/warning/critical)
- Alert notifications for anomalies

### API Endpoints

**Sensors**
```
GET  /api/sensors                    # List all sensor types
GET  /api/sensors/{type}/readings    # Historical readings with pagination
GET  /api/sensors/{type}/latest      # Most recent reading
GET  /api/sensors/{type}/health      # Sensor health status
```

**Anomalies**
```
GET  /api/anomalies                  # List anomalies with filters
POST /api/anomalies/{id}/acknowledge # Mark anomaly as reviewed
```

**System**
```
GET  /api/status                     # System status and metrics
POST /api/simulate/reading           # Trigger sensor reading (testing)
GET  /health                         # Health check endpoint
```

**WebSocket**
```
ws://host/ws/sensors                 # Real-time sensor data stream
ws://host/ws/anomalies               # Anomaly-only alerts
```

**Documentation**
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

### Configuration

Environment variables (prefix with `LIBREWATCH_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./librewatch.db` | Database connection string |
| `SAMPLING_INTERVAL_SECONDS` | `1.0` | Sensor polling rate |

## Project Structure

```
librewatch/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration with pydantic-settings
│   ├── database.py          # SQLAlchemy engine and session management
│   ├── models.py            # ORM models (SensorReading, AnomalyEvent, SystemState)
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── simulator.py         # Sensor data generator with drift and anomalies
│   ├── detector.py          # Anomaly detection with rolling averages
│   ├── reporter.py          # HTML/PDF report generation
│   └── routes/
│       ├── api.py           # REST endpoints
│       └── websocket.py     # Real-time data streaming
├── templates/
│   ├── index.html           # Dashboard template
│   └── report.html          # Validation report template
├── static/
│   ├── css/style.css        # Dashboard styles
│   └── js/dashboard.js      # WebSocket handling and Chart.js
├── tests/
│   ├── unit/                # Unit tests for each module
│   └── integration/         # End-to-end workflow tests
└── requirements.txt
```

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  Simulator  │────▶│   Detector   │────▶│  Database   │
└─────────────┘     └──────────────┘     └─────────────┘
       │                   │                    │
       │                   │                    │
       ▼                   ▼                    ▼
┌─────────────────────────────────────────────────────┐
│                    FastAPI App                       │
├─────────────┬───────────────┬───────────────────────┤
│  WebSocket  │   REST API    │      Dashboard        │
│   Stream    │   Endpoints   │    (Jinja2 + HTMX)    │
└─────────────┴───────────────┴───────────────────────┘
```

The sensor simulator generates readings at configurable intervals. Each reading passes through the anomaly detector which checks values against thresholds. All data is persisted to SQLite for historical queries and report generation. The dashboard receives real-time updates via WebSocket while the REST API serves historical data and system management functions.

## License

MIT
