# Task 7: Report Generation

## System Overview

This task implements the report generation system for LibreWatch. The reporter generates HTML and PDF validation reports containing sensor health status, anomaly history, and system state summaries. Reports are generated using Jinja2 templates and can be exported to PDF using WeasyPrint. The report format aligns with Computerized System Validation (CSV) documentation practices used in regulated manufacturing environments.

## Files to Implement

### app/reporter.py

**Responsibilities:**
- Generate HTML reports from templates
- Convert HTML reports to PDF
- Query database for report data
- Format data for report presentation
- Provide report generation API

**Public Interface:**
```python
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path
from enum import Enum

class ReportType(Enum):
    """Types of reports that can be generated."""
    DAILY_SUMMARY = "daily_summary"
    ANOMALY_REPORT = "anomaly_report"
    SENSOR_HEALTH = "sensor_health"
    FULL_VALIDATION = "full_validation"

@dataclass
class ReportConfig:
    """Configuration for report generation."""
    report_type: ReportType
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    sensor_types: Optional[list[str]] = None  # None = all sensors
    include_charts: bool = True
    title: Optional[str] = None

@dataclass
class SensorSummary:
    """Summary statistics for a sensor."""
    sensor_type: str
    reading_count: int
    min_value: float
    max_value: float
    avg_value: float
    anomaly_count: int
    unit: str
    status: str  # "healthy", "warning", "critical"

@dataclass
class ReportData:
    """Data structure for report content."""
    title: str
    generated_at: datetime
    period_start: datetime
    period_end: datetime
    sensor_summaries: list[SensorSummary]
    anomaly_events: list[dict]
    system_state: dict
    total_readings: int
    total_anomalies: int
    recommendations: list[str]

class ReportGenerator:
    """
    Generates validation reports for LibreWatch.

    Creates HTML and PDF reports containing sensor health status,
    anomaly history, and system state summaries aligned with
    CSV documentation practices.
    """

    def __init__(self, template_dir: Optional[Path] = None):
        """
        Initialize report generator.

        Args:
            template_dir: Directory containing Jinja2 templates.
                         Defaults to ./templates
        """
        ...

    def generate_report_data(self, config: ReportConfig) -> ReportData:
        """
        Gather data for report generation.

        Args:
            config: Report configuration

        Returns:
            ReportData with all necessary information
        """
        ...

    def render_html(self, data: ReportData) -> str:
        """
        Render report data to HTML.

        Args:
            data: Report data to render

        Returns:
            HTML string
        """
        ...

    def generate_html_report(self, config: ReportConfig) -> str:
        """
        Generate complete HTML report.

        Args:
            config: Report configuration

        Returns:
            HTML string
        """
        ...

    def generate_pdf_report(self, config: ReportConfig) -> bytes:
        """
        Generate PDF report.

        Args:
            config: Report configuration

        Returns:
            PDF content as bytes
        """
        ...

    def save_html_report(self, config: ReportConfig, output_path: Path) -> Path:
        """
        Generate and save HTML report to file.

        Args:
            config: Report configuration
            output_path: Where to save the report

        Returns:
            Path to saved file
        """
        ...

    def save_pdf_report(self, config: ReportConfig, output_path: Path) -> Path:
        """
        Generate and save PDF report to file.

        Args:
            config: Report configuration
            output_path: Where to save the report

        Returns:
            Path to saved file
        """
        ...

    def get_sensor_summary(
        self,
        sensor_type: str,
        start_time: datetime,
        end_time: datetime
    ) -> SensorSummary:
        """
        Get summary statistics for a sensor over a time period.

        Args:
            sensor_type: Type of sensor
            start_time: Start of period
            end_time: End of period

        Returns:
            SensorSummary with statistics
        """
        ...

    def generate_recommendations(self, data: ReportData) -> list[str]:
        """
        Generate recommendations based on report data.

        Args:
            data: Report data to analyze

        Returns:
            List of recommendation strings
        """
        ...

def get_default_reporter() -> ReportGenerator:
    """
    Factory function that creates a reporter with default settings.

    Returns:
        Configured ReportGenerator instance
    """
    ...

# Convenience functions
def generate_daily_report(date: Optional[datetime] = None) -> str:
    """
    Generate daily summary report as HTML.

    Args:
        date: Date for report (defaults to today)

    Returns:
        HTML string
    """
    ...

def generate_anomaly_report(
    start_time: datetime,
    end_time: datetime,
    sensor_types: Optional[list[str]] = None
) -> str:
    """
    Generate anomaly-focused report as HTML.

    Args:
        start_time: Start of period
        end_time: End of period
        sensor_types: Filter by sensor types

    Returns:
        HTML string
    """
    ...
```

