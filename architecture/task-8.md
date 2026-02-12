# Task 8: Dashboard Frontend

## System Overview

This task implements the web dashboard frontend for LibreWatch. The dashboard displays real-time sensor values using WebSocket connections, historical trend charts using Chart.js, and alert notifications for anomalies. HTMX is used for server interactions where needed. The frontend consists of HTML templates, CSS styling, and JavaScript for WebSocket handling and chart updates.

## Files to Implement

### templates/index.html

**Responsibilities:**
- Main dashboard layout with sensor panels
- Real-time value displays for each sensor
- Trend chart containers
- Alert notification area
- Navigation and controls

**Public Interface:**
```html
<!-- Template receives these variables from FastAPI -->
{{ request }}                  {# Starlette Request object #}
{{ sensors }}                  {# List of sensor type names #}
{{ thresholds }}               {# Dict of threshold configs per sensor #}

<!-- Required DOM elements for JavaScript -->
<div id="sensor-{sensor_type}">    {# Sensor value display panels #}
<canvas id="chart-{sensor_type}">  {# Chart.js canvas elements #}
<div id="alerts-container">        {# Alert notification container #}
<div id="connection-status">       {# WebSocket connection indicator #}
```

**Dependencies:**
- Chart.js (CDN or static)
- HTMX (CDN or static)
- dashboard.js (custom JavaScript)
- style.css (custom styles)

**Example Structure:**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LibreWatch Dashboard</title>
    <link rel="stylesheet" href="/static/css/style.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://unpkg.com/htmx.org@1.9.10"></script>
</head>
<body>
    <header>
        <h1>LibreWatch</h1>
        <div id="connection-status">Connecting...</div>
        <nav>
            <a href="/">Dashboard</a>
            <a href="/reports">Reports</a>
        </nav>
    </header>

    <main>
        <section id="alerts-container">
            <!-- Alert notifications appear here -->
        </section>

        <section id="sensors-grid">
            {% for sensor in sensors %}
            <div class="sensor-panel" id="sensor-{{ sensor }}">
                <h3>{{ sensor | title }}</h3>
                <div class="current-value">
                    <span class="value">--</span>
                    <span class="unit">{{ thresholds[sensor].unit }}</span>
                </div>
                <div class="status-indicator"></div>
                <canvas id="chart-{{ sensor }}"></canvas>
            </div>
            {% endfor %}
        </section>
    </main>

    <footer>
        <p>LibreWatch - Manufacturing Line Monitor</p>
    </footer>

    <script src="/static/js/dashboard.js"></script>
</body>
</html>
```

### static/css/style.css

**Responsibilities:**
- Dashboard layout styling
- Sensor panel design
- Status indicator colors (healthy/warning/critical)
- Alert notification styles
- Responsive design for various screen sizes

**Public Interface:**
```css
/* Key CSS classes used by JavaScript */
.sensor-panel              /* Container for each sensor */
.sensor-panel.healthy      /* Green status */
.sensor-panel.warning      /* Yellow status */
.sensor-panel.critical     /* Red status */
.current-value .value      /* Large number display */
.alert-notification        /* Alert toast container */
.alert-notification.warning
.alert-notification.critical
#connection-status.connected
#connection-status.disconnected
```

**Dependencies:**
- None (pure CSS)

**Example Structure:**
```css
/* Reset and base */
* { box-sizing: border-box; }
body { font-family: system-ui, sans-serif; margin: 0; }

/* Layout */
header { /* Navigation bar */ }
main { padding: 1rem; }
#sensors-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 1rem;
}

