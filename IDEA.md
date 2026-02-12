# LibreWatch

A real-time manufacturing line monitoring dashboard that simulates IoT sensor data from glucose monitoring device production equipment, detects anomalies using statistical thresholds, and logs events to a SQL database with automated validation reports.

## Why This Fits the Role

This project directly aligns with Abbott's Systems Engineering Intern responsibilities: supporting manufacturing through machine monitoring system development, working with Industry 4.0/IoT technologies, automated testing, SQL database querying, and operating within validation-focused workflows. It demonstrates understanding of computerized system validation concepts in a regulated environment while showcasing practical skills in the exact technology stack mentioned in the job description.

## Key Features

- **IoT Sensor Simulation**: Generate realistic time-series data (temperature, humidity, pressure, vibration) mimicking production line sensors for FreeStyle Libre manufacturing
- **Anomaly Detection Engine**: Statistical threshold monitoring with configurable alerts when sensor readings drift outside acceptable ranges
- **SQL Event Logging**: Structured database schema for audit-ready event tracking, supporting the traceability requirements of medical device manufacturing
- **Validation Report Generator**: Automated PDF/HTML reports summarizing system state, anomalies detected, and sensor health—aligned with CSV (Computerized System Validation) documentation practices
- **Dashboard UI**: Clean web interface showing real-time sensor feeds, historical trends, and system status indicators
