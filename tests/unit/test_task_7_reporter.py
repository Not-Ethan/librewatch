"""Unit tests for Task 7: Report Generation."""

import pytest
from datetime import datetime, timedelta
from pathlib import Path


class TestReportGenerator:
    """Tests for ReportGenerator class."""

    def test_reporter_instantiation_default(self):
        """Verify ReportGenerator can be instantiated with defaults."""
        from app.reporter import ReportGenerator
        reporter = ReportGenerator()
        assert reporter is not None

    def test_reporter_instantiation_custom_template_dir(self):
        """Verify ReportGenerator can be instantiated with custom template dir."""
        from app.reporter import ReportGenerator
        template_dir = Path(__file__).parent.parent.parent / "templates"
        reporter = ReportGenerator(template_dir=template_dir)
        assert reporter is not None

    def test_generate_report_data_returns_report_data(self):
        """Verify generate_report_data returns ReportData."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType, ReportData
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        data = reporter.generate_report_data(config)
        assert data is not None
        assert isinstance(data, ReportData)

    def test_report_data_has_required_fields(self):
        """Verify ReportData has all required fields."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        data = reporter.generate_report_data(config)
        assert hasattr(data, "title")
        assert hasattr(data, "generated_at")
        assert hasattr(data, "period_start")
        assert hasattr(data, "period_end")
        assert hasattr(data, "sensor_summaries")
        assert hasattr(data, "anomaly_events")
        assert hasattr(data, "total_readings")
        assert hasattr(data, "total_anomalies")
        assert hasattr(data, "recommendations")

    def test_render_html_returns_string(self):
        """Verify render_html returns a string."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        data = reporter.generate_report_data(config)
        html = reporter.render_html(data)
        assert isinstance(html, str)

    def test_generate_html_report_returns_string(self):
        """Verify generate_html_report returns a string."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        html = reporter.generate_html_report(config)
        assert isinstance(html, str)

    def test_generate_pdf_report_returns_bytes(self):
        """Verify generate_pdf_report returns bytes."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        pdf = reporter.generate_pdf_report(config)
        assert isinstance(pdf, bytes)

    def test_save_html_report_returns_path(self):
        """Verify save_html_report returns path."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        output_path = Path("/tmp/test_report.html")
        result = reporter.save_html_report(config, output_path)
        assert isinstance(result, Path)

    def test_save_pdf_report_returns_path(self):
        """Verify save_pdf_report returns path."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        output_path = Path("/tmp/test_report.pdf")
        result = reporter.save_pdf_report(config, output_path)
        assert isinstance(result, Path)

    def test_get_sensor_summary_returns_summary(self):
        """Verify get_sensor_summary returns SensorSummary."""
        from app.reporter import ReportGenerator, SensorSummary
        reporter = ReportGenerator()
        now = datetime.utcnow()
        summary = reporter.get_sensor_summary(
            sensor_type="temperature",
            start_time=now - timedelta(days=1),
            end_time=now
        )
        assert summary is not None
        assert isinstance(summary, SensorSummary)
        assert summary.sensor_type == "temperature"

    def test_generate_recommendations_returns_list(self):
        """Verify generate_recommendations returns list."""
        from app.reporter import ReportGenerator, ReportConfig, ReportType
        reporter = ReportGenerator()
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        data = reporter.generate_report_data(config)
        recommendations = reporter.generate_recommendations(data)
        assert isinstance(recommendations, list)


class TestReportConfig:
    """Tests for ReportConfig dataclass."""

    def test_report_config_creation(self):
        """Verify ReportConfig can be created."""
        from app.reporter import ReportConfig, ReportType
        config = ReportConfig(report_type=ReportType.DAILY_SUMMARY)
        assert config.report_type == ReportType.DAILY_SUMMARY

    def test_report_config_with_time_range(self):
        """Verify ReportConfig accepts time range."""
        from app.reporter import ReportConfig, ReportType
        now = datetime.utcnow()
        config = ReportConfig(
            report_type=ReportType.ANOMALY_REPORT,
            start_time=now - timedelta(hours=24),
            end_time=now
        )
        assert config.start_time is not None
        assert config.end_time is not None

    def test_report_config_with_sensor_filter(self):
        """Verify ReportConfig accepts sensor filter."""
        from app.reporter import ReportConfig, ReportType
        config = ReportConfig(
            report_type=ReportType.SENSOR_HEALTH,
            sensor_types=["temperature", "humidity"]
        )
        assert config.sensor_types is not None
        assert len(config.sensor_types) == 2


class TestReportType:
    """Tests for ReportType enum."""

    def test_report_type_values(self):
        """Verify ReportType has expected values."""
        from app.reporter import ReportType
        assert ReportType.DAILY_SUMMARY.value == "daily_summary"
        assert ReportType.ANOMALY_REPORT.value == "anomaly_report"
        assert ReportType.SENSOR_HEALTH.value == "sensor_health"
        assert ReportType.FULL_VALIDATION.value == "full_validation"


class TestSensorSummary:
    """Tests for SensorSummary dataclass."""

    def test_sensor_summary_creation(self):
        """Verify SensorSummary can be created."""
        from app.reporter import SensorSummary
        summary = SensorSummary(
            sensor_type="temperature",
            reading_count=100,
            min_value=18.5,
            max_value=27.3,
            avg_value=23.1,
            anomaly_count=2,
            unit="°C",
            status="healthy"
        )
        assert summary.sensor_type == "temperature"
        assert summary.reading_count == 100


class TestConvenienceFunctions:
    """Tests for convenience functions."""

    def test_get_default_reporter(self):
        """Verify get_default_reporter returns ReportGenerator."""
        from app.reporter import get_default_reporter, ReportGenerator
        reporter = get_default_reporter()
        assert reporter is not None
        assert isinstance(reporter, ReportGenerator)

    def test_generate_daily_report_returns_string(self):
        """Verify generate_daily_report returns string."""
        from app.reporter import generate_daily_report
        result = generate_daily_report()
        assert isinstance(result, str)

    def test_generate_anomaly_report_returns_string(self):
        """Verify generate_anomaly_report returns string."""
        from app.reporter import generate_anomaly_report
        now = datetime.utcnow()
        result = generate_anomaly_report(
            start_time=now - timedelta(days=1),
            end_time=now
        )
        assert isinstance(result, str)