/* Sensor panels */
.sensor-panel {
    background: #fff;
    border-radius: 8px;
    padding: 1rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.sensor-panel.healthy { border-left: 4px solid #22c55e; }
.sensor-panel.warning { border-left: 4px solid #eab308; }
.sensor-panel.critical { border-left: 4px solid #ef4444; }

/* Current value display */
.current-value .value { font-size: 3rem; font-weight: bold; }
.current-value .unit { font-size: 1.5rem; color: #666; }

/* Alerts */
#alerts-container { /* Fixed position for notifications */ }
.alert-notification { /* Toast notification style */ }

/* Connection status */
#connection-status.connected { color: #22c55e; }
#connection-status.disconnected { color: #ef4444; }

/* Responsive */
@media (max-width: 768px) { /* Mobile adjustments */ }
```

### static/js/dashboard.js

**Responsibilities:**
- Establish WebSocket connection to /ws/sensors
- Update sensor value displays in real-time
- Update Chart.js charts with new readings
- Display alert notifications for anomalies
- Handle connection/reconnection logic

**Public Interface:**
```javascript
// Global objects accessible for debugging
window.LibreWatch = {
    charts: {},           // Chart.js instances by sensor type
    connection: null,     // WebSocket connection
    latestReadings: {},   // Most recent reading per sensor
    config: {
        wsUrl: 'ws://localhost:8000/ws/sensors',
        maxDataPoints: 50,  // Points to keep in charts
        reconnectDelay: 3000
    }
};

// Main functions
function initDashboard(): void
    // Initialize WebSocket connection and charts

function connectWebSocket(): WebSocket
    // Create and configure WebSocket connection

function handleReadings(readings: SensorReading[]): void
    // Process incoming sensor readings

function handleAnomaly(anomaly: AnomalyData): void
    // Display alert notification

function updateSensorDisplay(reading: SensorReading): void
    // Update DOM with new sensor value

function updateChart(reading: SensorReading): void
    // Add data point to sensor's chart

function showAlert(anomaly: AnomalyData): void
    // Create and display alert notification

function dismissAlert(alertId: string): void
    // Remove alert notification

function setConnectionStatus(connected: boolean): void
    // Update connection status indicator

function initCharts(): void
    // Create Chart.js instances for each sensor
```

**Dependencies:**
- Chart.js (loaded in HTML)
- DOM elements defined in index.html

**Example Implementation:**
```javascript
// dashboard.js
(function() {
    'use strict';

    const config = {
        wsUrl: `ws://${window.location.host}/ws/sensors`,
        maxDataPoints: 50,
        reconnectDelay: 3000
    };

    const charts = {};
    let ws = null;

    function init() {
        initCharts();
        connectWebSocket();
    }

    function initCharts() {
        const sensors = ['temperature', 'humidity', 'pressure', 'vibration'];
        sensors.forEach(sensor => {
            const ctx = document.getElementById(`chart-${sensor}`);
            if (ctx) {
                charts[sensor] = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: sensor,
                            data: [],
                            borderColor: '#3b82f6',
                            tension: 0.1
                        }]
                    },
                    options: {
                        responsive: true,
                        scales: {
                            x: { display: false },
                            y: { beginAtZero: false }
                        }
                    }
                });
            }
        });
    }

    function connectWebSocket() {
        ws = new WebSocket(config.wsUrl);

        ws.onopen = () => setConnectionStatus(true);
        ws.onclose = () => {
            setConnectionStatus(false);
            setTimeout(connectWebSocket, config.reconnectDelay);
        };
        ws.onmessage = (event) => {
            const msg = JSON.parse(event.data);
            if (msg.type === 'readings') {
                handleReadings(msg.data);
            } else if (msg.type === 'anomaly') {
                handleAnomaly(msg.data);
            }
        };
    }

    function handleReadings(readings) {
        readings.forEach(reading => {
            updateSensorDisplay(reading);
            updateChart(reading);
        });
    }

    function handleAnomaly(anomaly) {
        showAlert(anomaly);
        // Update panel status
        const panel = document.getElementById(`sensor-${anomaly.sensor_type}`);
        if (panel) {
            panel.classList.remove('healthy', 'warning', 'critical');
            panel.classList.add(anomaly.severity);
        }
    }

    function updateSensorDisplay(reading) {
        const panel = document.getElementById(`sensor-${reading.sensor_type}`);
        if (panel) {
            const valueEl = panel.querySelector('.value');
            if (valueEl) {
                valueEl.textContent = reading.value.toFixed(2);
            }
        }
    }

    function updateChart(reading) {
        const chart = charts[reading.sensor_type];
        if (chart) {
            const now = new Date().toLocaleTimeString();
            chart.data.labels.push(now);
            chart.data.datasets[0].data.push(reading.value);

            // Keep only last N points
            if (chart.data.labels.length > config.maxDataPoints) {
                chart.data.labels.shift();
                chart.data.datasets[0].data.shift();
            }
            chart.update('none');
        }
    }

    function showAlert(anomaly) {
        const container = document.getElementById('alerts-container');
        const alert = document.createElement('div');
        alert.className = `alert-notification ${anomaly.severity}`;
        alert.innerHTML = `
            <strong>${anomaly.sensor_type}</strong>: ${anomaly.message}
            <button onclick="this.parentElement.remove()">×</button>
        `;
        container.appendChild(alert);

        // Auto-dismiss after 10 seconds
        setTimeout(() => alert.remove(), 10000);
    }

    function setConnectionStatus(connected) {
        const el = document.getElementById('connection-status');
        if (el) {
            el.textContent = connected ? 'Connected' : 'Disconnected';
            el.className = connected ? 'connected' : 'disconnected';
        }
    }

    // Initialize when DOM is ready
    document.addEventListener('DOMContentLoaded', init);

    // Export for debugging
    window.LibreWatch = { charts, config };
})();
```

## Dependency Contracts (Read-Only)

### From task-6: app/routes/websocket.py

WebSocket message format for readings:
```json
{
    "type": "readings",
    "data": [
        {
            "sensor_type": "temperature",
            "value": 25.5,
            "unit": "°C",
            "timestamp": "2024-01-15T10:30:00Z"
        }
    ]
}
```

WebSocket message format for anomalies:
```json
{
    "type": "anomaly",
    "data": {
        "sensor_type": "temperature",
        "value": 35.0,
        "severity": "critical",
        "message": "Temperature exceeded maximum threshold"
    }
}
```

### From task-6: app/main.py

```python
app: FastAPI  # Serves static files at /static
templates: Jinja2Templates  # Renders index.html at /

@app.get("/")
async def dashboard(request: Request):
    # Passes sensors and thresholds to template
    ...
```

### From task-2: app/config.py

```python
class Settings(BaseSettings):
    sensor_types: list[str]  # ["temperature", "humidity", "pressure", "vibration"]
    default_thresholds: Dict[str, Dict[str, float]]  # Includes "unit" for each sensor
```

## Test Expectations

Tests should verify:
- `index.html` renders without errors
- `index.html` includes all required sensor panels
- `index.html` includes Chart.js and HTMX scripts
- `index.html` links to style.css and dashboard.js
- `style.css` is valid CSS
- `style.css` defines status classes (healthy, warning, critical)
- `style.css` includes responsive breakpoints
- `dashboard.js` is valid JavaScript (no syntax errors)
- `dashboard.js` initializes charts for all sensors
- `dashboard.js` establishes WebSocket connection
- `dashboard.js` handles readings messages correctly
- `dashboard.js` handles anomaly messages correctly
- `dashboard.js` updates sensor value displays
- `dashboard.js` updates charts with new data
- `dashboard.js` shows alert notifications
- `dashboard.js` handles WebSocket reconnection
- Connection status indicator updates on connect/disconnect
- Charts limit data points to maxDataPoints
- Alerts auto-dismiss after timeout
