# LibreWatch - Technical Specification

## Tech Stack

- **Language**: Python 3.11+
- **Web Framework**: FastAPI (REST API + WebSocket for real-time data)
- **Frontend**: HTML/CSS/JavaScript with HTMX for reactivity (no heavy framework needed)
- **Database**: SQLite (simple, file-based, good for validation demos)
- **Charts**: Chart.js (lightweight, browser-based)
- **Reports**: Jinja2 templates for HTML reports, WeasyPrint for PDF export

## Features

### 1. Sensor Simulator
Generates realistic time-series data for 4 sensor types:
- Temperature (°C)
- Humidity (%)
- Pressure (PSI)
- Vibration (mm/s)

Includes configurable drift and occasional anomaly injection for testing.

### 2. Anomaly Detection
Statistical threshold monitoring:
- Upper/lower control limits per sensor
- Rolling average comparison
- Configurable alert thresholds

### 3. Event Logging
SQL-based audit trail:
- Timestamped sensor readings
- Anomaly events with severity levels
- System state changes

### 4. Validation Reports
Automated report generation:
- HTML summary reports
- PDF export capability
- Sensor health status
- Anomaly history

### 5. Dashboard
Real-time web interface:
- Live sensor value display
- Historical trend charts
- Alert notifications
- System status indicators

## File Structure

```
librewatch/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration settings
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Database setup
│   ├── simulator.py         # Sensor data generator
│   ├── detector.py          # Anomaly detection logic
│   ├── reporter.py          # Report generation
│   └── routes/
│       ├── __init__.py
│       ├── api.py           # REST endpoints
│       └── websocket.py     # Real-time data stream
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── dashboard.js
├── templates/
│   ├── index.html           # Dashboard page
│   └── report.html          # Report template
├── tests/
│   ├── __init__.py
│   ├── test_simulator.py
│   ├── test_detector.py
│   └── test_reporter.py
├── requirements.txt
└── README.md
```

## Dependencies

```
fastapi==0.109.0
uvicorn==0.27.0
sqlalchemy==2.0.25
jinja2==3.1.3
python-multipart==0.0.6
websockets==12.0
weasyprint==60.2
pytest==7.4.4
httpx==0.26.0
```

## Running the Project

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run the server
```bash
uvicorn app.main:app --reload
```

### Access the dashboard
Open http://localhost:8000 in a browser.

### Run tests
```bash
pytest tests/
```
