/**
 * LibreWatch Dashboard JavaScript
 * Handles WebSocket connections, Chart.js updates, and real-time UI updates
 */
(function() {
    'use strict';

    const config = {
        wsUrl: `ws://${window.location.host}/ws/sensors`,
        maxDataPoints: 50,
        reconnectDelay: 3000
    };

    const charts = {};
    let ws = null;
    let reconnectTimeout = null;

    /**
     * Initialize the dashboard
     */
    function init() {
        initCharts();
        connectWebSocket();
    }

    /**
     * Initialize Chart.js charts for each sensor
     */
    function initCharts() {
        const sensors = ['temperature', 'humidity', 'pressure', 'vibration'];

        sensors.forEach(sensor => {
            const canvas = document.getElementById(`chart-${sensor}`);
            if (canvas) {
                const ctx = canvas.getContext('2d');
                charts[sensor] = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: sensor,
                            data: [],
                            borderColor: getChartColor(sensor),
                            backgroundColor: getChartColor(sensor, 0.1),
                            borderWidth: 2,
                            fill: true,
                            tension: 0.3,
                            pointRadius: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: { display: false },
                            y: {
                                beginAtZero: false,
                                grid: { color: 'rgba(0,0,0,0.05)' }
                            }
                        },
                        animation: { duration: 0 }
                    }
                });
            }
        });
    }

    /**
     * Get color for a sensor's chart
     */
    function getChartColor(sensor, alpha = 1) {
        const colors = {
            temperature: `rgba(239, 68, 68, ${alpha})`,    // Red
            humidity: `rgba(59, 130, 246, ${alpha})`,       // Blue
            pressure: `rgba(34, 197, 94, ${alpha})`,        // Green
            vibration: `rgba(168, 85, 247, ${alpha})`       // Purple
        };
        return colors[sensor] || `rgba(107, 114, 128, ${alpha})`;
    }

    /**
     * Establish WebSocket connection
     */
    function connectWebSocket() {
        if (ws && ws.readyState === WebSocket.OPEN) {
            return;
        }

        ws = new WebSocket(config.wsUrl);

        ws.onopen = function() {
            setConnectionStatus(true);
            if (reconnectTimeout) {
                clearTimeout(reconnectTimeout);
                reconnectTimeout = null;
            }
        };

        ws.onclose = function() {
            setConnectionStatus(false);
            scheduleReconnect();
        };

        ws.onerror = function(error) {
            console.error('WebSocket error:', error);
        };

        ws.onmessage = function(event) {
            try {
                const msg = JSON.parse(event.data);
                if (msg.type === 'readings') {
                    handleReadings(msg.data);
                } else if (msg.type === 'anomaly') {
                    handleAnomaly(msg.data);
                }
            } catch (e) {
                console.error('Error parsing message:', e);
            }
        };
    }

    /**
     * Schedule reconnection attempt
     */
    function scheduleReconnect() {
        if (!reconnectTimeout) {
            reconnectTimeout = setTimeout(function() {
                reconnectTimeout = null;
                connectWebSocket();
            }, config.reconnectDelay);
        }
    }

    /**
     * Handle incoming sensor readings
     */
    function handleReadings(readings) {
        if (!Array.isArray(readings)) return;

        readings.forEach(function(reading) {
            updateSensorDisplay(reading);
            updateChart(reading);
        });
    }

    /**
     * Handle incoming anomaly alert
     */
    function handleAnomaly(anomaly) {
        showAlert(anomaly);

        // Update panel status
        const panel = document.getElementById(`sensor-${anomaly.sensor_type}`);
        if (panel) {
            panel.classList.remove('healthy', 'warning', 'critical');
            panel.classList.add(anomaly.severity);
        }
    }

    /**
     * Update sensor value display
     */
    function updateSensorDisplay(reading) {
        const panel = document.getElementById(`sensor-${reading.sensor_type}`);
        if (!panel) return;

        const valueEl = panel.querySelector('.value');
        if (valueEl) {
            valueEl.textContent = reading.value.toFixed(2);
        }

        // Reset status to healthy if not anomalous
        if (!panel.classList.contains('warning') && !panel.classList.contains('critical')) {
            panel.classList.add('healthy');
        }
    }

    /**
     * Update Chart.js chart with new reading
     */
    function updateChart(reading) {
        const chart = charts[reading.sensor_type];
        if (!chart) return;

        const now = new Date().toLocaleTimeString();
        chart.data.labels.push(now);
        chart.data.datasets[0].data.push(reading.value);

        // Keep only last N data points
        if (chart.data.labels.length > config.maxDataPoints) {
            chart.data.labels.shift();
            chart.data.datasets[0].data.shift();
        }

        chart.update('none');
    }

    /**
     * Display alert notification
     */
    function showAlert(anomaly) {
        const container = document.getElementById('alerts-container');
        if (!container) return;

        const alertId = `alert-${Date.now()}`;
        const alert = document.createElement('div');
        alert.id = alertId;
        alert.className = `alert-notification ${anomaly.severity}`;
        alert.innerHTML = `
            <div>
                <strong>${capitalizeFirst(anomaly.sensor_type)}</strong>: ${anomaly.message}
            </div>
            <button onclick="dismissAlert('${alertId}')" aria-label="Dismiss">&times;</button>
        `;

        container.appendChild(alert);

        // Auto-dismiss after 10 seconds
        setTimeout(function() {
            dismissAlert(alertId);
        }, 10000);
    }

    /**
     * Dismiss an alert notification
     */
    window.dismissAlert = function(alertId) {
        const alert = document.getElementById(alertId);
        if (alert) {
            alert.style.animation = 'slideIn 0.3s ease-out reverse';
            setTimeout(function() {
                alert.remove();
            }, 300);
        }
    };

    /**
     * Update connection status indicator
     */
    function setConnectionStatus(connected) {
        const el = document.getElementById('connection-status');
        if (el) {
            el.textContent = connected ? 'Connected' : 'Disconnected';
            el.className = connected ? 'connected' : 'disconnected';
        }
    }

    /**
     * Capitalize first letter of a string
     */
    function capitalizeFirst(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // Export for debugging
    window.LibreWatch = {
        charts: charts,
        config: config,
        connect: connectWebSocket
    };
})();
