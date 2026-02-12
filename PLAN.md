# LibreWatch - Implementation Plan

## Task 1: Project Setup
**Depends on:** None
**Description:** Create virtual environment, install dependencies, and set up the basic project structure with all required directories and empty `__init__.py` files.
**Deliverables:**
- `requirements.txt`
- `librewatch/` directory structure
- All `__init__.py` files
- Virtual environment created

## Task 2: Database & Models
**Depends on:** Task 1
**Description:** Implement SQLite database setup with SQLAlchemy models for sensor readings, anomaly events, and system state. Create configuration module.
**Deliverables:**
- `app/config.py` - Configuration settings
- `app/database.py` - Database connection and session management
- `app/models.py` - SQLAlchemy ORM models (SensorReading, AnomalyEvent, SystemState)

## Task 3: Sensor Simulator
**Depends on:** Task 2
**Description:** Build the sensor data generator that produces realistic time-series data for temperature, humidity, pressure, and vibration sensors. Include configurable drift and anomaly injection.
**Deliverables:**
- `app/simulator.py` - Sensor simulation logic
- `tests/test_simulator.py` - Unit tests for simulator

## Task 4: Anomaly Detection
**Depends on:** Task 2
**Description:** Implement statistical threshold monitoring with upper/lower control limits, rolling average comparison, and configurable alert thresholds.
**Deliverables:**
- `app/detector.py` - Anomaly detection logic
- `tests/test_detector.py` - Unit tests for detector

## Task 5: REST API Endpoints
**Depends on:** Tasks 3, 4
**Description:** Create FastAPI REST endpoints for sensor data retrieval, configuration, and historical queries.
**Deliverables:**
- `app/routes/api.py` - REST API endpoints
- `app/routes/__init__.py` - Route registration

## Task 6: WebSocket Real-time Stream
**Depends on:** Tasks 3, 5
**Description:** Implement WebSocket endpoint for streaming live sensor data to connected clients.
**Deliverables:**
- `app/routes/websocket.py` - WebSocket handler for real-time data
- `app/main.py` - FastAPI app entry point with route integration

## Task 7: Report Generation
**Depends on:** Task 4
**Description:** Build HTML and PDF report generation using Jinja2 templates and WeasyPrint. Include sensor health status and anomaly history.
**Deliverables:**
- `app/reporter.py` - Report generation logic
- `templates/report.html` - Report template
- `tests/test_reporter.py` - Unit tests for reporter

## Task 8: Dashboard Frontend
**Depends on:** Tasks 5, 6
**Description:** Create the web dashboard with HTMX for reactivity, Chart.js for trend visualization, and live sensor value display.
**Deliverables:**
- `templates/index.html` - Dashboard page
- `static/css/style.css` - Styling
- `static/js/dashboard.js` - Client-side logic for charts and WebSocket

## Task 9: Integration & Polish
**Depends on:** Tasks 7, 8
**Description:** Wire all components together, add error handling, finalize API documentation, and create README with usage instructions.
**Deliverables:**
- `README.md` - Project documentation
- Updated `app/main.py` with all routes and middleware
- End-to-end testing verification