**Dependencies:**
- jinja2 (Environment, FileSystemLoader)
- weasyprint (HTML, CSS) - for PDF generation
- app.models (SensorReading, AnomalyEvent, SystemState)
- app.database (get_db_context)
- app.detector (get_default_detector) - for health status

**Example Usage:**
```python
from app.reporter import ReportGenerator, ReportConfig, ReportType, get_default_reporter
from datetime import datetime, timedelta
from pathlib import Path

# Create reporter
reporter = get_default_reporter()

# Generate daily summary
config = ReportConfig(
    report_type=ReportType.DAILY_SUMMARY,
    start_time=datetime.now() - timedelta(days=1),
    end_time=datetime.now(),
    title="Daily Production Report"
)
html = reporter.generate_html_report(config)

# Save PDF report
pdf_path = reporter.save_pdf_report(config, Path("./reports/daily_report.pdf"))
print(f"Report saved to {pdf_path}")

# Generate anomaly report for specific sensors
config = ReportConfig(
    report_type=ReportType.ANOMALY_REPORT,
    start_time=datetime.now() - timedelta(hours=24),
    end_time=datetime.now(),
    sensor_types=["temperature", "pressure"]
)
pdf_bytes = reporter.generate_pdf_report(config)

# Use convenience function
from app.reporter import generate_daily_report
html = generate_daily_report()
```

### templates/report.html

**Responsibilities:**
- Define Jinja2 template for HTML reports
- Style report with embedded CSS for PDF compatibility
- Display sensor summaries, anomaly tables, and recommendations

**Public Interface:**
```html
<!-- Jinja2 template variables -->
{{ title }}                    {# Report title #}
{{ generated_at }}             {# Generation timestamp #}
{{ period_start }}             {# Report period start #}
{{ period_end }}               {# Report period end #}
{{ sensor_summaries }}         {# List of SensorSummary objects #}
{{ anomaly_events }}           {# List of anomaly event dicts #}
{{ system_state }}             {# System state dict #}
{{ total_readings }}           {# Total reading count #}
{{ total_anomalies }}          {# Total anomaly count #}
{{ recommendations }}          {# List of recommendation strings #}
```

**Dependencies:**
- Jinja2 template syntax
- CSS for styling (embedded for PDF compatibility)

**Example Template Structure:**
```html
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
    <style>
        /* Report styles for print/PDF */
    </style>
</head>
<body>
    <header>
        <h1>{{ title }}</h1>
        <p>Generated: {{ generated_at }}</p>
        <p>Period: {{ period_start }} to {{ period_end }}</p>
    </header>

    <section class="summary">
        <h2>Sensor Summary</h2>
        <!-- Sensor summary table -->
    </section>

    <section class="anomalies">
        <h2>Anomaly Events</h2>
        <!-- Anomaly event list -->
    </section>

    <section class="recommendations">
        <h2>Recommendations</h2>
        <!-- Recommendation list -->
    </section>

    <footer>
        <p>LibreWatch Validation Report</p>
    </footer>
</body>
</html>
```

## Dependency Contracts (Read-Only)

### From task-2: app/models.py

```python
class SensorReading(Base):
    __tablename__ = "sensor_readings"
    id: int
    sensor_type: str
    value: float
    unit: str
    timestamp: datetime

    def to_dict(self) -> dict: ...

class AnomalyEvent(Base):
    __tablename__ = "anomaly_events"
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

    def to_dict(self) -> dict: ...

class SystemState(Base):
    __tablename__ = "system_states"
    id: int
    state: str
    message: str
    timestamp: datetime

    def to_dict(self) -> dict: ...
```

### From task-2: app/database.py

```python
@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    ...
```

### From task-4: app/detector.py

```python
class AnomalyDetector:
    def get_sensor_health(self, sensor_type: str) -> dict:
        """Returns {"sensor_type": str, "status": str, ...}"""
        ...

def get_default_detector() -> AnomalyDetector: ...
```

## Test Expectations

Tests should verify:
- `ReportGenerator` can be instantiated with default template dir
- `ReportGenerator` can be instantiated with custom template dir
- `generate_report_data()` returns `ReportData` with required fields
- `generate_report_data()` respects time range filters
- `generate_report_data()` respects sensor type filters
- `render_html()` produces valid HTML string
- `generate_html_report()` creates complete HTML report
- `generate_pdf_report()` creates valid PDF bytes
- `save_html_report()` writes file to specified path
- `save_pdf_report()` writes file to specified path
- `get_sensor_summary()` calculates correct statistics (min, max, avg)
- `get_sensor_summary()` returns correct anomaly count
- `generate_recommendations()` produces list of strings
- Critical anomalies generate appropriate recommendations
- `ReportType` enum has all expected values
- Template renders sensor summaries correctly
- Template renders anomaly events correctly
- Template includes header with title and timestamps
- PDF generation handles embedded CSS correctly
