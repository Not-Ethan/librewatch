"""Report generation for LibreWatch."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Optional

from jinja2 import Environment, FileSystemLoader
from sqlalchemy import func

from app.database import get_db_context
from app.models import AnomalyEvent, SensorReading, SystemState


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
    sensor_summaries: list[SensorSummary] = field(default_factory=list)
    anomaly_events: list[dict] = field(default_factory=list)
    system_state: dict = field(default_factory=dict)
    total_readings: int = 0
    total_anomalies: int = 0
    recommendations: list[str] = field(default_factory=list)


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
        if template_dir is None:
            template_dir = Path(__file__).parent.parent / "templates"
        self._template_dir = template_dir
        self._env = Environment(loader=FileSystemLoader(str(template_dir)))

    def generate_report_data(self, config: ReportConfig) -> ReportData:
        """
        Gather data for report generation.

        Args:
            config: Report configuration

        Returns:
            ReportData with all necessary information
        """
        now = datetime.now(timezone.utc)
        start_time = config.start_time or (now - timedelta(days=1))
        end_time = config.end_time or now

        # Generate title based on report type
        if config.title:
            title = config.title
        else:
            title_map = {
                ReportType.DAILY_SUMMARY: "Daily Summary Report",
                ReportType.ANOMALY_REPORT: "Anomaly Report",
                ReportType.SENSOR_HEALTH: "Sensor Health Report",
                ReportType.FULL_VALIDATION: "Full Validation Report",
            }
            title = title_map.get(config.report_type, "LibreWatch Report")

        # Gather sensor summaries
        sensor_summaries: list[SensorSummary] = []
        total_readings = 0
        total_anomalies = 0

        with get_db_context() as db:
            # Get distinct sensor types
            if config.sensor_types:
                sensor_types = config.sensor_types
            else:
                sensor_type_query = db.query(SensorReading.sensor_type).distinct()
                sensor_types = [row[0] for row in sensor_type_query.all()]

            # Get summary for each sensor type
            for sensor_type in sensor_types:
                summary = self.get_sensor_summary(sensor_type, start_time, end_time)
                sensor_summaries.append(summary)
                total_readings += summary.reading_count
                total_anomalies += summary.anomaly_count

            # Get anomaly events
            anomaly_query = db.query(AnomalyEvent).filter(
                AnomalyEvent.timestamp >= start_time,
                AnomalyEvent.timestamp <= end_time
            )
            if config.sensor_types:
                anomaly_query = anomaly_query.filter(
                    AnomalyEvent.sensor_type.in_(config.sensor_types)
                )
            anomaly_events = [event.to_dict() for event in anomaly_query.all()]

            # Get latest system state
            latest_state = db.query(SystemState).order_by(
                SystemState.timestamp.desc()
            ).first()
            system_state = latest_state.to_dict() if latest_state else {"status": "unknown"}

        # Build report data
        report_data = ReportData(
            title=title,
            generated_at=now,
            period_start=start_time,
            period_end=end_time,
            sensor_summaries=sensor_summaries,
            anomaly_events=anomaly_events,
            system_state=system_state,
            total_readings=total_readings,
            total_anomalies=total_anomalies,
            recommendations=[]
        )

        # Generate recommendations
        report_data.recommendations = self.generate_recommendations(report_data)

        return report_data

    def render_html(self, data: ReportData) -> str:
        """
        Render report data to HTML.

        Args:
            data: Report data to render

        Returns:
            HTML string
        """
        template = self._env.get_template("report.html")
        return template.render(
            title=data.title,
            generated_at=data.generated_at,
            period_start=data.period_start,
            period_end=data.period_end,
            sensor_summaries=data.sensor_summaries,
            anomaly_events=data.anomaly_events,
            system_state=data.system_state,
            total_readings=data.total_readings,
            total_anomalies=data.total_anomalies,
            recommendations=data.recommendations
        )

    def generate_html_report(self, config: ReportConfig) -> str:
        """
        Generate complete HTML report.

        Args:
            config: Report configuration

        Returns:
            HTML string
        """
        data = self.generate_report_data(config)
        return self.render_html(data)

    def generate_pdf_report(self, config: ReportConfig) -> bytes:
        """
        Generate PDF report.

        Args:
            config: Report configuration

        Returns:
            PDF content as bytes
        """
        from weasyprint import HTML

        html_content = self.generate_html_report(config)
        pdf_document = HTML(string=html_content)
        return pdf_document.write_pdf()

    def save_html_report(self, config: ReportConfig, output_path: Path) -> Path:
        """
        Generate and save HTML report to file.

        Args:
            config: Report configuration
            output_path: Where to save the report

        Returns:
            Path to saved file
        """
        html_content = self.generate_html_report(config)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html_content, encoding="utf-8")
        return output_path

    def save_pdf_report(self, config: ReportConfig, output_path: Path) -> Path:
        """
        Generate and save PDF report to file.

        Args:
            config: Report configuration
            output_path: Where to save the report

        Returns:
            Path to saved file
        """
        pdf_content = self.generate_pdf_report(config)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(pdf_content)
        return output_path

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
        with get_db_context() as db:
            # Get reading statistics
            stats = db.query(
                func.count(SensorReading.id).label("count"),
                func.min(SensorReading.value).label("min_value"),
                func.max(SensorReading.value).label("max_value"),
                func.avg(SensorReading.value).label("avg_value")
            ).filter(
                SensorReading.sensor_type == sensor_type,
                SensorReading.timestamp >= start_time,
                SensorReading.timestamp <= end_time
            ).first()

            # Get unit from first reading
            first_reading = db.query(SensorReading).filter(
                SensorReading.sensor_type == sensor_type
            ).first()
            unit = first_reading.unit if first_reading else ""

            # Count anomalies for this sensor
            anomaly_count = db.query(func.count(AnomalyEvent.id)).filter(
                AnomalyEvent.sensor_type == sensor_type,
                AnomalyEvent.timestamp >= start_time,
                AnomalyEvent.timestamp <= end_time
            ).scalar() or 0

            # Determine status based on anomalies
            reading_count = stats.count or 0
            if reading_count == 0:
                status = "healthy"
            elif anomaly_count == 0:
                status = "healthy"
            else:
                # Check for critical anomalies
                critical_count = db.query(func.count(AnomalyEvent.id)).filter(
                    AnomalyEvent.sensor_type == sensor_type,
                    AnomalyEvent.timestamp >= start_time,
                    AnomalyEvent.timestamp <= end_time,
                    AnomalyEvent.severity == "critical"
                ).scalar() or 0
                if critical_count > 0:
                    status = "critical"
                else:
                    status = "warning"

            return SensorSummary(
                sensor_type=sensor_type,
                reading_count=reading_count,
                min_value=float(stats.min_value) if stats.min_value is not None else 0.0,
                max_value=float(stats.max_value) if stats.max_value is not None else 0.0,
                avg_value=float(stats.avg_value) if stats.avg_value is not None else 0.0,
                anomaly_count=anomaly_count,
                unit=unit,
                status=status
            )

    def generate_recommendations(self, data: ReportData) -> list[str]:
        """
        Generate recommendations based on report data.

        Args:
            data: Report data to analyze

        Returns:
            List of recommendation strings
        """
        recommendations = []

        # Check for critical sensors
        critical_sensors = [s for s in data.sensor_summaries if s.status == "critical"]
        for sensor in critical_sensors:
            recommendations.append(
                f"URGENT: {sensor.sensor_type.title()} sensor has critical anomalies. "
                f"Investigate immediately."
            )

        # Check for warning sensors
        warning_sensors = [s for s in data.sensor_summaries if s.status == "warning"]
        for sensor in warning_sensors:
            recommendations.append(
                f"Review {sensor.sensor_type.title()} sensor readings - "
                f"{sensor.anomaly_count} anomalies detected."
            )

        # Check overall anomaly rate
        if data.total_readings > 0:
            anomaly_rate = data.total_anomalies / data.total_readings
            if anomaly_rate > 0.1:
                recommendations.append(
                    "High anomaly rate detected (>10%). Consider reviewing sensor "
                    "calibration and environmental factors."
                )
            elif anomaly_rate > 0.05:
                recommendations.append(
                    "Moderate anomaly rate detected (>5%). Monitor sensor trends closely."
                )

        # Check for sensors with no readings
        no_data_sensors = [s for s in data.sensor_summaries if s.reading_count == 0]
        for sensor in no_data_sensors:
            recommendations.append(
                f"No readings from {sensor.sensor_type.title()} sensor. "
                f"Verify sensor connectivity."
            )

        # If no issues, report healthy status
        if not recommendations:
            recommendations.append("All sensors operating within normal parameters.")

        return recommendations


def get_default_reporter() -> ReportGenerator:
    """
    Factory function that creates a reporter with default settings.

    Returns:
        Configured ReportGenerator instance
    """
    return ReportGenerator()


def generate_daily_report(date: Optional[datetime] = None) -> str:
    """
    Generate daily summary report as HTML.

    Args:
        date: Date for report (defaults to today)

    Returns:
        HTML string
    """
    reporter = get_default_reporter()
    now = date or datetime.now(timezone.utc)

    # Get start of day
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1)

    config = ReportConfig(
        report_type=ReportType.DAILY_SUMMARY,
        start_time=start_of_day,
        end_time=end_of_day,
        title=f"Daily Summary Report - {start_of_day.strftime('%Y-%m-%d')}"
    )
    return reporter.generate_html_report(config)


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
    reporter = get_default_reporter()
    config = ReportConfig(
        report_type=ReportType.ANOMALY_REPORT,
        start_time=start_time,
        end_time=end_time,
        sensor_types=sensor_types,
        title="Anomaly Report"
    )
    return reporter.generate_html_report(config)
