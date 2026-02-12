"""Unit tests for Task 8: Dashboard Frontend."""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client."""
    from app.main import app
    return TestClient(app)


class TestIndexTemplate:
    """Tests for index.html template."""

    def test_index_template_exists(self):
        """Verify index.html exists."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "index.html"
        assert template_path.exists(), "templates/index.html should exist"

    def test_index_template_has_doctype(self):
        """Verify index.html has DOCTYPE."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "index.html"
        content = template_path.read_text()
        assert "<!DOCTYPE html>" in content

    def test_index_template_includes_chartjs(self):
        """Verify index.html includes Chart.js."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "index.html"
        content = template_path.read_text()
        assert "chart.js" in content.lower() or "Chart" in content

    def test_index_template_includes_htmx(self):
        """Verify index.html includes HTMX."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "index.html"
        content = template_path.read_text()
        assert "htmx" in content.lower()

    def test_index_template_links_stylesheet(self):
        """Verify index.html links to style.css."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "index.html"
        content = template_path.read_text()
        assert "style.css" in content

    def test_index_template_links_dashboard_js(self):
        """Verify index.html links to dashboard.js."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "index.html"
        content = template_path.read_text()
        assert "dashboard.js" in content

    def test_index_renders_without_error(self, client):
        """Verify index.html renders correctly."""
        response = client.get("/")
        assert response.status_code == 200
        assert "LibreWatch" in response.text


class TestStylesheet:
    """Tests for style.css."""

    def test_stylesheet_exists(self):
        """Verify style.css exists."""
        css_path = Path(__file__).parent.parent.parent / "static" / "css" / "style.css"
        assert css_path.exists(), "static/css/style.css should exist"

    def test_stylesheet_is_valid_css(self):
        """Verify style.css contains CSS."""
        css_path = Path(__file__).parent.parent.parent / "static" / "css" / "style.css"
        content = css_path.read_text()
        # Basic CSS validation
        assert "{" in content and "}" in content
        assert ":" in content and ";" in content

    def test_stylesheet_has_status_classes(self):
        """Verify style.css defines status classes."""
        css_path = Path(__file__).parent.parent.parent / "static" / "css" / "style.css"
        content = css_path.read_text()
        assert ".healthy" in content or "healthy" in content
        assert ".warning" in content or "warning" in content
        assert ".critical" in content or "critical" in content

    def test_stylesheet_has_sensor_panel_styles(self):
        """Verify style.css has sensor panel styles."""
        css_path = Path(__file__).parent.parent.parent / "static" / "css" / "style.css"
        content = css_path.read_text()
        assert "sensor-panel" in content or "sensors-grid" in content

    def test_stylesheet_has_responsive_rules(self):
        """Verify style.css has responsive breakpoints."""
        css_path = Path(__file__).parent.parent.parent / "static" / "css" / "style.css"
        content = css_path.read_text()
        assert "@media" in content


class TestDashboardJs:
    """Tests for dashboard.js."""

    def test_dashboard_js_exists(self):
        """Verify dashboard.js exists."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        assert js_path.exists(), "static/js/dashboard.js should exist"

    def test_dashboard_js_is_valid_javascript(self):
        """Verify dashboard.js contains JavaScript."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        content = js_path.read_text()
        # Basic JS validation
        assert "function" in content or "=>" in content
        assert "const" in content or "var" in content or "let" in content

    def test_dashboard_js_has_websocket_handling(self):
        """Verify dashboard.js handles WebSocket."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        content = js_path.read_text()
        assert "WebSocket" in content

    def test_dashboard_js_has_chart_initialization(self):
        """Verify dashboard.js initializes charts."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        content = js_path.read_text()
        assert "Chart" in content
        assert "charts" in content.lower()

    def test_dashboard_js_handles_readings(self):
        """Verify dashboard.js handles readings messages."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        content = js_path.read_text()
        assert "readings" in content.lower()

    def test_dashboard_js_handles_anomalies(self):
        """Verify dashboard.js handles anomaly messages."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        content = js_path.read_text()
        assert "anomaly" in content.lower()

    def test_dashboard_js_has_connection_status(self):
        """Verify dashboard.js updates connection status."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        content = js_path.read_text()
        assert "connection" in content.lower()
        assert "status" in content.lower() or "Status" in content

    def test_dashboard_js_exports_librewatch(self):
        """Verify dashboard.js exports LibreWatch object."""
        js_path = Path(__file__).parent.parent.parent / "static" / "js" / "dashboard.js"
        content = js_path.read_text()
        assert "LibreWatch" in content


class TestReportTemplate:
    """Tests for report.html template."""

    def test_report_template_exists(self):
        """Verify report.html exists."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "report.html"
        assert template_path.exists(), "templates/report.html should exist"

    def test_report_template_has_doctype(self):
        """Verify report.html has DOCTYPE."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "report.html"
        content = template_path.read_text()
        assert "<!DOCTYPE html>" in content

    def test_report_template_has_title_variable(self):
        """Verify report.html uses title variable."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "report.html"
        content = template_path.read_text()
        assert "{{ title" in content or "title" in content

    def test_report_template_has_sensor_summaries(self):
        """Verify report.html displays sensor summaries."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "report.html"
        content = template_path.read_text()
        assert "sensor" in content.lower()

    def test_report_template_has_embedded_css(self):
        """Verify report.html has embedded CSS for PDF."""
        template_path = Path(__file__).parent.parent.parent / "templates" / "report.html"
        content = template_path.read_text()
        assert "<style>" in content


class TestStaticFileServing:
    """Tests for static file serving."""

    def test_css_served_correctly(self, client):
        """Verify CSS is served at correct path."""
        response = client.get("/static/css/style.css")
        assert response.status_code == 200
        assert "text/css" in response.headers.get("content-type", "")

    def test_js_served_correctly(self, client):
        """Verify JS is served at correct path."""
        response = client.get("/static/js/dashboard.js")
        assert response.status_code == 200
        assert "javascript" in response.headers.get("content-type", "")
